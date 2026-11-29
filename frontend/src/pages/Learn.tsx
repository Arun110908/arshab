import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, LearningPath } from "../lib/api";
import { Bar } from "./Dashboard";

export default function Learn() {
  const [paths, setPaths] = useState<LearningPath[] | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api<LearningPath[]>("/api/paths").then(setPaths).catch((e: Error) => setError(e.message));
  }, []);

  if (error) return <div className="dashboard-error"><strong>Unable to load learning paths.</strong><p>{error}</p></div>;
  if (!paths) return <div className="loading-card"><div className="loading-orb">✦</div><p>Preparing your courses...</p></div>;
  if (!paths.length) return <div className="learning-empty">📚<h2>No courses yet</h2><p>Your learning paths will appear here.</p></div>;

  const totalTopics = paths.reduce((n, p) => n + p.topics.length, 0);
  const totalLessons = paths.reduce((n, p) => n + p.topics.reduce((a, t) => a + t.lessons_total, 0), 0);
  const completed = paths.reduce((n, p) => n + p.topics.reduce((a, t) => a + t.lessons_done, 0), 0);

  return (
    <div className="learning-page">
      <section className="learning-hero">
        <div>
          <span className="section-kicker">THE LEARNING HUB</span>
          <h1>Explore. Learn. <span>Grow.</span></h1>
          <p>Your AI Engineer journey starts with one lesson. Choose a path and keep building your skills.</p>
        </div>
        <div className="learning-hero-art">📚<span>✦</span></div>
      </section>

      <div className="learning-overview">
        <div><span>🧭</span><strong>{paths.length}</strong><small>Learning paths</small></div>
        <div><span>🗂️</span><strong>{totalTopics}</strong><small>Topics to explore</small></div>
        <div><span>✅</span><strong>{completed}/{totalLessons}</strong><small>Lessons completed</small></div>
      </div>

      {paths.map((p, index) => {
        const done = p.topics.reduce((n, t) => n + t.lessons_done, 0);
        const total = p.topics.reduce((n, t) => n + t.lessons_total, 0);
        const percent = total ? Math.round(done * 100 / total) : 0;
        const python = p.slug.toLowerCase().includes("python");
        return (
          <section className="learning-path-section" key={p.slug}>
            <div className="learning-path-heading">
              <div className="learning-path-icon">{python ? "🐍" : "🟨"}</div>
              <div><span className="section-kicker">PATH 0{index + 1}</span><h2>{p.title}</h2><p>{p.topics.length} topics · {total} lessons</p></div>
              <div className="learning-path-percent">{percent}%<small>complete</small></div>
            </div>
            <Bar percent={percent} label={`${p.title} progress`} />
            <div className="learning-topic-grid">
              {p.topics.map((t, i) => {
                const pct = t.lessons_total ? Math.round(100 * t.lessons_done / t.lessons_total) : 0;
                return (
                  <Link to={`/topic/${t.id}`} key={t.id} className={`learning-topic-card ${t.locked ? "topic-locked" : ""}`}>
                    <div className="topic-card-top"><span className="topic-number">{String(i + 1).padStart(2, "0")}</span><span>{t.locked ? "🔒" : pct === 100 ? "✅" : "✦"}</span></div>
                    <h3>{t.title}</h3>
                    <p>{t.locked ? "Complete prerequisites to unlock" : `Level ${t.level} · ${t.lessons_total} lessons`}</p>
                    <Bar percent={pct} label={`${t.title} progress`} />
                    <div className="topic-card-bottom"><span>{t.lessons_done}/{t.lessons_total} completed</span><span>{t.locked ? "Locked" : "Explore →"}</span></div>
                  </Link>
                );
              })}
            </div>
          </section>
        );
      })}
      <div className="learning-footer">✨ Every expert was once a beginner. Keep going!</div>
    </div>
  );
}
