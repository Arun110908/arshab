import { useEffect, useRef, useState } from "react";

type Language = "javascript" | "python";

const examples = [
  { title: "Add two numbers", language: "javascript" as Language, description: "Write a function to add two numbers.", code: "function add(a, b) {\n  return a + b;\n}\nconsole.log(add(12, 8));" },
  { title: "Even numbers", language: "javascript" as Language, description: "Print only even numbers from the array.", code: "const numbers = [3, 8, 11, 14, 20, 7];\nfor (const n of numbers) {\n  if (n % 2 === 0) console.log(n);\n}" },
  { title: "Word counter", language: "python" as Language, description: "Count the words in a sentence.", code: "sentence = 'Python makes problem solving fun'\nwords = sentence.split()\nprint('Word count:', len(words))" },
  { title: "Fibonacci sequence", language: "python" as Language, description: "Print the first eight Fibonacci numbers.", code: "a, b = 0, 1\nfor _ in range(8):\n    print(a)\n    a, b = b, a + b" }
];

function makeRunner(language: Language, code: string) {
  const safe = JSON.stringify(code).replace(/</g, "\\u003c");
  const loader = language === "python"
    ? '<script src="https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.js"><\/script>'
    : "";
  const execution = language === "python"
    ? `async function run(){try{send("Loading Python runtime...");const py=await loadPyodide();let lines=[];py.setStdout({batched:s=>lines.push(s)});py.setStderr({batched:s=>lines.push(s)});await py.runPythonAsync(${safe});send(lines.join("\\n")||"Program finished with no output.");}catch(e){send("Error: "+e.message);}}run();`
    : `async function run(){try{let lines=[];const fmt=v=>typeof v==="string"?v:JSON.stringify(v);console.log=(...a)=>lines.push(a.map(fmt).join(" "));console.warn=(...a)=>lines.push("Warning: "+a.map(fmt).join(" "));console.error=(...a)=>lines.push("Error: "+a.map(fmt).join(" "));const AsyncFunction=Object.getPrototypeOf(async function(){}).constructor;await new AsyncFunction(${safe})();send(lines.join("\\n")||"Program finished with no output.");}catch(e){send("Error: "+e.message);}}run();`;
  return `<!doctype html><html><body>${loader}<script>function send(value){parent.postMessage({type:"arshab-output",value},"*")}window.onerror=(_,__,___,____,e)=>send("Error: "+(e?.message||"Unknown error"));${execution}<\/script></body></html>`;
}

export default function Playground() {
  const [language, setLanguage] = useState<Language>("javascript");
  const [code, setCode] = useState(examples[0].code);
  const [selected, setSelected] = useState(0);
  const [runId, setRunId] = useState(0);
  const [output, setOutput] = useState("Your program output will appear here.");
  const [running, setRunning] = useState(false);
  const frame = useRef<HTMLIFrameElement>(null);

  useEffect(() => {
    const receive = (event: MessageEvent) => {
      if (event.source !== frame.current?.contentWindow || event.data?.type !== "arshab-output") return;
      setOutput(String(event.data.value));
      setRunning(false);
    };
    window.addEventListener("message", receive);
    return () => window.removeEventListener("message", receive);
  }, []);

  function choose(index: number) {
    const item = examples[index];
    setSelected(index);
    setLanguage(item.language);
    setCode(item.code);
    setOutput("Exercise loaded. Press Run to execute.");
  }

  function changeLanguage(next: Language) {
    const index = examples.findIndex(item => item.language === next);
    setLanguage(next);
    choose(index);
  }

  function run() {
    setOutput(language === "python" ? "Starting Python runtime..." : "Running JavaScript...");
    setRunning(true);
    setRunId(n => n + 1);
  }

  return <div className="space-y-6 arshab-page playground-page">
    <header className="space-y-2">
      <p className="text-xs font-bold uppercase tracking-widest text-indigo-600">Learn by doing</p>
      <h1 className="text-3xl font-bold">Coding Playground</h1>
      <p className="text-sm text-slate-500">Write, run and experiment with Python and JavaScript directly in your browser.</p>
    </header>

    <div className="grid gap-4 lg:grid-cols-[1.5fr_0.8fr]">
      <section className="card playground-editor min-w-0 space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="font-bold">Code editor</h2>
          <select aria-label="Programming language" className="input w-auto" value={language} onChange={e => changeLanguage(e.target.value as Language)}>
            <option value="javascript">JavaScript</option>
            <option value="python">Python</option>
          </select>
        </div>
        <textarea aria-label="Code editor" spellCheck={false} value={code} onChange={e => setCode(e.target.value)} className="min-h-[320px] w-full resize-y rounded-xl border border-slate-800 bg-slate-950 p-4 font-mono text-sm leading-6 text-emerald-300 outline-none focus:border-indigo-500" />
        <div className="flex flex-wrap gap-3">
          <button className="btn" onClick={run} disabled={running || !code.trim()}>{running ? "Running..." : "▶ Run code"}</button>
          <button className="rounded-lg border px-4 py-2 text-sm dark:border-slate-700" onClick={() => {setCode(examples[selected].code);setOutput("Code reset.");}}>Reset</button>
        </div>
        <div className="overflow-hidden rounded-xl border dark:border-slate-700">
          <div className="bg-slate-100 px-4 py-2 text-xs font-bold uppercase dark:bg-slate-800">Output console</div>
          <pre aria-live="polite" className="min-h-28 whitespace-pre-wrap break-words bg-slate-950 p-4 font-mono text-sm text-emerald-300">{output}</pre>
        </div>
        {runId > 0 && <iframe key={runId} ref={frame} title="Isolated code execution" sandbox="allow-scripts" srcDoc={makeRunner(language, code)} className="hidden" />}
      </section>

      <aside className="space-y-4">
        <section className="card space-y-3">
          <h2 className="font-bold">Practice exercises</h2>
          {examples.map((item, index) => <button key={item.title} onClick={() => choose(index)} className={`w-full rounded-xl border p-3 text-left ${selected === index ? "border-indigo-500 bg-indigo-50 dark:bg-indigo-950" : "border-slate-200 dark:border-slate-700"}`}>
            <span className="block text-sm font-semibold">{item.title}</span>
            <span className="text-xs text-slate-500">{item.language}</span>
          </button>)}
        </section>
        <section className="card space-y-2">
          <h2 className="font-bold">Challenge</h2>
          <p className="text-sm leading-6 text-slate-500">{examples[selected].description}</p>
          <p className="text-xs text-slate-400">Try changing the values and running your solution again.</p>
        </section>
        <section className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-xs leading-5 text-amber-900 dark:border-amber-900 dark:bg-amber-950 dark:text-amber-200">
          <strong>Python runtime</strong>
          <p className="mt-1">Python uses the open-source Pyodide runtime. First load requires an internet connection and may take a little time.</p>
        </section>
      </aside>
    </div>
  </div>;
}
