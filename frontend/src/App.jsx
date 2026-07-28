import { useState } from 'react';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

function App() {
  const [inputType, setInputType] = useState('url'); // 'url' or 'file'
  const [source, setSource] = useState('');
  const [file, setFile] = useState(null);
  const [language, setLanguage] = useState('english');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  // Chat State
  const [messages, setMessages] = useState([]);
  const [question, setQuestion] = useState('');
  const [chatLoading, setChatLoading] = useState(false);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError('');

    if (inputType === 'url' && !source.trim()) {
      setError('Please enter a YouTube URL or local file path.');
      return;
    }
    if (inputType === 'file' && !file) {
      setError('Please select an audio or video file to upload.');
      return;
    }

    setLoading(true);
    setResult(null);
    setMessages([]);

    try {
      let response;
      if (inputType === 'url') {
        response = await fetch(`${API_BASE_URL}/process`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ source: source.trim(), language }),
          mode: 'cors',
        });
      } else {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('language', language);
        response = await fetch(`${API_BASE_URL}/upload`, {
          method: 'POST',
          body: formData,
          mode: 'cors',
        });
      }

      if (!response.ok) {
        let detail = await response.text();
        try {
          const json = JSON.parse(detail);
          detail = json.detail || json.error || detail;
        } catch (_e) {
          // keep text
        }
        throw new Error(detail || `HTTP ${response.status}`);
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err.message || 'An unexpected error occurred while processing.');
    } finally {
      setLoading(false);
    }
  };

  const handleSendQuestion = async (e) => {
    e.preventDefault();
    if (!question.trim() || chatLoading) return;

    const userMessage = question.trim();
    setQuestion('');
    setMessages((prev) => [...prev, { role: 'user', content: userMessage }]);
    setChatLoading(true);

    try {
      const response = await fetch(`${API_BASE_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: userMessage }),
      });

      if (!response.ok) {
        let detail = await response.text();
        try {
          const json = JSON.parse(detail);
          detail = json.detail || detail;
        } catch (_e) {}
        throw new Error(detail || `HTTP ${response.status}`);
      }

      const data = await response.json();
      setMessages((prev) => [...prev, { role: 'assistant', content: data.answer }]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: `⚠️ Error: ${err.message}` },
      ]);
    } finally {
      setChatLoading(false);
    }
  };

  return (
    <div className="app-container">
      <header className="hero-header">
        <div className="badge">AI-POWERED VIDEO ASSISTANT</div>
        <h1>Video & Meeting Intelligence Agent</h1>
        <p>Transcribe audio, extract actionable insights, and ask question using RAG engine.</p>
      </header>

      <main className="main-content">
        <div className="input-card">
          <div className="tab-group">
            <button
              type="button"
              className={`tab-btn ${inputType === 'url' ? 'active' : ''}`}
              onClick={() => setInputType('url')}
            >
              🔗 URL / Path
            </button>
            <button
              type="button"
              className={`tab-btn ${inputType === 'file' ? 'active' : ''}`}
              onClick={() => setInputType('file')}
            >
              📁 File Upload
            </button>
          </div>

          <form onSubmit={handleSubmit} className="form-grid">
            {inputType === 'url' ? (
              <div className="form-group">
                <label htmlFor="source">YouTube URL or Local File Path</label>
                <input
                  id="source"
                  type="text"
                  value={source}
                  onChange={(e) => setSource(e.target.value)}
                  placeholder="e.g. https://www.youtube.com/watch?v=... or C:/media/video.mp4"
                />
              </div>
            ) : (
              <div className="form-group">
                <label htmlFor="file">Upload Audio / Video File</label>
                <input
                  id="file"
                  type="file"
                  accept="audio/*,video/*,.mp4,.mkv,.mov,.wav,.mp3,.m4a,.webm"
                  onChange={(e) => setFile(e.target.files[0] || null)}
                />
              </div>
            )}

            <div className="form-row">
              <div className="form-group">
                <label htmlFor="language">Language</label>
                <select id="language" value={language} onChange={(e) => setLanguage(e.target.value)}>
                  <option value="english">English</option>
                  <option value="hinglish">Hinglish</option>
                </select>
              </div>

              <button type="submit" className="submit-btn" disabled={loading}>
                {loading ? (
                  <>
                    <span className="spinner"></span> Processing Media...
                  </>
                ) : (
                  '🚀 Process Media'
                )}
              </button>
            </div>
          </form>

          {error && <div className="error-banner">{error}</div>}
        </div>

        {result && (
          <div className="results-section">
            <div className="result-header-card">
              <h2>📌 {result.title || 'Processed Result'}</h2>
            </div>

            <div className="grid-2col">
              <div className="result-card">
                <h3>📋 Summary</h3>
                <div className="card-content">{result.summary}</div>
              </div>

              <div className="result-card">
                <h3>✅ Action Items</h3>
                <div className="card-content">{result.action_items}</div>
              </div>

              <div className="result-card">
                <h3>🔑 Key Decisions</h3>
                <div className="card-content">{result.key_decisions}</div>
              </div>

              <div className="result-card">
                <h3>❓ Open Questions</h3>
                <div className="card-content">{result.open_questions}</div>
              </div>
            </div>

            <div className="result-card full-width">
              <h3>📜 Transcript Preview</h3>
              <div className="transcript-box">
                {result.transcript}
              </div>
            </div>

            {/* RAG Chat Section */}
            <div className="chat-card">
              <div className="chat-header">
                <h3>💬 Ask Questions about this Video</h3>
                <p>Retrieval-Augmented Generation (RAG) powered by ChromaDB & Mistral AI</p>
              </div>

              <div className="chat-messages">
                {messages.length === 0 ? (
                  <div className="chat-placeholder">
                    Ask any question about the video transcript above...
                  </div>
                ) : (
                  messages.map((msg, index) => (
                    <div key={index} className={`chat-bubble ${msg.role}`}>
                      <div className="chat-role">{msg.role === 'user' ? 'You' : 'Assistant'}</div>
                      <div className="chat-text">{msg.content}</div>
                    </div>
                  ))
                )}
                {chatLoading && (
                  <div className="chat-bubble assistant loading">
                    <span className="spinner small"></span> Searching transcript...
                  </div>
                )}
              </div>

              <form onSubmit={handleSendQuestion} className="chat-input-form">
                <input
                  type="text"
                  placeholder="Ask a question (e.g. 'What was discussed about project timeline?')"
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                  disabled={chatLoading}
                />
                <button type="submit" disabled={chatLoading || !question.trim()}>
                  Send
                </button>
              </form>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
