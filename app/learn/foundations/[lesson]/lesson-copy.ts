/**
 * Per-lesson teaching furniture rendered by LessonShell (objectives +
 * prerequisites). The body prose lives in content/lessons/*.mdx so that
 * content stays independent of presentation chrome.
 */

export interface LessonCopy {
  objectives: string[];
  prerequisites: { label: string; detail: string }[];
}

export const LESSON_COPY: Record<string, LessonCopy> = {
  "running-programs": {
    objectives: [
      "Describe what happens when Python runs a script: source compiled, then statements executed one at a time, top to bottom.",
      "Tell an expression apart from a statement, and say what print() evaluates to (None) and why that matters.",
      "Predict the console output of short programs, including spacing and newlines.",
      "Explain the difference between a syntax error (nothing runs) and a runtime error (execution stops where it fails).",
    ],
    prerequisites: [],
  },
  "names-and-objects": {
    objectives: [
      "Explain the name–object model: assignment evaluates the right-hand side, then binds a name to the resulting object.",
      "Predict what two names bound to the same object see when one of them mutates it.",
      "Distinguish rebinding a name from mutating an object, and predict the effect of each.",
      "Use `is` and `==` precisely: identity of objects versus equality of values.",
    ],
    prerequisites: [
      {
        label: "Lesson 1.1 · Running programs",
        detail:
          "You need its execution-order model and its “right-hand side evaluates first” rule — this lesson assumes both.",
      },
    ],
  },
  "mutable-and-immutable": {
    objectives: [
      "Decide, for a given operation, whether an object was mutated in place or a name was rebound to a new object.",
      "Explain why `list += x` is visible through every alias but `int += x` is not.",
      "Debug a simple aliasing bug: find the shared object and fix it by breaking the alias deliberately.",
      "Choose correctly between `is`, `==` and `is None`, and explain why `is` must never compare literal values.",
    ],
    prerequisites: [
      {
        label: "Lesson 1.2 · Names & objects",
        detail:
          "Mutation-versus-rebinding is meaningless without 1.2's model of names pointing at objects — that picture is used on every line here.",
      },
    ],
  },
};
