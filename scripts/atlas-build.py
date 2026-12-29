#!/usr/bin/env python3
"""Build the website's Source Atlas data from the page scan.

Outputs
-------
content/atlas/books.json
    Every book, every chapter, every section, with PDF page ranges — the same
    tree the notes are generated from, so the site can show that no page of any
    book is missing from the map.
content/atlas/lesson-sources.json
    lesson topic id -> the book chapters/pages that support it, ranked by the
    keyword evidence found on those pages.

    python3 scripts/atlas-build.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "docs" / "book-analysis" / "pages"
OUT = ROOT / "content" / "atlas"
BOOKS = ["B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B9", "B10"]
TOPIC_IDS = [
    "m01-l1", "m01-l2", "m01-l3", "m02-l1", "m02-l2", "m02-l3",
    "m03-l1", "m03-l2", "m03-l3", "m04-l1", "m04-l2", "m04-l3",
    "m05-l1", "m05-l2", "m05-l3", "m06-l1", "m06-l2", "m06-l3",
    "m07-l1", "m07-l2", "m07-l3", "m08-l1", "m08-l2", "m08-l3",
    "m09-l1", "m09-l2", "m09-l3", "m10-l1", "m10-l2", "m10-l3",
    "m11-l1", "m11-l2", "m11-l3", "m12-l1", "m12-l2",
    "m12-l3a", "m12-l3b", "m12-l3c", "m12-l3d",
    "m13-l1", "m13-l2", "m13-l3",
    "m14-l1", "m14-l2", "m14-l3",
    "m15-l1", "m15-l2", "m15-l3",
    "m16-l1", "m16-l2", "m16-l3",
]


def flat(nodes: list[dict]) -> list[dict]:
    out = []
    for n in nodes:
        out.append(n)
        out.extend(flat(n.get("children", [])))
    return out


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    books = []
    structures: dict[str, list[dict]] = {}
    topic_map = json.loads((PAGES / "TOPIC-MAP.json").read_text())

    for bid in BOOKS:
        st = json.loads((PAGES / f"{bid}-structure.json").read_text())
        tp = json.loads((PAGES / f"{bid}-topics.json").read_text())
        lvl = st["chapterLevel"]
        nodes = flat(st["nodes"])
        keep = [n for n in nodes if n["level"] <= lvl + 1]
        structures[bid] = keep
        chapters = []
        for n in keep:
            if n["level"] != lvl:
                continue
            secs = [[k["title"], k["start"], k["end"]]
                    for k in flat(n.get("children", [])) if k["level"] == lvl + 1]
            chapters.append({"t": n["title"], "s": n["start"], "e": n["end"], "secs": secs})
        books.append({"id": bid, "title": st["title"], "pages": st["pages"],
                      "toc": st["tocEntries"], "tagged": tp["tagged"],
                      "chapters": chapters})
        print(f"{bid}: {len(chapters)} chapters, {sum(len(c['secs']) for c in chapters)} sections")

    (OUT / "books.json").write_text(json.dumps(
        {"books": books,
         "totals": {"pages": sum(b["pages"] for b in books),
                    "tagged": sum(b["tagged"] for b in books),
                    "chapters": sum(len(b["chapters"]) for b in books),
                    "sections": sum(len(c["secs"]) for b in books for c in b["chapters"])}},
        ensure_ascii=False, separators=(",", ":")))

    def label(bid: str, page: int) -> tuple[str, int, int]:
        """(nearest section title, section start, section end) for a page."""
        for n in structures[bid]:
            if n["start"] <= page <= n["end"]:
                label_, s, e = n["title"], n["start"], n["end"]
        if re.search(r"(quiz|exercise|summary|test your knowledge|index|contents)", label_, re.I):
            for n in structures[bid]:
                if n["start"] <= page <= n["end"] and n["level"] == 1:
                    label_, s, e = n["title"], n["start"], n["end"]
        if "label_" not in locals():
            return ("", page, page)
        return (label_, s, e)

    sources: dict[str, list[dict]] = {}
    for tid in TOPIC_IDS:
        rows = topic_map.get(tid, [])
        # group pages that sit next to each other in the same book
        groups: list[dict] = []
        for r in sorted(rows, key=lambda r: (-r["score"], r["book"], r["page"])):
            placed = False
            for g in groups:
                if g["b"] == r["book"] and abs(r["page"] - g["p"]) <= 12:
                    g["score"] += r["score"]
                    g["n"] += 1
                    g["p"] = min(g["p"], r["page"])
                    g["q"] = max(g["q"], r["page"])
                    placed = True
                    break
            if not placed:
                groups.append({"b": r["book"], "p": r["page"], "q": r["page"],
                               "score": r["score"], "n": 1})
        groups.sort(key=lambda g: -g["score"])
        out = []
        for g in groups[:10]:
            title, s, e = label(g["b"], g["p"])
            out.append({"b": g["b"], "p": s, "q": max(e, g["q"]),
                        "h": title[:90], "n": g["n"]})
        sources[tid] = out

    (OUT / "lesson-sources.json").write_text(
        json.dumps(sources, ensure_ascii=False, separators=(",", ":")))
    empty = [t for t, v in sources.items() if not v]
    print(f"lesson-sources: {len(sources)} topics, empty: {empty}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
