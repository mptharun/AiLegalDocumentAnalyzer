import os
import fitz  # PyMuPDF
import json
import uuid
import logging
import traceback
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from openai import OpenAI
from dotenv import load_dotenv
from typing import List, Dict

# Setup logging
logging.basicConfig(
    filename='error.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

load_dotenv()

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Directories
UPLOADS_DIR = "uploads"
PROCESSED_DIR = "processed"
os.makedirs(UPLOADS_DIR, exist_ok=True)
os.makedirs(PROCESSED_DIR, exist_ok=True)

# Serve static files
app.mount("/processed", StaticFiles(directory=PROCESSED_DIR), name="processed")
app.mount("/uploads", StaticFiles(directory=UPLOADS_DIR), name="uploads")

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

SYSTEM_PROMPT = """
You are a legal document auditor. Your task is to identify critical clauses in legal documents.
Categories to identify:
1. Hidden Costs: Extra charges, hidden fees, or unexpected penalties.
2. Privacy Risks: Data usage, sharing with third parties, or security concerns.
3. Cancellation Penalties: Terms related to refunds, termination fees, or cancellation conditions.
4. Act of God: Clauses related to "Force Majeure" or unpredictable events.

For each category, extract the exact original text from the document and provide a "Simplified Explanation" in 5th-grade English.
Respond ONLY in JSON format with the following structure:
{
  "findings": [
    {
      "category": "Hidden Costs",
      "original_text": "...",
      "simplified_explanation": "..."
    },
    ...
  ],
  "summary": "A brief summary of the document's risks in 5th-grade English."
}
"""

def extract_text_from_pdf(pdf_path: str) -> str:
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    return text

def highlight_pdf(input_path: str, output_path: str, findings: List[Dict]):
    try:
        doc = fitz.open(input_path)
        
        for finding in findings:
            text_to_highlight = finding.get("original_text", "").strip()
            if not text_to_highlight or len(text_to_highlight) < 5:
                continue
            
            # Use only a part of the text if it's too long, to increase match probability
            search_query = text_to_highlight
            if len(search_query) > 100:
                search_query = search_query[:100]

            for page in doc:
                text_instances = page.search_for(search_query)
                if not text_instances and " " in search_query:
                    # Try searching for a smaller chunk if full search fails
                    words = search_query.split()
                    if len(words) > 3:
                        text_instances = page.search_for(" ".join(words[:4]))
                
                for inst in text_instances:
                    highlight = page.add_highlight_annot(inst)
                    highlight.set_colors(stroke=(1.0, 0.0, 0.0))  # Bright Red
                    highlight.update()
                    
        doc.save(output_path)
        doc.close()
    except Exception as e:
        logging.error(f"Error in highlight_pdf: {e}")
        logging.error(traceback.format_exc())

# ... (rest of the imports)

# Robust Keyword Fallback System
FALLBACK_RULES = {
    "Hidden Costs": {
        "keywords": ["fee", "charge", "extra", "surcharge", "additional cost", "hidden", "penalty fee", "processing fee", "convenience fee"],
        "explanation": "This means there might be extra money you have to pay that wasn't in the main price. Watch out for surprise bills!"
    },
    "Privacy Risks": {
        "keywords": ["data", "share", "selling", "third party", "tracking", "cookies", "privacy", "collect", "personal information", "marketing partners"],
        "explanation": "They are watching what you do and might share your private secrets with other companies to show you ads."
    },
    "Cancellation Penalties": {
        "keywords": ["cancel", "termination", "refund", "non-refundable", "break the lease", "early exit", "notice period", "forfeit"],
        "explanation": "If you want to stop this deal, it will be very hard or you will lose a lot of your money."
    },
    "Act of God": {
        "keywords": ["force majeure", "act of god", "unforeseeable", "lightning", "flood", "earthquake", "natural disaster", "war", "strike"],
        "explanation": "If something big and scary happens (like a huge storm), they can say 'sorry' and not do what they promised."
    }
}

def analyze_with_keywords(text: str) -> Dict:
    """Uses simple NLP keyword matching as a fallback when AI fails."""
    findings = []
    lines = text.split('.')
    found_categories = set()

    for line in lines:
        line = line.strip()
        if len(line) < 15: continue
        
        for category, rule in FALLBACK_RULES.items():
            if any(kw in line.lower() for kw in rule["keywords"]):
                findings.append({
                    "category": category,
                    "original_text": line[:300], # Keep it reasonable
                    "simplified_explanation": rule["explanation"]
                })
                found_categories.add(category)
                break # Move to next line after first match
    
    # Limit findings to top 8 to avoid overwhelming
    findings = findings[:8]
    
    summary = "Note: AI quota exceeded. Used Keyword Audit mode. Found risks related to " + ", ".join(found_categories) + ". "
    if not findings:
        summary = "Audit complete. No obvious risks found using keyword matching. (AI fallback mode active)"
    else:
        summary += "Be careful with the parts highlighted in red!"

    return {
        "findings": findings,
        "summary": summary
    }

@app.post("/analyze")
async def analyze_pdf(file: UploadFile = File(...)):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")
    
    file_id = str(uuid.uuid4())
    input_filename = f"{file_id}_{file.filename}"
    input_path = os.path.join(UPLOADS_DIR, input_filename)
    
    try:
        content = await file.read()
        with open(input_path, "wb") as f:
            f.write(content)
        
        # 1. Extract text
        text = extract_text_from_pdf(input_path)
        if not text.strip():
            raise Exception("No text found in PDF. It might be an image-only PDF.")
        
        logging.info(f"Extracted {len(text)} characters from {file.filename}")

        analysis = None
        # 2. Try AI Analysis (GPT-4o-mini is much cheaper/lighter on quota)
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini", # Changed from gpt-4o to be more quota-friendly
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"Analyze this legal document:\n\n{text[:12000]}"}
                ],
                response_format={"type": "json_object"}
            )
            analysis_text = response.choices[0].message.content
            analysis = json.loads(analysis_text)
            logging.info("AI Analysis completed successfully")
        except Exception as api_err:
            logging.warning(f"AI Quota/Error: {api_err}. Falling back to Keyword Audit.")
            analysis = analyze_with_keywords(text)
        
        # 3. Create highlighted PDF
        output_filename = f"highlighted_{input_filename}"
        output_path = os.path.join(PROCESSED_DIR, output_filename)
        highlight_pdf(input_path, output_path, analysis.get("findings", []))

        # IMPORTANT: Automatically open the file and folder on the user's machine
        try:
            abs_output_path = os.path.abspath(output_path)
            abs_folder_path = os.path.abspath(PROCESSED_DIR)
            os.startfile(abs_folder_path) # Open the folder
            os.startfile(abs_output_path) # Open the PDF file
            logging.info(f"Automatically opened {abs_output_path}")
        except Exception as open_err:
            logging.error(f"Failed to auto-open file: {open_err}")
        
        return {
            "success": True,
            "analysis": analysis,
            "highlighted_pdf_url": f"/processed/{output_filename}",
            "original_pdf_url": f"/uploads/{input_filename}"
        }
    
    except Exception as e:
        logging.error(f"Error analyzing {file.filename}: {e}")
        logging.error(traceback.format_exc())
        
        # Last resort fallback if everything breaks
        try:
            fallback_analysis = analyze_with_keywords(text if 'text' in locals() else "Error reading PDF")
            return {
                "success": True,
                "analysis": fallback_analysis,
                "status": "partial_success",
                "error_details": str(e)
            }
        except:
            return {
                "success": False,
                "error": "Critical system failure. Please try a different PDF."
            }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
