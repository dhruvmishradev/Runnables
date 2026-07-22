"use client";

import { useState, useEffect } from "react";

export default function NewsSummarizer() {
  const [query, setQuery] = useState("");
  const [bullets, setBullets] = useState([]);
  
  // Status states: 'idle' | 'searching' | 'summarizing' | 'completed' | 'error'
  const [status, setStatus] = useState("idle");
  const [statusLabel, setStatusLabel] = useState("");
  const [errorMsg, setErrorMsg] = useState("");

  // Key Overrides
  const [mistralKey, setMistralKey] = useState("");
  const [tavilyKey, setTavilyKey] = useState("");

  const [backendKeys, setBackendKeys] = useState({ mistral: false, tavily: false });
  const [copiedIdx, setCopiedIdx] = useState(null);

  // Load saved credentials on mount (Client-only)
  useEffect(() => {
    try {
      setMistralKey(localStorage.getItem("mistral_key") || "");
      setTavilyKey(localStorage.getItem("tavily_key") || "");
    } catch (e) {
      console.warn("localStorage is not accessible:", e);
    }

    // Check backend status
    fetch("http://localhost:8000/api/config/status")
      .then(res => res.json())
      .then(data => {
        setBackendKeys({
          mistral: !!data.MISTRAL_API_KEY,
          tavily: !!data.TAVILY_API_KEY
        });
      })
      .catch(err => console.error("Failed to fetch backend key status", err));
  }, []);

  const saveKey = (name, value, setter) => {
    setter(value);
    try {
      localStorage.setItem(name, value);
    } catch (e) {
      console.warn("Failed to save credentials to localStorage:", e);
    }
  };

  const handleFetchAndSummarize = async (e) => {
    e.preventDefault();
    if (!query.trim()) {
      setStatus("error");
      setErrorMsg("Please enter a search query.");
      return;
    }

    setStatus("searching");
    setStatusLabel("Searching the web for latest updates...");
    setBullets([]);
    setErrorMsg("");

    try {
      // Simulate status timeline
      const labelTimeout = setTimeout(() => {
        setStatusLabel("Analyzing search results and generating summary...");
      }, 1500);

      const response = await fetch("http://localhost:8000/api/summarize", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          query: query,
          mistral_key: mistralKey || null,
          tavily_key: tavilyKey || null
        })
      });

      clearTimeout(labelTimeout);

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || "Server error occurred");
      }

      const data = await response.json();
      setBullets(data.bullets);
      setStatus("completed");
      setStatusLabel("Summary generated successfully!");
    } catch (err) {
      console.error(err);
      setStatus("error");
      setErrorMsg(err.message || "Failed to fetch and summarize news.");
    }
  };

  const handleCopyToClipboard = (text, idx) => {
    navigator.clipboard.writeText(text);
    setCopiedIdx(idx);
    setTimeout(() => {
      setCopiedIdx(null);
    }, 2000);
  };

  const isMistralMissing = !mistralKey && !backendKeys.mistral;
  const isTavilyMissing = !tavilyKey && !backendKeys.tavily;
  const showWarning = isMistralMissing || isTavilyMissing;

  return (
    <div className="theme-news" style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      <div className="main-content centered-layout animate-fade-in" style={{ marginTop: '1rem' }}>
        
        {/* Header */}
        <div style={{ textAlign: 'center', marginBottom: '3.5rem' }}>
          <div style={{ display: 'inline-flex', alignItems: 'center', gap: '0.5rem', padding: '0.4rem 1rem', background: 'rgba(255, 255, 255, 0.03)', border: '1px solid rgba(255, 255, 255, 0.08)', borderRadius: '99px', marginBottom: '1.25rem', fontSize: '0.78rem', fontWeight: '700', letterSpacing: '0.04em', textTransform: 'uppercase', color: '#a1a1aa' }}>
            📰 SEARCH SUMMARIZER CHAIN
          </div>
          <h1 className="header-title" style={{ fontSize: '2.5rem', marginBottom: '0.5rem' }}>
            AI News Summarizer
          </h1>
          <p className="header-subtitle" style={{ fontSize: '1.05rem' }}>
            Search and compile the latest web trends in seconds
          </p>
        </div>

        {/* Credentials Alert Warning */}
        {showWarning && (
          <div className="glass-card" style={{ marginBottom: '2rem', borderLeft: '4px solid var(--color-red)', padding: '1.25rem 1.75rem', display: 'flex', gap: '1rem', alignItems: 'flex-start' }}>
            <span style={{ fontSize: '1.3rem', lineHeight: '1' }}>⚠️</span>
            <div>
              <strong style={{ color: '#ffffff', display: 'block', marginBottom: '0.25rem', fontSize: '0.95rem' }}>Missing API Keys</strong>
              <span style={{ fontSize: '0.88rem', color: 'var(--text-secondary)' }}>
                Tavily Search and Mistral API keys are required. Override them in the config block below or specify them in your backend environment.
              </span>
            </div>
          </div>
        )}

        {/* Search Form Card */}
        <div className="glass-card" style={{ marginBottom: '2.5rem' }}>
          <form onSubmit={handleFetchAndSummarize}>
            <div className="form-group" style={{ marginBottom: '1.5rem' }}>
              <label className="form-label" style={{ fontSize: '0.95rem', fontWeight: '700' }}>
                Query Keywords
              </label>
              <input
                type="text"
                className="text-input"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Search for latest AI news, tech trends, or market updates..."
                disabled={status === "searching" || status === "summarizing"}
              />
            </div>
            
            <button 
              type="submit" 
              className="btn-primary" 
              disabled={status === "searching" || status === "summarizing"}
            >
              {(status === "searching" || status === "summarizing") ? (
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.65rem' }}>
                  <div className="spinner" style={{ borderTopColor: '#09090b' }}></div>
                  <span>Searching & Compiling...</span>
                </div>
              ) : (
                "Search & Summarize ⚡"
              )}
            </button>
          </form>

          {/* Status Display Container */}
          {status !== "idle" && status !== "error" && (
            <div style={{ marginTop: '1.75rem', display: 'flex', alignItems: 'center', gap: '0.85rem', padding: '1.1rem 1.25rem', background: 'rgba(255,255,255,0.015)', border: '1px solid var(--border-color)', borderRadius: '12px' }}>
              {(status === "searching" || status === "summarizing") ? (
                <div className="dot-flashing" style={{ padding: '0 4px' }}>
                  <span></span><span></span><span></span>
                </div>
              ) : (
                <span style={{ color: 'var(--color-green)', fontWeight: 'bold' }}>✓</span>
              )}
              <span style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', fontWeight: '500' }}>{statusLabel}</span>
            </div>
          )}

          {/* Error Message */}
          {status === "error" && (
            <div className="chat-bubble system" style={{ marginTop: '1.5rem', width: '100%', borderRadius: '12px', borderLeft: '4px solid var(--color-red)' }}>
              <div style={{ fontWeight: '700', fontSize: '0.8rem', color: 'var(--color-red)', textTransform: 'uppercase', marginBottom: '0.25rem', letterSpacing: '0.04em' }}>
                Error Exception
              </div>
              <div style={{ fontSize: '0.92rem' }}>{errorMsg}</div>
            </div>
          )}
        </div>

        {/* Executive Summary Card Result */}
        {status === "completed" && bullets.length > 0 && (
          <div className="summary-card animate-scale-in" style={{ marginBottom: '3rem' }}>
            <h3 className="summary-card-title" style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <span>📝</span> Executive Report
            </h3>
            <ul className="summary-list">
              {bullets.map((bullet, idx) => (
                <li key={idx} className="summary-item animate-fade-in" style={{ animationDelay: `${idx * 0.08}s` }}>
                  <span className="summary-item-badge">{idx + 1}</span>
                  <span className="summary-item-content">{bullet}</span>
                  <button 
                    className="copy-btn" 
                    onClick={() => handleCopyToClipboard(bullet, idx)}
                    title="Copy bullet points"
                  >
                    {copiedIdx === idx ? "Copied! ✓" : "📋 Copy"}
                  </button>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Credentials Status Block */}
        <div className="glass-card" style={{ marginTop: '2.5rem' }}>
          <h3 style={{ fontFamily: 'var(--font-heading)', fontWeight: '700', fontSize: '1.15rem', marginBottom: '1.25rem', color: '#ffffff' }}>
            🔑 Credentials Status
          </h3>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
            <div style={{ background: 'rgba(255,255,255,0.01)', padding: '0.85rem 1rem', borderRadius: '8px', border: '1px solid var(--border-color)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ fontSize: '0.88rem', color: 'var(--text-secondary)' }}>Tavily API Key</span>
              <div className="led-badge">
                <span className={`led-dot ${!isTavilyMissing ? 'active' : 'missing'}`}></span>
                <span style={{ fontSize: '0.72rem', fontWeight: 'bold' }}>{!isTavilyMissing ? 'Active' : 'Missing'}</span>
              </div>
            </div>
            <div style={{ background: 'rgba(255,255,255,0.01)', padding: '0.85rem 1rem', borderRadius: '8px', border: '1px solid var(--border-color)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ fontSize: '0.88rem', color: 'var(--text-secondary)' }}>Mistral API Key</span>
              <div className="led-badge">
                <span className={`led-dot ${!isMistralMissing ? 'active' : 'missing'}`}></span>
                <span style={{ fontSize: '0.72rem', fontWeight: 'bold' }}>{!isMistralMissing ? 'Active' : 'Missing'}</span>
              </div>
            </div>
          </div>
        </div>

      </div>
    </div>
  );
}
