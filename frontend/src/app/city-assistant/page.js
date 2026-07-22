"use client";

import { useState, useEffect, useRef } from "react";

export default function CityAssistant() {
  const [messages, setMessages] = useState([]);
  const [statusLogs, setStatusLogs] = useState([]);
  const [pendingApproval, setPendingApproval] = useState(null);
  const [isRunning, setIsRunning] = useState(false);
  const [inputMessage, setInputMessage] = useState("");
  
  // Credential Overrides
  const [mistralKey, setMistralKey] = useState("");
  const [weatherKey, setWeatherKey] = useState("");
  const [tavilyKey, setTavilyKey] = useState("");
  
  // Toggle states for tool results inside message bubbles
  const [expandedTools, setExpandedTools] = useState({});

  const [backendKeys, setBackendKeys] = useState({ mistral: false, weather: false, tavily: false });

  const wsRef = useRef(null);
  const chatEndRef = useRef(null);

  // Load saved credentials from localStorage on mount (Client-only)
  useEffect(() => {
    // Reset any cached scroll offsets on mount
    window.scrollTo(0, 0);
    if (document.documentElement) document.documentElement.scrollTop = 0;
    if (document.body) document.body.scrollTop = 0;

    try {
      setMistralKey(localStorage.getItem("mistral_key") || "");
      setWeatherKey(localStorage.getItem("weather_key") || "");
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
          weather: !!data.OPENWEATHER_API_KEY,
          tavily: !!data.TAVILY_API_KEY
        });
      })
      .catch(err => console.error("Failed to fetch backend key status", err));

    try {
      const savedHistory = localStorage.getItem("city_chat_history");
      if (savedHistory) {
        setMessages(JSON.parse(savedHistory));
      }
    } catch (e) {
      console.error("Failed to load chat history", e);
    }
  }, []);

  // Save credentials override
  const saveKey = (name, value, setter) => {
    setter(value);
    try {
      localStorage.setItem(name, value);
    } catch (e) {
      console.warn("Failed to save credentials to localStorage:", e);
    }
  };

  // Scroll to bottom
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, statusLogs, isRunning]);

  // Clean chat session
  const handleClearHistory = () => {
    setMessages([]);
    setStatusLogs([]);
    setPendingApproval(null);
    setIsRunning(false);
    localStorage.removeItem("city_chat_history");
    if (wsRef.current) {
      wsRef.current.close();
    }
  };

  // Send message over Websocket
  const sendMessage = (promptText) => {
    if (!promptText.trim() || isRunning) return;

    const updatedMessages = [...messages, { role: "user", content: promptText }];
    setMessages(updatedMessages);
    localStorage.setItem("city_chat_history", JSON.stringify(updatedMessages));
    
    setInputMessage("");
    setStatusLogs(["Spawning agent context thread...", "Resolving active connection over WebSocket..."]);
    setIsRunning(true);

    const currentTurnTools = [];

    // Connect to backend WebSocket
    const ws = new WebSocket("ws://localhost:8000/api/city-assistant/chat");
    wsRef.current = ws;

    ws.onopen = () => {
      ws.send(JSON.stringify({
        type: "start",
        query: promptText,
        keys: {
          MISTRAL_API_KEY: mistralKey,
          OPENWEATHER_API_KEY: weatherKey,
          TAVILY_API_KEY: tavilyKey
        }
      }));
    };

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);

      if (data.type === "status") {
        setStatusLogs(prev => [...prev, data.content]);
      } 
      else if (data.type === "tool_start") {
        currentTurnTools.push({
          name: data.name,
          args: JSON.stringify(data.args),
          result: "Executing..."
        });
      } 
      else if (data.type === "tool_end") {
        const toolIdx = currentTurnTools.findIndex(t => t.name === data.name && t.result === "Executing...");
        if (toolIdx !== -1) {
          currentTurnTools[toolIdx].result = typeof data.result === "object" ? JSON.stringify(data.result) : data.result;
        }
      }
      else if (data.type === "approval_request") {
        setPendingApproval({
          id: data.tool_call_id,
          name: data.name,
          args: JSON.stringify(data.args)
        });
      } 
      else if (data.type === "result") {
        const finalMessages = [
          ...updatedMessages,
          { 
            role: "assistant", 
            content: data.content, 
            tools: [...currentTurnTools] 
          }
        ];
        setMessages(finalMessages);
        localStorage.setItem("city_chat_history", JSON.stringify(finalMessages));
        setIsRunning(false);
        setStatusLogs([]);
        ws.close();
      } 
      else if (data.type === "error") {
        setMessages(prev => [
          ...prev, 
          { 
            role: "assistant", 
            content: `❌ Error during agent execution: ${data.content}` 
          }
        ]);
        setIsRunning(false);
        setStatusLogs([]);
        ws.close();
      }
    };

    ws.onerror = (err) => {
      console.error(err);
      setStatusLogs(prev => [...prev, "⚠️ Connection error occurred."]);
      setIsRunning(false);
    };

    ws.onclose = () => {
      setIsRunning(false);
    };
  };

  const handleApprovalResponse = (approved) => {
    if (!wsRef.current || !pendingApproval) return;
    
    wsRef.current.send(JSON.stringify({
      type: "approval_response",
      tool_call_id: pendingApproval.id,
      approved: approved
    }));
    
    setPendingApproval(null);
  };

  const toggleToolExpand = (idx) => {
    setExpandedTools(prev => ({
      ...prev,
      [idx]: !prev[idx]
    }));
  };

  const examples = [
    "What is the weather and news in London?",
    "Give me weather details of Tokyo and search news.",
    "Check weather in Mumbai and fetch local news updates."
  ];

  const isMistralActive = mistralKey || backendKeys.mistral;
  const isWeatherActive = weatherKey || backendKeys.weather;
  const isTavilyActive = tavilyKey || backendKeys.tavily;

  return (
    <div className="main-content animate-fade-in">
      
      {/* Tool Call Approval overlay */}
      {pendingApproval && (
        <div className="approval-overlay">
          <div className="approval-card animate-scale-in">
            <div className="approval-header-title">
              <span>🛡️</span> Authorization Required
            </div>
            <div className="approval-body">
              <p style={{ marginBottom: '1rem', color: '#ffffff', fontWeight: '600' }}>
                Tool execution authorization request:
              </p>
              <div style={{ background: '#030303', padding: '1rem', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '0.2rem' }}>FUNCTION</span>
                <code style={{ color: 'var(--color-cyan)', fontFamily: 'var(--font-mono)', fontWeight: 'bold' }}>{pendingApproval.name}</code>
                <div style={{ marginTop: '0.75rem' }}>
                  <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '0.2rem' }}>ARGUMENTS</span>
                  <code className="approval-code">{pendingApproval.args}</code>
                </div>
              </div>
            </div>
            <div className="approval-actions">
              <button className="btn-approve" onClick={() => handleApprovalResponse(true)}>
                Authorize Execution
              </button>
              <button className="btn-deny" onClick={() => handleApprovalResponse(false)}>
                Deny
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Grid workspace system */}
      <div className="split-workspace">
        
        {/* Left Column: Chat Workspace */}
        <div style={{ display: 'flex', flexDirection: 'column', minWidth: 0 }}>
          
          {/* Header */}
          <div className="page-header">
            <div className="header-title-group">
              <div className="header-logo">🏙️</div>
              <div>
                <h1 className="header-title">City Assistant AI</h1>
                <p className="header-subtitle">Interactive explorer for real-time weather & city updates</p>
              </div>
            </div>
          </div>

          {/* Chat Card Panel */}
          <div className="glass-card chat-card">
            {messages.length === 0 && !isRunning && (
              <div style={{ margin: 'auto', textAlign: 'center', color: 'var(--text-muted)', padding: '2rem 1.5rem' }}>
                <span style={{ fontSize: '3rem', display: 'block', marginBottom: '1rem' }}>
                  🤖
                </span>
                <p style={{ fontSize: '1.2rem', fontWeight: '700', color: '#ffffff' }}>Agent Console Standby</p>
                <p style={{ fontSize: '0.9rem', marginTop: '0.4rem', maxWidth: '340px', lineHeight: '1.5', margin: '0.4rem auto 0 auto' }}>
                  Provide keywords or explore weather news trends using the quick start chips on the right.
                </p>
              </div>
            )}
            
            <div className="chat-container">
              {messages.map((msg, idx) => (
                <div key={idx} className={`chat-row ${msg.role}`}>
                  <div className={`chat-avatar ${msg.role}`}>
                    {msg.role === 'user' ? '👤' : '🤖'}
                  </div>
                  <div className={`chat-bubble ${msg.role}`}>
                    <div style={{ whiteSpace: 'pre-wrap', color: 'var(--text-primary)', fontSize: '0.94rem' }}>{msg.content}</div>
                    
                    {/* Embedded Tool Call results */}
                    {msg.tools && msg.tools.length > 0 && (
                      <div style={{ marginTop: '0.75rem' }}>
                        {msg.tools.map((tool, tIdx) => {
                          const uniqueKey = `${idx}-${tIdx}`;
                          const isExpanded = expandedTools[uniqueKey];
                          return (
                            <div key={tIdx} className="tool-summary">
                              <div className="tool-summary-header" onClick={() => toggleToolExpand(uniqueKey)}>
                                <span style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                  <span>🛠️</span> Executed: <strong>{tool.name}</strong>
                                </span>
                                <span>{isExpanded ? '▲ Hide' : '▼ Inspect'}</span>
                              </div>
                              {isExpanded && (
                                <div className="tool-summary-body">
                                  <span style={{ color: 'var(--text-muted)' }}>Arguments:</span>
                                  <pre style={{ margin: '0.2rem 0 0.5rem 0', background: 'rgba(0,0,0,0.3)', padding: '0.5rem 0.75rem', borderRadius: '4px', border: '1px solid var(--border-color)' }}>
                                    {tool.args}
                                  </pre>
                                  <span style={{ color: 'var(--text-muted)' }}>Result:</span>
                                  <pre style={{ marginTop: '0.2rem', background: 'rgba(0,0,0,0.3)', padding: '0.5rem 0.75rem', borderRadius: '4px', border: '1px solid var(--border-color)' }}>
                                    {tool.result}
                                  </pre>
                                </div>
                              )}
                            </div>
                          );
                        })}
                      </div>
                    )}
                  </div>
                </div>
              ))}
              
              {/* Live Progress timeline logs */}
              {isRunning && statusLogs.length > 0 && (
                <div className="timeline-logs animate-scale-in">
                  <div className="timeline-title">
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                      <div className="spinner"></div>
                      <span>Operations Timeline</span>
                    </div>
                  </div>
                  <div className="timeline-list">
                    {statusLogs.map((log, lIdx) => (
                      <div key={lIdx} className="timeline-item animate-fade-in">
                        {log}
                      </div>
                    ))}
                  </div>
                </div>
              )}
              <div ref={chatEndRef} />
            </div>

            {/* Form input capsule */}
            <form 
              onSubmit={(e) => { e.preventDefault(); sendMessage(inputMessage); }}
              className="input-capsule"
            >
              <input
                type="text"
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                placeholder="Ask about weather, news or city updates..."
                disabled={isRunning}
              />
              <button type="submit" className="input-send-btn" disabled={isRunning || !inputMessage.trim()}>
                <span>▲</span>
              </button>
            </form>
          </div>
        </div>

        {/* Right Column: Sticky config Panel */}
        <div className="workspace-sidebar">
          
          {/* Credentials */}
          <div className="glass-card">
            <h3 style={{ fontFamily: 'var(--font-heading)', fontWeight: '700', fontSize: '1.05rem', marginBottom: '1.25rem', color: '#ffffff' }}>
              🔑 Credentials Status
            </h3>
            
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', background: 'rgba(255,255,255,0.01)', padding: '0.85rem 1rem', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
              <div className="led-badge">
                <span className={`led-dot ${isMistralActive ? 'active' : 'missing'}`}></span>
                <span>Mistral AI</span>
              </div>
              <div className="led-badge">
                <span className={`led-dot ${isWeatherActive ? 'active' : 'missing'}`}></span>
                <span>OpenWeather</span>
              </div>
              <div className="led-badge">
                <span className={`led-dot ${isTavilyActive ? 'active' : 'missing'}`}></span>
                <span>Tavily News</span>
              </div>
            </div>
          </div>

          {/* Example Queries */}
          <div className="glass-card">
            <h3 style={{ fontFamily: 'var(--font-heading)', fontWeight: '700', fontSize: '1.05rem', marginBottom: '0.25rem', color: '#ffffff' }}>
              📍 Try Examples
            </h3>
            <div className="examples-grid">
              {examples.map((ex, idx) => (
                <button 
                  key={idx} 
                  className="example-chip"
                  onClick={() => sendMessage(ex)}
                  disabled={isRunning}
                >
                  {ex}
                </button>
              ))}
            </div>
          </div>

          {/* Clear button */}
          <button 
            className="btn-secondary" 
            onClick={handleClearHistory} 
            style={{ width: '100%', borderColor: 'rgba(239, 68, 68, 0.1)', color: 'var(--color-red)' }}
          >
            🗑️ Clear History
          </button>
        </div>

      </div>
    </div>
  );
}
