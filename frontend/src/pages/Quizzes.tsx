import { useEffect, useState } from "react";
import { api, post } from "../lib/api";

type Quiz = { slug: string; title: string; questions: number; attempts: number; best_score: number };
type Question = { id: number; question: string; options: string[] };
type QuizData = { slug: string; title: string; questions: Question[] };
type Result = { attempt_id: number; score: number; total: number; percent: number; results: { id: number; correct: boolean; correct_option: number; explanation: string }[] };

export default function Quizzes() {
  const [quizzes, setQuizzes] = useState<Quiz[]>([]);
  const [active, setActive] = useState<QuizData | null>(null);
  const [answers, setAnswers] = useState<Record<number, number>>({});
  const [result, setResult] = useState<Result | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const refresh = () => api<Quiz[]>("/api/quizzes").then(setQuizzes).catch((e: Error) => setError(e.message));
  useEffect(() => { void refresh(); }, []);

  async function start(slug: string) {
    setLoading(true); setError(""); setResult(null); setAnswers({});
    try { setActive(await api<QuizData>(`/api/quizzes/${slug}`)); }
    catch (e) { setError((e as Error).message); }
    finally { setLoading(false); }
  }

  async function submit() {
    if (!active || Object.keys(answers).length !== active.questions.length) return;
    setLoading(true); setError("");
    try {
      const data = await post<Result>(`/api/quizzes/${active.slug}/submit`, { answers });
      setResult(data); await refresh();
    } catch (e) { setError((e as Error).message); }
    finally { setLoading(false); }
  }

  return <div className="space-y-6 arshab-page quizzes-page">
    <div><h1 className="text-2xl font-bold">Knowledge Quizzes</h1><p className="mt-1 text-sm text-slate-500">Test what you learn. Review every answer and improve with each attempt.</p></div>
    {error && <p role="alert" className="text-sm text-red-600">{error}</p>}
    {!active && <div className="grid gap-4 sm:grid-cols-2">
      {quizzes.map(q => <article key={q.slug} className="card quiz-card space-y-3">
        <div className="text-xs font-semibold uppercase tracking-wide text-indigo-600">Knowledge check</div>
        <h2 className="text-lg font-semibold">{q.title}</h2>
        <p className="text-sm text-slate-500">{q.questions} questions · {q.attempts} attempts · Best score {q.best_score}/{q.questions}</p>
        <button disabled={loading} onClick={() => void start(q.slug)} className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white disabled:opacity-50">Start quiz</button>
      </article>)}
    </div>}
    {active && <section className="card quiz-active space-y-6">
      <div className="flex items-center justify-between gap-3"><h2 className="text-xl font-bold">{active.title}</h2><button className="text-sm text-indigo-600" onClick={() => {setActive(null);setResult(null);void refresh();}}>Back to quizzes</button></div>
      {!result ? <>
        {active.questions.map((q, i) => <fieldset key={q.id} className="space-y-3 border-b border-slate-200 pb-5 dark:border-slate-700">
          <legend className="font-semibold">{i+1}. {q.question}</legend>
          <div className="grid gap-2 sm:grid-cols-2">{q.options.map((option, index) => <label key={index} className={`flex cursor-pointer items-center gap-2 rounded-lg border p-3 text-sm ${answers[q.id] === index ? "border-indigo-500 bg-indigo-50 dark:bg-indigo-950" : "border-slate-200 dark:border-slate-700"}`}>
            <input type="radio" name={`q-${q.id}`} checked={answers[q.id] === index} onChange={() => setAnswers(a => ({...a,[q.id]:index}))}/>{option}
          </label>)}</div>
        </fieldset>)}
        <button disabled={loading || Object.keys(answers).length !== active.questions.length} onClick={() => void submit()} className="rounded-lg bg-indigo-600 px-5 py-2.5 font-semibold text-white disabled:opacity-50">{loading ? "Submitting…" : `Submit answers (${Object.keys(answers).length}/${active.questions.length})`}</button>
      </> : <div className="space-y-5">
        <div className="rounded-xl bg-indigo-50 p-5 text-center dark:bg-indigo-950"><div className="text-sm text-slate-600 dark:text-slate-300">Your score</div><div className="text-4xl font-bold text-indigo-600">{result.percent}%</div><div className="mt-1 font-medium">{result.score} / {result.total} correct</div></div>
        {result.results.map((r,i) => <div key={r.id} className="space-y-1"><p className="font-semibold">{r.correct ? "✓" : "✗"} Question {i+1} — {r.correct ? "Correct" : "Review this answer"}</p><p className="text-sm text-slate-500">Correct option: {active.questions[i].options[r.correct_option]}</p><p className="text-sm">{r.explanation}</p></div>)}
        <button onClick={() => {setActive(null);setResult(null);void refresh();}} className="rounded-lg bg-indigo-600 px-5 py-2.5 font-semibold text-white">Finish</button>
      </div>}
    </section>}
  </div>;
}
