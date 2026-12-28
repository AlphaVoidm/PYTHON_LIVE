import { describe, expect, it } from "vitest";
import {
  EXECUTION_MODEL,
  MEMORY_VIZ,
  MUTATION_VIZ,
  type VizModel,
} from "@/lib/viz-models";
import { ALL_LESSONS } from "@/lib/curriculum";

const MODELS: { model: VizModel; expectedFinalConsole: string[] }[] = [
  {
    model: EXECUTION_MODEL,
    expectedFinalConsole: ["Hello, Python!", "Aisha", "Aisha is 17"],
  },
  { model: MEMORY_VIZ, expectedFinalConsole: ["[1, 2, 3, 4]"] },
  { model: MUTATION_VIZ, expectedFinalConsole: ["[1, 2, 3] 10 15"] },
];

/**
 * Structural truth-model invariants. Diagram, readout and narration all
 * derive from these steps, so a step that references a non-existent
 * object (or a missing narration) would ship a lying visualisation.
 * The matching final-console values are additionally executed against
 * real CPython by scripts/verify-lessons.py (npm run verify:lessons).
 */
describe("viz truth models", () => {
  it.each(MODELS)("$model.id is internally consistent", ({ model }) => {
    expect(model.steps.length).toBeGreaterThanOrEqual(2);
    expect(model.code.length).toBeGreaterThan(0);

    // Code is executable-shaped: no blank lines to highlight.
    for (const line of model.code) expect(line.trim().length).toBeGreaterThan(0);

    model.steps.forEach((step, idx) => {
      expect(step.narration.trim().length).toBeGreaterThan(0);
      expect(step.readout.trim().length).toBeGreaterThan(0);
      expect(step.line).toBeGreaterThanOrEqual(-1);
      expect(step.line).toBeLessThan(model.code.length);
      // Highlighted line matches the step number (step 0 = before run).
      if (idx === 0) expect(step.line).toBe(-1);
      else expect(step.line).toBe(idx - 1);

      const objectIds = step.objects.map((o) => o.id);
      expect(new Set(objectIds).size).toBe(objectIds.length);

      for (const name of step.names) {
        expect(objectIds).toContain(name.objectId);
      }
      for (const changed of step.changedNames ?? []) {
        expect(step.names.map((n) => n.name)).toContain(changed);
      }
      for (const changed of step.changedObjects ?? []) {
        expect(objectIds).toContain(changed);
      }
      for (const obj of step.objects) {
        expect(obj.type.trim().length).toBeGreaterThan(0);
        expect(obj.value.trim().length).toBeGreaterThan(0);
      }
    });
  });

  it.each(MODELS)("$model.id ends with the verified console output", ({ model, expectedFinalConsole }) => {
    const last = model.steps[model.steps.length - 1];
    expect(last.console).toEqual(expectedFinalConsole);
  });

  it("memory model keeps both lists distinct at the end", () => {
    const last = MEMORY_VIZ.steps.at(-1)!;
    const byName = Object.fromEntries(last.names.map((n) => [n.name, n.objectId]));
    expect(byName.a).toBe("o1");
    expect(byName.b).toBe("o2");
    expect(byName.a).not.toBe(byName.b);
    // o1 carries the append; o2 is the rebound list.
    expect(last.objects.find((o) => o.id === "o1")?.value).toBe("[1, 2, 3, 4]");
    expect(last.objects.find((o) => o.id === "o2")?.value).toBe("[9, 9]");
  });

  it("mutation model: list alias survives +=, int alias does not", () => {
    const last = MUTATION_VIZ.steps.at(-1)!;
    const byName = Object.fromEntries(last.names.map((n) => [n.name, n.objectId]));
    expect(byName.nums).toBe(byName.alias); // same list object
    expect(byName.count).not.toBe(byName.shadow); // int rebound to new object
    expect(last.objects.find((o) => o.id === "L1")?.value).toBe("[1, 2, 3]");
    expect(last.objects.find((o) => o.id === "I10")?.value).toBe("10");
    expect(last.objects.find((o) => o.id === "I15")?.value).toBe("15");
  });
});

describe("curriculum registry", () => {
  it("has Modules 01-08 (twenty-four lessons) in order", () => {
    expect(ALL_LESSONS.map((l) => l.slug)).toEqual([
      "running-programs",
      "names-and-objects",
      "mutable-and-immutable",
      "numbers-and-operators",
      "strings-and-conversions",
      "booleans-and-none",
      "lists-and-copying",
      "tuples-and-immutability",
      "dicts-sets-and-hashability",
      "conditionals-and-match",
      "loops-and-iteration",
      "comprehensions-and-loop-hazards",
      "defining-and-calling",
      "scope-legb-and-closures",
      "call-by-sharing-and-mutable-defaults",
      "exceptions-and-try-except",
      "custom-exceptions-and-validation",
      "traceback-debugging-workflow",
      "files-encodings-and-with",
      "paths-with-pathlib",
      "csv-json-and-serialization",
      "imports-and-namespaces",
      "packages-and-main-guard",
      "environments-and-packaging",
    ]);
    for (const lesson of ALL_LESSONS) {
      expect(lesson.href).toBe(`/learn/${lesson.moduleSlug}/${lesson.slug}`);
    }
  });
});
