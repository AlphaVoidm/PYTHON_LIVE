"use client";

import { useEffect, useRef, useState } from "react";
import { CheckCircle2, FlaskConical, Loader2, Play, RotateCcw, Square, XCircle } from "lucide-react";
import Editor, { loader, type OnMount } from "@monaco-editor/react";
import * as monaco from "monaco-editor";
import { usePyodide } from "@/lib/usePyodide";
import { useThemeMotion } from "@/app/providers";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

let monacoConfigured = false;
function configureMonaco() {
  if (monacoConfigured) return;
  monacoConfigured = true;
  loader.config({ monaco });
  monaco.editor.defineTheme("pythonlive-night", {
    base: "vs-dark",
    inherit: true,
    rules: [
      { token: "comment", foreground: "7d8aa5", fontStyle: "italic" },
      { token: "keyword", foreground: "5ea9e6" },
      { token: "string", foreground: "ffd43b" },
      { token: "number", foreground: "ff9f5a" },
    ],
    colors: {
      "editor.background": "#1a1236",
      "editor.lineHighlightBackground": "#251a4a",
      "editorCursor.foreground": "#ffd43b",
      "editorLineNumber.foreground": "#5a6a8a",
      "editor.activeLineNumber.foreground": "#ffd43b",
    },
  });
  monaco.editor.defineTheme("pythonlive-day", {
    base: "vs",
    inherit: true,
    rules: [
      { token: "comment", foreground: "6b7280", fontStyle: "italic" },
      { token: "keyword", foreground: "2470b8" },
      { token: "string", foreground: "8a5a00" },
      { token: "number", foreground: "b45309" },
    ],
    colors: {
      "editor.background": "#fffdf4",
      "editor.lineHighlightBackground": "#f1e9d2",
      "editorCursor.foreground": "#7a5e00",
      "editorLineNumber.foreground": "#9a8a5f",
      "editor.activeLineNumber.foreground": "#7a5e00",
    },
  });
}

// Initialise at MODULE LOAD — before any <Editor> mounts — so the loader
// uses the bundled local Monaco instead of racing off to a CDN fetch
// (which fails offline/behind strict CSP and strands the editor on
// "Loading…"). The worker is wired locally too; if either fails, the
// component falls back to a plain textarea editor.
try {
  configureMonaco();
} catch {
  /* component effect retries and falls back */
}
const globalScope = globalThis as unknown as { MonacoEnvironment?: unknown };
if (typeof Worker !== "undefined" && !globalScope.MonacoEnvironment) {
  globalScope.MonacoEnvironment = {
    getWorker: (_workerId: string, _label: string) =>
      new Worker(
        new URL("../../node_modules/monaco-editor/esm/vs/editor/editor.worker.js", import.meta.url),
        { type: "module" },
      ),
  };
}

export interface CodeLabProps {
  title?: string;
  code: string;
  /** If set, output is checked against this (trimmed) after Run. */
  expectedOutput?: string;
  successMessage?: string;
  hint?: string;
}

type Status = "idle" | "running" | "pass" | "fail" | "error";

