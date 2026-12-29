export const ITERATION_COPY: Record<
  string,
  { objectives: string[]; prerequisites: { label: string; detail: string }[] }
> = {
  "iterators-and-generators": {
    objectives: [
      "Explain the iterator protocol: __iter__, __next__ and StopIteration",
      "Write generator functions with yield and say why they save memory",
      "Diagnose exhaustion bugs: a generator can only be consumed once",
    ],
    prerequisites: [{ label: "Module 04", detail: "Loops and iteration" }],
  },
  "itertools-and-pipelines": {
    objectives: [
      "Build lazy pipelines with itertools: chain, islice, groupby, tee",
      "Avoid materialising intermediate lists and understand when itertools returns iterators",
      "Compose small generator stages into a readable processing pipeline",
    ],
    prerequisites: [{ label: "Lesson 10.1", detail: "Iterators and generators" }],
  },
  "context-managers-and-decorators": {
    objectives: [
      "Write context managers with contextlib.contextmanager and a class with __enter__/__exit__",
      "Use closing, suppress and ExitStack for real cleanup problems",
      "Write decorators that preserve metadata with functools.wraps",
    ],
    prerequisites: [
      { label: "Module 07", detail: "Files and the with statement" },
      { label: "Lesson 10.2", detail: "itertools and pipelines" },
    ],
  },
};
