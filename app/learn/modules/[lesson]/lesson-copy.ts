export const MODULES_COPY: Record<
  string,
  { objectives: string[]; prerequisites: { label: string; detail: string }[] }
> = {
  "imports-and-namespaces": {
    objectives: [
      "Explain how import executes a module once and caches it in sys.modules",
      "Choose clear import forms and avoid from module import *",
      "Break circular import cycles cleanly",
    ],
    prerequisites: [
      { label: "Module 07", detail: "Files and structured data" },
    ],
  },
  "packages-and-main-guard": {
    objectives: [
      "Structure multi-file Python packages using the src/ layout",
      "Use if __name__ == '__main__': so modules remain safely importable",
    ],
    prerequisites: [
      { label: "Lesson 8.1", detail: "Imports and namespaces" },
    ],
  },
  "environments-and-packaging": {
    objectives: [
      "Isolate projects with virtual environments (.venv)",
      "Recognize pyproject.toml and the pip/uv/Poetry/Conda ecosystem",
    ],
    prerequisites: [
      { label: "Lesson 8.2", detail: "Packages and __main__" },
    ],
  },
};
