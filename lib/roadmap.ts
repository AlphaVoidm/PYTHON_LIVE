/**
 * Coverage of the roadmap.sh "Learn to become a modern Python developer" map
 * (the PDF the learner supplied: Python → Learn the Basics → … → DevOps).
 *
 * Status values mean exactly this:
 *   covered  — a lesson teaches the topic and runs working code for it;
 *   partial  — a lesson touches it (one section, one example, or a pointer to
 *              where to go next) but does not teach it end to end;
 *   planned  — no lesson yet; the row names the module it will land in.
 *
 * Keep this file honest: it is the public answer to "what is done and what is
 * left", so a topic moves to `covered` only when its lesson exists and passes
 * scripts/verify-lessons.py.
 */

export type CoverageStatus = "covered" | "partial" | "planned";

export interface RoadmapNode {
  label: string;
  status: CoverageStatus;
  /** Lesson hrefs that teach (or touch) the topic. */
  lessons?: string[];
  /** Short, factual note: what the lesson does, or which module is coming. */
  note: string;
}

export interface RoadmapGroup {
  id: string;
  title: string;
  /** The roadmap branch these nodes come from, verbatim where possible. */
  branch: string;
  nodes: RoadmapNode[];
}

const L = {
  running: "/learn/foundations/running-programs",
  names: "/learn/foundations/names-and-objects",
  mutable: "/learn/foundations/mutable-and-immutable",
  numbers: "/learn/values/numbers-and-operators",
  strings: "/learn/values/strings-and-conversions",
  bools: "/learn/values/booleans-and-none",
  lists: "/learn/collections/lists-and-copying",
  tuples: "/learn/collections/tuples-and-immutability",
  dicts: "/learn/collections/dicts-sets-and-hashability",
  conditionals: "/learn/control-flow/conditionals-and-match",
  loops: "/learn/control-flow/loops-and-iteration",
  comprehensions: "/learn/control-flow/comprehensions-and-loop-hazards",
  functions: "/learn/functions/defining-and-calling",
  scope: "/learn/functions/scope-legb-and-closures",
  sharing: "/learn/functions/call-by-sharing-and-mutable-defaults",
  exceptions: "/learn/errors/exceptions-and-try-except",
  customErrors: "/learn/errors/custom-exceptions-and-validation",
  tracebacks: "/learn/errors/traceback-debugging-workflow",
  files: "/learn/files/files-encodings-and-with",
  paths: "/learn/files/paths-with-pathlib",
  csvJson: "/learn/files/csv-json-and-serialization",
  imports: "/learn/modules/imports-and-namespaces",
  packages: "/learn/modules/packages-and-main-guard",
  envs: "/learn/modules/environments-and-packaging",
  classes: "/learn/oop/classes-and-instances",
  dunders: "/learn/oop/dataclasses-and-dunders",
  protocols: "/learn/oop/composition-and-protocols",
  generators: "/learn/iteration/iterators-and-generators",
  itertools: "/learn/iteration/itertools-and-pipelines",
  decorators: "/learn/iteration/context-managers-and-decorators",
  testing: "/learn/testing/unit-testing-and-pytest",
  typing: "/learn/testing/type-hints-and-static-checks",
  profiling: "/learn/testing/debugging-and-profiling",
  cli: "/learn/capstone/cli-data-pipeline",
  concurrency: "/learn/capstone/concurrency-and-asyncio",
  electives: "/learn/capstone/roadmap-and-electives",
  arrays: "/learn/algorithms/arrays-deques-and-queues",
  structures: "/learn/algorithms/hash-tables-trees-and-recursion",
  sorting: "/learn/algorithms/sorting-and-complexity",
  style: "/learn/tooling/style-and-static-checks",
  docs: "/learn/tooling/docs-doctest-and-sphinx",
  delivery: "/learn/tooling/packaging-environments-and-ci",
  http: "/learn/web/http-from-first-principles",
  wsgi: "/learn/web/wsgi-and-sync-frameworks",
  asgi: "/learn/web/asgi-and-async-frameworks",
  paradigms: "/learn/ecosystem/paradigms-procedural-functional-oop",
  libraries: "/learn/ecosystem/requests-httpx-click-and-rich",
  dashboards: "/learn/ecosystem/dashboards-from-data-to-page",
} as const;