export default function CodeLab({
  title = "Code Lab — this bench runs real Python 3.13",
  code,
  expectedOutput,
  successMessage = "Exactly right — the machine agrees with you.",
  hint,
}: CodeLabProps) {
  const [value, setValue] = useState(code);
  const [stdout, setStdout] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [status, setStatus] = useState<Status>("idle");
  const [usePlainEditor, setUsePlainEditor] = useState(false);
  const editorRef = useRef<monaco.editor.IStandaloneCodeEditor | null>(null);
  const sectionRef = useRef<HTMLElement | null>(null);
  const [editorMounted, setEditorMounted] = useState(false);
  // Mount Monaco only when the bench approaches the viewport: pages carry
  // 2-3 labs, and three editor instances parsing up front is the main
  // first-render cost. rootMargin mounts it well before it is visible.
  useEffect(() => {
    const el = sectionRef.current;
    if (!el || typeof IntersectionObserver === "undefined") {
      setEditorMounted(true);
      return;
    }
    const io = new IntersectionObserver(
      (entries) => {
        if (entries.some((e) => e.isIntersecting)) {
          setEditorMounted(true);
          io.disconnect();
        }
      },
      { rootMargin: "600px" },
    );
    io.observe(el);
    return () => io.disconnect();
  }, []);
  const { run, stop, warmup, running } = usePyodide();
  const { theme } = useThemeMotion();

  useEffect(() => {
    try {
      configureMonaco();
    } catch {
      setUsePlainEditor(true);
    }
    // If the local Monaco still cannot initialise, swap in the plain
    // textarea editor rather than stranding the learner on "Loading…".
    loader.init().catch(() => setUsePlainEditor(true));
    // Boot the shared Pyodide worker while the learner reads, so the
    // first Run doesn't spend its timeout budget on engine startup.
    warmup();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const editorTheme = theme === "day" ? "pythonlive-day" : "pythonlive-night";
  useEffect(() => {
    // monaco.editor.setTheme is the global theme setter in monaco 0.58.
    try {
      monaco.editor.setTheme(editorTheme);
    } catch {
      /* editor not mounted yet — the Editor theme prop covers first paint */
    }
  }, [editorTheme]);

  const onMount: OnMount = (editor) => {
    editorRef.current = editor;
  };

  async function handleRun() {
    setStatus("running");
    setStdout(null);
    setError(null);
    const result = await run(value);
    if (result.error) {
      setError(result.error);
      setStdout(result.stdout || "");
      setStatus("error");
      return;
    }
    setStdout(result.stdout);
    if (expectedOutput !== undefined) {
      const ok = result.stdout.trim() === expectedOutput.trim();
      setStatus(ok ? "pass" : "fail");
    } else {
      setStatus("pass");
    }
  }

  function handleStop() {
    stop();
    setStatus("error");
    setError("Run stopped. The bench worker was reset — your code is unchanged.");
  }

  function handleReset() {
    stop();
    setValue(code);
    setStdout(null);
    setError(null);
    setStatus("idle");
  }

  return (
    <section
      ref={sectionRef}
      aria-label={title}
      data-lesson-section="code"
      className="pixel-panel my-6 overflow-hidden"
    >
      <header className="flex flex-wrap items-center gap-3 px-4 py-3 border-b-2 border-line bg-surface2">
        <FlaskConical size={18} className="text-accent" aria-hidden />
        <h3 className="font-pixel text-[12px] sm:text-[13px] tracking-wide">{title}</h3>
        <span aria-hidden className="ml-1 hidden sm:flex gap-1">
          <span className="w-2.5 h-2.5 bg-surface3 border border-line" />
          <span className="w-2.5 h-2.5 bg-surface3 border border-line" />
        </span>
        <span
          aria-hidden
          className={cn(
            "ml-auto inline-block w-3 h-3 border-2 border-line",
            status === "running"
              ? "bg-warn animate-lamp"
              : status === "pass"
                ? "bg-good"
                : status === "fail" || status === "error"
                  ? "bg-bad"
                  : "bg-surface3",
          )}
        />
        <span className="sr-only" role="status">
          {status === "running"
            ? "Program running"
            : status === "pass"
              ? "Program ran successfully"
              : status === "error" || status === "fail"
                ? "Program needs attention"
                : "Bench idle"}
        </span>
      </header>

      <div className="border-b-2 border-line">
        {usePlainEditor ? (
          <textarea
            value={value}
            onChange={(e) => setValue(e.target.value)}
            aria-label="Python code editor"
            spellCheck={false}
            className="w-full min-h-44 bg-surface2 p-4 font-mono text-[15px] leading-relaxed text-text outline-none resize-y"
          />
        ) : !editorMounted ? (
          <div className="h-[260px] bg-surface2 grid place-items-center">
            <p className="flex items-center gap-2.5 text-muted font-display text-sm">
              <Loader2 size={18} className="animate-spin" aria-hidden />
              Warming up the bench…
            </p>
          </div>
        ) : (
          <Editor
            height="260px"
            language="python"
            theme={editorTheme}
            value={value}
            onChange={(v) => setValue(v ?? "")}
            onMount={onMount}
            options={{
              minimap: { enabled: false },
              fontSize: 15,
              fontFamily: "'JetBrains Mono', monospace",
              scrollBeyondLastLine: false,
              automaticLayout: true,
              padding: { top: 12 },
              renderLineHighlight: "line",
              smoothScrolling: false,
            }}
          />
        )}
      </div>

      {(stdout !== null || error) && (
        <div className="px-4 py-3 bg-surface2 border-b-2 border-line" aria-live="polite">
          <p className="font-pixel text-[10px] tracking-wider text-muted mb-1.5">
            OUTPUT
          </p>
          {stdout ? (
            <pre className="font-mono text-[15px] whitespace-pre-wrap break-words">
              {stdout}
            </pre>
          ) : !error ? (
            <p className="font-mono text-[15px] text-muted">(ran, but printed nothing)</p>
          ) : null}
          {error ? (
            <pre className="font-mono text-[14px] whitespace-pre-wrap break-words text-bad mt-1">
              {error}
            </pre>
          ) : null}
        </div>
      )}

      {status === "pass" && expectedOutput !== undefined ? (
        <p className="px-4 py-3 bg-surface flex items-start gap-2 text-good font-display font-semibold" role="status">
          <CheckCircle2 size={19} className="mt-0.5 shrink-0" /> {successMessage}
        </p>
      ) : null}
      {status === "fail" ? (
        <p className="px-4 py-3 bg-surface flex items-start gap-2 text-warn font-display font-semibold" role="status">
          <XCircle size={19} className="mt-0.5 shrink-0" />
          <span>
            It ran, but the output isn&apos;t the target yet.
            {hint ? <span className="block text-text font-normal mt-1">Hint: {hint}</span> : null}
          </span>
        </p>
      ) : null}

      <footer className="flex flex-wrap items-center gap-2 px-4 py-3 bg-surface">
        {running ? (
          <Button type="button" variant="danger" onClick={handleStop}>
            <Square size={16} /> Stop
          </Button>
        ) : (
          <Button type="button" variant="run" onClick={handleRun}>
            {status === "running" ? (
              <Loader2 size={17} className="animate-spin" />
            ) : (
              <Play size={17} />
            )}
            Run Python
          </Button>
        )}
        <Button type="button" variant="surface" onClick={handleReset}>
          <RotateCcw size={16} /> Reset code
        </Button>
        <span className="text-xs text-muted ml-auto hidden sm:block">
          Runs in a browser worker · 10s limit · nothing leaves this page
        </span>
      </footer>
    </section>
  );
}
