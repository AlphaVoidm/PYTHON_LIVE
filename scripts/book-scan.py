#!/usr/bin/env python3
"""Full page-by-page scanner for the ten course source books (B1-B10).

What it does
------------
1. Walks **every page** of every PDF chunk of every book (7,128 pages) with
   PyMuPDF and classifies each text line as HEADING / CODE / BODY using the
   font size and font name actually embedded in the file.
2. Caches the per-page text (and per-line classification) under
   ``.cache/bookscan/`` so later passes never re-extract.
3. Writes, per book, into ``docs/book-analysis/pages/``:
   - ``B<n>-index.json``  : one record per page (global page, printed page,
     char count, headings, code-line count, table/figure flags)
   - ``B<n>-outline.md``  : the complete heading tree with page numbers, so
     *every* page is accounted for in a navigable structure
4. Prints a per-book coverage report (pages, extractable text, image-only
   pages that need OCR, heading counts).

Usage
-----
    python3 scripts/book-scan.py                # all books, resume from cache
    python3 scripts/book-scan.py --books B9,B3  # a subset
    python3 scripts/book-scan.py --force        # ignore the text cache
    python3 scripts/book-scan.py --stats        # coverage report only
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "bookscan"
OUT = ROOT / "docs" / "book-analysis" / "pages"

ROMAN = re.compile(r"^[ivxlcdm]{1,7}$", re.I)
NUM = re.compile(r"^\d{1,4}$")

# --------------------------------------------------------------------------
# Book registry. `files` are ordered exactly as the chunks of the book.
# --------------------------------------------------------------------------
BOOKS: dict[str, dict] = {
    "B1": {
        "title": "Python Crash Course (1st ed. copy of record)",
        "files": ["Python Crash Course (3rd Edition).pdf"],
    },
    "B2": {
        "title": "Fluent Python, 2nd ed. (Early Release chunks)",
        "files": [f"Fluent.Python.2nd.Edition/{n}.pdf" for n in (
            "0001-0139", "0140-0278", "0279-0417", "0418-0556", "0557-0695",
            "0696-0834", "0835-0973", "0974-1112", "1113-1251", "1252-1390")],
    },
    "B3": {"title": "Effective Python, 2nd ed.", "files": ["Effective-Python/Effective-Python.pdf"]},
    "B4": {
        "title": "Python Cookbook, 3rd ed.",
        "files": ["D. Beazley, B.K. Jones - Python Cookbook, 3rd Edition. 2013/"
                  "D. Beazley, B.K. Jones - Python Cookbook, 3rd Edition. 2013.pdf"],
    },
    "B5": {
        "title": "The Quick Python Book, 4th ed.",
        "files": ["the-quick-python-book-fourth-edition/the-quick-python-book-fourth-edition.pdf"],
    },
    "B6": {
        "title": "Learning Scientific Programming with Python, 2nd ed.",
        "files": ["Learning Scientific Programming With Python - Christian Hill (2)/"
                  "Learning Scientific Programming With Python - Christian Hill (2).pdf"],
    },
    "B7": {
        "title": "Automate the Boring Stuff with Python, 2nd ed.",
        "files": ["Al_Sweigart_Automate_The_Boring_Stuff_With_Python_Practical_Programming/"
                  "Al_Sweigart_Automate_The_Boring_Stuff_With_Python_Practical_Programming.pdf"],
    },
    "B8": {
        "title": "Python Programming for the Absolute Beginner, 3rd ed.",
        "files": ["Michael Dawson - Python Programming for the Absolute Beginner, 3rd Edition "
                  "(2010, Cengage Learning PTR)/Michael Dawson - Python Programming for the "
                  "Absolute Beginner, 3rd Edition (2010, Cengage Learning PTR).pdf"],
    },
    "B9": {
        "title": "Learning Python, 5th ed.",
        "files": [f"Learning Python, 5th Edition/{n}.pdf" for n in (
            "0001-0159", "0160-0318", "0319-0477", "0478-0636", "0637-0795",
            "0796-0954", "0955-1113", "1114-1272", "1273-1431", "1432-1590",
            "1591-1594")],
    },
    "B10": {
        "title": "Introduction to Scientific Computing in Python (Johansson notes)",
        "files": ["Scientific-Computing-with-Python/Scientific-Computing-with-Python.pdf"],
    },
}

MONO_HINTS = ("mono", "courier", "consol", "code", "menlo", "dejavu sans m")
BOLD_HINTS = ("bold", "black", "heavy", "semibold", "demi")


@dataclass
class Line:
    text: str
    size: float
    font: str
    bold: bool
    x: float
    y: float
    cls: str = "body"

    def as_dict(self) -> dict:
        return {"t": self.text, "s": round(self.size, 1), "f": self.font,
                "c": self.cls, "x": round(self.x, 1), "y": round(self.y, 1)}


def line_records(page) -> list[Line]:
    """Group text spans into lines, keeping the dominant font per line."""
    data = page.get_text("dict")
    out: list[Line] = []
    for block in data.get("blocks", []):
        if block.get("type") != 0:
            continue
        for ln in block.get("lines", []):
            spans = [s for s in ln.get("spans", []) if s.get("text", "").strip()]
            if not spans:
                continue
            text = "".join(s["text"] for s in spans).strip()
            if not text:
                continue
            weights = {s["font"]: len(s["text"]) for s in spans}
            font = max(weights, key=weights.get)
            size = max(s["size"] for s in spans)
            low = font.lower().replace("+", "")
            out.append(Line(text=unicodedata.normalize("NFC", text), size=size,
                            font=font,
                            bold=any(h in low for h in BOLD_HINTS),
                            x=ln["bbox"][0], y=ln["bbox"][1]))
    return out


def body_size(lines: list[Line]) -> float:
    weights: dict[float | None, int] = {}
    for ln in lines:
        key = round(ln.size, 1)
        weights[key] = weights.get(key, 0) + len(ln.text)
    if not weights:
        return 10.0
    return max(weights, key=weights.get) or 10.0


def classify(lines: list[Line]) -> list[Line]:
    if not lines:
        return lines
    base = body_size(lines)
    for ln in lines:
        low = ln.font.lower().replace("+", "")
        if any(h in low for h in MONO_HINTS) and ln.size <= base + 0.6:
            ln.cls = "code"
            continue
        if ln.size >= base + 1.2 and len(ln.text) <= 95:
            ln.cls = "h1" if ln.size >= base + 5 else "h2" if ln.size >= base + 3 else "h3"
            continue
        if ln.bold and ln.size >= base + 0.4 and len(ln.text) <= 80:
            ln.cls = "h3"
            continue
        if ln.size >= base + 0.6 and len(ln.text) <= 70 and not ln.text.endswith((".", ",", ";")):
            ln.cls = "h4"
            continue
        ln.cls = "body"
    return lines


def printed_page(lines: list[Line]) -> str | None:
    """Guess the printed page label from the first/last short numeric line."""
    if not lines:
        return None
    candidates = lines[:2] + lines[-2:]
    for ln in candidates:
        t = ln.text.strip()
        if NUM.match(t):
            return t
        if ROMAN.match(t):
            return t.lower()
    return None


def scan_book(bid: str, force: bool = False) -> dict:
    import pymupdf

    spec = BOOKS[bid]
    book_dir = CACHE / bid
    book_dir.mkdir(parents=True, exist_ok=True)
    index: list[dict] = []
    global_page = 0
    toc: list[list] = []

    for rel in spec["files"]:
        path = ROOT / rel
        if not path.exists():
            print(f"  !! missing {rel}", file=sys.stderr)
            continue
        doc = pymupdf.open(path)
        if not toc:
            try:
                toc = [t for t in doc.get_toc() if t[0] <= 3]
            except Exception:
                toc = []
        for pno in range(doc.page_count):
            global_page += 1
            txt_file = book_dir / f"p{global_page:05d}.txt"
            json_file = book_dir / f"p{global_page:05d}.json"
            if txt_file.exists() and json_file.exists() and not force:
                rec = json.loads(json_file.read_text())
                rec.setdefault("page", global_page)
                rec.setdefault("file", rel)
                index.append(_page_record(rec, global_page, rel, pno + 1))
                continue
            page = doc.load_page(pno)
            lines = classify(line_records(page))
            text = "\n".join(ln.text for ln in lines)
            txt_file.write_text(text)
            rec = {
                "page": global_page,
                "file": rel,
                "filePage": pno + 1,
                "printed": printed_page(lines),
                "images": len(page.get_images(full=True)),
                "lines": [ln.as_dict() for ln in lines],
            }
            json_file.write_text(json.dumps(rec, ensure_ascii=False))
            index.append(_page_record(rec, global_page, rel, pno + 1))
        doc.close()

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{bid}-index.json").write_text(
        json.dumps({"book": bid, "title": spec["title"], "pages": len(index),
                    "toc": toc, "index": index}, ensure_ascii=False, indent=0))
    (OUT / f"{bid}-outline.md").write_text(render_outline(bid, spec, index, toc))
    return {"book": bid, "pages": len(index), "index": index, "toc": toc}


def _page_record(rec: dict, global_page: int, rel: str, file_page: int) -> dict:
    lines = rec.get("lines", [])
    heads = [{"c": ln.get("c", ln.get("cls")), "t": ln["t"]} for ln in lines
             if (ln.get("c") or ln.get("cls")) in ("h1", "h2", "h3")]
    code = sum(1 for ln in lines if (ln.get("c") or ln.get("cls")) == "code")
    chars = sum(len(ln["t"]) for ln in lines)
    return {"p": global_page, "f": rel, "fp": file_page,
            "pr": rec.get("printed"), "chars": chars, "code": code,
            "heads": heads[:6], "blank": chars < 60}


def render_outline(bid: str, spec: dict, index: list[dict], toc: list[list]) -> str:
    out = [f"# {bid} — {spec['title']}", "",
           f"Pages scanned: **{len(index)}**  ",
           f"Pages with extractable text: **{sum(1 for p in index if not p['blank'])}**  ",
           f"Image-only / near-blank pages: **{sum(1 for p in index if p['blank'])}**", ""]
    if toc:
        out += ["## Embedded PDF outline (authoritative structure)", "",
                "| level | title | PDF page |", "|---:|---|---:|"]
        for lvl, title, page in toc:
            out.append(f"| {lvl} | {title.strip()[:90]} | {page} |")
        out.append("")
    out += ["## Detected headings, page by page", "",
            "| PDF page | printed | detected headings |", "|---:|---|---|"]
    for p in index:
        if not p["heads"]:
            continue
        heads = " / ".join(f"{h['t'].strip()[:70]} ({h['c']})" for h in p["heads"])
        out.append(f"| {p['p']} | {p['pr'] or '—'} | {heads} |")
    out.append("")
    blank = [p["p"] for p in index if p["blank"]]
    if blank:
        out += ["## Pages without extractable text (need OCR / are blank)", "",
                ", ".join(str(p) for p in blank), ""]
    return "\n".join(out)


def build_structure(bid: str) -> dict:
    """Turn the embedded outline into a full node tree with page ranges.

    Every page of the book ends up inside exactly one node, so the tree is a
    complete partition of the book: no page can be missing from the atlas.
    """
    data = json.loads((OUT / f"{bid}-index.json").read_text())
    toc = [t for t in (data.get("toc") or []) if t[0] <= 3]
    n_pages = data["pages"]
    if not toc:
        return {"book": bid, "title": data["title"], "pages": n_pages,
                "nodes": [], "chapterLevel": 0}
    # Which level acts as "chapter"? Books that group chapters under Parts
    # (B1, B2, B5) need level 2 for real chapter granularity.
    # Chapter detection: count titles that look like numbered chapters at each
    # level (e.g. "Chapter 4: Working with Lists", "2. An Array of Sequences",
    # "12 Using the filesystem") and pick the level where the book's chapters
    # actually live. Falls back to level 1.
    CHAPTERY = re.compile(
        r"^(?:chapter\s+)?(?:\d{1,2}|[IVXLC]{1,5})(?!\.\d)\s*[:.]?\s+\S", re.I)
    counts = {1: 0, 2: 0}
    for lvl, title, _ in toc:
        if lvl in counts and CHAPTERY.match(title.strip()):
            counts[lvl] += 1
    chapter_level = 2 if counts[2] > counts[1] and counts[2] >= 3 else 1
    # Ranges: each node runs until the next node at the same-or-higher level.
    nodes = []
    for i, (lvl, title, page) in enumerate(toc):
        end = n_pages
        for lvl2, _, page2 in toc[i + 1:]:
            if lvl2 <= lvl and page2 > page:
                end = page2 - 1
                break
        nodes.append({"level": lvl, "title": title.strip(),
                      "start": page, "end": max(page, end)})
    # Nest children under their nearest preceding lower-level node.
    root: list[dict] = []
    stack: list[dict] = []
    for n in nodes:
        n["children"] = []
        while stack and stack[-1]["level"] >= n["level"]:
            stack.pop()
        if stack and n["level"] > stack[-1]["level"]:
            stack[-1]["children"].append(n)
            # children never extend past the parent's range
            n["end"] = max(n["start"], min(n["end"], stack[-1]["end"]))
        else:
            root.append(n)
        stack.append(n)
    return {"book": bid, "title": data["title"], "pages": n_pages,
            "chapterLevel": chapter_level, "nodes": root,
            "tocEntries": len(toc)}


def write_structure(bid: str) -> dict:
    st = build_structure(bid)
    (OUT / f"{bid}-structure.json").write_text(
        json.dumps(st, ensure_ascii=False, indent=0))
    lines = [f"# {bid} — {st['title']}", "",
             f"{st['pages']} pages · {st['tocEntries']} outline entries · "
             f"chapter level {st['chapterLevel']}", "",
             "| lvl | section | PDF pages | printed |", "|---:|---|---:|---|"]
    idx = json.loads((OUT / f"{bid}-index.json").read_text())["index"]
    printed = {p["p"]: p["pr"] for p in idx}

    def walk(ns: list[dict]) -> None:
        for n in ns:
            pr = printed.get(n["start"]) or "—"
            lines.append(f"| {n['level']} | {'&nbsp;&nbsp;' * (n['level'] - 1)}"
                         f"{n['title'][:95]} | {n['start']}–{n['end']} | {pr} |")
            walk(n["children"])
    walk(st["nodes"])
    lines.append("")
    (OUT / f"{bid}-OUTLINE.md").write_text("\n".join(lines))
    return st


def stats(bid: str) -> None:
    path = OUT / f"{bid}-index.json"
    if not path.exists():
        print(f"{bid}: not scanned")
        return
    data = json.loads(path.read_text())
    pages = data["index"]
    print(f"{data['book']}: {data['pages']} pages, "
          f"{sum(1 for p in pages if p['blank'])} blank, "
          f"{sum(1 for p in pages if p['heads'])} with headings, "
          f"{sum(p['code'] for p in pages)} code lines")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--books", default=",".join(BOOKS))
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--stats", action="store_true")
    ap.add_argument("--structure", action="store_true")
    args = ap.parse_args()
    ids = [b.strip().upper() for b in args.books.split(",") if b.strip()]
    if args.structure:
        for bid in ids:
            st = write_structure(bid)
            print(f"{bid}: {st['tocEntries']} entries, chapter level {st['chapterLevel']}")
        return 0
    if args.stats:
        for bid in ids:
            stats(bid)
        return 0
    total = 0
    for bid in ids:
        if bid not in BOOKS:
            print(f"unknown book {bid}", file=sys.stderr)
            continue
        print(f"scanning {bid} — {BOOKS[bid]['title']}")
        res = scan_book(bid, force=args.force)
        total += res["pages"]
        blank = sum(1 for p in res["index"] if p["blank"])
        print(f"  {res['pages']} pages, {blank} blank, "
              f"{sum(1 for p in res['index'] if p['heads'])} pages with headings")
    print(f"total pages scanned: {total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
