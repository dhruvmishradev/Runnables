import Link from "next/link";

export default function Home() {
  return (
    <div className="main-content animate-fade-in">
      {/* Hero Welcome Section */}
      <div style={{ textAlign: 'center', marginBottom: '4rem', marginTop: '1rem' }}>
        <div style={{ display: 'inline-flex', alignItems: 'center', gap: '0.5rem', padding: '0.4rem 1rem', background: 'rgba(59, 130, 246, 0.06)', border: '1px solid rgba(59, 130, 246, 0.15)', borderRadius: '99px', marginBottom: '1.5rem', fontSize: '0.78rem', fontWeight: '700', letterSpacing: '0.04em', textTransform: 'uppercase', color: 'var(--accent-primary)' }}>
          🚀 ADVANCED COCKPIT SYSTEM
        </div>
        <h1 style={{ fontFamily: 'var(--font-heading)', fontWeight: '800', fontSize: '3rem', marginBottom: '1.25rem', background: 'linear-gradient(135deg, #ffffff 0%, #a5b4fc 40%, #3b82f6 100%)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent', letterSpacing: '-0.04em' }}>
          Intelligence Agents Center
        </h1>
        <p style={{ color: 'var(--text-secondary)', fontSize: '1.15rem', lineHeight: '1.65', maxWidth: '640px', margin: '0 auto', fontWeight: '400' }}>
          Deploy, monitor, and coordinate autonomous LLM processes. Open an assistant workspace below to explore weather news agents or trend summarizers.
        </p>
      </div>

      {/* Grid Cards layout */}
      <div className="dashboard-grid">
        <Link href="/city-assistant" style={{ textDecoration: 'none' }}>
          <div className="glass-card dashboard-card">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div className="dashboard-card-icon">🏙️</div>
              <span className="badge" style={{ backgroundColor: 'rgba(139, 92, 246, 0.08)', color: 'var(--accent-secondary)', border: '1px solid rgba(139, 92, 246, 0.15)' }}>
                LangChain Agent
              </span>
            </div>
            <div>
              <h2 className="dashboard-card-title" style={{ color: 'var(--accent-secondary)', marginBottom: '0.5rem' }}>City Assistant AI</h2>
              <p className="dashboard-card-desc">
                An interactive assistant that calls Weather & News search tools. Review operations timeline logs and manage human-in-the-loop approvals.
              </p>
            </div>
            <div style={{ marginTop: 'auto', display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--accent-secondary)', fontSize: '0.92rem', fontWeight: '700', letterSpacing: '0.02em' }}>
              LAUNCH WORKSPACE <span style={{ transition: 'transform 0.25s ease' }}>→</span>
            </div>
          </div>
        </Link>

        <Link href="/news-summarizer" style={{ textDecoration: 'none' }}>
          <div className="glass-card dashboard-card">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div className="dashboard-card-icon">📰</div>
              <span className="badge" style={{ backgroundColor: 'rgba(255, 255, 255, 0.05)', color: '#ffffff', border: '1px solid rgba(255, 255, 255, 0.1)' }}>
                LLM Chain
              </span>
            </div>
            <div>
              <h2 className="dashboard-card-title" style={{ color: '#ffffff', marginBottom: '0.5rem' }}>News Summarizer</h2>
              <p className="dashboard-card-desc">
                Retrieve queries using Tavily search and leverage Mistral Small LLM to synthesize clean metallic titanium reports.
              </p>
            </div>
            <div style={{ marginTop: 'auto', display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#a1a1aa', fontSize: '0.92rem', fontWeight: '700', letterSpacing: '0.02em' }}>
              LAUNCH WORKSPACE <span style={{ transition: 'transform 0.25s ease' }}>→</span>
            </div>
          </div>
        </Link>
      </div>
    </div>
  );
}
