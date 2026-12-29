export const CAPSTONE_COPY: Record<
  string,
  { objectives: string[]; prerequisites: { label: string; detail: string }[] }
> = {
  "cli-data-pipeline": {
    objectives: [
      "Structure a real program: module layout, entry point and argparse interface",
      "Stream data through the pipeline instead of loading everything into memory",
      "Handle bad input, missing files and exit codes like a tool other people can run",
    ],
    prerequisites: [
      { label: "Module 07", detail: "Files and structured data" },
      { label: "Module 10", detail: "Iteration and generators" },
    ],
  },
  "concurrency-and-asyncio": {
    objectives: [
      "Tell I/O-bound from CPU-bound work and pick threads, processes or asyncio",
      "Use ThreadPoolExecutor and asyncio.gather for concurrent I/O safely",
      "Explain the GIL, race conditions and why locks exist",
    ],
    prerequisites: [{ label: "Lesson 12.1", detail: "CLI data pipeline" }],
  },
  "roadmap-and-electives": {
    objectives: [
      "Choose the next specialisation: regex, NumPy/pandas, web or performance",
      "Know which book chapters back each elective",
      "Keep learning with a reading plan instead of tutorial hopping",
    ],
    prerequisites: [{ label: "Lesson 12.2", detail: "Concurrency and asyncio" }],
  },
};
