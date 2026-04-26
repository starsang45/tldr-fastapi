import { useState } from "react";
import "./App.css";

const API = "http://localhost:8000/api";

function App() {
  const [url, setUrl] = useState("");
  const [summary, setSummary] = useState("");
  const [showModal, setShowModal] = useState(false);
  const [ingestLoading, setIngestLoading] = useState(false);
  const [ingestError, setIngestError] = useState("");

  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [sources, setSources] = useState<string[]>([]);
  const [queryLoading, setQueryLoading] = useState(false);
  const [queryError, setQueryError] = useState("");

  const handleIngest = async () => {
    if (!url) return;
    setIngestLoading(true);
    setIngestError("");
    setSummary("");
    try {
      const res = await fetch(`${API}/ingest`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url }),
      });
      if (!res.ok) throw new Error((await res.json()).detail ?? "Failed");
      const data = await res.json();
      setSummary(data.summary ?? "No summary returned");
      setShowModal(true);
    } catch (err: any) {
      setIngestError(err.message);
    } finally {
      setIngestLoading(false);
    }
  };

  const handleQuery = async () => {
    if (!question) return;
    setQueryLoading(true);
    setQueryError("");
    setAnswer("");
    setSources([]);
    try {
      const res = await fetch(`${API}/query`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });
      if (!res.ok) throw new Error((await res.json()).detail ?? "Failed");
      const data = await res.json();
      setAnswer(data.answer ?? "");
      setSources(data.sources ?? []);
    } catch (err: any) {
      setQueryError(err.message);
    } finally {
      setQueryLoading(false);
    }
  };

  return (
    <div className="app-container">
      <div className="title-container">
        <img src="/logo.png" alt="app logo" className="title-logo" />
        <h1 className="title-text">TL;DR Summarizer</h1>
      </div>

      <section className="section-box">
        <h2 className="section-title">URL Summarize & Save</h2>
        <input
          type="text"
          className="url-input"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleIngest()}
          placeholder="https://example.com"
        />
        <button className="ingest-btn" onClick={handleIngest} disabled={ingestLoading || !url}>
          {ingestLoading ? "Summarizing..." : "Summarize & Save"}
        </button>
        {ingestError && <p className="error-msg">⚠️ {ingestError}</p>}
      </section>

      <div className="divider" />

      <section className="section-box">
        <h2 className="section-title">Ask Your Pages</h2>
        <p className="section-desc">Search and answer from your saved pages (RAG)</p>
        <input
          type="text"
          className="url-input"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleQuery()}
          placeholder="e.g. What is the main topic of these pages?"
        />
        <button className="query-btn" onClick={handleQuery} disabled={queryLoading || !question}>
          {queryLoading ? "Thinking..." : "Ask"}
        </button>
        {queryError && <p className="error-msg">⚠️ {queryError}</p>}

        {answer && (
          <div className="answer-card">
            <h3 className="answer-title">Answer</h3>
            <p className="answer-text">{answer}</p>
            {sources.length > 0 && (
              <div className="sources">
                <p className="sources-label">Sources</p>
                <ul className="sources-list">
                  {sources.map((s) => (
                    <li key={s}>
                      <a href={s} target="_blank" rel="noopener noreferrer">{s}</a>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}
      </section>

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <img src="/logo.png" alt="app logo" className="modal-logo" />
            <button className="close-icon" onClick={() => setShowModal(false)}>✕</button>
            <h2 style={{ color: "#22c55e" }}>Summary</h2>
            <p>{summary}</p>
            <p className="modal-url">🔗 {url}</p>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;