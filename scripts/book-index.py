#!/usr/bin/env python3
"""Topic index over all 7,128 scanned pages.

For every page of every book this assigns the curriculum topics the page
covers, using weighted keyword evidence from the page's own text. The result is
a checkable claim: each page of each book is mapped to the lessons that teach
it, and each lesson can list the exact book pages behind it.

Outputs (docs/book-analysis/pages/):
  <book>-topics.json   per-page topic hits (page -> topics with scores)
  TOPIC-MAP.json       topic -> [{book, page, score, heading}] across all books
  TOPIC-COVERAGE.md    human-readable matrix, one row per topic

    python3 scripts/book-index.py
    python3 scripts/book-index.py --report m10-l3
"""

from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "bookscan"
PAGES = ROOT / "docs" / "book-analysis" / "pages"
BOOKS = ["B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B9", "B10"]

# topic id -> (human title, [(term, weight), ...])
TOPICS: dict[str, tuple[str, list[tuple[str, float]]]] = {
    "m01-l1": ("Running programs & the REPL", [
        ("interpreter", 3), ("command line", 2), ("terminal", 2), ("repl", 3),
        ("script", 2), ("pyodide", 3), ("idle", 2), ("vs code", 2), ("running python", 4),
        ("hello world", 3), ("installation", 2)]),
    "m01-l2": ("Names, objects, identity", [
        ("variable", 3), ("assignment", 3), ("object", 3), ("reference", 3),
        ("identity", 3), ("is operator", 3), ("garbage collect", 2), ("namespace", 2),
        ("binding", 2), ("__name__", 1)]),
    "m01-l3": ("Mutability & copying", [
        ("mutable", 4), ("immutable", 4), ("copy", 3), ("shallow", 4), ("deepcopy", 4),
        ("aliasing", 3), ("in place", 2), ("id()", 2)]),
    "m02-l1": ("Numbers & operators", [
        ("integer", 3), ("float", 3), ("operator", 3), ("division", 3), ("modulo", 3),
        ("round", 2), ("complex", 2), ("decimal", 3), ("fraction", 3), ("bitwise", 3),
        ("precedence", 3), ("overflow", 2), ("numeric", 2)]),
    "m02-l2": ("Strings & conversions", [
        ("string", 3), ("f-string", 4), ("format", 3), ("slice", 3), ("encoding", 2),
        ("unicode", 3), ("strip", 2), ("split", 2), ("join", 2), ("escape", 2),
        ("concatenat", 3), ("repr", 3), ("str()", 2), ("convert", 2), ("casefold", 2)]),
    "m02-l3": ("Booleans, None & truthiness", [
        ("boolean", 3), ("true", 2), ("false", 2), ("truthy", 4), ("falsy", 4),
        ("none", 3), ("truth value", 3), ("comparison", 2), ("and or not", 2)]),
    "m03-l1": ("Lists & copying", [
        ("list", 3), ("append", 3), ("extend", 2), ("insert", 2), ("pop", 3),
        ("sort", 3), ("reverse", 2), ("index", 2), ("slice assignment", 3), ("list methods", 3)]),
    "m03-l2": ("Tuples & records", [
        ("tuple", 4), ("unpack", 3), ("namedtuple", 4), ("packing", 2), ("record", 2),
        ("immutable sequence", 3)]),
    "m03-l3": ("Dicts, sets & hashing", [
        ("dictionary", 3), ("dict", 3), ("set", 3), ("hashable", 4), ("hash", 3),
        ("key-value", 3), ("keys()", 2), ("values()", 2), ("items()", 2),
        ("defaultdict", 3), ("counter", 2), ("frozenset", 3)]),
    "m04-l1": ("Conditionals & match", [
        ("if statement", 3), ("elif", 3), ("else", 2), ("conditional", 3),
        ("match statement", 4), ("pattern matching", 4), ("case", 2), ("ternary", 3),
        ("boolean expression", 2)]),
    "m04-l2": ("Loops & iteration protocol", [
        ("for loop", 3), ("while loop", 3), ("break", 2), ("continue", 2), ("loop", 3),
        ("iterable", 3), ("iterator", 3), ("range", 2), ("enumerate", 3), ("zip", 2)]),
    "m04-l3": ("Comprehensions", [
        ("comprehension", 5), ("list comprehension", 4), ("generator expression", 4),
        ("dict comprehension", 4), ("nested comprehension", 3)]),
    "m05-l1": ("Defining & calling functions", [
        ("function", 3), ("def ", 3), ("argument", 3), ("parameter", 3), ("return", 2),
        ("docstring", 3), ("keyword argument", 3), ("positional", 3), ("lambda", 3)]),
    "m05-l2": ("Scope, LEGB & closures", [
        ("scope", 4), ("local", 3), ("global", 3), ("nonlocal", 4), ("closure", 4),
        ("legb", 4), ("enclosing", 3), ("free variable", 4)]),
    "m05-l3": ("Argument passing & mutable defaults", [
        ("call by", 3), ("mutable default", 4), ("*args", 4), ("**kwargs", 4),
        ("pass by", 3), ("shared reference", 2), ("side effect", 2)]),
    "m06-l1": ("Exceptions & try/except", [
        ("exception", 4), ("try", 3), ("except", 4), ("finally", 4), ("raise", 3),
        ("error handling", 3), ("else clause", 2), ("traceback", 2)]),
    "m06-l2": ("Custom exceptions & validation", [
        ("custom exception", 5), ("exception class", 4), ("inherit", 2), ("valuerror", 2),
        ("raise ... from", 4), ("exception chaining", 4), ("assert", 3)]),
    "m06-l3": ("Tracebacks & debugging workflow", [
        ("traceback", 4), ("debug", 4), ("breakpoint", 4), ("pdb", 4), ("logging", 3),
        ("stack trace", 4), ("stack trace", 3)]),
    "m07-l1": ("Files, encodings & with", [
        ("open()", 3), ("file object", 3), ("with statement", 4), ("context manager", 4),
        ("encoding", 3), ("utf-8", 3), ("read()", 2), ("write()", 2), ("newline", 3),
        ("binary mode", 3)]),
    "m07-l2": ("pathlib & the filesystem", [
        ("pathlib", 4), ("path object", 4), ("mkdir", 3), ("glob", 3), ("os.path", 3),
        ("working directory", 3), ("shutil", 3), ("directory", 2)]),
    "m07-l3": ("CSV, JSON & serialisation", [
        ("csv", 4), ("json", 4), ("serialize", 4), ("deserial", 3), ("pickle", 4),
        ("yaml", 3), ("dictwriter", 3), ("json.load", 3)]),
    "m08-l1": ("Imports & modules", [
        ("import", 3), ("module", 4), ("sys.path", 4), ("importlib", 4), ("package", 3),
        ("__init__", 2), ("relative import", 4), ("circular import", 4)]),
    "m08-l2": ("Packages & __main__", [
        ("__main__", 4), ("entry point", 3), ("setup.py", 3), ("pyproject", 4),
        ("namespace package", 4), ("subpackage", 3), ("__all__", 4)]),
    "m08-l3": ("Environments & packaging", [
        ("virtual environment", 4), ("venv", 4), ("pip", 3), ("conda", 3), ("wheel", 3),
        ("dependency", 2), ("install", 2), ("requirements.txt", 4)]),
    "m09-l1": ("Classes & instances", [
        ("class", 3), ("instance", 3), ("__init__", 3), ("self", 3), ("method", 3),
        ("attribute", 3), ("object-oriented", 4), ("instantiate", 3)]),
    "m09-l2": ("Data classes & dunder methods", [
        ("dataclass", 5), ("__repr__", 4), ("__eq__", 4), ("special method", 4),
        ("dunder", 5), ("__str__", 3), ("__hash__", 4), ("__slots__", 4)]),
    "m09-l3": ("Composition, inheritance & protocols", [
        ("inherit", 3), ("subclass", 3), ("super()", 4), ("composition", 3),
        ("protocol", 4), ("abstract", 3), ("mixin", 3), ("interface", 2), ("duck typing", 4)]),
    "m10-l1": ("Iterators & generators", [
        ("generator", 4), ("yield", 4), ("__iter__", 4), ("__next__", 4),
        ("lazy", 3), ("iterator protocol", 4), ("stopping", 2)]),
    "m10-l2": ("itertools & pipelines", [
        ("itertools", 5), ("chain", 2), ("islice", 4), ("groupby", 4), ("product", 2),
        ("permutation", 2), ("tee", 3), ("pipeline", 3)]),
    "m10-l3": ("Context managers & decorators", [
        ("context manager", 5), ("__enter__", 4), ("__exit__", 4),
        ("contextlib", 4), ("decorator", 5), ("wraps", 4), ("functools", 3)]),
    "m11-l1": ("Unit testing & pytest", [
        ("test", 3), ("pytest", 5), ("unittest", 5), ("assertion", 3), ("fixture", 4),
        ("mock", 4), ("doctest", 4), ("coverage", 3), ("parametrize", 4)]),
    "m11-l2": ("Type hints & static checks", [
        ("type hint", 5), ("typing", 4), ("annotation", 4), ("mypy", 5), ("optional", 2),
        ("generic", 3), ("protocol", 2), ("literal", 2), ("static type", 4)]),
    "m11-l3": ("Debugging & profiling", [
        ("profile", 4), ("profil", 3), ("cprofile", 5), ("timeit", 4), ("benchmark", 3),
        ("memory", 2), ("optimiz", 3), ("linter", 3), ("flake8", 4), ("pylint", 4)]),
    "m12-l1": ("CLI tools & data pipelines", [
        ("argparse", 5), ("sys.argv", 4), ("command-line", 3), ("cli", 3),
        ("subprocess", 4), ("pipeline", 3), ("script", 2)]),
    "m12-l2": ("Concurrency & asyncio", [
        ("thread", 4), ("process", 2), ("async", 4), ("await", 4), ("asyncio", 5),
        ("concurren", 4), ("parallel", 4), ("gil", 4), ("multiprocessing", 5),
        ("queue", 3), ("lock", 3), ("coroutine", 4), ("event loop", 4)]),
    "m12-l3a": ("Regex & text processing", [
        ("regular expression", 5), ("regex", 5), ("re module", 4), ("pattern", 2),
        ("match object", 3), ("greedy", 3)]),
    "m12-l3b": ("Scientific stack: NumPy & pandas", [
        ("numpy", 5), ("array", 3), ("ndarray", 5), ("pandas", 5), ("dataframe", 5),
        ("matplotlib", 4), ("scipy", 4), ("sympy", 4), ("vectorized", 4)]),
    "m12-l3c": ("Web, automation & data formats", [
        ("requests", 3), ("http", 3), ("flask", 4), ("django", 4), ("selenium", 4),
        ("beautifulsoup", 4), ("scraping", 4), ("smtplib", 3), ("sqlite", 4)]),
    "m16-l1": ("Paradigms, functional style & design patterns", [
        ("first-class function", 5), ("higher-order", 5), ("functional programming", 4),
        ("strategy", 3), ("design pattern", 4), ("closure", 3), ("immutable", 2),
        ("procedural", 3), ("object-oriented", 2)]),
    "m16-l2": ("Libraries: requests, click, argparse, tqdm", [
        ("argparse", 5), ("command line", 3), ("requests", 3), ("progress", 3),
        ("license", 2), ("package index", 3), ("pip install", 3), ("terminal", 2)]),
    "m16-l3": ("Dashboards, figures & plotting", [
        ("figure", 4), ("plot", 3), ("matplotlib", 4), ("chart", 3), ("axis", 2),
        ("jupyter", 3), ("notebook", 3), ("data visual", 4)]),
    "m15-l1": ("HTTP, requests & the stdlib server", [
        ("http", 4), ("status code", 4), ("header", 3), ("url", 3), ("urllib", 4),
        ("http.server", 5), ("cookie", 4), ("json", 2), ("requests", 3)]),
    "m15-l2": ("WSGI, Flask & Django", [
        ("wsgi", 5), ("flask", 4), ("django", 5), ("view", 3), ("urls.py", 5),
        ("template", 3), ("jinja", 4), ("gunicorn", 5), ("middleware", 3)]),
    "m15-l3": ("ASGI, asyncio & async frameworks", [
        ("asgi", 5), ("asyncio", 4), ("await", 3), ("coroutine", 3), ("uvicorn", 5),
        ("starlette", 5), ("fastapi", 5), ("websocket", 4), ("event loop", 3)]),
    "m14-l1": ("Style, linters & static checks", [
        ("pep 8", 5), ("style guide", 3), ("flake8", 5), ("pylint", 5), ("linter", 4),
        ("static analys", 4), ("type hint", 3), ("annotation", 2), ("mypy", 4), ("docstring", 2)]),
    "m14-l2": ("Docstrings, doctest & Sphinx", [
        ("docstring", 5), ("__doc__", 4), ("pydoc", 5), ("sphinx", 5), ("doctest", 4),
        ("reStructuredText", 4), ("documentation", 3), ("help(", 2)]),
    "m14-l3": ("Virtual environments, packaging & CI", [
        ("virtual environment", 5), ("venv", 5), ("pyvenv", 4), ("pip install", 3),
        ("requirements", 3), ("site-packages", 3), ("sdist", 5), ("setup.py", 4),
        ("pyenv", 4), ("dependency", 2)]),
    "m13-l1": ("Arrays, deques, stacks & queues", [
        ("deque", 5), ("heapq", 5), ("priority queue", 5), ("queue", 3), ("stack", 2),
        ("array", 3), ("memoryview", 4), ("appendleft", 4), ("popleft", 4),
        ("big-o", 4), ("complexity", 3), ("o(1)", 3), ("o(n)", 3)]),
    "m13-l2": ("Hash tables, trees & recursion", [
        ("hash table", 5), ("hashable", 4), ("bucket", 3), ("collision", 3),
        ("bisect", 5), ("binary search", 5), ("recursion", 4), ("recursive", 3),
        ("binary tree", 5), ("traversal", 3), ("memoiz", 4), ("recursion limit", 4)]),
    "m13-l3": ("Sorting, searching & complexity", [
        ("sorting", 4), ("sorted", 3), ("sort key", 4), ("stable sort", 5),
        ("quicksort", 5), ("merge sort", 5), ("insertion sort", 4), ("timsort", 5),
        ("time complexity", 4), ("big o", 4), ("bisect", 3), ("nlargest", 4)]),
    "m12-l3d": ("Performance, C extensions & internals", [
        ("cython", 5), ("ctypes", 4), ("c extension", 5), ("extension module", 4),
        ("bytecode", 4), ("dis", 2), ("cpython internals", 4), ("optimiz", 2)]),
}

