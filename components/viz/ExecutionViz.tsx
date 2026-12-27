"use client";

import { EXECUTION_MODEL } from "@/lib/viz-models";
import { useStepper } from "./use-stepper";
import StepperFrame from "./StepperFrame";

/** Lesson 1.1 — linear execution flow: code highlight + growing console. */
export default function ExecutionViz() {
  const model = EXECUTION_MODEL;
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
      <div className="pixel-inset p-4 min-h-44">
        <p className="font-pixel text-[10px] tracking-wider text-muted mb-3">
          CONSOLE — WHAT THE PROGRAM PRINTED
        </p>
        {step.console.length === 0 ? (
          <p className="font-mono text-muted text-sm">(nothing yet)</p>
        ) : (
          <ol className="font-mono text-[15px] space-y-1.5">
            {step.console.map((line, i) => (
              <li
                key={`${i}-${stepper.index}-${line}`}
                className="animate-pop flex gap-2"
              >
                <span aria-hidden className="text-pyblue select-none">&gt;</span>
                <span className="break-words">{line}</span>
              </li>
            ))}
          </ol>
        )}
      </div>
      {step.names.length > 0 ? (
        <p className="mt-3 text-sm text-muted">
          Names bound so far:{" "}
          {step.names.map((n) => (
            <code key={n.name} className="font-mono text-pyyellow">
              {n.name}{" "}
            </code>
          ))}
        </p>
      ) : null}
    </StepperFrame>
  );
}
