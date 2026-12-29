#!/usr/bin/env python3
"""Chapter/page digests of every scanned page (built on book-scan.py output).

The scan caches a classified line record for all 7,128 pages. This tool folds
those pages into *chapter* digests that keep a block for **every page** in the
chapter: its headings, its code-block openers, and its highest-signal prose
lines (definitions, rules, warnings, version notes).

    python3 scripts/book-digest.py --books B9 --list
    python3 scripts/book-digest.py --books B9 --chapter 3
    python3 scripts/book-digest.py --books B9,B10 --all --out /tmp/d
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "bookscan"
INDEX = ROOT / "docs" / "book-analysis" / "pages"
OUT = ROOT / "docs" / "book-analysis" / "digests"

SIGNAL = re.compile(
    r"( is | are | means | called | known as | refers to | use[sd]? | don'?t | do not"
    r"| never | always | avoid | must | should | note that | warning | important"
    r"| because | returns? | raises? | exception | instead | unlike | however"
    r"| pitfall | gotcha | version | deprecated | default)", re.I)
LISTY = re.compile(r"^(?:[•·▪–-]|\d+[.)])\s+\S")


def load(bid: str) -> dict:
    return json.loads((INDEX / f"{bid}-index.json").read_text())


def lines_of(bid: str, page: int) -> list[dict]:
    f = CACHE / bid / f"p{page:05d}.json"
    return json.loads(f.read_text())["lines"] if f.exists() else []


def chapters(bid: str) -> list[dict]:
    idx = load(bid)
    pages = idx["index"]
    toc = [t for t in (idx.get("toc") or []) if t[0] == 1]
    out: list[dict] = []
    if toc:
        for i, (_, title, page) in enumerate(toc):
            nxt = toc[i + 1][2] if i + 1 < len(toc) else pages[-1]["p"] + 1
            out.append({"title": title.strip(), "start": page, "end": max(page, nxt - 1)})
        # merge 1-page front-matter entries into a single block
        if out and out[0]["start"] <= 2:
            out[0]["end"] = max(out[0]["end"], out[0]["start"])
    else:
        cur = None
        for p in pages:
            for h in p["heads"]:
                if h["c"] == "h1":
                    if cur:
                        cur["end"] = p["p"] - 1
                        out.append(cur)
                    cur = {"title": h["t"].strip(), "start": p["p"], "end": p["p"]}
            if cur:
                cur["end"] = p["p"]
        if cur:
            out.append(cur)
    return out


def page_block(bid: str, page: int, printed: str | None, cap: int = 320) -> str:
    lines = lines_of(bid, page)
    if not lines:
        return ""
    heads: list[str] = []
    facts: list[str] = []
    codes: list[str] = []
    in_code = False
    for ln in lines:
        t = ln["t"].strip()
        c = ln.get("c", "body")
        if not t:
            continue
        if c.startswith("h"):
            heads.append(t)
            continue
        if c == "code":
            if not in_code:
                codes.append(t[:80])
                in_code = True
            continue
        in_code = False
        if len(t) < 4:
            continue
        if len(t) < 110 and LISTY.match(t):
            facts.append(t)
        elif SIGNAL.search(t) and 25 <= len(t) <= 400:
            facts.append(t)
    body = ""
    if heads:
        body += "  \n".join(f"  *{h[:80]}*" for h in heads[:3]) + "  \n"
    if codes:
        body += "  `code:` " + " | ".join(f"`{c}`" for c in codes[:2]) + "  \n"
    for f in facts:
        if len(body) > cap:
            break
        body += "  - " + f[:300] + "  \n"
    return body


def render(bid: str, chapter: int | None, cap: int) -> str:
    idx = load(bid)
    chs = chapters(bid)
    out = [f"# {bid} — {idx['title']}", f"_{idx['pages']} pages · {len(chs)} chapters_"]
    if chapter is not None:
        chs = [c for c in chs if re.search(rf"\b{chapter}\b", c["title"])][:1] or chs[chapter:chapter + 1]
    for ch in chs:
        out.append(f"\n## {ch['title']}  — PDF pp. {ch['start']}–{ch['end']}")
        used = 0
        for p in idx["index"]:
            if not (ch["start"] <= p["p"] <= ch["end"]):
                continue
            block = page_block(bid, p["p"], p.get("pr"))
            if not block:
                continue
            if used + len(block) > cap:
                out.append(f"_[{ch['end'] - p['p'] + 1} further pages in this chapter elided at "
                           f"cap={cap}; re-run with a higher --cap or read pages directly]_")
                break
            used += len(block)
            label = f"p{p['p']}" + (f" / printed {p['pr']}" if p.get("pr") else "")
            out.append(f"\n**{label}**  \n{block}")
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--books", required=True)
    ap.add_argument("--chapter", type=int)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--rollup", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--cap", type=int, default=22000)
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    for bid in [b.strip().upper() for b in args.books.split(",")]:
        if args.list:
            for i, c in enumerate(chapters(bid)):
                print(f"{bid} [{i}] {c['title'][:70]}  pp.{c['start']}–{c['end']}")
            continue
        if args.rollup:
            text = rollup(bid)
            path = Path(args.out) / f"{bid}-ROLLUP.md"
            path.write_text(text)
            print(f"{path}  ({len(text):,} chars)")
            continue
        text = render(bid, args.chapter, args.cap)
        name = f"{bid}" + (f"-ch{args.chapter}" if args.chapter is not None else "") + "-pages.md"
        path = Path(args.out) / name
        path.write_text(text)
        print(f"{path}  ({len(text):,} chars)")
    return 0



# ---------------------------------------------------------------------------
# Rollup mode: one compact block per chapter, listing every section in it with
# its page range plus the strongest line of evidence in that section.
# ---------------------------------------------------------------------------
def structure(bid: str) -> dict:
    p = INDEX / f"{bid}-structure.json"
    return json.loads(p.read_text()) if p.exists() else {"nodes": [], "chapterLevel": 1}


def flat(nodes: list[dict]) -> list[dict]:
    out = []
    for n in nodes:
        out.append(n)
        out.extend(flat(n.get("children", [])))
    return out


def rollup(bid: str, per_section: int = 260, cap: int = 4000) -> str:
    st = structure(bid)
    idx = load(bid)
    lvl = st["chapterLevel"]
    nodes = flat(st["nodes"])
    chapters = [n for n in nodes if n["level"] == lvl]
    out = [f"# {bid} — {idx['title']}",
           f"_{idx['pages']} pages · {len(chapters)} chapters · rollup of every section_"]
    seen: set[str] = set()
    for ch in chapters:
        out.append(f"\n## {ch['title']} — PDF pp. {ch['start']}–{ch['end']}")
        used = 0
        kids = [k for k in flat(ch["children"]) if k["level"] <= lvl + 2] or []
        if not kids:
            kids = [ch]
        for k in kids:
            ev = section_evidence(bid, k["start"], k["end"], per_section, seen)
            line = f"- **{k['title'][:70]}** (pp.{k['start']}–{k['end']})"
            if ev:
                line += ": " + ev
            if used + len(line) > cap:
                out.append(f"- _[{len(kids) - kids.index(k)} more sections elided at cap]_")
                break
            used += len(line)
            out.append(line)
    return "\n".join(out)


def section_evidence(bid: str, start: int, end: int, cap: int,
                     seen: set[str] | None = None) -> str:
    seen = seen if seen is not None else set()
    picked: list[str] = []
    total = 0
    for p in range(start, min(end, start + 30) + 1):
        for ln in lines_of(bid, p):
            t = ln["t"].strip()
            c = ln.get("c", "body")
            if c.startswith("h") or c == "code":
                continue
            if 40 <= len(t) <= 260 and SIGNAL.search(t) and t not in seen:
                seen.add(t)
                picked.append(t)
                total += len(t)
        if total >= cap:
            break
    return (" … ".join(picked))[:cap]


if __name__ == "__main__":
    raise SystemExit(main())
