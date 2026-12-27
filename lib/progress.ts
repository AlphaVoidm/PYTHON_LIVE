"use client";

import { useCallback, useEffect, useState } from "react";

const KEY = "python-live-progress-v1";
const EVENT = "python-live-progress-changed";

export interface ProgressState {
  completed: string[];
  /** Local YYYY-MM-DD days on which a lesson was completed (streak source). */
  activityDays: string[];
}

function read(): ProgressState {
  try {
    const raw = localStorage.getItem(KEY);
    if (!raw) return { completed: [], activityDays: [] };
    const parsed = JSON.parse(raw) as ProgressState;
    return {
      completed: Array.isArray(parsed.completed) ? parsed.completed : [],
      activityDays: Array.isArray(parsed.activityDays)
        ? parsed.activityDays.filter((d) => typeof d === "string")
        : [],
    };
  } catch {
    return { completed: [], activityDays: [] };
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
  const [state, setState] = useState<ProgressState>({ completed: [], activityDays: [] });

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
    const today = todayLocal(0);
    write({
      completed: cur.completed.includes(lessonId)
        ? cur.completed
        : [...cur.completed, lessonId],
      activityDays: cur.activityDays.includes(today)
        ? cur.activityDays
        : [...cur.activityDays, today],
    });
  }, []);

  const isComplete = useCallback(
    (lessonId: string) => state.completed.includes(lessonId),
    [state.completed],
  );

  return {
    completed: state.completed,
    activityDays: state.activityDays,
    streak: streakDays(state.activityDays),
    markComplete,
    isComplete,
  };
}

/** Erase all local progress (completed lessons + streak days). */
export function resetProgress() {
  write({ completed: [], activityDays: [] });
}

export function lessonId(moduleSlug: string, lessonSlug: string) {
  return `${moduleSlug}/${lessonSlug}`;
}

function todayLocal(offset = 0): string {
  const d = new Date();
  d.setDate(d.getDate() + offset);
  const m = String(d.getMonth() + 1).padStart(2, "0");
  const day = String(d.getDate()).padStart(2, "0");
  return `${d.getFullYear()}-${m}-${day}`;
}

/** Consecutive days with at least one completed lesson, ending today or yesterday. */
export function streakDays(days: string[]): number {
  const set = new Set(days);
  const start = set.has(todayLocal(0)) ? 0 : set.has(todayLocal(-1)) ? -1 : null;
  if (start === null) return 0;
  let n = 0;
  for (let o = start; set.has(todayLocal(o)); o--) n++;
  return n;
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
