"use client";

import { useCallback, useState } from "react";

export interface RunResult {
  stdout: string;
  error: string | null;
  timedOut?: boolean;
}

const DEFAULT_TIMEOUT_MS = 10000;
const WARMUP_TIMEOUT_MS = 60000;

/**
 * Learner Python runs in ONE shared Web Worker (see pyodide.worker.ts),
 * serialised through a queue so every CodeLab on a page reuses a single
 * warmed CPython 3.13 instance instead of booting several. A runaway
 * program is stopped by terminating the worker; the next queued run
 * spawns a fresh one. Nothing executes on the main thread or a server.
 */
let sharedWorker: Worker | null = null;
let pending: {
  resolve: (r: RunResult) => void;
  timer: ReturnType<typeof setTimeout>;
} | null = null;
let queueTail: Promise<unknown> = Promise.resolve();
let everReady = false;

function spawn(onReady: () => void): Worker {
  const w = new Worker(new URL("./pyodide.worker.ts", import.meta.url), {
    type: "module",
  });
  w.onmessage = (event: MessageEvent) => {
    everReady = true;
    onReady();
    const current = pending;
    if (!current) return;
    clearTimeout(current.timer);
    pending = null;
    const { stdout, error } = event.data as {
      stdout: string;
      error: string | null;
    };
    current.resolve({ stdout, error });
  };
  sharedWorker = w;
  return w;
}

function killWorker() {
  sharedWorker?.terminate();
  sharedWorker = null;
  everReady = false;
}

function runOnce(
  code: string,
  timeoutMs: number,
  onReady: () => void,
): Promise<RunResult> {
  return new Promise((resolve) => {
    const w = sharedWorker ?? spawn(onReady);
    const timer = setTimeout(() => {
      killWorker();
      if (pending?.resolve === resolve) pending = null;
      resolve({
        stdout: "",
        error: `Stopped after ${Math.round(timeoutMs / 1000)} seconds — the program never finished (an endless loop?). The bench has been reset; check your loop's exit condition.`,
        timedOut: true,
      });
    }, timeoutMs);
    pending = { resolve, timer };
    w.postMessage({ id: Date.now(), code });
  });
}

export function usePyodide() {
  const [running, setRunning] = useState(false);
  const [ready, setReady] = useState(everReady);

  const markReady = useCallback(() => setReady(true), []);

  const run = useCallback(
    (code: string, timeoutMs = DEFAULT_TIMEOUT_MS): Promise<RunResult> => {
      setRunning(true);
      const task = queueTail.then(() => runOnce(code, timeoutMs, markReady));
      queueTail = task.catch(() => undefined);
      return task.then((result) => {
        setRunning(false);
        return result;
      });
    },
    [markReady],
  );

  /** Boot the shared worker now (idempotent) so the first real Run is fast. */
  const warmup = useCallback(() => {
    void run("", WARMUP_TIMEOUT_MS);
  }, [run]);

  const stop = useCallback(() => {
    if (pending) {
      clearTimeout(pending.timer);
      const resolvePending = pending.resolve;
      pending = null;
      killWorker();
      resolvePending({
        stdout: "",
        error: "Run stopped. The bench worker was reset — your code is unchanged.",
      });
    } else {
      killWorker();
    }
    setRunning(false);
  }, []);

  return { run, stop, warmup, running, ready };
}
