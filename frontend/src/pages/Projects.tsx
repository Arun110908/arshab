import { useEffect, useMemo, useState } from "react";
import { api, post } from "../lib/api";
import { updateArshaContext, clearArshaContext } from "../lib/arshaContext";

type Task = { id: number; title: string; completed?: boolean };
type Project = {
  slug: string; title: string; level: string; stack: string;
  description: string; outcome: string; prerequisites: string;
  tasks: Task[]; completed_tasks: number; progress: number;
};

const levels = ["All", "Beginner", "Intermediate", "Advanced"];

export default function Projects() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [active, setActive] = useState<Project | null>(null);
  const [search, setSearch] = useState("");
  const [level, setLevel] = useState("All");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function refresh() {
    try {
      const data = await api<Project[]>("/api/projects");
      setProjects(data);
      if (active) {
        const updated = await api<Project>(`/api/projects/${active.slug}`);
        setActive(updated);
      }
      setError("");
    } catch (e) {
      setError((e as Error).message || "Unable to load projects.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { void refresh(); }, []);

  useEffect(() => {
    return () => clearArshaContext();
  }, []);

  useEffect(() => {
    if (!active) {
      clearArshaContext();
      return;
    }

    updateArshaContext({
      page: "project",
      project_slug: active.slug,
      project_title: active.title,
      level: active.level,
      technology_stack: active.stack,
      description: active.description,
      expected_outcome: active.outcome,
      prerequisites: active.prerequisites,
      progress_percent: active.progress,
      completed_milestones: active.tasks
        .filter(task => task.completed)
        .map(task => task.title),
      pending_milestones: active.tasks
        .filter(task => !task.completed)
        .map(task => task.title),
      milestones: active.tasks.map(task => ({
        id: task.id,
        title: task.title,
        completed: Boolean(task.completed)
      }))
    });
  }, [active]);


  const filtered = useMemo(() => projects.filter(p => {
    const matchesLevel = level === "All" || p.level === level;
    const q = search.trim().toLowerCase();
    const matchesSearch = !q || `${p.title} ${p.stack} ${p.description}`.toLowerCase().includes(q);
    return matchesLevel && matchesSearch;
  }), [projects, level, search]);

  async function openProject(slug: string) {
    setLoading(true);
    try {
      setActive(await api<Project>(`/api/projects/${slug}`));
      setError("");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  }

  async function toggleTask(task: Task) {
    if (!active || task.completed) return;
    try {
      await post(`/api/projects/${active.slug}/tasks/${task.id}/complete`);
      const updated = await api<Project>(`/api/projects/${active.slug}`);
      setActive(updated);
      setProjects(old => old.map(p => p.slug === updated.slug ? updated : p));
    } catch (e) {
      setError((e as Error).message);
    }
  }

  const totalTasks = projects.reduce((n, p) => n + p.tasks.length, 0);
  const doneTasks = projects.reduce((n, p) => n + p.completed_tasks, 0);

  return <div className="space-y-6 arshab-page projects-page">
    <header className="space-y-2">
      <div className="text-xs font-bold uppercase tracking-[0.2em] text-indigo-600">Build. Practise. Create.</div>
      <h1 className="text-3xl font-bold tracking-tight">Real-World Projects</h1>
      <p className="max-w-2xl text-sm leading-6 text-slate-500">Move beyond tutorials. Build practical software and AI projects, one milestone at a time.</p>
    </header>

    <section className="grid grid-cols-2 gap-3 sm:grid-cols-3">
      <div className="card"><p className="text-xs text-slate-500">Available projects</p><p className="mt-1 text-2xl font-bold">{projects.length}</p></div>
      <div className="card"><p className="text-xs text-slate-500">Tasks completed</p><p className="mt-1 text-2xl font-bold">{doneTasks}<span className="text-sm font-normal text-slate-400"> / {totalTasks}</span></p></div>
      <div className="card col-span-2 sm:col-span-1"><p className="text-xs text-slate-500">Overall task progress</p><p className="mt-1 text-2xl font-bold">{totalTasks ? Math.round(doneTasks * 100 / totalTasks) : 0}%</p></div>
    </section>

    {error && <p role="alert" className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700 dark:border-red-900 dark:bg-red-950 dark:text-red-300">{error}</p>}

    {active ? <section className="card space-y-6">
      <button onClick={() => { setActive(null); setError(""); }} className="text-sm font-medium text-indigo-600">← All projects</button>
      <div className="space-y-3">
        <div className="flex flex-wrap items-center gap-2">
          <span className="rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700 dark:bg-indigo-950 dark:text-indigo-300">{active.level}</span>
          <span className="text-xs text-slate-500">{active.stack}</span>
        </div>
        <h2 className="text-2xl font-bold">{active.title}</h2>
        <p className="text-sm leading-6 text-slate-500">{active.description}</p>
      </div>
      <div className="grid gap-3 sm:grid-cols-2">
        <div className="rounded-xl bg-slate-50 p-4 dark:bg-slate-800"><h3 className="mb-1 font-semibold">Expected outcome</h3><p className="text-sm text-slate-500">{active.outcome}</p></div>
        <div className="rounded-xl bg-slate-50 p-4 dark:bg-slate-800"><h3 className="mb-1 font-semibold">Before you start</h3><p className="text-sm text-slate-500">{active.prerequisites}</p></div>
      </div>
      <div className="space-y-3">
        <div className="flex items-center justify-between gap-2"><h3 className="text-lg font-bold">Project milestones</h3><span className="text-sm font-semibold text-indigo-600">{active.progress}%</span></div>
        <div className="h-2 overflow-hidden rounded-full bg-slate-200 dark:bg-slate-700"><div className="h-full rounded-full bg-indigo-600 transition-all" style={{ width: `${active.progress}%` }} /></div>
        <p className="text-xs text-slate-500">{active.completed_tasks} of {active.tasks.length} milestones completed</p>
        {active.tasks.map((task, i) => <label key={task.id} className={`flex items-start gap-3 rounded-xl border p-4 transition ${task.completed ? "border-emerald-200 bg-emerald-50/60 dark:border-emerald-900 dark:bg-emerald-950/30" : "border-slate-200 dark:border-slate-700"}`}>
          <input type="checkbox" checked={!!task.completed} disabled={!!task.completed} onChange={() => void toggleTask(task)} className="mt-1 h-4 w-4 accent-indigo-600" />
          <span className="min-w-0 flex-1"><span className="text-xs text-slate-400">MILESTONE {i + 1}</span><span className={`mt-1 block text-sm font-medium ${task.completed ? "text-slate-400 line-through" : ""}`}>{task.title}</span></span>
          {task.completed && <span className="text-xs font-semibold text-emerald-600">Done</span>}
        </label>)}
      </div>
      {active.progress === 100 && <div className="rounded-xl bg-emerald-50 p-4 text-center font-semibold text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300">Project milestones completed! Great work.</div>}
    </section> : <>
      <section className="flex flex-col gap-3 sm:flex-row">
        <input value={search} onChange={e => setSearch(e.target.value)} placeholder="Search projects, technologies..." className="min-w-0 flex-1 rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm outline-none focus:border-indigo-500 dark:border-slate-700 dark:bg-slate-900" />
        <div className="flex flex-wrap gap-2">{levels.map(item => <button key={item} onClick={() => setLevel(item)} className={`rounded-lg px-3 py-2 text-xs font-semibold ${level === item ? "bg-indigo-600 text-white" : "bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300"}`}>{item}</button>)}</div>
      </section>
      {loading ? <p className="py-10 text-center text-sm text-slate-500">Loading projects...</p> : filtered.length === 0 ? <div className="card py-10 text-center text-sm text-slate-500">No matching projects found. Try another search.</div> :
      <section className="grid gap-4 md:grid-cols-2">
        {filtered.map(p => <article key={p.slug} className="card flex flex-col gap-4 transition hover:-translate-y-0.5 hover:shadow-md">
          <div className="flex items-center justify-between gap-2"><span className="rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700 dark:bg-indigo-950 dark:text-indigo-300">{p.level}</span><span className="text-xs text-slate-500">{p.tasks.length} milestones</span></div>
          <div className="space-y-2"><h2 className="text-lg font-bold">{p.title}</h2><p className="text-sm leading-6 text-slate-500">{p.description}</p></div>
          <p className="text-xs font-medium text-slate-500">{p.stack}</p>
          <div className="mt-auto space-y-2"><div className="flex justify-between text-xs"><span className="text-slate-500">Your progress</span><span className="font-semibold">{p.progress}%</span></div><div className="h-1.5 overflow-hidden rounded-full bg-slate-200 dark:bg-slate-700"><div className="h-full rounded-full bg-indigo-600" style={{ width: `${p.progress}%` }} /></div><button onClick={() => void openProject(p.slug)} className="w-full rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700">Open project →</button></div>
        </article>)}
      </section>}
    </>}
  </div>;
}
