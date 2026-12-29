export const TOOLING_COPY: Record<
  string,
  { objectives: string[]; prerequisites: { label: string; detail: string }[] }
> = {
  "style-and-static-checks": {
    objectives: [
      "Read PEP 8's import rules as a decidable check and run it with ast",
      "Write lexical and tree checks that catch bare except, mutable defaults and unused imports",
      "Configure one tool block and understand the annotation traps mypy catches",
    ],
    prerequisites: [
      { label: "Module 08", detail: "Modules, packages and imports" },
      { label: "Module 11", detail: "Testing, typing and performance" },
    ],
  },
  "docs-doctest-and-sphinx": {
    objectives: [
      "Turn docstrings into data with inspect.getdoc and a section parser",
      "Run docstring examples as tests, including exceptions and ellipsis",
      "Render documentation with pydoc and know what Sphinx adds",
    ],
    prerequisites: [{ label: "Lesson 14.1", detail: "Style, linters and static checks" }],
  },
  "packaging-environments-and-ci": {
    objectives: [
      "Explain what a virtual environment actually is: a directory with pyvenv.cfg",
      "Simulate a dependency conflict and see why two environments are the fix",
      "Read installed metadata, build an sdist, and run a CI matrix cell",
    ],
    prerequisites: [{ label: "Lesson 14.2", detail: "Docstrings, doctest and Sphinx" }],
  },
};
