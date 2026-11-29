import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, DashboardSummary } from "../lib/api";

function Mascot() {
  return (
    <div className="mascot-stage" aria-label="Friendly ARSHAB AI mascot">
      <div className="mascot-orbit orbit-one" /><div className="mascot-orbit orbit-two" />
      <div className="mascot-spark spark-one">✦</div><div className="mascot-spark spark-two">✧</div>
      <svg className="mascot" viewBox="0 0 220 220" role="img" aria-label="Cute smiling AI robot">
        <ellipse cx="110" cy="197" rx="57" ry="10" fill="#6d5ce7" opacity=".14"/>
        <path d="M76 163 L65 184 Q62 194 76 194 L99 194 L104 165 M144 163 L155 184 Q158 194 144 194 L121 194 L116 165" fill="#5d56c9"/>
        <rect x="48" y="66" width="124" height="103" rx="42" fill="#fff" stroke="#c9c5ff" strokeWidth="4"/>
        <rect x="55" y="76" width="110" height="82" rx="34" fill="#f4f2ff"/>
        <path d="M110 39 V58" stroke="#7770dc" strokeWidth="7" strokeLinecap="round"/>
        <circle cx="110" cy="29" r="13" fill="#ffbd69" stroke="#fff" strokeWidth="4"/>
        <path d="M48 105 H34 Q24 105 24 116 Q24 127 36 127 H50 M170 105 H184 Q196 105 196 116 Q196 127 184 127 H170" fill="#aaa4f5" stroke="#7770dc" strokeWidth="4"/>
        <ellipse cx="87" cy="111" rx="8" ry="12" fill="#5149a9" className="mascot-eye"/>
        <ellipse cx="133" cy="111" rx="8" ry="12" fill="#5149a9" className="mascot-eye"/>
        <path d="M94 133 Q110 149 126 133" fill="none" stroke="#ed8b9a" strokeWidth="5" strokeLinecap="round"/>
        <circle cx="72" cy="128" r="8" fill="#ffb6c2" opacity=".75"/><circle cx="148" cy="128" r="8" fill="#ffb6c2" opacity=".75"/>
        <path d="M75 171 Q110 184 145 171" fill="none" stroke="#c9c5ff" strokeWidth="4"/>
        <path d="M34 65 Q22 49 39 43" fill="none" stroke="#ffbd69" strokeWidth="5" strokeLinecap="round"/>
      </svg>
      <div className="mascot-wave">👋</div>
      <div className="mascot-label">ARSHAB · YOUR AI BUDDY</div>
    </div>
  );
}

function Stat({ icon, label, value, note }: { icon: string; label: string; value: string; note: string }) {
  return <div className="stat-card">
    <div className="stat-top"><span className="stat-icon">{icon}</span><span className="stat-note">{note}</span></div>
    <div className="stat-value">{value}</div><div className="stat-label">{label}</div>
  </div>;
}

export function Bar({ percent, label }: { percent: number; label: string }) {
  const safe = Math.max(0, Math.min(100, percent));
  return <div role="progressbar" aria-label={label} aria-valuenow={safe} aria-valuemin={0} aria-valuemax={100} className="progress-track">
    <div className="progress-fill" style={{ width: `${safe}%` }} />
  </div>;
}

export default function Dashboard() {
  const [data, setData] = useState<DashboardSummary | null>(null);
  const [error, setError] = useState("");
  useEffect(() => {
    api<DashboardSummary>("/api/learn/dashboard/summary").then(setData).catch((e: Error) => setError(e.message));
  }, []);

  if (error) return <div role="alert" className="dashboard-error"><strong>Oops! Dashboard couldn't load.</strong><p>{error}</p><button className="action-button" onClick={() => window.location.reload()}>Try again ↻</button></div>;
  if (!data) return <div className="loading-card"><div className="loading-orb">✦</div><p>Getting your learning universe ready...</p></div>;

  return <div className="dashboard-page">
    <section className="welcome-hero">
      <div className="hero-copy">
        <div className="eyebrow"><span className="eyebrow-dot" /> YOUR JOURNEY STARTS HERE</div>
        <h1>Hey! I’m <span>ARSHAB 🤖</span></h1>
        <p className="hero-description">Your friendly AI learning companion is here! Let’s become amazing AI Engineers together.</p>
        <div className="hero-actions">
          <Link to="/learn" className="action-button">Continue learning <span>→</span></Link>
          <span className="hero-caption">One concept at a time ✨</span>
        </div>
      </div>
      <Mascot />
      <div className="hero-decoration decoration-a">✧</div><div className="hero-decoration decoration-b">✦</div>
    </section>

    <div className="section-heading"><div><span className="section-kicker">YOUR PROGRESS</span><h2>Your learning snapshot</h2></div><span className="live-pill"><span /> LIVE</span></div>
    <div className="stats-grid">
      <Stat icon="🎯" label="Overall progress" value={`${data.overall_percent}%`} note="Your journey" />
      <Stat icon="📖" label="Lessons completed" value={`${data.lessons_completed}/${data.lessons_total}`} note="Keep going" />
      <Stat icon="🔥" label="Learning streak" value={`${data.streak_days} day${data.streak_days === 1 ? "" : "s"}`} note="Consistency" />
      <Stat icon="⏱️" label="Time spent" value={`${data.minutes_spent} min`} note="Time invested" />
    </div>

    <div className="dashboard-columns">
      <section className="content-panel">
        <div className="panel-heading"><div><span className="section-kicker">KEEP GROWING</span><h2>Learning paths</h2></div><span className="panel-emoji">🪴</span></div>
        {data.paths.length === 0 && <p className="muted-copy">Your learning paths will appear here.</p>}
        <div className="path-list">{data.paths.map((p, i) => (
          <div className="path-row" key={p.slug}>
            <div className="path-symbol">{p.slug.toLowerCase().includes("python") ? "🐍" : "🟨"}</div>
            <div className="path-info"><div className="path-title"><strong className="capitalize">{p.slug}</strong><span>{p.completed}/{p.total} lessons · {p.percent}%</span></div><Bar percent={p.percent} label={`${p.slug} progress`} /></div>
            <span className="path-index">0{i + 1}</span>
          </div>
        ))}</div>
        <Link to="/learn" className="text-link">Explore all lessons <span>→</span></Link>
      </section>

      <section className="next-panel">
        <div className="next-art">🚀</div><span className="section-kicker">YOUR NEXT ADVENTURE</span>
        <h2>Build something cool.</h2>
        <p>Learn by doing. Try a challenge, experiment with code, and bring your ideas to life.</p>
        <div className="next-links"><Link to="/projects">Explore projects <span>↗</span></Link><Link to="/playground">Open playground <span>↗</span></Link><Link to="/quizzes">Try a quiz <span>↗</span></Link></div>
      </section>
    </div>
    <div className="footer-encouragement">✨ Progress is progress, no matter how small. Keep creating!</div>
  </div>;
}
