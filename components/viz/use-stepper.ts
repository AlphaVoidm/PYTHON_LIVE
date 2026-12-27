"use client";

import { useCallback, useEffect, useRef, useState } from "react";

/**
 * Shared stepper control logic for all tracing visualisations.
 * Play advances on an interval and stops at the end; every control is
 * keyboard-operable through real <button>s in StepperFrame.
 */
export function useStepper(total: number) {
  const [index, setIndex] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState<1 | 2>(1);
  const timer = useRef<ReturnType<typeof setInterval> | null>(null);

  const stop = useCallback(() => {
    setPlaying(false);
    if (timer.current) {
      clearInterval(timer.current);
      timer.current = null;
    }
  }, []);

  const reset = useCallback(() => {
    stop();
    setIndex(0);
  }, [stop]);

  const next = useCallback(() => {
    stop();
    setIndex((i) => Math.min(i + 1, total - 1));
  }, [stop, total]);

  const prev = useCallback(() => {
    stop();
    setIndex((i) => Math.max(i - 1, 0));
  }, [stop]);

  const togglePlay = useCallback(() => {
    if (playing) {
      stop();
      return;
    }
    if (index >= total - 1) setIndex(0);
    setPlaying(true);
  }, [playing, index, total, stop]);

  useEffect(() => {
    if (!playing) return;
    timer.current = setInterval(
      () => {
        setIndex((i) => {
          if (i >= total - 1) {
            stop();
            return i;
          }
          return i + 1;
        });
      },
      speed === 1 ? 1600 : 800,
    );
    return () => {
      if (timer.current) clearInterval(timer.current);
    };
  }, [playing, speed, total, stop]);

  return {
    index,
    playing,
    speed,
    setSpeed,
    next,
    prev,
    reset,
    togglePlay,
    atStart: index === 0,
    atEnd: index === total - 1,
  };
}
