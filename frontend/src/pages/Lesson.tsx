import { ReactNode, useEffect, useRef, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { api, LessonDetail, post } from "../lib/api";
import { updateArshaContext, clearArshaContext } from "../lib/arshaContext";

function Code({ code }: { code: string }) {
  return <pre className="lesson-code"><code>{code}</code></pre>;
}

function Section({ title, icon, children }: { title: string; icon: string; children: ReactNode }) {
  return <section className="lesson-section"><div className="lesson-section-heading"><span>{icon}</span><h2>{title}</h2></div>{children}</section>;
}

export default function Lesson() {
  const { id } = useParams();
  const nav = useNavigate();
  const [lesson, setLesson] = useState<LessonDetail | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const startedAt = useRef(Date.now());

  useEffect(() => {
    if (!lesson) {
      clearArshaContext();
      return;
    }

    const c = lesson.content;
    updateArshaContext({
      page: "lesson",
      lesson_id: lesson.id,
      lesson_title: lesson.title,
      topic: lesson.topic_title,
      completed: lesson.completed,
      explanation: c.explanation,
      syntax: c.syntax,
      examples: c.examples,
      exercises: c.exercises,
      common_mistakes: c.common_mistakes,
      interview_questions: c.interview_questions,
      real_world: c.real_world
    });

    return () => clearArshaContext();
  }, [lesson]);

  useEffect(() => {
    setLesson(null);
    setError("");
    setBusy(false);
    startedAt.current = Date.now();
    api<LessonDetail>(`/api/lessons/${id}`).then(setLesson).catch((e: Error) => setError(e.message));
  }, [id]);

  if (error) return <div className="dashboard-error"><strong>Unable to load this lesson.</strong><p>{error}</p><button className="action-button" onClick={() => window.location.reload()}>Try again ↻</button></div>;
  if (!lesson) return <div className="loading-card"><div className="loading-orb">✦</div><p>Preparing your lesson...</p></div>;

  const c = lesson.content;
  const complete = async () => {
    setBusy(true);
    try {
      const seconds = Math.min(Math.round((Date.now() - startedAt.current) / 1000), 6 * 3600);
      await post(`/api/lessons/${lesson.id}/complete`, { seconds_spent: seconds });
      nav(lesson.next_lesson_id ? `/lesson/${lesson.next_lesson_id}` : `/topic/${lesson.topic_id}`);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not save progress");
    } finally {
      setBusy(false);
    }
  };

  return (
    <article className="lesson-page">
      <Link to={`/topic/${lesson.topic_id}`} className="topic-back">← {lesson.topic_title}</Link>
      <header className="lesson-hero">
        <span className="section-kicker">ARSHAB LEARNING EXPERIENCE</span>
        <div className="lesson-hero-icon">💡</div>
        <h1>{lesson.title}</h1>
        <p>Understand the concept, explore examples, and put your knowledge into practice.</p>
        <div className="lesson-meta"><span>📖 Learning lesson</span><span>🧠 Practice included</span>{lesson.completed && <span>✅ Completed</span>}</div>
      </header>

      <div className="lesson-content">
        <Section title="Explanation" icon="📘"><p className="lesson-explanation">{c.explanation}</p></Section>

        <Section title="Syntax" icon="⌨️"><Code code={c.syntax} /></Section>

        <Section title="Examples" icon="🧪">
          <div className="lesson-examples">
            {c.examples.map((e, i) => (
              <div className="lesson-example" key={e.title}>
                <div className="lesson-example-title"><span>EXAMPLE 0{i + 1}</span><strong>{e.title}</strong></div>
                <Code code={e.code} />
                <div className="lesson-output"><strong>Output</strong><code>{e.output}</code></div>
              </div>
            ))}
          </div>
        </Section>

        <Section title="Practice exercises" icon="✍️">
          <ol className="lesson-exercises">
            {c.exercises.map((x, i) => (
              <li key={x.prompt}><span className="exercise-number">{String(i + 1).padStart(2, "0")}</span><div><p>{x.prompt}</p><details><summary>💡 Show hint</summary><p>{x.hint}</p></details></div></li>
            ))}
          </ol>
        </Section>

        <Section title="Common mistakes" icon="⚠️">
          <ul className="lesson-mistakes">{c.common_mistakes.map(m => <li key={m}>{m}</li>)}</ul>
        </Section>

        <Section title="Interview questions" icon="🎤">
          <div className="lesson-interviews">
            {c.interview_questions.map((q, i) => (
              <details key={q.q}><summary><span>Q{i + 1}</span>{q.q}</summary><p>{q.a}</p></details>
            ))}
          </div>
        </Section>

        <Section title="Real-world use" icon="🌍"><p className="lesson-explanation">{c.real_world}</p></Section>
      </div>

      <footer className="lesson-finish">
        <div><strong>{lesson.completed ? "Ready for the next step?" : "Lesson complete?"}</strong><p>Keep your learning momentum going. Every concept counts!</p></div>
        <button className="action-button" onClick={complete} disabled={busy}>{busy ? "Saving progress..." : lesson.completed ? "Continue →" : "Mark complete & continue →"}</button>
      </footer>
    </article>
  );
}
