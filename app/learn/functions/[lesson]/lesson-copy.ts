export const FUNCTIONS_COPY: Record<
  string,
  { objectives: string[]; prerequisites: { label: string; detail: string }[] }
> = {
  "defining-and-calling": {
    objectives: [
      "Distinguish parameters from arguments and use *args/**kwargs fluently",
      "Lock down clean APIs with positional-only / and keyword-only * separators",
      "Return values cleanly and recognize implicit None returns",
    ],
    prerequisites: [
      { label: "Module 04", detail: "Control flow and loops" },
    ],
  },
  "scope-legb-and-closures": {
    objectives: [
      "Trace name lookup using the LEGB rule",
      "Diagnose UnboundLocalError and avoid mutable global state",
      "Build closures cleanly and avoid loop late-binding bugs",
    ],
    prerequisites: [
      { label: "Lesson 5.1", detail: "Defining and calling functions" },
    ],
  },
  "call-by-sharing-and-mutable-defaults": {
    objectives: [
      "Explain call by sharing in terms of Module 01 object binding",
      "Fix mutable default argument bugs using the None sentinel pattern",
      "Write simple recursive functions with reachable base cases",
    ],
    prerequisites: [
      { label: "Lesson 5.2", detail: "Scope, LEGB, and closures" },
    ],
  },
};
