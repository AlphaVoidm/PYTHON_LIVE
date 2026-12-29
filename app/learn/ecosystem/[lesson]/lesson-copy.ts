export const ECOSYSTEM_COPY: Record<
  string,
  { objectives: string[]; prerequisites: { label: string; detail: string }[] }
> = {
  "paradigms-procedural-functional-oop": {
    objectives: [
      "Write one rule engine three ways and say what changes in each",
      "Use higher-order functions and closures without tripping over single-use iterators",
      "Enforce purity where it matters with frozen dataclasses, and refactor Strategy to functions",
    ],
    prerequisites: [
      { label: "Module 09", detail: "Classes, dataclasses and protocols" },
      { label: "Module 10", detail: "Iterators, generators and pipelines" },
    ],
  },
  "requests-httpx-click-and-rich": {
    objectives: [
      "Build a CLI on argparse and generate one from decorators like click does",
      "Wrap urllib into a requests-shaped client with status, json and raise_for_status",
      "Add retries with backoff, a progress bar, a width-aware table, and audit dependencies",
    ],
    prerequisites: [{ label: "Lesson 16.1", detail: "Paradigms and design" }],
  },
  "dashboards-from-data-to-page": {
    objectives: [
      "Aggregate data and express it as a Plotly-shaped figure spec",
      "Render a spec to SVG with correct baselines, scaling and the empty-data guard",
      "Serve a page plus JSON callbacks from one process and cache the expensive part",
    ],
    prerequisites: [{ label: "Lesson 15.1", detail: "HTTP from first principles" }],
  },
};
