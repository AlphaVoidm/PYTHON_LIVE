"use client";

import { useState } from "react";
import { Eye } from "lucide-react";
import { MUTATION_VIZ } from "@/lib/viz-models";
import { useStepper } from "./use-stepper";
import StepperFrame from "./StepperFrame";
import { ObjectStage } from "./MemoryViz";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

/** Lesson 1.3 — mutation vs rebinding, same stage language, verdict-led. */
export default function MutationViz() {
  const model = MUTATION_VIZ;
  const stepper = useStepper(model.steps.length);
  const step = model.steps[stepper.index];
  const focusId = step.changedObjects?.[0];
  const focus = step.objects.find((o) => o.id === focusId);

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
      {focus ? (
        <p className="mb-3 inline-flex items-center gap-2 border-2 border-line bg-surface px-3 py-1.5 font-display text-sm font-semibold">
          <Eye size={16} className="text-pyyellow" aria-hidden />
          Focus object {focus.id}: a {focus.type} holding{" "}
          <code className="font-mono">{focus.value}</code>
        </p>
      ) : null}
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

interface Pair {
  id: string;
  setup: string;
  question: string;
  isResult: boolean;
  eqResult: boolean;
  note: string;
}

const PAIRS: Pair[] = [
  {
    id: "lists-distinct",
    setup: "a = [1, 2]\nb = [1, 2]",
    question: "a and b — same object?",
    isResult: false,
    eqResult: true,
    note: "Two constructions, two objects — but with equal contents. == compares values; is compares identity.",
  },
  {
    id: "lists-alias",
    setup: "a = [1, 2]\nb = a",
    question: "a and b — same object?",
    isResult: true,
    eqResult: true,
    note: "b = a binds the same object. Identity and equality agree — because there's literally one list.",
  },
  {
    id: "nums-computed",
    setup: 'x = int("10")\ny = int("10")',
    question: "x and y — same object?",
    isResult: false,
    eqResult: true,
    note: "Each int() call builds a new object. (Small literals like 10 in source may be shared by the interpreter — an implementation detail. Never use `is` to compare values.)",
  },
];

/** Predict-then-reveal identity vs equality playground (Lesson 1.3). */
export function EqualityPlayground() {
  const [revealed, setRevealed] = useState<Record<string, boolean>>({});

  return (
    <section
      aria-label="Identity versus equality playground"
      className="pixel-panel my-6 overflow-hidden"
    >
      <header className="px-4 py-3 border-b-2 border-line bg-surface">
        <h3 className="font-display font-bold text-[15px]">
          Playground: <code className="font-mono text-pyblue">is</code> vs{" "}
          <code className="font-mono text-pyyellow">==</code>
        </h3>
        <p className="text-sm text-muted mt-1">
          For each pair: predict, then reveal. <code className="font-mono">is</code>{" "}
          asks “same object?” — <code className="font-mono">==</code> asks “equal
          contents?”
        </p>
      </header>
      <div className="p-4 space-y-4">
        {PAIRS.map((pair) => {
          const open = revealed[pair.id];
          return (
            <article key={pair.id} className="border-2 border-line bg-surface2 p-4">
              <pre className="font-mono text-[15px] whitespace-pre-wrap">{pair.setup}</pre>
              <p className="mt-2 font-display font-semibold">{pair.question}</p>
              {open ? (
                <div role="status" className="mt-3 space-y-2">
                  <p className="font-mono text-[15px]">
                    <code>a is b</code> →{" "}
                    <strong className={pair.isResult ? "text-good" : "text-bad"}>
                      {String(pair.isResult)}
                    </strong>
                    {"  ·  "}
                    <code>a == b</code> →{" "}
                    <strong className={pair.eqResult ? "text-good" : "text-bad"}>
                      {String(pair.eqResult)}
                    </strong>
                  </p>
                  <p className="leading-relaxed">{pair.note}</p>
                </div>
              ) : (
                <Button
                  type="button"
                  size="sm"
                  variant="yellow"
                  className="mt-3"
                  onClick={() => setRevealed((r) => ({ ...r, [pair.id]: true }))}
                >
                  <Eye size={15} /> Reveal verdicts
                </Button>
              )}
            </article>
          );
        })}
        <p
          className={cn(
            "text-sm border-2 border-dashed border-warn bg-surface p-3 leading-relaxed",
          )}
        >
          <strong className="text-warn">Trap warning:</strong> comparing literals
          with <code className="font-mono">is</code> (like{" "}
          <code className="font-mono">x is 10</code>) triggers a{" "}
          <code className="font-mono">SyntaxWarning</code> and may “work” by
          accident when the interpreter shares objects. Use{" "}
          <code className="font-mono">==</code> for values; reserve{" "}
          <code className="font-mono">is</code> for identity questions (and{" "}
          <code className="font-mono">is None</code>).
        </p>
      </div>
    </section>
  );
}
