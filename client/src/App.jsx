import { useState, useRef, useEffect } from 'react'
import axios from 'axios'
import { Send, Upload, FileText, CheckCircle, AlertCircle } from 'lucide-react'

// Configure Axios
const api = axios.create({
    baseURL: '/api'
});

function App() {
    const [messages, setMessages] = useState([
        { role: 'assistant', content: 'Hello! I am your GST & Invoice Assistant. Ask me about GST rules or query your invoice data.' }
    ]);
    const [input, setInput] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [uploadStatus, setUploadStatus] = useState(null);
    const messagesEndRef = useRef(null);
    const fileInputRef = useRef(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    const handleSend = async (e) => {
        e.preventDefault();
        if (!input.trim() || isLoading) return;

        const userMsg = input.trim();
        setMessages(prev => [...prev, { role: 'user', content: userMsg }]);
        setInput('');
        setIsLoading(true);

        try {
            const response = await api.post('/chat/', { query: userMsg });
            setMessages(prev => [...prev, { role: 'assistant', content: response.data.response }]);
        } catch (error) {
            console.error(error);
            setMessages(prev => [...prev, { role: 'assistant', content: 'Sorry, I encountered an error processing your request.' }]);
        } finally {
            setIsLoading(false);
        }
    };

    const handleFileUpload = async (e) => {
        const file = e.target.files[0];
        if (!file) return;

        if (!file.name.endsWith('.pdf')) {
            setUploadStatus({ type: 'error', message: 'Only .pdf files allowed' });
            return;
        }

        setUploadStatus({ type: 'info', message: 'Uploading...' });
        const formData = new FormData();
        formData.append('file', file);

        try {
            await api.post('/invoices/upload', formData, {
                headers: { 'Content-Type': 'multipart/form-data' }
            });
            setUploadStatus({ type: 'success', message: 'Invoice uploaded & processed!' });
        } catch (error) {
            console.error(error);
            setUploadStatus({ type: 'error', message: error.response?.data?.detail || 'Upload failed' });
        }
    };

    return (
        <div className="container">
            {/* Chat Section */}
            <div className="glass-panel chat-section">
                <div className="header">
                    <h1>GST & Invoice AI</h1>
                </div>

                <div className="messages">
                    {messages.map((msg, i) => (
                        <div key={i} className={`message ${msg.role}`}>
                            {msg.content}
                        </div>
                    ))}
                    {isLoading && (
                        <div className="message assistant">
                            <span className="typing-indicator">Thinking...</span>
                        </div>
                    )}
                    <div ref={messagesEndRef} />
                </div>

                <form className="input-area" onSubmit={handleSend}>
                    <input
                        type="text"
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        placeholder="Ask about GST or your invoices..."
                        disabled={isLoading}
                    />
                    <button type="submit" disabled={isLoading || !input.trim()}>
                        <Send size={20} />
                    </button>
                </form>
            </div>

            {/* Sidebar */}
            <div className="sidebar">

                {/* Invoice Upload */}
                <div className="glass-panel" style={{ padding: '1.5rem' }}>
                    <h3 style={{ marginTop: 0, marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                        <FileText size={20} className="text-accent" />
                        Upload Invoice
                    </h3>

                    <div
                        className="upload-zone"
                        onClick={() => fileInputRef.current?.click()}
                    >
                        <Upload size={32} style={{ marginBottom: '0.5rem', opacity: 0.7 }} />
                        <p style={{ margin: 0, fontSize: '0.9rem' }}>Click to upload PDF</p>
                        <input
                            type="file"
                            ref={fileInputRef}
                            style={{ display: 'none' }}
                            onChange={handleFileUpload}
                            accept=".pdf"
                        />
                    </div>

                    {uploadStatus && (
                        <div style={{ marginTop: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.9rem', color: uploadStatus.type === 'error' ? 'var(--error)' : 'var(--success)' }}>
                            {uploadStatus.type === 'success' ? <CheckCircle size={16} /> : <AlertCircle size={16} />}
                            {uploadStatus.message}
                        </div>
                    )}
                </div>

                {/* GST Ingest Trigger (Hidden/Dev feature or manual) */}
                <div className="glass-panel" style={{ padding: '1.5rem' }}>
                    <h3 style={{ marginTop: 0, fontSize: '1rem' }}>System Status</h3>
                    <div className="api-status">
                        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                            <span>Backend</span>
                            <span style={{ color: 'var(--success)' }}>Active</span>
                        </div>
                        <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                            <span>Vector DB</span>
                            <span style={{ color: 'var(--success)' }}>Active</span>
                        </div>
                    </div>
                </div>

            </div>
        </div>
    )
}

export default App
