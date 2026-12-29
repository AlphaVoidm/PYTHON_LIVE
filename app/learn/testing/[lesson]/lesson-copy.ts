export const TESTING_COPY: Record<
  string,
  { objectives: string[]; prerequisites: { label: string; detail: string }[] }
> = {
  "unit-testing-and-pytest": {
    objectives: [
      "Write and run pytest tests, including assertions, raises and parametrize",
      "Use fixtures to share setup without hidden global state",
      "Choose what to test first, and keep tests fast, isolated and readable",
    ],
    prerequisites: [
      { label: "Module 06", detail: "Exceptions" },
      { label: "Module 10", detail: "Iteration and generators" },
    ],
  },
  "type-hints-and-static-checks": {
    objectives: [
      "Annotate functions, containers and Optional values precisely",
      "Run a static checker (mypy) and read its errors",
      "Know where hints are enforced at runtime (dataclasses, pydantic) and where they are not",
    ],
    prerequisites: [{ label: "Lesson 11.1", detail: "Unit testing and pytest" }],
  },
  "debugging-and-profiling": {
    objectives: [
      "Follow a traceback from the raise site to the call chain and reproduce the bug",
      "Use pdb/breakpoint() and logging instead of print archaeology",
      "Measure before optimising with timeit and cProfile",
    ],
    prerequisites: [{ label: "Lesson 11.2", detail: "Type hints and static checks" }],
  },
};
