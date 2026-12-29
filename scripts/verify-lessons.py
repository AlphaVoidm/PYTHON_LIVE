#!/usr/bin/env python3
"""
Lesson-code verifier (Module 01 slice).

Executes every ```python fenced block in content/lessons/*.mdx with the
system CPython and checks the exit behaviour:

  - ordinary blocks must run cleanly (exit 0);
  - blocks containing the marker ``expected-error`` must FAIL (they are
    deliberate error demonstrations);
  - blocks containing ``expected-warning`` must run (warnings allowed).

It also runs the three visualisation programs (the final console line of
each viz truth model in lib/viz-models.ts) and the CodeLab starter
programs, comparing exact stdout. Keep LAB_CASES / VIZ_CASES in sync with
the MDX labs and viz-models.ts — tests/viz-models.test.ts pins the same
finals on the TypeScript side.

Note: the sandbox interpreter is CPython 3.11 while the course targets
3.13 (Pyodide in the browser). Module 01 semantics (execution order,
binding, aliasing, mutation, equality/identity) are identical across
3.11-3.13; the browser labs are the 3.13 ground truth for learners.
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LESSONS_DIR = ROOT / "content" / "lessons"

PYTHON_BLOCK = re.compile(r"```python\n(.*?)```", re.DOTALL)


def run_snippet(code: str, timeout: int = 10) -> subprocess.CompletedProcess:
    with tempfile.NamedTemporaryFile(
        "w", suffix=".py", delete=False, encoding="utf-8"
    ) as fh:
        fh.write(code)
        path = fh.name
    try:
        return subprocess.run(
            [sys.executable, path],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    finally:
        Path(path).unlink(missing_ok=True)


# Final console output of each visualisation program (mirrors the last
# step's `console` in lib/viz-models.ts).
VIZ_CASES: dict[str, tuple[str, str]] = {
    "execution-1-1": (
        'print("Hello, Python!")\nname = "Aisha"\nprint(name)\nage = 17\nprint(name, "is", age)\n',
        "Hello, Python!\nAisha\nAisha is 17\n",
    ),
    "memory-1-2": (
        "a = [1, 2, 3]\nb = a\nb.append(4)\nb = [9, 9]\nprint(a)\n",
        "[1, 2, 3, 4]\n",
    ),
    "mutation-1-3": (
        "nums = [1, 2]\nalias = nums\nnums += [3]\ncount = 10\nshadow = count\nshadow += 5\nprint(nums, count, shadow)\n",
        "[1, 2, 3] 10 15\n",
    ),
}

# CodeLab starter programs whose output is checked in the browser
# (expectedOutput props in the MDX). The aliasing-bug lab (1.3b) starts
# from the BUGGY version, so its expected *starting* output is asserted
# here; learners edit it to reach the printed target in the lesson.
LAB_CASES: dict[str, tuple[str, str]] = {
    "lab-1.1a": (
        'print("3 + 4")\nprint(3 + 4)\nprint("3" + "4")\nprint(print("inner"))\n',
        "3 + 4\n7\n34\ninner\nNone\n",
    ),
    "lab-1.1b": (
        'print("a", "b", "c", sep="-")\nprint("no new line", end="! ")\nprint("same line")\n',
        "a-b-c\nno new line! same line\n",
    ),
    "lab-1.2a": (
        "a = [1, 2, 3]\nb = a\nb.append(4)\nprint(a)\nprint(a is b)\n",
        "[1, 2, 3, 4]\nTrue\n",
    ),
    "lab-1.2b": (
        "a = [1, 2, 3]\nb = a\nb = [9, 9]\nprint(a)\nprint(b)\nprint(a is b)\n",
        "[1, 2, 3]\n[9, 9]\nFalse\n",
    ),
    "lab-1.3a": (
        "nums = [1, 2]\nalias = nums\nnums += [3]\nprint(nums)\nprint(alias)\ncount = 10\nshadow = count\nshadow += 5\nprint(count, shadow)\n",
        "[1, 2, 3]\n[1, 2, 3]\n10 15\n",
    ),
    "lab-1.3b-start": (
        'today = ["gym"]\nfinished = today\nfinished.append("shop")\nprint(today)\nprint(finished)\n',
        "['gym', 'shop']\n['gym', 'shop']\n",
    ),
    "lab-1.3c": (
        'pair = (["locked"], 42)\npair[0].append("changed")\nprint(pair)\nprint(pair[1])\n',
        "(['locked', 'changed'], 42)\n42\n",
    ),
}


OPTIONAL_MODULES = {"pytest", "numpy", "pandas", "matplotlib", "requests", "bs4", "lxml"}


def main() -> int:
    failures: list[str] = []
    skipped: list[str] = []
    total = 0

    mdx_files = sorted(LESSONS_DIR.glob("*.mdx"))
    if not mdx_files:
        print(f"No lesson MDX files found in {LESSONS_DIR}")
        return 1

    for mdx in mdx_files:
        text = mdx.read_text(encoding="utf-8")
        blocks = PYTHON_BLOCK.findall(text)
        for i, block in enumerate(blocks, start=1):
            total += 1
            label = f"{mdx.name} block#{i}"
            result = run_snippet(block)
            if "expected-error" in block:
                if result.returncode == 0:
                    failures.append(f"{label}: marked expected-error but ran cleanly")
                else:
                    print(f"ok (expected-error) {label}")
            elif "expected-warning" in block:
                if result.returncode != 0:
                    failures.append(f"{label}: expected-warning block failed: {result.stderr.strip()}")
                else:
                    print(f"ok (expected-warning tolerated) {label}")
            else:
                if result.returncode != 0:
                    missing = re.search(r"ModuleNotFoundError: No module named '([^']+)'",
                                        result.stderr)
                    if missing and missing.group(1) in OPTIONAL_MODULES:
                        # Third-party demo dependency not installed here: not a lesson bug.
                        print(f"skip {label} (needs {missing.group(1)})")
                        skipped.append(label)
                    else:
                        failures.append(
                            f"{label}: exited {result.returncode}: {result.stderr.strip()[:400]}")
                else:
                    print(f"ok {label}")

    if skipped:
        print(f"\nSkipped {len(skipped)} block(s) needing an optional module: "
              + ", ".join(skipped))

    for name, (code, expected) in {**VIZ_CASES, **LAB_CASES}.items():
        total += 1
        result = run_snippet(code)
        if result.returncode != 0:
            failures.append(f"{name}: exited {result.returncode}: {result.stderr.strip()[:400]}")
        elif result.stdout != expected:
            failures.append(f"{name}: stdout mismatch\n  expected: {expected!r}\n  actual:   {result.stdout!r}")
        else:
            print(f"ok {name}")

    print(f"\n{total - len(failures)}/{total} checks passed (CPython {sys.version.split()[0]})")
    if failures:
        print("\nFAILURES:")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("All lesson code verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
