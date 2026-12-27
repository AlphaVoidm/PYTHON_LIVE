"use client";

import { useCallback, useEffect, useState } from "react";

const KEY = "python-live-progress-v1";
const EVENT = "python-live-progress-changed";

export interface ProgressState {
  completed: string[];
}

function read(): ProgressState {
  try {
    const raw = localStorage.getItem(KEY);
    if (!raw) return { completed: [] };
    const parsed = JSON.parse(raw) as ProgressState;
    return { completed: Array.isArray(parsed.completed) ? parsed.completed : [] };
  } catch {
    return { completed: [] };
  }
}

function write(state: ProgressState) {
  try {
    localStorage.setItem(KEY, JSON.stringify(state));
  } catch {
    // storage unavailable (private mode etc.) — progress simply won't persist
  }
  window.dispatchEvent(new Event(EVENT));
}

/** Single-device progress (slice scope: localStorage only, no accounts). */
export function useProgress() {
  const [state, setState] = useState<ProgressState>({ completed: [] });

  useEffect(() => {
    setState(read());
    const onChange = () => setState(read());
    window.addEventListener(EVENT, onChange);
    window.addEventListener("storage", onChange);
    return () => {
      window.removeEventListener(EVENT, onChange);
      window.removeEventListener("storage", onChange);
    };
  }, []);

  const markComplete = useCallback((lessonId: string) => {
    const cur = read();
    if (!cur.completed.includes(lessonId)) {
      write({ completed: [...cur.completed, lessonId] });
    }
  }, []);

  const isComplete = useCallback(
    (lessonId: string) => state.completed.includes(lessonId),
    [state.completed],
  );

  return { completed: state.completed, markComplete, isComplete };
}

export function lessonId(moduleSlug: string, lessonSlug: string) {
  return `${moduleSlug}/${lessonSlug}`;
}

/** Rank titles derived honestly from completed-lesson count (no fake XP economy). */
export const RANKS = [
  "Path Starter",
  "Foundations Initiate",
  "Code Apprentice",
  "Byte Knight",
] as const;

export function rankFor(completedCount: number): string {
  const idx = Math.min(Math.max(completedCount, 0), RANKS.length - 1);
  return RANKS[idx];
}
