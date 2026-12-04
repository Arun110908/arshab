import { useEffect, useState } from "react";
import { api, post } from "../lib/api";
import { updateArshaContext, clearArshaContext } from "../lib/arshaContext";

type Quiz = {
  slug: string;
  title: string;
  questions: number;
  total_sets: number;
  attempts: number;
  best_score: number;
};

type Question = {
  id: number;
  question: string;
  options: string[];
  topic?: string;
  difficulty?: string;
  type?: string;
};

type QuizData = {
  slug: string;
  title: string;
  set_number: number;
  total_sets: number;
  difficulty: string;
  questions: Question[];
};

type Result = {
  attempt_id: number;
  score: number;
  total: number;
  percent: number;
  set_number: number;
  difficulty: string;
  recommended_difficulty: string;
  next_set: number | null;
  feedback: string;
  results: {
    id: number;
    correct: boolean;
    correct_option: number;
    explanation: string;
  }[];
};

type HistoryItem = {
  id: number;
  score: number;
  total: number;
  percent: number;
  set_number: number;
  difficulty: string;
  completed_at: string;
  recommended_difficulty?: string | null;
  question_count?: number;
};

export default function Quizzes() {
  const [quizzes, setQuizzes] = useState<Quiz[]>([]);
  const [active, setActive] = useState<QuizData | null>(null);
  const [answers, setAnswers] = useState<Record<number, number>>({});
  const [result, setResult] = useState<Result | null>(null);
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [engineLanguage, setEngineLanguage] = useState("python");
  const [engineCount, setEngineCount] = useState(5);
  const [engineDifficulty, setEngineDifficulty] = useState("mixed");
  const [engineMode, setEngineMode] = useState(false);

  async function refresh() {
    try {
      const data = await api<Quiz[]>("/api/quizzes");
      setQuizzes(data);
      setError("");
    } catch (e) {
      setError((e as Error).message || "Unable to load quizzes.");
    }
  }

  useEffect(() => {
    void refresh();
  }, []);

  useEffect(() => {
    return () => clearArshaContext();
  }, []);

  useEffect(() => {
    if (!active) {
      clearArshaContext();
      return;
    }

    updateArshaContext({
      page: "quiz",
      quiz_title: active.title,
      quiz_slug: active.slug,
      set_number: active.set_number,
      total_sets: active.total_sets,
      difficulty: active.difficulty,
      questions: active.questions.map((question) => ({
        id: question.id,
        question: question.question,
        options: question.options,
        selected_option: answers[question.id] ?? null,
        selected_answer: answers[question.id] !== undefined
          ? question.options[answers[question.id]]
          : null
      })),
      submitted: Boolean(result),
      result: result ? {
        score: result.score,
        total: result.total,
        percent: result.percent,
        recommended_difficulty: result.recommended_difficulty,
        feedback: result.feedback,
        answers: result.results.map((item) => {
          const question = active.questions.find((q) => q.id === item.id);
          return {
            question: question?.question,
            selected_answer: question && answers[item.id] !== undefined
              ? question.options[answers[item.id]]
              : null,
            correct_answer: question?.options[item.correct_option],
            correct: item.correct,
            explanation: item.explanation
          };
        })
      } : null
    });
  }, [active, answers, result]);

  async function loadHistory(slug: string) {
    try {
      const data = await api<HistoryItem[]>(`/api/quizzes/history/${slug}`);
      setHistory(data);
    } catch {
      setHistory([]);
    }
  }

  async function startEngine(language = engineLanguage) {
    setLoading(true);
    setError("");
    setNotice("");
    setResult(null);
    setAnswers({});
    setEngineMode(true);
    try {
      const data = await api<any>(
        `/api/quizzes/engine/${language}?count=${engineCount}${engineDifficulty !== "mixed" ? `&difficulty=${engineDifficulty}` : ""}`
      );
      setActive({
        slug: `${language}-engine`,
        title: data.title,
        set_number: 1,
        total_sets: 1,
        difficulty: data.difficulty,
        questions: data.questions
      });
      await loadHistory(`${language}-engine`);
    } catch (e) {
      setError((e as Error).message || "Could not load coding challenge.");
      setEngineMode(false);
    } finally {
      setLoading(false);
    }
  }

  async function start(slug: string, setNumber = 1) {
    setEngineMode(false);
    setLoading(true);
    setError("");
    setNotice("");
    setResult(null);
    setAnswers({});
    try {
      const data = await api<QuizData>(
        `/api/quizzes/${slug}?set_number=${setNumber}`
      );
      setActive(data);
      await loadHistory(slug);
    } catch (e) {
      setError((e as Error).message || "Could not start this quiz.");
    } finally {
      setLoading(false);
    }
  }

  async function submit() {
    if (!active || Object.keys(answers).length !== active.questions.length) {
      setError("Please answer every question before submitting.");
      return;
    }

    setLoading(true);
    setError("");
    try {
      const data = engineMode
        ? await post<Result>(`/api/quizzes/engine/${active.slug.replace("-engine", "")}/submit`, {
            question_ids: active.questions.map(q => q.id),
            answers
          })
        : await post<Result>(`/api/quizzes/${active.slug}/submit`, {
            answers,
            set_number: active.set_number
          });
      setResult(data);
      await refresh();
      await loadHistory(active.slug);
    } catch (e) {
      setError((e as Error).message || "Submission failed. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  function nextSet() {
    if (!active || !result?.next_set) return;
    void start(active.slug, result.next_set);
  }

  function finish() {
    setActive(null);
    setResult(null);
    setAnswers({});
    setHistory([]);
    setNotice("Quiz session completed. Your attempts are saved in your history.");
    void refresh();
  }

  return (
    <div className="space-y-6 arshab-page quizzes-page">
      <div>
        <h1 className="text-2xl font-bold">Adaptive Knowledge Quizzes</h1>
        <p className="mt-1 text-sm text-slate-500">
          Complete each set, understand your mistakes, and progress through fresh questions.
        </p>
      </div>

      {error && (
        <div role="alert" className="rounded-lg border border-red-300 bg-red-50 p-3 text-sm text-red-700 dark:bg-red-950 dark:text-red-200">
          {error}
          <button className="ml-3 font-semibold underline" onClick={() => setError("")}>
            Dismiss
          </button>
        </div>
      )}

      {notice && (
        <p role="status" className="rounded-lg bg-emerald-50 p-3 text-sm text-emerald-700 dark:bg-emerald-950 dark:text-emerald-200">
          {notice}
        </p>
      )}

      {!active && (
        <>
        <section className="card space-y-4">
          <div>
            <p className="text-xs font-bold uppercase tracking-wider text-indigo-600">New · Randomized practice</p>
            <h2 className="mt-1 text-xl font-bold">Coding Challenge Arena</h2>
            <p className="mt-1 text-sm text-slate-500">Fresh questions from programming, output prediction, debugging and concepts.</p>
          </div>
          <div className="flex flex-wrap gap-2">
            {["python", "javascript", "java"].map(language => (
              <button key={language} onClick={() => setEngineLanguage(language)}
                className={`rounded-lg border px-4 py-2 text-sm font-semibold capitalize ${engineLanguage === language ? "border-indigo-600 bg-indigo-600 text-white" : "border-slate-300 dark:border-slate-700"}`}>
                {language}
              </button>
            ))}
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <label className="text-sm font-medium">Questions</label>
            <select value={engineCount} onChange={e => setEngineCount(Number(e.target.value))}
              className="rounded-lg border border-slate-300 bg-transparent px-3 py-2 text-sm dark:border-slate-700">
              {[5, 8, 10].map(n => <option key={n} value={n}>{n} questions</option>)}
            </select>
            <label className="text-sm font-medium" htmlFor="engine-difficulty">Level</label>
            <select id="engine-difficulty" value={engineDifficulty} onChange={e => setEngineDifficulty(e.target.value)}
              className="rounded-lg border border-slate-300 bg-transparent px-3 py-2 text-sm dark:border-slate-700">
              <option value="mixed">Mixed</option>
              <option value="easy">Easy</option>
              <option value="medium">Medium</option>
              <option value="hard">Hard</option>
            </select>
            <button disabled={loading} onClick={() => void startEngine()}
              className="rounded-lg bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white disabled:opacity-50">
              {loading ? "Loading..." : "Start Random Challenge →"}
            </button>
          </div>
        </section>
        <div className="grid gap-4 sm:grid-cols-2">
          {quizzes.map((quiz) => (
            <article key={quiz.slug} className="card quiz-card space-y-3">
              <div className="text-xs font-semibold uppercase tracking-wide text-indigo-600">
                Adaptive learning
              </div>
              <h2 className="text-lg font-semibold">{quiz.title}</h2>
              <p className="text-sm text-slate-500">
                {quiz.total_sets} sets · {quiz.questions} questions per set
              </p>
              <p className="text-sm text-slate-500">
                {quiz.attempts} attempts · Best score {quiz.best_score}/{quiz.questions}
              </p>
              <button
                disabled={loading}
                onClick={() => void start(quiz.slug)}
                className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white disabled:opacity-50"
              >
                {loading ? "Loading..." : "Start learning"}
              </button>
            </article>
          ))}
          {!quizzes.length && !error && (
            <p className="text-sm text-slate-500">Loading available quizzes...</p>
          )}
        </div>
        </>
      )}

      {active && (
        <section className="card quiz-active space-y-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-xl font-bold">{active.title}</h2>
              <p className="mt-1 text-sm text-slate-500">
                {engineMode ? `${active.questions.length} questions · ${active.difficulty} level` : `Set ${active.set_number} of ${active.total_sets} · ${active.difficulty} level`}
              </p>
            </div>
            <button
              className="text-sm text-indigo-600"
              onClick={finish}
              disabled={loading}
            >
              Exit quiz
            </button>
          </div>

          <div className="h-2 overflow-hidden rounded-full bg-slate-200 dark:bg-slate-700">
            <div
              className="h-full rounded-full bg-indigo-600 transition-all"
              style={{ width: `${engineMode ? (Object.keys(answers).length / active.questions.length) * 100 : (active.set_number / Math.max(active.total_sets, 1)) * 100}%` }}
            />
          </div>

          {!result ? (
            <>
              {active.questions.map((question, index) => (
                <fieldset
                  key={question.id}
                  className="space-y-3 border-b border-slate-200 pb-5 dark:border-slate-700"
                >
                  <legend className="font-semibold">
                    {index + 1}. {question.question}
                  </legend>
                  <div className="grid gap-2 sm:grid-cols-2">
                    {question.options.map((option, optionIndex) => (
                      <label
                        key={optionIndex}
                        className={`flex cursor-pointer items-center gap-2 rounded-lg border p-3 text-sm ${
                          answers[question.id] === optionIndex
                            ? "border-indigo-500 bg-indigo-50 dark:bg-indigo-950"
                            : "border-slate-200 dark:border-slate-700"
                        }`}
                      >
                        <input
                          type="radio"
                          name={`q-${question.id}`}
                          checked={answers[question.id] === optionIndex}
                          onChange={() =>
                            setAnswers((previous) => ({
                              ...previous,
                              [question.id]: optionIndex
                            }))
                          }
                        />
                        {option}
                      </label>
                    ))}
                  </div>
                </fieldset>
              ))}

              <div className="flex flex-wrap items-center justify-between gap-3">
                <p className="text-sm text-slate-500">
                  Answered {Object.keys(answers).length}/{active.questions.length}
                </p>
                <button
                  disabled={
                    loading ||
                    Object.keys(answers).length !== active.questions.length
                  }
                  onClick={() => void submit()}
                  className="rounded-lg bg-indigo-600 px-5 py-2.5 font-semibold text-white disabled:opacity-50"
                >
                  {loading ? "Checking answers..." : "Submit set"}
                </button>
              </div>
            </>
          ) : (
            <div className="space-y-5">
              <div className="rounded-xl bg-indigo-50 p-5 text-center dark:bg-indigo-950">
                <div className="text-sm text-slate-600 dark:text-slate-300">
                  {engineMode ? "Challenge result" : `Set ${result.set_number} result`}
                </div>
                <div className="text-4xl font-bold text-indigo-600">
                  {result.percent}%
                </div>
                <div className="mt-1 font-medium">
                  {result.score}/{result.total} correct
                </div>
                <p className="mt-3 text-sm">{result.feedback}</p>
              </div>

              <div className="rounded-lg border border-slate-200 p-4 dark:border-slate-700">
                <p className="font-semibold">Learning recommendation</p>
                <p className="mt-1 text-sm text-slate-500">
                  Your next recommended level: {result.recommended_difficulty}
                </p>
                <p className="mt-1 text-xs text-slate-500">
                  {engineMode ? "Your coding challenge attempt is saved. Start another round to practise a fresh selection." : "Performance is recorded to guide future adaptive recommendations."}
                </p>
              </div>

              {result.results.map((item, index) => (
                <div key={item.id} className="space-y-1">
                  <p className="font-semibold">
                    {item.correct ? "✓ Correct" : "✗ Review"} — Question {index + 1}
                  </p>
                  <p className="text-sm text-slate-500">
                    Correct answer: {active.questions[index].options[item.correct_option]}
                  </p>
                  <p className="text-sm">{item.explanation}</p>
                </div>
              ))}

              <div className="flex flex-wrap gap-3">
                {result.next_set ? (
                  <button
                    disabled={loading}
                    onClick={nextSet}
                    className="rounded-lg bg-indigo-600 px-5 py-2.5 font-semibold text-white disabled:opacity-50"
                  >
                    {loading ? "Loading..." : `Continue to Set ${result.next_set}`}
                  </button>
                ) : (
                  <button
                    onClick={finish}
                    className="rounded-lg bg-indigo-600 px-5 py-2.5 font-semibold text-white"
                  >
                    Complete quiz
                  </button>
                )}
                <button
                  onClick={() => void loadHistory(active.slug)}
                  className="rounded-lg border px-5 py-2.5 text-sm font-semibold"
                >
                  Refresh history
                </button>
              </div>
            </div>
          )}

          <div className="border-t border-slate-200 pt-4 dark:border-slate-700">
            <h3 className="mb-3 font-semibold">Your attempt history</h3>
            {history.length ? (
              <div className="space-y-2">
                {history.slice(0, 8).map((item) => (
                  <div
                    key={item.id}
                    className="flex flex-wrap justify-between gap-2 text-sm"
                  >
                    <span>
                      {engineMode ? `${item.question_count ?? item.total} questions · ${item.difficulty}` : `Set ${item.set_number} · ${item.difficulty}`}
                    </span>
                    <span className="font-semibold">
                      {item.score}/{item.total} ({item.percent}%)
                    </span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-slate-500">No saved attempts yet.</p>
            )}
          </div>
        </section>
      )}
    </div>
  );
}
