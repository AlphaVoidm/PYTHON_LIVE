/**
 * Truth models for visualisations.
 *
 * Each step model is the SINGLE source that drives the diagram, the
 * readout and the narration (Anatomy skill: "truth first"). Models are
 * asserted against real CPython execution in tests
 * (tests/viz-models.test.ts + scripts/verify-lessons.py) — if Python's
 * behaviour changed, the test fails before a learner sees a lie.
 */

export interface VizName {
  name: string;
  objectId: string;
}

export interface VizObject {
  id: string;
  type: string;
  value: string;
}

export interface VizStep {
  /** 0-based highlighted code line; -1 = none (initial state). */
  line: number;
  narration: string;
  /** Readout shown bottom-right of the frame (derived from the model). */
  readout: string;
  names: VizName[];
  objects: VizObject[];
  console: string[];
  /** ids/names that changed in this step (for highlight pulses). */
  changedNames?: string[];
  changedObjects?: string[];
}

export interface VizModel {
  id: string;
  title: string;
  hint: string;
  code: string[];
  steps: VizStep[];
}

/* ---------------- Lesson 1.1 — execution flow ---------------- */

export const EXECUTION_MODEL: VizModel = {
  id: "execution-1-1",
  title: "Fig 1.1 — One line at a time, top to bottom",
  hint: "Step or play. Watch the console grow.",
  code: [
    'print("Hello, Python!")',
    'name = "Aisha"',
    "print(name)",
    "age = 17",
    'print(name, "is", age)',
  ],
  steps: [
    {
      line: -1,
      narration:
        "The program hasn't run yet. Python will execute one statement at a time, from the first line to the last — unless a line changes that order (we'll meet those later).",
      readout: "0 lines run · console empty",
      names: [],
      objects: [],
      console: [],
    },
    {
      line: 0,
      narration:
        "Line 1 runs: the expression \"Hello, Python!\" is built, then print() is called with it. Calling print writes to the console. Its own result is None — the point was the output.",
      readout: "1 line run · 1 line printed",
      names: [],
      objects: [],
      console: ["Hello, Python!"],
    },
    {
      line: 1,
      narration:
        "Line 2 is an assignment statement: the right-hand side is evaluated first (the text Aisha becomes a string object), then the name `name` is bound to it. Nothing prints.",
      readout: "2 lines run · name bound",
      names: [{ name: "name", objectId: "o-str" }],
      objects: [{ id: "o-str", type: "str", value: '"Aisha"' }],
      console: ["Hello, Python!"],
    },
    {
      line: 2,
      narration:
        "Line 3 evaluates the name `name` — Python looks up which object it currently refers to — and prints that object's value: Aisha.",
      readout: "3 lines run · 2 lines printed",
      names: [{ name: "name", objectId: "o-str" }],
      objects: [{ id: "o-str", type: "str", value: '"Aisha"' }],
      console: ["Hello, Python!", "Aisha"],
    },
    {
      line: 3,
      narration:
        "Line 4 binds the name `age` to the integer object 17. Still no output — binding is silent.",
      readout: "4 lines run · two names bound",
      names: [
        { name: "name", objectId: "o-str" },
        { name: "age", objectId: "o-int" },
      ],
      objects: [
        { id: "o-str", type: "str", value: '"Aisha"' },
        { id: "o-int", type: "int", value: "17" },
      ],
      console: ["Hello, Python!", "Aisha"],
      changedNames: ["age"],
      changedObjects: ["o-int"],
    },
    {
      line: 4,
      narration:
        "Line 5 evaluates three expressions left to right — the string \"is\", then the lookups of name and age — and print() writes them separated by single spaces.",
      readout: "5 lines run · program finished",
      names: [
        { name: "name", objectId: "o-str" },
        { name: "age", objectId: "o-int" },
      ],
      objects: [
        { id: "o-str", type: "str", value: '"Aisha"' },
        { id: "o-int", type: "int", value: "17" },
      ],
      console: ["Hello, Python!", "Aisha", "Aisha is 17"],
    },
  ],
};

