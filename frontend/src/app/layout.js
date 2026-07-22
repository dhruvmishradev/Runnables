import "./globals.css";
import Link from "next/link";

export const metadata = {
  title: "AI Workspace - Modern Intelligence Portal",
  description: "Next-gen React & Next.js dashboard for AI agents",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>
        <div className="workspace-shell">
          {/* Top Floating Glass Navbar */}
          <header className="navbar">
            <div className="navbar-container">
              <Link href="/" className="navbar-logo">
                <span className="logo-icon">✨</span>
                <span className="logo-text">AI Workspace</span>
              </Link>
              
              <nav className="navbar-links">
                <Link href="/" className="nav-item">
                  Dashboard
                </Link>
                <Link href="/city-assistant" className="nav-item">
                  City Explorer
                </Link>
                <Link href="/news-summarizer" className="nav-item">
                  News Summarizer
                </Link>
              </nav>

              <div className="navbar-status">
                <span className="status-indicator"></span>
                <span className="status-label">Active Node</span>
              </div>
            </div>
          </header>

          {/* Main Content Area */}
          <main className="content-frame">
            {children}
          </main>
        </div>
      </body>
    </html>
  );
}
