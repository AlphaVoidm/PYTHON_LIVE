"use client";

import { ArrowRight } from "lucide-react";
import { MEMORY_VIZ, type VizStep } from "@/lib/viz-models";
import { useStepper } from "./use-stepper";
import StepperFrame from "./StepperFrame";
import { cn } from "@/lib/utils";

/** Shared objects stage: object cards with their bound name-tags attached. */
export function ObjectStage({ step }: { step: VizStep }) {
  if (step.objects.length === 0) {
    return (
      <div className="pixel-inset p-4 min-h-44 grid place-items-center">
        <p className="text-muted text-sm text-center">
          No objects yet. Run the first line and watch one appear.
        </p>
      </div>
    );
  }
  return (
    <div className="space-y-3" aria-label="Current names and objects">
      {step.objects.map((obj) => {
        const bound = step.names.filter((n) => n.objectId === obj.id);
        const changed = step.changedObjects?.includes(obj.id);
        return (
          <article
            key={`${obj.id}-${step.objects.length}`}
            className={cn(
              "border-2 border-line bg-surface p-3.5",
              changed && "animate-pop border-pyyellow",
            )}
          >
            <header className="flex items-center justify-between gap-2">
              <span className="font-pixel text-[10px] bg-surface3 border border-line px-1.5 py-0.5 text-viz-type">
                {obj.type}
              </span>
              <span className="font-mono text-[11px] text-muted">object {obj.id}</span>
            </header>
            <p
              key={obj.value}
              className={cn(
                "font-mono text-xl sm:text-2xl mt-2 break-words",
                changed && "animate-pop text-pyyellow",
              )}
            >
              {obj.value}
            </p>
            <p className="mt-2.5 flex flex-wrap items-center gap-1.5 text-sm">
              <span className="text-muted">names pointing here:</span>
              {bound.length === 0 ? (
                <span className="font-mono text-bad">none — orphaned</span>
              ) : (
                bound.map((n) => (
                  <code
                    key={n.name}
                    className={cn(
                      "font-mono font-bold bg-surface2 border-2 border-pyyellow text-viz-name px-2 py-0.5",
                      step.changedNames?.includes(n.name) && "animate-pop",
                    )}
                  >
                    {n.name}
                  </code>
                ))
              )}
            </p>
          </article>
        );
      })}
      <p className="text-sm text-muted flex items-center gap-1.5">
        <ArrowRight size={15} aria-hidden /> Yellow tag = a name. Blue card = the
        object itself. Assignment moves tags; only mutation edits cards.
      </p>
    </div>
  );
}

/** Lesson 1.2 — the name↔object memory model. */
export default function MemoryViz() {
  const model = MEMORY_VIZ;
  const stepper = useStepper(model.steps.length);
  const step = model.steps[stepper.index];

  return (
    <StepperFrame
      title={model.title}
      hint={model.hint}
      code={model.code}
      highlightLine={step.line}
      stepIndex={stepper.index}
      totalSteps={model.steps.length}
      readout={step.readout}
      narration={step.narration}
      playing={stepper.playing}
      speed={stepper.speed}
      onTogglePlay={stepper.togglePlay}
      onNext={stepper.next}
      onPrev={stepper.prev}
      onReset={stepper.reset}
      onToggleSpeed={() => stepper.setSpeed(stepper.speed === 1 ? 2 : 1)}
    >
      <ObjectStage step={step} />
      {step.console.length > 0 ? (
        <p className="mt-3 font-mono text-[15px] pixel-inset p-3">
          <span className="text-pyblue mr-2" aria-hidden>&gt;</span>
          {step.console[step.console.length - 1]}
        </p>
      ) : null}
    </StepperFrame>
  );
}
