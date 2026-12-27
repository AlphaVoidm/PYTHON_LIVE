"use client";

import { useEffect, useRef, useState, type FormEvent } from "react";
import { Loader2, Play } from "lucide-react";
import { usePyodide } from "@/lib/usePyodide";
import { useThemeMotion } from "@/app/providers";
import { Button } from "@/components/ui/button";

interface Line {
  kind: "in" | "out" | "err" | "sys";
  text: string;
}

/**
 * Bottom Python console (reference panel #15): a real one-line REPL on
 * the shared Pyodide worker. Expressions echo their value like a REPL;
 * statements run as-is. Multi-line programs belong in the Code Labs.
 */
export default function MiniConsole() {
  const [lines, setLines] = useState<Line[]>([
    { kind: "sys", text: "Python 3.13.2 (Pyodide, running in your browser)" },
    { kind: "sys", text: "Type one line and press Enter — expressions echo their value." },
  ]);
  const [value, setValue] = useState("");
  const [busy, setBusy] = useState(false);
  const { run, warmup } = usePyodide();
  const { motion } = useThemeMotion();
  const logRef = useRef<HTMLDivElement | null>(null);

  const warmedRef = useRef(false);
  function warmOnFocus() {
    if (warmedRef.current) return;
    warmedRef.current = true;
    warmup();
  }

  useEffect(() => {
    logRef.current?.scrollTo({ top: logRef.current.scrollHeight });
  }, [lines]);

  async function submit(e: FormEvent) {
    e.preventDefault();
    const code = value.trim();
    if (!code || busy) return;
    setValue("");
    setBusy(true);
    setLines((ls) => [...ls, { kind: "in", text: code }]);
    // REPL semantics: a lone expression echoes its repr (unless None);
    // anything else executes as a statement via exec.
    const wrapped = [
      "import ast",
      `_src = ${JSON.stringify(code)}`,
      "_tree = ast.parse(_src)",
      "if len(_tree.body) == 1 and isinstance(_tree.body[0], ast.Expr):",
      "    _val = eval(compile(ast.Expression(_tree.body[0].value), '<console>', 'eval'))",
      "    if _val is not None:",
      "        print(repr(_val))",
      "else:",
      "    exec(compile(_tree, '<console>', 'exec'))",
    ].join("\n");
    const result = await run(wrapped, 15000);
    setLines((ls) => {
      const next = [...ls];
      if (result.stdout) {
        for (const t of result.stdout.split("\n")) next.push({ kind: "out", text: t });
      }
      if (result.error) next.push({ kind: "err", text: result.error });
      return next.slice(-60);
    });
    setBusy(false);
  }

  return (
    <section aria-label="Python console" className="pixel-panel overflow-hidden mt-8">
      <header className="flex items-center gap-2 px-4 py-2.5 border-b-2 border-line bg-surface2">
        <span className="font-pixel text-[11px] tracking-wider text-accent">
          PYTHON CONSOLE
        </span>
        <span className="ml-auto font-mono text-[11px] text-muted">
          CPython 3.13.2 · Pyodide
        </span>
      </header>
      <div className="flex gap-4 p-4">
        <div className="flex-1 min-w-0">
          <div
            ref={logRef}
            aria-live="polite"
            className="pixel-inset h-36 overflow-y-auto p-3 font-mono text-[13px] leading-relaxed"
          >
            {lines.map((line, i) => (
              <p key={i} className="whitespace-pre-wrap break-words">
                {line.kind === "in" ? (
                  <>
                    <span className="text-good font-bold">&gt;&gt;&gt; </span>
                    {line.text}
                  </>
                ) : line.kind === "err" ? (
                  <span className="text-bad">{line.text}</span>
                ) : line.kind === "sys" ? (
                  <span className="text-muted">{line.text}</span>
                ) : (
                  line.text
                )}
              </p>
            ))}
          </div>
          <form onSubmit={submit} className="flex items-center gap-2 mt-3">
            <label htmlFor="mini-console-input" className="font-mono font-bold text-good">
              &gt;&gt;&gt;
            </label>
            <input
              id="mini-console-input"
              value={value}
              onFocus={warmOnFocus}
              onChange={(e) => setValue(e.target.value)}
              disabled={busy}
              placeholder={busy ? "Running…" : "e.g. [1, 2] + [3]  or  x = 5"}
              autoComplete="off"
              spellCheck={false}
              className="flex-1 min-w-0 bg-surface2 border-2 border-line px-3 min-h-11 font-mono text-[15px] text-text placeholder:text-muted outline-none focus:border-accent"
            />
            <Button type="submit" variant="run" size="sm" disabled={busy || !value.trim()}>
              {busy ? <Loader2 size={15} className="animate-spin" /> : <Play size={15} />}
              Run
            </Button>
          </form>
          <p className="text-xs text-muted mt-2">
            One line at a time, same real Python as the labs. Longer programs
            belong on the benches above.
          </p>
        </div>
        <img
          src={motion === "reduced" ? "/assets/bundle/crt-console.png" : "/assets/bundle/crt-console.gif"}
          alt=""
          className="hidden sm:block w-36 h-auto shrink-0 self-center"
          style={{ imageRendering: "pixelated" }}
        />
      </div>
    </section>
  );
}