/* ---------------- Lesson 1.2 — names & objects ---------------- */

export const MEMORY_VIZ: VizModel = {
  id: "memory-1-2",
  title: "Fig 1.2 — Names point at objects",
  hint: "Step through. Watch links rewire; watch objects change (or not).",
  code: ["a = [1, 2, 3]", "b = a", "b.append(4)", "b = [9, 9]", "print(a)"],
  steps: [
    {
      line: -1,
      narration:
        "Before anything runs there are no names and no objects. Python keeps objects in its runtime storage; names are how we reach them.",
      readout: "no names · no objects",
      names: [],
      objects: [],
      console: [],
    },
    {
      line: 0,
      narration:
        "Line 1: the list [1, 2, 3] is built as an object, then the name `a` is bound to it. The name doesn't hold the list — it points at it.",
      readout: "a → list [1, 2, 3]",
      names: [{ name: "a", objectId: "o1" }],
      objects: [{ id: "o1", type: "list", value: "[1, 2, 3]" }],
      console: [],
      changedNames: ["a"],
      changedObjects: ["o1"],
    },
    {
      line: 1,
      narration:
        "Line 2: `b = a` evaluates `a` (the list object itself — no copy is made) and binds `b` to that same object. Two names, one object: a is b → True.",
      readout: "a → o1 · b → o1 (same object)",
      names: [
        { name: "a", objectId: "o1" },
        { name: "b", objectId: "o1" },
      ],
      objects: [{ id: "o1", type: "list", value: "[1, 2, 3]" }],
      console: [],
      changedNames: ["b"],
    },
    {
      line: 2,
      narration:
        "Line 3: b.append(4) mutates the object through the name b — it changes the list itself. Because `a` points at the same object, `a` now shows the change too.",
      readout: "object o1 mutated → both names see it",
      names: [
        { name: "a", objectId: "o1" },
        { name: "b", objectId: "o1" },
      ],
      objects: [{ id: "o1", type: "list", value: "[1, 2, 3, 4]" }],
      console: [],
      changedObjects: ["o1"],
    },
    {
      line: 3,
      narration:
        "Line 4: `b = [9, 9]` builds a NEW list object and rebinds only the name `b`. The original object is untouched — and `a` still points at it.",
      readout: "b → new object · a → o1 (unchanged)",
      names: [
        { name: "a", objectId: "o1" },
        { name: "b", objectId: "o2" },
      ],
      objects: [
        { id: "o1", type: "list", value: "[1, 2, 3, 4]" },
        { id: "o2", type: "list", value: "[9, 9]" },
      ],
      console: [],
      changedNames: ["b"],
      changedObjects: ["o2"],
    },
    {
      line: 4,
      narration:
        "Line 5 prints whatever `a` refers to now: the first list, including the append — [1, 2, 3, 4]. The [9, 9] list was never `a`'s object.",
      readout: "print(a) → [1, 2, 3, 4]",
      names: [
        { name: "a", objectId: "o1" },
        { name: "b", objectId: "o2" },
      ],
      objects: [
        { id: "o1", type: "list", value: "[1, 2, 3, 4]" },
        { id: "o2", type: "list", value: "[9, 9]" },
      ],
      console: ["[1, 2, 3, 4]"],
    },
  ],
};

/* ---------------- Lesson 1.3 — mutation vs rebinding ---------------- */