SENT_SPLIT = re.compile(r"(?<=[.!?])\s+")


def page_text(bid: str, page: int) -> str:
    f = CACHE / bid / f"p{page:05d}.txt"
    return f.read_text() if f.exists() else ""


def score_page(text: str) -> dict[str, float]:
    low = text.lower()
    hits: dict[str, float] = {}
    for tid, (_, terms) in TOPICS.items():
        s = 0.0
        for term, w in terms:
            c = low.count(term)
            if c:
                s += w * (1 + math.log(c))
        if s > 0:
            hits[tid] = round(s, 2)
    return hits


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--report")
    ap.add_argument("--min", type=float, default=6.0)
    args = ap.parse_args()
    if args.report:
        data = json.loads((PAGES / "TOPIC-MAP.json").read_text())
        rows = data.get(args.report, [])
        print(f"# {args.report} — {TOPICS[args.report][0]} ({len(rows)} pages across 10 books)")
        for r in rows[:60]:
            print(f"{r['book']} p{r['page']:5d} score={r['score']:7.2f} {r['head'][:70]}")
        return 0

    topic_map: dict[str, list[dict]] = {tid: [] for tid in TOPICS}
    per_book: dict[str, dict] = {}
    for bid in BOOKS:
        idx = json.loads((PAGES / f"{bid}-index.json").read_text())
        pages: dict[str, dict[int, list[str]]] = {}
        tagged = 0
        for p in idx["index"]:
            text = page_text(bid, p["p"])
            head = (p["heads"][0]["t"] if p["heads"] else "").strip()
            hits = score_page(text) if text.strip() else {}
            hits = {k: v for k, v in hits.items() if v >= args.min}
            if hits:
                tagged += 1
            for tid, sc in hits.items():
                pages.setdefault(tid, {})[p["p"]] = [sc, head]
                topic_map[tid].append({"book": bid, "page": p["p"], "score": sc,
                                       "head": head})
        (PAGES / f"{bid}-topics.json").write_text(
            json.dumps({"book": bid, "title": idx["title"], "pages": idx["pages"],
                        "tagged": tagged, "topics": pages}, ensure_ascii=False))
        per_book[bid] = {"pages": idx["pages"], "tagged": tagged,
                         "untagged": idx["pages"] - tagged}
        print(f"{bid}: {tagged}/{idx['pages']} pages tagged with at least one topic")

    for tid in topic_map:
        topic_map[tid].sort(key=lambda r: -r["score"])
    (PAGES / "TOPIC-MAP.json").write_text(json.dumps(topic_map, ensure_ascii=False))

    lines = ["# Topic → source-page coverage (all 10 books, every page scanned)", "",
             "Every page of every book was classified against the curriculum topics.",
             "A page may support several topics; a topic lists its strongest pages.", "",
             "| topic | title | pages | books |", "|---|---|---:|---|"]
    for tid, rows in topic_map.items():
        books = sorted({r["book"] for r in rows}, key=lambda b: int(b[1:]))
        lines.append(f"| `{tid}` | {TOPICS[tid][0]} | {len(rows)} | {', '.join(books) or '—'} |")
    uncovered = [tid for tid, rows in topic_map.items() if not rows]
    lines += ["", f"Topics with no page support: {', '.join(uncovered) or 'none'}", ""]
    lines += ["## Per-book tagging density", "", "| book | pages | tagged | untagged |",
              "|---|---:|---:|---:|"]
    for b, s in per_book.items():
        lines.append(f"| {b} | {s['pages']} | {s['tagged']} | {s['untagged']} |")
    (PAGES / "TOPIC-COVERAGE.md").write_text("\n".join(lines) + "\n")
    tot = sum(s["pages"] for s in per_book.values())
    tag = sum(s["tagged"] for s in per_book.values())
    print(f"total {tot} pages, {tag} tagged ({tag/tot:.1%})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
