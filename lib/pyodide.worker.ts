/**
 * Pyodide execution worker.
 * Learner code runs ONLY here (browser worker, same-origin runtime from
 * /pyodide — CPython 3.13.2 via pyodide@0.29.5). No network, no real FS:
 * Pyodide's in-memory filesystem starts empty per worker; the main
 * thread terminates this worker on timeout, killing runaway code.
 */

interface RunRequest {
  id: number;
  code: string;
}

let pyodidePromise: Promise<any> | null = null;

async function load() {
  if (!pyodidePromise) {
    pyodidePromise = (async () => {
      // Dynamic import of the same-origin module build (avoids bundler
      // trying to inline the WASM asset graph).
      // @ts-ignore -- runtime URL served from public/, no type declarations
      const mod: any = await import(/* webpackIgnore: true */ "/pyodide/pyodide.mjs");
      return mod.loadPyodide({ indexURL: "/pyodide/" });
    })();
  }
  return pyodidePromise;
}

self.onmessage = async (event: MessageEvent<RunRequest>) => {
  const { id, code } = event.data;
  let stdout = "";
  let stderr = "";
  try {
    const py = await load();
    py.setStdout({
      batched: (s: string) => {
        stdout += s + "\n";
      },
    });
    py.setStderr({
      batched: (s: string) => {
        stderr += s + "\n";
      },
    });
    py.runPython(code);
    (self as unknown as Worker).postMessage({
      id,
      ok: true,
      stdout: stdout.replace(/\n$/, ""),
      error: stderr.trim() ? stderr.trim() : null,
    });
  } catch (e: any) {
    const message = String(e?.message ?? e ?? "Unknown error");
    // Pyodide's JS error wraps the Python traceback; surface its tail
    // (exception type + message) — the part learners should read first.
    const lines = message.split("\n").filter(Boolean);
    const tail = lines.slice(-4).join("\n");
    (self as unknown as Worker).postMessage({
      id,
      ok: false,
      stdout: stdout.replace(/\n$/, ""),
      error: tail,
    });
  }
};
