export interface LessonMeta {
  slug: string;
  moduleSlug: string;
  order: number;
  shortTitle: string;
  title: string;
  summary: string;
  href: string;
}

export interface ModuleMeta {
  slug: string;
  order: number;
  title: string;
  tagline: string;
  description: string;
  lessons: LessonMeta[];
}

function lesson(
  moduleSlug: string,
  order: number,
  slug: string,
  shortTitle: string,
  title: string,
  summary: string,
): LessonMeta {
  return {
    slug,
    moduleSlug,
    order,
    shortTitle,
    title,
    summary,
    href: `/learn/${moduleSlug}/${slug}`,
  };
}

export const MODULES: ModuleMeta[] = [
  {
    slug: "foundations",
    order: 1,
    title: "How Python runs and remembers",
    tagline: "Programs, names, objects",
    description:
      "Before syntax drills: learn what a program is when it runs, what a name actually is, and why some changes are visible everywhere while others are not. Every later Python idea stands on this module.",
    lessons: [
      lesson(
        "foundations",
        1,
        "running-programs",
        "Running programs",
        "Running programs: statements, expressions and output",
        "How Python executes a script line by line, what expressions and statements are, and how to read output — and errors — like a programmer.",
      ),
      lesson(
        "foundations",
        2,
        "names-and-objects",
        "Names & objects",
        "Names refer to objects: variables are not boxes",
        "The mental model underpinning all of Python: names bound to objects, assignment as binding, and why two names can point at one thing.",
      ),
      lesson(
        "foundations",
        3,
        "mutable-and-immutable",
        "Mutable vs immutable",
        "Mutable and immutable objects: when changes stick",
        "Why lists change under every alias while numbers seem to change alone — mutation vs rebinding, and identity vs equality.",
      ),
    ],
  },
  {
    slug: "values",
    order: 2,
    title: "Values and types: numbers, strings, truth",
    tagline: "Numbers, strings, bools & None",
    description:
      "Make Python's core value types explicit: exact integers vs IEEE 754 floats, floor division, immutable Unicode strings, f-strings, explicit conversions, truthiness, short-circuit logic, and None.",
    lessons: [
      lesson(
        "values",
        1,
        "numbers-and-operators",
        "Numbers & operators",
        "Numbers and operators: exact integers, binary floats, and floor division",
        "Why Python ints never overflow, why // depends on operand types, and how to handle binary float drift safely.",
      ),
      lesson(
        "values",
        2,
        "strings-and-conversions",
        "Strings & conversions",
        "Strings as immutable sequences and explicit type conversions",
        "Indexing, slicing, why string methods return new strings, f-strings, and explicit int/float/str conversions.",
      ),
      lesson(
        "values",
        3,
        "booleans-and-none",
        "Booleans & None",
        "Booleans, truthiness, and None: making decisions honestly",
        "The bool-is-subclass-of-int quirk, falsy vs truthy values, short-circuiting and/or, and testing None with is.",
      ),
    ],
  },
  {
    slug: "collections",
    order: 3,
    title: "Collections: lists, tuples, dictionaries, sets",
    tagline: "Containers, copying & hashability",
    description:
      "Master Python's working data structures: in-place mutation vs new objects, shallow vs deep copying, tuple packing and relative immutability, hash-table lookup, and what makes an object hashable.",
    lessons: [
      lesson(
        "collections",
        1,
        "lists-and-copying",
        "Lists & copying",
        "Lists in depth: mutation methods, slicing, and shallow vs deep copying",
        "In-place methods that return None, slice replacement, and why nested lists need copy.deepcopy().",
      ),
      lesson(
        "collections",
        2,
        "tuples-and-immutability",
        "Tuples & immutability",
        "Tuples, packing, and relative immutability",
        "Packing/unpacking, single-element tuple commas, and the classic tuple += edge case on inner mutable objects.",
      ),
      lesson(
        "collections",
        3,
        "dicts-sets-and-hashability",
        "Dicts, sets & hashability",
        "Dictionaries, sets, and hashability: fast lookup by key",
        "Safe dict lookups, set algebra, empty {} vs set(), and why only hashable objects can be keys or set members.",
      ),
    ],
  },
  {
    slug: "control-flow",
    order: 4,
    title: "Control flow: decisions and repetition",
    tagline: "Branches, loops & comprehensions",
    description:
      "Write programs that branch and repeat cleanly: if/elif/else, guard clauses, chained comparisons, match/case, for/while with enumerate/zip/else, comprehensions, and loop hazards.",
    lessons: [
      lesson(
        "control-flow",
        1,
        "conditionals-and-match",
        "Conditionals & match",
        "Conditionals, guard clauses, and structural pattern matching (match)",
        "Branch ordering, chained comparisons, flat guard clauses, ternary expressions, and Python 3.10+ match/case.",
      ),
      lesson(
        "control-flow",
        2,
        "loops-and-iteration",
        "Loops & iteration",
        "Loops and iteration: for, while, enumerate, zip, and else",
        "Choosing for vs while, lazy range(), enumerate(), zip(strict=True), break/continue, and for...else.",
      ),
      lesson(
        "control-flow",
        3,
        "comprehensions-and-loop-hazards",
        "Comprehensions",
        "Comprehensions, generator expressions, and loop hazards",
        "List/dict/set comprehensions, readability limits, lazy generator expressions, and classic loop bugs.",
      ),
    ],
  },
  {
    slug: "functions",
    order: 5,
    title: "Functions: abstraction with scope",
    tagline: "Signatures, LEGB & defaults",
    description:
      "Design reusable functions with clear contracts: positional/keyword/*args/**kwargs, / and * separators, LEGB scope, closures, call by sharing, mutable default traps, and recursion.",
    lessons: [
      lesson(
        "functions",
        1,
        "defining-and-calling",
        "Defining & calling",
        "Defining and calling functions: signatures, arguments, and contracts",
        "Parameters vs arguments, *args/**kwargs, positional-only / and keyword-only *, and implicit None returns.",
      ),
      lesson(
        "functions",
        2,
        "scope-legb-and-closures",
        "Scope & closures",
        "Scope, LEGB resolution, and closures",
        "Local/Enclosing/Global/Built-in lookup, UnboundLocalError, avoiding globals, nonlocal, and closures.",
      ),
      lesson(
        "functions",
        3,
        "call-by-sharing-and-mutable-defaults",
        "Defaults & recursion",
        "Call by sharing, mutable default arguments, and recursion",
        "Why items=[] leaks across calls, the None sentinel fix, defensive copying, and recursion basics.",
      ),
    ],
  },
  {
    slug: "errors",
    order: 6,
    title: "Errors and robustness: exceptions done properly",
    tagline: "try/except, validation & debugging",
    description:
      "Handle failure deliberately: exception hierarchy, try/except/else/finally, EAFP vs LBYL, custom exceptions, boundary validation, and systematic traceback debugging.",
    lessons: [
      lesson(
        "errors",
        1,
        "exceptions-and-try-except",
        "try/except/else/finally",
        "Exceptions and try/except/else/finally",
        "Exception hierarchy, specific catches, keeping try blocks small, and EAFP vs LBYL.",
      ),
      lesson(
        "errors",
        2,
        "custom-exceptions-and-validation",
        "Custom exceptions",
        "Custom exceptions, validation, and defensive design",
        "Raising informative errors, domain exception classes, and validating at system boundaries.",
      ),
      lesson(
        "errors",
        3,
        "traceback-debugging-workflow",
        "Debugging workflow",
        "Traceback-driven debugging workflow",
        "Reading tracebacks bottom-up, the five-step debugging loop, and proving fixes.",
      ),
    ],
  },
  {
    slug: "files",
    order: 7,
    title: "Files and structured data",
    tagline: "with, pathlib, CSV & JSON",
    description:
      "Persist and exchange data safely: explicit UTF-8 encodings, context managers, streaming reads, cross-platform pathlib, CSV DictReader, and JSON serialization.",
    lessons: [
      lesson(
        "files",
        1,
        "files-encodings-and-with",
        "Files & with",
        "Opening files, encodings, and with context managers",
        "Safe file handles, UTF-8 encoding, streaming lines, and file modes.",
      ),
      lesson(
        "files",
        2,
        "paths-with-pathlib",
        "pathlib",
        "Modern paths with pathlib",
        "Cross-platform Path joining, extensions with .with_suffix(), and browser-FS caveats.",
      ),
      lesson(
        "files",
        3,
        "csv-json-and-serialization",
        "CSV & JSON",
        "CSV, JSON, and structured data serialization",
        "JSON round-trips and type limits, plus safe quoted CSV parsing with DictReader.",
      ),
    ],
  },
  {
    slug: "modules",
    order: 8,
    title: "Modules, packages, and program structure",
    tagline: "imports, __main__, venv & pyproject",
    description:
      "Organize real Python projects: sys.modules caching, clean imports, breaking circular dependencies, src/ package layout, if __name__ == '__main__', virtualenvs, and pyproject.toml.",
    lessons: [
      lesson(
        "modules",
        1,
        "imports-and-namespaces",
        "Imports & sys.modules",
        "Imports, sys.modules, and module namespaces",
        "How imports execute once and cache, clean import styles, and breaking circular imports.",
      ),
      lesson(
        "modules",
        2,
        "packages-and-main-guard",
        "Packages & __main__",
        "Packages, __init__.py, and if __name__ == '__main__':",
        "Standard src/ package layout, public exports, and guarded script entrypoints.",
      ),
      lesson(
        "modules",
        3,
        "environments-and-packaging",
        "Envs & packaging",
        "Virtual environments, pyproject.toml, and dependency hygiene",
        "venv, pip, uv, Poetry, Conda, and unified pyproject.toml project configuration.",
      ),
    ],
  },
  {
    slug: "oop",
    order: 9,
    title: "Object-oriented Python",
    tagline: "classes, dataclasses & Protocols",
    description:
      "Design clean custom types: classes vs instances, @property, @dataclass and dunder methods, composition over inheritance, and structural typing with Protocol.",
    lessons: [
      lesson(
        "oop",
        1,
        "classes-and-instances",
        "Classes & instances",
        "Classes, instances, self, and attributes",
        "Class vs instance attributes, avoiding shared mutable state, and @property.",
      ),
      lesson(
        "oop",
        2,
        "dataclasses-and-dunders",
        "Dataclasses & dunders",
        "Dataclasses, special (dunder) methods, and equality",
        "Frozen @dataclass records, __repr__ vs __str__, and Python's data model.",
      ),
      lesson(
        "oop",
        3,
        "composition-and-protocols",
        "Composition & Protocol",
        "Composition, inheritance, and duck typing / protocols",
        "Favoring composition over deep inheritance and structural typing with Protocol.",
      ),
    ],
  },
  {
    slug: "iteration",
    order: 10,
    title: "Iteration, generators, and decorators",
    tagline: "yield, itertools & wraps",
    description:
      "Write memory-flat lazy pipelines with generators and itertools, and reuse cross-cutting behavior cleanly with decorators and context managers.",
    lessons: [
      lesson(
        "iteration",
        1,
        "iterators-and-generators",
        "Generators & yield",
        "Iterators, generators, and lazy evaluation",
        "Iterable vs iterator protocol, generator functions, and single-use caveats.",
      ),
      lesson(
        "iteration",
        2,
        "itertools-and-pipelines",
        "itertools pipelines",
        "Composing pipelines with itertools",
        "Lazy composition with chain, islice, and generator expressions.",
      ),
      lesson(
        "iteration",
        3,
        "context-managers-and-decorators",
        "Decorators & with",
        "Decorators and custom context managers",
        "Preserving metadata with functools.wraps and guaranteeing cleanup with contextlib.",
      ),
    ],
  },
  {
    slug: "testing",
    order: 11,
    title: "Testing, typing, and performance",
    tagline: "pytest, mypy & profiling",
    description:
      "Build confidence before shipping: Arrange-Act-Assert unit tests, static type hints, and disciplined debugging/profiling.",
    lessons: [
      lesson(
        "testing",
        1,
        "unit-testing-and-pytest",
        "Testing & pytest",
        "Writing reliable tests with unittest and pytest",
        "Arrange-Act-Assert tests, edge cases, and exception assertions.",
      ),
      lesson(
        "testing",
        2,
        "type-hints-and-static-checks",
        "Type hints",
        "Type hints, mypy/pyright, and static checks",
        "Static annotations vs runtime dynamism, mypy, pyright, and ruff.",
      ),
      lesson(
        "testing",
        3,
        "debugging-and-profiling",
        "Profiling & debug",
        "Debugging, profiling, and performance basics",
        "Measuring with timeit/cProfile before optimizing.",
      ),
    ],
  },
  {
    slug: "capstone",
    order: 12,
    title: "Capstone, concurrency, and next steps",
    tagline: "pipeline, asyncio & roadmap",
    description:
      "Combine every module into a testable data pipeline, survey threading/multiprocessing/asyncio, and map out elective tracks.",
    lessons: [
      lesson(
        "capstone",
        1,
        "cli-data-pipeline",
        "CLI data pipeline",
        "Designing a real CLI data pipeline",
        "Separating pure business logic from I/O with dataclasses and summaries.",
      ),
      lesson(
        "capstone",
        2,
        "concurrency-and-asyncio",
        "Concurrency & asyncio",
        "Asynchronous I/O and concurrency overview",
        "Choosing between threading, multiprocessing, and asyncio.",
      ),
      lesson(
        "capstone",
        3,
        "roadmap-and-electives",
        "Roadmap & electives",
        "Roadmap completion: electives & next steps",
        "Full 12-module summary and next elective tracks.",
      ),
    ],
  },
  {
    slug: "algorithms",
    order: 13,
    title: "Data structures & algorithms",
    tagline: "cost models that decide design",
    description:
      "The container costs that decide whether a program scales: arrays vs deques, heaps, hash tables, sorted arrays with bisect, binary search trees, recursion and its limits, and what sorting actually guarantees.",
    lessons: [
      lesson(
        "algorithms",
        1,
        "arrays-deques-and-queues",
        "Arrays & queues",
        "Arrays, deques, stacks and queues",
        "Choosing a container by its cost: O(1) ends with deque, heaps for 'smallest now', array and memoryview for raw data.",
      ),
      lesson(
        "algorithms",
        2,
        "hash-tables-trees-and-recursion",
        "Hashing & trees",
        "Hash tables, trees, and recursion",
        "How dict/set find a key, when bisect beats a tree, and why recursion needs a base case and a limit.",
      ),
      lesson(
        "algorithms",
        3,
        "sorting-and-complexity",
        "Sorting & complexity",
        "Sorting, searching, and measurable complexity",
        "key vs comparator, stability, sort-once-then-bisect, top-N with a heap, and the complexities behind it.",
      ),
    ],
  },
  {
    slug: "tooling",
    order: 14,
    title: "Tooling and delivery",
    tagline: "linters, docs & CI",
    description:
      "The machinery around the code: static checks you can read, docstrings that double as tests, documentation builds, dependency resolution, distributable archives, and a CI matrix.",
    lessons: [
      lesson(
        "tooling",
        1,
        "style-and-static-checks",
        "Linters & checks",
        "Style, linters, and static checks that actually run",
        "PEP 8 as a program, tokenize and ast checks that catch real bugs, annotation traps, and one tool config file.",
      ),
      lesson(
        "tooling",
        2,
        "docs-doctest-and-sphinx",
        "Docs & doctest",
        "Docstrings, doctest, and Sphinx",
        "Docstrings as data, executable examples that cannot rot, pydoc with no setup, and what Sphinx adds.",
      ),
      lesson(
        "tooling",
        3,
        "packaging-environments-and-ci",
        "Packaging & CI",
        "Packaging, environments, and CI matrices",
        "venv and pyvenv.cfg, simulated dependency conflicts, sdist contents, and a matrix run in the sandbox.",
      ),
    ],
  },
  {
    slug: "web",
    order: 15,
    title: "Web frameworks",
    tagline: "HTTP, WSGI & ASGI",
    description:
      "From bytes on a socket to a deployed API: the HTTP wire format, status codes and framing, WSGI apps/middleware, and the ASGI contract with the async frameworks built on it.",
    lessons: [
      lesson(
        "web",
        1,
        "http-from-first-principles",
        "HTTP from scratch",
        "HTTP from first principles",
        "Raw request transcripts, status codes as a type system, Content-Length framing, cookies, and a router on http.server.",
      ),
      lesson(
        "web",
        2,
        "wsgi-and-sync-frameworks",
        "WSGI & Flask/Django",
        "WSGI and the synchronous frameworks",
        "The WSGI contract, middleware as composition, typed routing, template escaping, and what gunicorn actually runs.",
      ),
      lesson(
        "web",
        3,
        "asgi-and-async-frameworks",
        "ASGI & async apps",
        "ASGI and the asynchronous frameworks",
        "scope/receive/send driven by hand, one worker overlapping many waits, blocking-in-coroutine hazards, and 422 from signatures.",
      ),
    ],
  },
  {
    slug: "ecosystem",
    order: 16,
    title: "Ecosystem and design",
    tagline: "paradigms, libraries, dashboards",
    description:
      "The elective layer: the same engine written procedurally, functionally and with objects, the third-party libraries that replace stdlib primitives (rendered as runnable equivalents), and a dashboard built from aggregate to callbacks.",
    lessons: [
      lesson(
        "ecosystem",
        1,
        "paradigms-procedural-functional-oop",
        "Paradigms",
        "Paradigms: procedural, functional, object-oriented",
        "One discount engine in three styles, higher-order functions, closures vs objects, purity and frozen dataclasses, and the Strategy refactor measured.",
      ),
      lesson(
        "ecosystem",
        2,
        "requests-httpx-click-and-rich",
        "Libraries",
        "The wider ecosystem: requests, httpx, click, rich",
        "argparse to click, urllib to requests, retries with backoff, a progress bar, a width-aware table, and a dependency audit.",
      ),
      lesson(
        "ecosystem",
        3,
        "dashboards-from-data-to-page",
        "Dashboards",
        "Dashboards: from data to a page you can serve",
        "Aggregate, build a figure spec, render it as SVG, serve it with callbacks, and cache the expensive part.",
      ),
    ],
  },
];

export const ALL_LESSONS: LessonMeta[] = MODULES.flatMap((m) => m.lessons);

export function getLesson(moduleSlug: string, lessonSlug: string): LessonMeta | undefined {
  return ALL_LESSONS.find((l) => l.moduleSlug === moduleSlug && l.slug === lessonSlug);
}

export function getAdjacent(lesson: LessonMeta): {
  prev?: LessonMeta;
  next?: LessonMeta;
} {
  const idx = ALL_LESSONS.findIndex(
    (l) => l.moduleSlug === lesson.moduleSlug && l.slug === lesson.slug,
  );
  return {
    prev: idx > 0 ? ALL_LESSONS[idx - 1] : undefined,
    next: idx >= 0 && idx < ALL_LESSONS.length - 1 ? ALL_LESSONS[idx + 1] : undefined,
  };
}

export function getModule(moduleSlug: string): ModuleMeta | undefined {
  return MODULES.find((m) => m.slug === moduleSlug);
}
