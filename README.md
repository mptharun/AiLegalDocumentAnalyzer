# AI Legal Auditor 🛡️

An AI-powered legal document auditor that highlights risks and explains them in simple English.

## Features
- **Upload & Analyze**: Drag-and-drop legal PDFs.
- **AI Highlighting**: Automatically identifies and highlights in **bright red**:
  - Hidden Costs 💰
  - Privacy Risks 🔒
  - Cancellation Penalties ❌
  - Act of God Clauses ⛈️
- **Simple Explanations**: Explains complex legal jargon in 5th-grade English.
- **PDF Export**: Download the analyzed PDF with highlights.

## Tech Stack
- **Frontend**: React, Vite, Framer Motion, Lucide Icons.
- **Backend**: FastAPI (Python), PyMuPDF, OpenAI GPT-4o.
- **Styling**: Modern Vanilla CSS with Glassmorphism.

## How to Run
1. Make sure you have Python (version 3.8+) and Node.js installed.
2. Double-click `run.bat` in the root folder.
3. Open [http://localhost:5173](http://localhost:5173) in your browser.

## Project Structure
- `frontend/`: React application.
- `backend/`: FastAPI server and AI logic.
- `datasets/`: Place for sample documents.
- `backend/uploads/`: Original uploaded files.
- `backend/processed/`: Highlighted result files.
