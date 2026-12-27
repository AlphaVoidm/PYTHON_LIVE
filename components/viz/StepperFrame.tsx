"use client";

import type { ReactNode } from "react";
import { Gauge, Pause, Play, RotateCcw, StepBack, StepForward } from "lucide-react";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

/**
 * Anatomy-style figure card: title top-right, hint bottom-left,
 * live readout bottom-right, narration for screen readers + sighted
 * learners alike. Code column left, stage right (stacks on mobile).
 */
export default function StepperFrame({
  title,
  hint,
  code,
  highlightLine,
  stepIndex,
  totalSteps,
  readout,
  narration,
  playing,
  speed,
  onTogglePlay,
  onNext,
  onPrev,
  onReset,
  onToggleSpeed,
  children,
}: {
  title: string;
  hint: string;
  code: string[];
  highlightLine: number;
  stepIndex: number;
  totalSteps: number;
  readout: string;
  narration: string;
  playing: boolean;
  speed: number;
  onTogglePlay: () => void;
  onNext: () => void;
  onPrev: () => void;
  onReset: () => void;
  onToggleSpeed: () => void;
  children: ReactNode;
}) {
  return (
    <figure
      aria-label={title}
      data-lesson-section="visualize"
      className="pixel-panel my-6 overflow-hidden"
      tabIndex={0}
    >
      <figcaption className="flex items-center justify-between gap-4 px-4 py-3 border-b-2 border-line bg-surface2">
        <span className="flex items-center gap-2.5 min-w-0">
          <span className="font-pixel text-[10px] bg-accent-deep text-white border border-line px-1.5 py-1 shrink-0">
            FIG
          </span>
          <span className="font-display font-bold text-right sm:text-left text-[15px] truncate">
            {title}
          </span>
        </span>
        <span aria-hidden className="hidden sm:flex gap-1 shrink-0">
          <span className="w-2.5 h-2.5 bg-surface3 border border-line" />
          <span className="w-2.5 h-2.5 bg-surface3 border border-line" />
          <span className="w-2.5 h-2.5 bg-pyyellow border border-line" />
        </span>
      </figcaption>

      <div className="grid md:grid-cols-[1fr_1.15fr]">
        <div className="pixel-inset m-4 mb-0 md:mb-4 p-3 font-mono text-[14px] leading-relaxed overflow-x-auto self-start">
          <ol>
            {code.map((line, i) => (
              <li
                key={i}
                className={cn(
                  "flex gap-3 px-2 py-0.5 whitespace-pre",
                  i === highlightLine &&
                    "bg-pyyellow text-[#1a1400] font-bold animate-pop",
                )}
                aria-current={i === highlightLine ? "step" : undefined}
              >
                <span aria-hidden className="text-muted select-none w-5 text-right shrink-0">
                  {i + 1}
                </span>
                <span>{line}</span>
              </li>
            ))}
          </ol>
        </div>
        <div className="p-4 min-w-0">{children}</div>
      </div>

      <p aria-live="polite" className="px-4 pb-3 text-[15px] leading-relaxed">
        {narration}
      </p>

      <footer className="border-t-2 border-line bg-surface px-4 py-3">
        <div className="flex flex-wrap items-center gap-2">
          <Button type="button" size="sm" variant="yellow" onClick={onTogglePlay}>
            {playing ? <Pause size={15} /> : <Play size={15} />}
            {playing ? "Pause" : "Play"}
          </Button>
          <Button type="button" size="sm" variant="surface" onClick={onPrev} disabled={stepIndex === 0}>
            <StepBack size={15} /> Back
          </Button>
          <Button
            type="button"
            size="sm"
            variant="surface"
            onClick={onNext}
            disabled={stepIndex === totalSteps - 1}
          >
            Step <StepForward size={15} />
          </Button>
          <Button type="button" size="sm" variant="surface" onClick={onReset}>
            <RotateCcw size={15} /> Reset
          </Button>
          <Button
            type="button"
            size="sm"
            variant="ghost"
            onClick={onToggleSpeed}
            aria-label={`Playback speed ${speed}x — toggle`}
            className="border-2 border-line"
          >
            <Gauge size={15} /> {speed}×
          </Button>
          <span className="font-mono text-xs text-muted ml-auto">
            step {stepIndex + 1}/{totalSteps}
          </span>
        </div>
        <div className="flex items-end justify-between gap-4 mt-3">
          <p className="text-xs text-muted">{hint}</p>
          <p className="font-mono text-xs text-pyblue text-right" role="status">
            {readout}
          </p>
        </div>
      </footer>
    </figure>
  );
}
