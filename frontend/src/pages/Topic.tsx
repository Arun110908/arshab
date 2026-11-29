import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api, TopicDetail } from "../lib/api";
import { Bar } from "./Dashboard";

export default function Topic() {
  const { id } = useParams();
  const [topic, setTopic] = useState<TopicDetail | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    setTopic(null);
    setError("");
    api<TopicDetail>(`/api/topics/${id}`).then(setTopic).catch((e: Error) => setError(e.message));
  }, [id]);

  if (error) return <div className="dashboard-error"><strong>Could not load this topic.</strong><p>{error}</p><Link to="/learn" className="text-link">← Back to learning hub</Link></div>;
  if (!topic) return <div className="loading-card"><div className="loading-orb">✦</div><p>Loading your learning roadmap...</p></div>;

  const done = topic.lessons.filter(l => l.completed).length;
  const percent = topic.lessons.length ? Math.round(done * 100 / topic.lessons.length) : 0;

  return (
    <div className="topic-page">
      <Link to="/learn" className="topic-back">← All learning paths</Link>
      <section className="topic-hero">
        <div className="topic-hero-icon">🎯</div>
        <span className="section-kicker">YOUR LEARNING ROADMAP</span>
        <h1>{topic.title}</h1>
        <p>Learn each concept step by step. Complete your lessons and unlock your next achievement.</p>
        <div className="topic-progress-info"><strong>{done} of {topic.lessons.length} lessons completed</strong><span>{percent}%</span></div>
        <Bar percent={percent} label="Topic completion" />
      </section>

      {topic.locked && (
        <div className="topic-lock-notice"><span>🔒</span><div><strong>This topic is locked for now</strong><p>Complete these prerequisite topics first: <b>{topic.requires.join(", ")}</b></p></div></div>
      )}

      <div className="topic-roadmap-heading"><div><span className="section-kicker">YOUR CURRICULUM</span><h2>Lesson roadmap</h2></div><span className="live-pill">{topic.lessons.length} LESSONS</span></div>
      <div className="lesson-roadmap">
        {topic.lessons.map((lesson, i) => (
          <div className={`roadmap-item ${lesson.completed ? "roadmap-done" : ""} ${topic.locked ? "roadmap-locked" : ""}`} key={lesson.id}>
            <div className="roadmap-marker">{lesson.completed ? "✓" : topic.locked ? "🔒" : String(i + 1).padStart(2, "0")}</div>
            <div className="roadmap-content">
              <span className="roadmap-step">LESSON {String(i + 1).padStart(2, "0")}</span>
              <h3>{lesson.title}</h3>
              <p>{lesson.completed ? "You've completed this lesson. Great work!" : topic.locked ? "Unlock this lesson by completing prerequisites." : "Ready when you are. Keep learning!"}</p>
            </div>
            {topic.locked ? <span className="roadmap-status">Locked</span> : <Link className="roadmap-action" to={`/lesson/${lesson.id}`}>{lesson.completed ? "Review →" : "Start →"}</Link>}
          </div>
        ))}
      </div>
      <Link to="/learn" className="topic-back-bottom">← Back to all courses</Link>
    </div>
  );
}
