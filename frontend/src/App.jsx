import React, { useState } from 'react';
import { Upload, FileText, ShieldAlert, DollarSign, XCircle, CloudRain, Download, Search, AlertTriangle } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

function App() {
    const [file, setFile] = useState(null);
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState(null);
    const [error, setError] = useState(null);

    const handleFileChange = (e) => {
        const selectedFile = e.target.files[0];
        if (selectedFile && selectedFile.type === 'application/pdf') {
            setFile(selectedFile);
            setError(null);
        } else {
            setError('Please select a valid PDF file.');
        }
    };

    const handleUpload = async () => {
        if (!file) return;

        setLoading(true);
        setResult(null);
        setError(null);

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch('/analyze', {
                method: 'POST',
                body: formData,
            });

            if (!response.ok) throw new Error('Failed to analyze PDF');

            const data = await response.json();
            if (data.success === false) {
                throw new Error(data.error || 'Failed to analyze PDF');
            }
            setResult(data);
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    const getIcon = (category) => {
        switch (category) {
            case 'Hidden Costs': return <DollarSign className="text-pink-500" />;
            case 'Privacy Risks': return <ShieldAlert className="text-pink-500" />;
            case 'Cancellation Penalties': return <XCircle className="text-pink-500" />;
            case 'Act of God': return <CloudRain className="text-pink-500" />;
            default: return <AlertTriangle className="text-pink-500" />;
        }
    };

    return (
        <div className="container">
            <header style={{ marginBottom: '3rem', textAlign: 'center' }}>
                <motion.h1
                    initial={{ opacity: 0, y: -20 }}
                    animate={{ opacity: 1, y: 0 }}
                    style={{ fontSize: '3.5rem', marginBottom: '1rem', background: 'linear-gradient(to right, #6366f1, #f43f5e)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}
                >
                    AI Legal Auditor
                </motion.h1>
                <motion.p
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    transition={{ delay: 0.2 }}
                    style={{ color: '#94a3b8', fontSize: '1.2rem' }}
                >
                    Audit your rental agreements and T&Cs for hidden risks in seconds.
                </motion.p>
            </header>

            {!result && !loading && (
                <motion.div
                    initial={{ opacity: 0, scale: 0.95 }}
                    animate={{ opacity: 1, scale: 1 }}
                    className="glass-card"
                    style={{ maxWidth: '700px', margin: '0 auto' }}
                >
                    <div
                        className="upload-zone"
                        onClick={() => document.getElementById('file-input').click()}
                    >
                        <Upload size={48} color="#6366f1" style={{ marginBottom: '1rem' }} />
                        <h3>{file ? file.name : "Drag & Drop Legal PDF here"}</h3>
                        <p style={{ marginTop: '0.5rem', color: '#94a3b8' }}>or click to browse files</p>
                        <input
                            id="file-input"
                            type="file"
                            accept=".pdf"
                            style={{ display: 'none' }}
                            onChange={handleFileChange}
                        />
                    </div>

                    {file && (
                        <div style={{ marginTop: '2rem', textAlign: 'center' }}>
                            <button className="btn btn-primary" onClick={handleUpload}>
                                <Search size={20} />
                                Analyze Document
                            </button>
                        </div>
                    )}

                    {error && (
                        <p style={{ color: '#f43f5e', marginTop: '1rem', textAlign: 'center' }}>{error}</p>
                    )}
                </motion.div>
            )}

            {loading && (
                <div style={{ textAlign: 'center', marginTop: '5rem' }}>
                    <span className="loader"></span>
                    <h2 style={{ marginTop: '2rem' }}>Analyzing clauses...</h2>
                    <p style={{ color: '#94a3b8' }}>Comparing against 5th-grade English standards.</p>
                </div>
            )}

            {result && (
                <div className="grid">
                    <motion.div
                        initial={{ opacity: 0, x: -20 }}
                        animate={{ opacity: 1, x: 0 }}
                    >
                        <div className="summary-section">
                            <h2 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1rem' }}>
                                <Search size={24} color="#6366f1" />
                                Audit Summary
                            </h2>
                            <p className="explanation">{result.analysis.summary}</p>

                            <div style={{ marginTop: '2rem', display: 'flex', gap: '1rem' }}>
                                <a
                                    href={result.highlighted_pdf_url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="btn btn-primary"
                                >
                                    <Download size={20} />
                                    Download Highlighted PDF
                                </a>
                                <button className="btn btn-outline" onClick={() => { setResult(null); setFile(null); }}>
                                    Upload New
                                </button>
                            </div>
                        </div>

                        <div className="findings">
                            <h3 style={{ marginBottom: '1.5rem' }}>Identified Clauses</h3>
                            <AnimatePresence>
                                {result.analysis.findings.map((finding, index) => (
                                    <motion.div
                                        key={index}
                                        initial={{ opacity: 0, y: 10 }}
                                        animate={{ opacity: 1, y: 0 }}
                                        transition={{ delay: index * 0.1 }}
                                        className="finding-card"
                                    >
                                        <span className="category-tag">
                                            {getIcon(finding.category)}
                                            {finding.category}
                                        </span>
                                        <p className="explanation"><strong>Simplified:</strong> {finding.simplified_explanation}</p>
                                        <div className="original-text">
                                            <strong>Original Text:</strong><br />
                                            {finding.original_text}
                                        </div>
                                    </motion.div>
                                ))}
                            </AnimatePresence>
                        </div>
                    </motion.div>

                    <motion.div
                        initial={{ opacity: 0, x: 20 }}
                        animate={{ opacity: 1, x: 0 }}
                        style={{ position: 'sticky', top: '2rem' }}
                    >
                        <div className="glass-card" style={{ height: 'fit-content' }}>
                            <h3 style={{ marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                <FileText size={20} color="#6366f1" />
                                Category Legend
                            </h3>
                            <ul style={{ listStyle: 'none', color: '#94a3b8', lineHeight: '2' }}>
                                <li style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                    <span style={{ width: '12px', height: '12px', background: '#f43f5e', borderRadius: '50%' }}></span>
                                    <strong>Red Highlights:</strong> Risks detected
                                </li>
                                <li>• <strong>Hidden Costs:</strong> Extra fees</li>
                                <li>• <strong>Privacy:</strong> Data sharing</li>
                                <li>• <strong>Cancellation:</strong> Refund terms</li>
                                <li>• <strong>Act of God:</strong> "Unlucky" events</li>
                            </ul>

                            <div style={{ marginTop: '2rem', padding: '1rem', background: 'rgba(99, 102, 241, 0.1)', borderRadius: '12px' }}>
                                <p style={{ fontSize: '0.9rem' }}>
                                    <strong>Pro Tip:</strong> Click the download button to get the PDF with all these clauses highlighted in bright red!
                                </p>
                            </div>
                        </div>
                    </motion.div>
                </div>
            )}
        </div>
    );
}

export default App;
