"use client";

import { useState } from "react";
import { Check, X } from "lucide-react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";

export interface ExerciseOption {
  id: string;
  label: string;
}

/**
 * Predict/check exercise: commit to an answer, get instant feedback
 * with the reason — never bare pass/fail. Used for prediction,
 * misconception and reasoning questions across lessons.
 */
export function CheckExercise({
  title = "Check yourself",
  prompt,
  code,
  options,
  correctId,
  explanation,
  correctExplanation,
}: {
  title?: string;
  prompt: string;
  code?: string;
  options: ExerciseOption[];
  correctId: string;
  explanation: string;
  correctExplanation?: string;
}) {
  const [picked, setPicked] = useState<string | null>(null);
  const answered = picked !== null;
  const wasCorrect = picked === correctId;

  return (
    <section
      aria-label={title}
      data-lesson-section="practice"
      className="pixel-panel my-6 overflow-hidden"
    >
      <header className="flex items-center gap-2 px-4 py-3 border-b-2 border-line bg-surface2">
        <img src="/assets/bundle/crossed-swords.webp" alt="" aria-hidden className="h-6 w-auto" style={{ imageRendering: "pixelated" }} />
        <h3 className="font-pixel text-[12px] sm:text-[13px] tracking-wide">{title}</h3>
        <span aria-hidden className="ml-auto hidden sm:flex gap-1">
          <span className="w-2.5 h-2.5 bg-surface3 border border-line" />
          <span className="w-2.5 h-2.5 bg-surface3 border border-line" />
        </span>
      </header>
      <div className="p-4 sm:p-5">
        <p className="leading-relaxed">{prompt}</p>
        {code ? (
          <pre className="pixel-inset mt-3 p-4 overflow-x-auto font-mono text-[15px] leading-relaxed">
            <code>{code}</code>
          </pre>
        ) : null}
        <div className="mt-4 space-y-2" role="radiogroup" aria-label={prompt}>
          {options.map((opt) => {
            const isPicked = picked === opt.id;
            const isCorrect = opt.id === correctId;
            return (
              <button
                key={opt.id}
                type="button"
                role="radio"
                aria-checked={isPicked}
                disabled={answered}
                onClick={() => setPicked(opt.id)}
                className={cn(
                  "w-full text-left border-2 px-4 py-3 min-h-11 font-mono text-[15px] flex items-center gap-3 cursor-pointer disabled:cursor-default",
                  !answered && "border-line bg-surface2 hover:border-pyyellow pixel-press",
                  answered && isCorrect && "border-good bg-surface text-good font-bold",
                  answered && isPicked && !isCorrect && "border-bad bg-surface text-bad",
                  answered && !isPicked && !isCorrect && "border-line bg-surface2 opacity-60",
                )}
              >
                {answered && isCorrect ? (
                  <Check size={18} className="shrink-0" aria-hidden />
                ) : answered && isPicked ? (
                  <X size={18} className="shrink-0" aria-hidden />
                ) : (
                  <span
                    aria-hidden
                    className="shrink-0 w-4 h-4 border-2 border-line bg-bg"
                  />
                )}
                <span className="whitespace-pre-wrap break-words">{opt.label}</span>
              </button>
            );
          })}
        </div>
        {answered ? (
          <div
            role="status"
            className={cn(
              "mt-4 border-2 px-4 py-3 leading-relaxed",
              wasCorrect ? "border-good bg-surface" : "border-warn bg-surface",
            )}
          >
            <p className={cn("font-display font-bold", wasCorrect ? "text-good" : "text-warn")}>
              {wasCorrect ? "Exactly — you called it." : "Not quite — and that's the useful kind of wrong."}
            </p>
            <p className="mt-1.5">
              {wasCorrect && correctExplanation ? correctExplanation : explanation}
            </p>
          </div>
        ) : null}
        {answered && !wasCorrect ? (
          <Button
            type="button"
            variant="surface"
            size="sm"
            className="mt-3"
            onClick={() => setPicked(null)}
          >
            Try again
          </Button>
        ) : null}
      </div>
    </section>
  );
}
