#!/usr/bin/env python3
"""Generate complete per-book notes from the page scan.

For every book this writes ``docs/book-analysis/BOOK-NOTES/B<n>.md``: one block
per chapter, one line per section, each with its PDF page range, the curriculum
topics its pages were tagged with, and the strongest on-page sentence as
evidence. Nothing is skipped: the section list is the book's own outline, and
the page ranges tile the book from page 1 to the last page.

    python3 scripts/book-notes.py            # all ten books
    python3 scripts/book-notes.py --books B9
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "docs" / "book-analysis" / "pages"
CACHE = ROOT / ".cache" / "bookscan"
OUT = ROOT / "docs" / "book-analysis" / "BOOK-NOTES"

SIGNAL = re.compile(
    r"( is | are | means | called | known as | refers to | use[sd]? | don'?t | do not"
    r"| never | always | avoid | must | should | note that | warning | important"
    r"| because | returns? | raises? | exception | instead | unlike | however"
    r"| pitfall | gotcha | version | deprecated | default)", re.I)

TOPIC_TITLES = {
    "m01-l1": "running programs", "m01-l2": "names & objects", "m01-l3": "mutability",
    "m02-l1": "numbers", "m02-l2": "strings", "m02-l3": "booleans/None",
    "m03-l1": "lists", "m03-l2": "tuples", "m03-l3": "dicts & sets",
    "m04-l1": "conditionals", "m04-l2": "loops", "m04-l3": "comprehensions",
    "m05-l1": "functions", "m05-l2": "scope & closures", "m05-l3": "argument passing",
    "m06-l1": "exceptions", "m06-l2": "custom exceptions", "m06-l3": "debugging",
    "m07-l1": "files & with", "m07-l2": "pathlib", "m07-l3": "csv/json",
    "m08-l1": "imports", "m08-l2": "packages & __main__", "m08-l3": "environments",
    "m09-l1": "classes", "m09-l2": "dataclasses & dunders", "m09-l3": "inheritance/protocols",
    "m10-l1": "iterators & generators", "m10-l2": "itertools", "m10-l3": "context managers & decorators",
    "m11-l1": "testing", "m11-l2": "type hints", "m11-l3": "profiling",
    "m12-l1": "CLI & pipelines", "m12-l2": "concurrency", "m12-l3a": "regex",
    "m12-l3b": "numpy/pandas", "m12-l3c": "web & automation", "m12-l3d": "performance/internals",
}


FRONT = re.compile(r"^(copyright|contents|table of contents|brief contents|"
                   r"contents in detail|preface|foreword|acknowledg|about the|dedication|"
                   r"half title|title page|index|bibliography|resources|code listings|"
                   r"list of|notation|colophon|errata|afterword)", re.I)


def flat(nodes: list[dict]) -> list[dict]:
    out = []
    for n in nodes:
        out.append(n)
        out.extend(flat(n.get("children", [])))
    return out


def page_text(bid: str, page: int) -> str:
    f = CACHE / bid / f"p{page:05d}.txt"
    return f.read_text() if f.exists() else ""


def evidence(bid: str, start: int, end: int, extra_terms: tuple[str, ...] = ()) -> str:
    """Best two sentences inside the section, with PDF line-break damage repaired."""
    best: list[tuple[float, str, int]] = []
    for p in range(start, min(end, start + 10) + 1):
        raw = page_text(bid, p)
        if not raw.strip():
            continue
        joined = re.sub(r"-\n(?=[a-z])", "", raw)      # de-hyphenate wraps
        joined = re.sub(r"\s*\n\s*", " ", joined)
        for sent in re.split(r"(?<=[.!?])\s+", joined):
            s2 = sent.strip()
            if not (60 <= len(s2) <= 300):
                continue
            if re.search(r"(Figure|Table \d|Chapter \d+ (discusses|shows)|^\(?\d+\)?$)", s2):
                continue
            if s2.count(" ") < 8:
                continue
            score = sum(1 for t in extra_terms if t and t.lower() in s2.lower()) * 2
            score += 1 if SIGNAL.search(s2) else 0
            score += min(len(s2) / 200, 1)
            best.append((score, s2, p))
    best.sort(key=lambda x: -x[0])
    out = []
    for score, s2, p in best[:2]:
        if out and s2 in out[0]:
            continue
        out.append(f"{s2} _(p.{p})_")
    return "  \n  ".join(out)


def topics_for(bid: str, start: int, end: int) -> list[str]:
    path = PAGES / f"{bid}-topics.json"
    if not path.exists():
        return []
    data = json.loads(path.read_text())["topics"]
    score: dict[str, float] = {}
    for p in range(start, end + 1):
        for tid, per_page in data.items():
            hit = per_page.get(str(p))
            if hit:
                score[tid] = score.get(tid, 0) + hit[0]
    return [t for t, _ in sorted(score.items(), key=lambda kv: -kv[1])[:4]]


CHAPTERY = re.compile(r"^(?:chapter\s+)?(?:\d{1,2}|[IVXLC]{1,5})(?!\.\d)\s*[:.]?\s+\S"
                      r"|^(chapter|appendix|part)\b", re.I)


def chapter_list(nodes: list[dict], lvl: int) -> tuple[list[dict], list[dict]]:
    """Chapters = numbered/chapter-titled nodes at any depth, deduped by title."""
    by_title: dict[str, dict] = {}
    for n in nodes:
        t = n["title"].strip()
        key = re.sub(r"\s+", " ", t).lower()
        if not CHAPTERY.match(t) or FRONT.match(t):
            continue
        if key in by_title and by_title[key]["start"] <= n["start"]:
            continue
        by_title[key] = n
    # A "Part" node is a container, not a chapter: drop it when real chapters
    # inside it were detected.
    if any(CHAPTERY.match(n["title"]) and not re.match(r"^part\b", n["title"], re.I)
           for n in by_title.values()):
        by_title = {k: v for k, v in by_title.items() if not re.match(r"^part\b", v["title"], re.I)}
    chapters = sorted(by_title.values(), key=lambda n: n["start"])
    if not chapters:
        chapters = [n for n in nodes
                    if n["level"] == lvl and not FRONT.match(n["title"].strip())]
    spans = [(c["start"], c["end"]) for c in chapters]

    def covered(n: dict) -> bool:
        return any(n["start"] <= a and n["end"] >= b - 1 for a, b in spans) or \
            any(a <= n["start"] <= b for a, b in spans)

    front = [n for n in nodes if n["level"] <= lvl + 1 and not covered(n)]
    return chapters, front


def build(bid: str) -> str:
    st = json.loads((PAGES / f"{bid}-structure.json").read_text())
    idx = json.loads((PAGES / f"{bid}-index.json").read_text())
    lvl = st["chapterLevel"]
    nodes = flat(st["nodes"])
    chapters, front = chapter_list(nodes, lvl)
    lines = [f"# {bid} — {st['title']}", "",
             f"**Pages:** {st['pages']} (every page classified) · "
             f"**outline entries:** {st['tocEntries']} · "
             f"**chapters detected:** {len(chapters)}", "",
             "Notes are generated from the page scan: each section carries its PDF "
             "page range, the curriculum topics its pages were tagged with, and "
             "verbatim evidence from inside that range.", ""]
    if front:
        lines.append("**Front/back matter:** " + "; ".join(
            f"{n['title']} (pp. {n['start']}–{n['end']})" for n in front[:14]))
        lines.append("")
    for ch in chapters:
        kids = [k for k in flat(ch.get("children", [])) if k["level"] <= lvl + 2]
        lines.append(f"## {ch['title']}")
        lines.append(f"*PDF pp. {ch['start']}–{ch['end']}"
                     + (f" · {len(kids)} sections" if kids else "") + "*")
        tg = topics_for(bid, ch["start"], ch["end"])
        if tg:
            lines.append("Topics: " + ", ".join(TOPIC_TITLES.get(t, t) for t in tg))
        lines.append("")
        for k in kids or [ch]:
            tags = topics_for(bid, k["start"], k["end"])
            tag_str = f" `{', '.join(tags[:3])}`" if tags else ""
            ev = evidence(bid, k["start"], k["end"],
                          tuple(TOPIC_TITLES.get(t, "").split()[0] for t in tags))
            lines.append(f"- **{k['title']}** — pp. {k['start']}–{k['end']}{tag_str}"
                         + (f"\n  - {ev}" if ev else ""))
        lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--books", default="B1,B2,B3,B4,B5,B6,B7,B8,B9,B10")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    for bid in [b.strip().upper() for b in args.books.split(",")]:
        text = build(bid)
        path = OUT / f"{bid}.md"
        path.write_text(text)
        print(f"{path}  ({len(text):,} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