export const ROADMAP_GROUPS: RoadmapGroup[] = [
  {
    id: "basics",
    title: "Learn the basics",
    branch: "Learn the Basics",
    nodes: [
      {
        label: "Basic syntax",
        status: "covered",
        lessons: [L.running, L.names],
        note: "Statements vs expressions, the compile→bytecode→run pipeline, and how names bind to objects.",
      },
      {
        label: "Variables and data types",
        status: "covered",
        lessons: [L.names, L.numbers, L.strings, L.bools],
        note: "Names have no type; int/float/Decimal/str/bytes/bool/None and their rules.",
      },
      {
        label: "Conditionals",
        status: "covered",
        lessons: [L.conditionals],
        note: "if/elif/else, truthiness, chained comparisons, and match/case with guards.",
      },
      {
        label: "Type casting",
        status: "covered",
        lessons: [L.strings, L.numbers],
        note: "int()/float()/str()/bool() boundaries, ValueError vs TypeError, no implicit coercion.",
      },
      {
        label: "Exceptions",
        status: "covered",
        lessons: [L.exceptions, L.customErrors, L.tracebacks],
        note: "try/except/else/finally, raise ... from, exception hierarchies, reading tracebacks.",
      },
      {
        label: "Functions, builtin functions",
        status: "covered",
        lessons: [L.functions, L.scope, L.sharing],
        note: "Parameters, *args/**kwargs, keyword-only args, LEGB, closures, callables, built-ins.",
      },
      { label: "Lists", status: "covered", lessons: [L.lists], note: "Slicing, aliasing, copy/deepcopy, list methods and their complexity." },
      { label: "Tuples", status: "covered", lessons: [L.tuples], note: "Unpacking, namedtuple, hashability, when a tuple beats a dataclass." },
      { label: "Sets", status: "covered", lessons: [L.dicts], note: "set/frozenset, algebra, membership tests, frozenset keys." },
      { label: "Dictionaries", status: "covered", lessons: [L.dicts], note: "dict ordering, get/setdefault, views, Counter/defaultdict." },
      { label: "Loops", status: "covered", lessons: [L.loops, L.comprehensions], note: "for/while, enumerate/zip, else clauses, comprehension scope." },
    ],
  },
  {
    id: "dsa",
    title: "Data structures & algorithms",
    branch: "Data Structures & Algorithms",
    nodes: [
      {
        label: "Arrays (contiguous storage)",
        status: "covered",
        lessons: [L.arrays, L.lists],
        note: "list as a dynamic array of pointers, array.array typecodes, memoryview zero-copy slices, and the cost of front insertion.",
      },
      {
        label: "Linked lists",
        status: "covered",
        lessons: [L.arrays, L.structures],
        note: "Singly linked nodes with O(1) prepend, a tail pointer for O(1) popleft, in-place reversal, and a sentinel-based doubly linked list with O(1) delete-by-node driving a real LRU cache.",
      },
      {
        label: "Heaps, stacks and queues",
        status: "covered",
        lessons: [L.arrays, L.itertools],
        note: "LIFO with list, FIFO with deque (O(1) both ends), heapq priority queues, nlargest/nsmallest, and BFS vs DFS driven by the container.",
      },
      {
        label: "Hash tables",
        status: "covered",
        lessons: [L.structures, L.dicts],
        note: "Buckets, chaining, load factor and resizing built by hand, then measured against dict/set; __hash__/__eq__ contract and unhashable keys.",
      },
      {
        label: "Binary search tree",
        status: "covered",
        lessons: [L.structures],
        note: "Insert/search/iterative in-order traversal, the degenerate sorted-input case, and bisect on a sorted list as the stdlib alternative.",
      },
      {
        label: "Recursion",
        status: "covered",
        lessons: [L.structures],
        note: "Base cases, RecursionError and the C-stack limit, recursion → explicit stack → generators, and memoisation with lru_cache.",
      },
      {
        label: "Sorting algorithms",
        status: "covered",
        lessons: [L.sorting, L.arrays],
        note: "Insertion/merge/quick sort written out, compared with Timsort's guarantees and stability, plus the complexity table and timeit measurements.",
      },
    ],
  },
  {
    id: "language",
    title: "The language, deeper",
    branch: "Modules · Lambdas · Decorators · Iterators · Regex · OOP · Comprehensions · Context managers",
    nodes: [
      { label: "Modules — builtin and custom", status: "covered", lessons: [L.imports, L.packages], note: "sys.modules, __init__.py, __all__, namespace packages, python -m." },
      { label: "Lambdas", status: "covered", lessons: [L.functions, L.itertools], note: "Lambda limits, key= usage, and why def wins for anything named." },
      { label: "Decorators", status: "covered", lessons: [L.decorators], note: "Closures → decorators, functools.wraps, decorators with arguments, lru_cache." },
      { label: "Iterators", status: "covered", lessons: [L.generators, L.itertools], note: "Iterator protocol, generators, yield from, itertools pipelines." },
      { label: "Regular expressions", status: "covered", lessons: [L.electives], note: "re.compile, groups, greedy vs lazy, sub with back-references, when not to use regex." },
      {
        label: "Object-oriented programming",
        status: "covered",
        lessons: [L.classes, L.dunders, L.protocols],
        note: "Classes and instances, @dataclass, dunder protocol, inheritance and MRO, composition and Protocol.",
      },
      { label: "List comprehensions", status: "covered", lessons: [L.comprehensions], note: "Nested comprehensions, filtering, scope, and the loop-hazard traps." },
      { label: "Generator expressions", status: "covered", lessons: [L.generators, L.comprehensions], note: "Lazy evaluation, memory behaviour, when a generator expression beats a list." },
      { label: "Paradigms", status: "covered", lessons: [L.paradigms, L.protocols], note: "One rule engine written procedurally, functionally and with objects; higher-order functions, closures vs callables, purity and frozen dataclasses, and the Strategy refactor measured with inspect." },
      { label: "Context manager", status: "covered", lessons: [L.decorators, L.files], note: "with, __enter__/__exit__, contextlib.contextmanager, async with." },
    ],
  },
  {
    id: "tooling",
    title: "Packaging, configuration & quality gates",
    branch: "Package Managers · Configuration · Static Typing · Code Formatting · Documentation · Testing",
    nodes: [
      { label: "PyPI / pip", status: "covered", lessons: [L.envs], note: "Installing, pip per environment, requirements.txt, why Debian splits pip out." },
      { label: "Poetry / Conda / Pipenv", status: "covered", lessons: [L.delivery], note: "A by-problem comparison of venv, pip, pyenv, conda, poetry, pipenv and uv; lock files, dependency graphs and where each layer sits." },
      { label: "pyproject.toml", status: "covered", lessons: [L.envs], note: "Project metadata, build backends, dependency groups, tool configuration sections." },
      { label: "virtualenv / pyenv / uv / Environments", status: "covered", lessons: [L.delivery], note: "pyvenv.cfg inspected, sys.prefix vs sys.base_prefix, venv.EnvBuilder, and the interpreter-vs-packages split that pyenv and uv occupy." },
      { label: "Static typing — mypy", status: "covered", lessons: [L.typing], note: "Annotations, Optional, protocols, mypy runs and what it does/does not catch." },
      { label: "Static typing — Pydantic / pyright / pyre", status: "covered", lessons: [L.typing], note: "mypy vs pyright vs pyre compared with config samples, plus a pydantic-shaped runtime validator built from get_type_hints that returns 422-style error payloads." },
      { label: "Code formatting — ruff / black / yapf", status: "covered", lessons: [L.style], note: "Formatter vs linter, flake8/blue/black -S from the books, quote normalisation breaking doctests, and one [tool.*] config parsed with tomllib." },
      { label: "Documentation — Sphinx", status: "covered", lessons: [L.docs], note: "Docstrings as data, inspect.getdoc, doctest as executable docs, pydoc plaintext/HTML rendering, and the reST/autodoc build Sphinx performs." },
      { label: "Testing — pytest / unittest", status: "covered", lessons: [L.testing], note: "Arrange-Act-Assert, fixtures, parametrisation, mocking, coverage, unittest equivalence." },
      { label: "Testing — doctest / tox / nose", status: "covered", lessons: [L.docs, L.delivery], note: "doctest run for real (including tracebacks and ELLIPSIS), tox env_list parsed and a compile+unittest matrix executed; nose is unmaintained and only named." },
      { label: "Common packages", status: "covered", lessons: [L.libraries, L.csvJson], note: "requests/httpx and click rebuilt on urllib and argparse (client shim with raise_for_status, decorator-registry CLI), a tqdm-style progress bar, a rich-style width-aware table, plus csv/json/pathlib/itertools/collections." },
    ],
  },
  {
    id: "runtime",
    title: "Concurrency & execution",
    branch: "Concurrency · GIL · Threading · Multiprocessing · Asynchrony",
    nodes: [
      { label: "GIL", status: "covered", lessons: [L.concurrency], note: "What the GIL does, why threads do not speed up pure-Python CPU work, when it is released." },
      { label: "Threading", status: "covered", lessons: [L.concurrency], note: "Thread, Lock, queue.Queue, ThreadPoolExecutor, blocking I/O." },
      { label: "Multiprocessing", status: "covered", lessons: [L.concurrency], note: "Pool, ProcessPoolExecutor, pickling costs, the __main__ guard requirement." },
      { label: "Asynchrony (asyncio)", status: "covered", lessons: [L.concurrency], note: "Event loop, async/await, gather, create_task, async with, run_in_executor." },
    ],
  },
  {
    id: "frameworks",
    title: "Frameworks & DevOps",
    branch: "Learn a Framework · DevOps",
    nodes: [
      {
        label: "Web frameworks — Flask / Django / FastAPI",
        status: "covered",
        lessons: [L.http, L.wsgi, L.asgi],
        note: "Raw HTTP on a socket, status codes and Content-Length framing, the WSGI contract with middleware and routing, and the ASGI scope/receive/send protocol both FastAPI and Django's async mode ride on.",
      },
      {
        label: "Async frameworks — aiohttp / Sanic / Tornado / gevent",
        status: "covered",
        lessons: [L.asgi],
        note: "asyncio.start_server as the transport, the ASGI contract driven by hand, one worker overlapping many waits, blocking-call hazards, and how aiohttp/Sanic/FastAPI differ (B2 p. 1064).",
      },
      {
        label: "Dashboards — Plotly Dash, Pyramid",
        status: "covered",
        lessons: [L.dashboards],
        note: "Aggregation to a Plotly-shaped figure spec, the spec rendered as hand-built SVG, a page plus JSON callback endpoint served from one process, lru_cache warming, and the Dash/Streamlit comparison.",
      },
      {
        label: "DevOps",
        status: "covered",
        lessons: [L.delivery, L.wsgi],
        note: "CI matrices and locked installs, sdist artifacts, env-driven 12-factor config, Dockerfile stages/context/.dockerignore/layer-cache order parsed and simulated in code, and the dev-vs-gunicorn/uvicorn command matrix. Orchestration and observability are named as out of scope.",
      },
    ],
  },
];

export const COVERAGE_TOTALS = (() => {
  const nodes = ROADMAP_GROUPS.flatMap((g) => g.nodes);
  return {
    nodes: nodes.length,
    covered: nodes.filter((n) => n.status === "covered").length,
    partial: nodes.filter((n) => n.status === "partial").length,
    planned: nodes.filter((n) => n.status === "planned").length,
  };
})();