export const MUTATION_VIZ: VizModel = {
  id: "mutation-1-3",
  title: "Fig 1.3 — Same object, or new object?",
  hint: "Step. Ask of every += : did the object change, or did the name move?",
  code: [
    "nums = [1, 2]",
    "alias = nums",
    "nums += [3]",
    "count = 10",
    "shadow = count",
    "shadow += 5",
    "print(nums, count, shadow)",
  ],
  steps: [
    {
      line: -1,
      narration:
        "Two names will share one list; two other names will share one number. Watch what += does to each kind.",
      readout: "ready",
      names: [],
      objects: [],
      console: [],
    },
    {
      line: 0,
      narration: "Line 1 binds `nums` to a new list object [1, 2].",
      readout: "nums → list [1, 2]",
      names: [{ name: "nums", objectId: "L1" }],
      objects: [{ id: "L1", type: "list", value: "[1, 2]" }],
      console: [],
      changedNames: ["nums"],
      changedObjects: ["L1"],
    },
    {
      line: 1,
      narration:
        "Line 2 binds `alias` to the very same list object. No copy — assignment never copies.",
      readout: "nums → L1 · alias → L1",
      names: [
        { name: "nums", objectId: "L1" },
        { name: "alias", objectId: "L1" },
      ],
      objects: [{ id: "L1", type: "list", value: "[1, 2]" }],
      console: [],
      changedNames: ["alias"],
    },
    {
      line: 2,
      narration:
        "Line 3: for a list, += extends the object in place. The object itself changed — so `alias`, pointing at it, sees [1, 2, 3] too. Same object.",
      readout: "L1 mutated in place → alias sees it",
      names: [
        { name: "nums", objectId: "L1" },
        { name: "alias", objectId: "L1" },
      ],
      objects: [{ id: "L1", type: "list", value: "[1, 2, 3]" }],
      console: [],
      changedObjects: ["L1"],
    },
    {
      line: 3,
      narration: "Line 4 binds `count` to the integer object 10.",
      readout: "count → int 10",
      names: [
        { name: "nums", objectId: "L1" },
        { name: "alias", objectId: "L1" },
        { name: "count", objectId: "I10" },
      ],
      objects: [
        { id: "L1", type: "list", value: "[1, 2, 3]" },
        { id: "I10", type: "int", value: "10" },
      ],
      console: [],
      changedNames: ["count"],
      changedObjects: ["I10"],
    },
    {
      line: 4,
      narration:
        "Line 5 binds `shadow` to that same integer object 10. (Integers are immutable — nothing can change 10 itself.)",
      readout: "count → I10 · shadow → I10",
      names: [
        { name: "nums", objectId: "L1" },
        { name: "alias", objectId: "L1" },
        { name: "count", objectId: "I10" },
        { name: "shadow", objectId: "I10" },
      ],
      objects: [
        { id: "L1", type: "list", value: "[1, 2, 3]" },
        { id: "I10", type: "int", value: "10" },
      ],
      console: [],
      changedNames: ["shadow"],
    },
    {
      line: 5,
      narration:
        "Line 6: for an int, += cannot change 10 — it builds a NEW object 15 and rebinds `shadow` to it. `count` still points at 10. New object, not mutation.",
      readout: "shadow → new int 15 · count → 10",
      names: [
        { name: "nums", objectId: "L1" },
        { name: "alias", objectId: "L1" },
        { name: "count", objectId: "I10" },
        { name: "shadow", objectId: "I15" },
      ],
      objects: [
        { id: "L1", type: "list", value: "[1, 2, 3]" },
        { id: "I10", type: "int", value: "10" },
        { id: "I15", type: "int", value: "15" },
      ],
      console: [],
      changedNames: ["shadow"],
      changedObjects: ["I15"],
    },
    {
      line: 6,
      narration:
        "Line 7 prints all three names: the shared, mutated list — and the two integers living separate lives.",
      readout: "print → [1, 2, 3] 10 15",
      names: [
        { name: "nums", objectId: "L1" },
        { name: "alias", objectId: "L1" },
        { name: "count", objectId: "I10" },
        { name: "shadow", objectId: "I15" },
      ],
      objects: [
        { id: "L1", type: "list", value: "[1, 2, 3]" },
        { id: "I10", type: "int", value: "10" },
        { id: "I15", type: "int", value: "15" },
      ],
      console: ["[1, 2, 3] 10 15"],
    },
  ],
};
