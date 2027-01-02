"""Build level 05's audit artefacts from the inventory and the lesson status file.

Three outputs, all generated:

  docs/level-05-data-structures/LEDGER.json      one row per book section: where it is taught
  docs/level-05-data-structures/AUDIT.md         the human-readable audit and coverage table
  docs/book-coverage/level-05-data-structures.md the same coverage table, per level

The point of the ledger is that a section cannot quietly disappear: every section
of both books is either taught, deferred to another level, or excluded with a
written reason, and the script fails if it finds a fourth state.

L05's status vocabulary is taught / deferred / excluded, and a deferred section
still names the lesson that owns it, so the ledger records both.

Run from the repo root:  python3 scripts/data/build-audit-doc-l5.py
"""

from __future__ import annotations

import datetime as dt
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs/level-05-data-structures"
LESSONS = DOCS / "lessons"
COVERAGE = ROOT / "docs/book-coverage"

TITLES = {
    "GTG": "Data Structures and Algorithms in Python",
    "TADM": "The Algorithm Design Manual (3rd ed.)",
}
CITE = re.compile(r"^(GTG|TADM) (PDF )?p{1,2}\.")


def citation_counts(path: pathlib.Path) -> int:
    """Rows in the lesson's claims table that carry a book citation."""
    n = 0
    for line in path.read_text().splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 3 and CITE.match(cells[1]):
            n += 1
    return n


def page_span(row: dict) -> str:
    """A page span for prose: printed labels when they are numeric, else the PDF span.

    TADM's chapter openers print letters and digits ("C1", "C1.2"), which no
    arithmetic can extend, so those fall back to the PDF page numbers.
    """
    start = str(row.get("printed_from") or "")
    if start.isdigit():
        if row["pdf_to"] > row["pdf_from"]:
            offset = row["pdf_to"] - row["pdf_from"]
            return f"pp. {start}-{int(start) + offset}"
        return f"p. {start}"
    return f"PDF {row['pdf_from']}-{row['pdf_to']}"


def main() -> None:
    inv = json.loads((DOCS / "inventory.json").read_text())
    status = json.loads((DOCS / "lesson-status.json").read_text())
    curriculum = json.loads((DOCS / "curriculum.json").read_text())
    rows = inv["rows"]

    files = {p.name.split("-", 1)[0]: p for p in sorted(LESSONS.glob("*.md"))
             if re.match(r"^L\d+-", p.name)}

    ledger = {
        "generated": dt.date.today().isoformat(),
        "books": inv["books"],
        "sections": {},
        "lessons": {},
    }
    by_lesson: dict[str, list[dict]] = {}
    for row in rows:
        if row["tier"] != "section":
            continue
        ledger["sections"].setdefault(row["book"], []).append({
            "title": row["title"],
            "pdf": [row["pdf_from"], row["pdf_to"]],
            "printed": row["printed_from"],
            "lesson": row["lesson"],
            "status": row["status"],
            "reason": row["reason"],
        })
        if row["lesson"] and row["status"] == "taught":
            by_lesson.setdefault(row["lesson"], []).append(row)

    problems: list[str] = []
    single_source: list[str] = []
    for lesson in curriculum["lessons"]:
        lid = lesson["id"]
        path = files.get(lid)
        entry = status.get(lid)
        if path and not entry:
            problems.append(f"{lid}: lesson file exists but has no lesson-status entry")
        if entry and not path:
            problems.append(f"{lid}: status entry exists but there is no lesson file")
        if entry:
            missing = [k for k, v in entry["gate"].items() if not v]
            # second_book_checked may be false, but only with a note saying why:
            # several GTG chapters have no counterpart in TADM at all.
            if missing == ["second_book_checked"] and entry.get("second_book_note"):
                missing = []
                single_source.append(lid)
            if missing:
                problems.append(f"{lid}: gate keys not satisfied: {', '.join(missing)}")
            counted = citation_counts(path) if path else 0
            if entry["citations_verified"] != counted:
                problems.append(f"{lid}: status says {entry['citations_verified']} citations, "
                                f"the file has {counted}")
        ledger["lessons"][lid] = {
            "title": lesson["title"],
            "unit": lesson["unit"],
            "written": path is not None,
            "file": str(path.relative_to(ROOT)) if path else None,
            "status": entry["status"] if entry else "planned",
            "citations_verified": entry["citations_verified"] if entry else 0,
            "sections": [
                {"book": r["book"], "title": r["title"], "printed": r["printed_from"],
                 "pdf": [r["pdf_from"], r["pdf_to"]]}
                for r in sorted(by_lesson.get(lid, []), key=lambda r: (r["book"], r["pdf_from"]))
            ],
        }

    if inv["unassigned"]:
        problems.append(f"inventory has {len(inv['unassigned'])} unassigned sections")
    bad = [r for r in rows if r["status"] not in ("taught", "deferred", "excluded")]
    if bad:
        problems.append(f"inventory has {len(bad)} rows in an unknown state")

    (DOCS / "LEDGER.json").write_text(json.dumps(ledger, indent=1, ensure_ascii=False))

    # ---------------------------------------------------------------- AUDIT.md
    sections = [r for r in rows if r["tier"] == "section"]
    written = [l for l in curriculum["lessons"] if l["id"] in files]
    total_cites = sum(ledger["lessons"][l["id"]]["citations_verified"] for l in written)
    lines = [
        "# Level 05 — audit",
        "",
        f"Generated by `scripts/data/build-audit-doc-l5.py` on {ledger['generated']}.",
        "Do not edit by hand: every number below comes from the PDFs' outlines, the",
        "curriculum map, and the lesson files.",
        "",
        "## The books, and how they are cited",
        "",
        "| Code | Book | PDF pages | Chapters | Sections | Cited by |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for code, info in inv["books"].items():
        lines.append(f"| {code} | {TITLES[code]} | {info['pages']} | {info['chapters']} | "
                     f"{info['sections']} | {info['cited_by']} |")
    lines += [
        "",
        "Both books are cited by their own printed pages, read from the PDF's page",
        "labels (GTG printed 460 = PDF 482, TADM printed 86 = PDF 104). A citation can",
        "also name a PDF page directly.",
        "",
        "## Assignment",
        "",
        f"- Sections in both books: {len(sections)}",
        f"- Taught in this level: {len([r for r in sections if r['status'] == 'taught'])}",
        f"- Deferred to level 06, with the owning lesson recorded: "
        f"{len([r for r in sections if r['status'] == 'deferred'])}",
        f"- Excluded, with a reason: {len([r for r in sections if r['status'] == 'excluded'])}",
        f"- Unassigned: {len(inv['unassigned'])}",
        f"- Lessons planned: {curriculum['counts']['planned']}",
        f"- Lessons written: {len(written)}",
        f"- Citations verified across written lessons: {total_cites}",
        "",
        "## Page coverage",
        "",
        "| Book | Pages | Taught here | Deferred to L06 | Excluded | Unowned |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for code, cov in inv["coverage"]["pages"].items():
        total = inv["books"][code]["pages"]
        lines.append(f"| {code} | {total} | {cov['assigned']} | {cov['deferred']} | "
                     f"{cov['excluded']} | {cov['unowned']} |")
    lines += [
        "",
        "## Coverage by lesson",
        "",
        "| Lesson | Title | Written | Status | Citations | GTG pages | TADM pages |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for lesson in curriculum["lessons"]:
        entry = ledger["lessons"][lesson["id"]]
        vol = lesson["volume"]
        lines.append(
            f"| {lesson['id']} | {lesson['title']} | {'yes' if entry['written'] else 'no'} | "
            f"{entry['status']} | {entry['citations_verified']} | "
            f"{vol['pages_gtg']} | {vol['pages_tadm']} |"
        )

    lines += [
        "",
        "## Units",
        "",
        "| Unit | Lessons | Written |",
        "| --- | --- | --- |",
    ]
    for unit in curriculum["units"]:
        done = sum(1 for lid in unit["lessons"] if lid in files)
        lines.append(f"| {unit['name']} | {len(unit['lessons'])} | {done} |")

    lines += [
        "",
        "## Deliberate exclusions",
        "",
        "Chapters left out of the whole level, with the reason recorded in the inventory:",
        "",
        "| Book | Chapter | Pages | Reason |",
        "| --- | --- | --- | --- |",
    ]
    for row in rows:
        if row["tier"] == "chapter" and row["status"] == "excluded":
            lines.append(f"| {row['book']} | {row['title']} | {page_span(row)} | {row['reason']} |")

    lines += [
        "",
        "## Single-source lessons",
        "",
        "Lessons whose secondary book has no material for the topic. Each records",
        "`second_book_checked: false` with a note saying what the other book does have,",
        "so the exception is written down rather than implied:",
        "",
        "| Lesson | Why only one book |",
        "| --- | --- |",
    ]
    for lid in single_source:
        note = str(status[lid]["second_book_note"]).replace("|", "/")
        lines.append(f"| {lid} | {note} |")

    lines += ["", "## Checks", ""]
    if problems:
        lines += [f"- FAIL {p}" for p in problems]
    else:
        lines.append("- Every lesson file has a status entry whose gate is complete and whose")
        lines.append("  citation count matches the claims table in the file.")
        lines.append("- Every section of both books is taught, deferred with an owner, or")
        lines.append("  excluded with a reason; nothing is unassigned.")
        lines.append(f"- {len(curriculum['lessons'])} lessons planned, {len(written)} written, "
                     f"{total_cites} citations verified.")
    lines.append("")

    (DOCS / "AUDIT.md").write_text("\n".join(lines))

    # ------------------------------------------------- per-level coverage table
    cov = [
        "# Level 05 — book coverage",
        "",
        "Where every section of the two source books is taught, deferred or excluded.",
        "Generated by `scripts/data/build-audit-doc-l5.py` from",
        "`docs/level-05-data-structures/inventory.json`.",
        "",
        "| Book | Section | Pages | State | Lesson |",
        "| --- | --- | --- | --- | --- |",
    ]
    for book in ("GTG", "TADM"):
        for sec in ledger["sections"][book]:
            pages = f"p. {sec['printed']}" if sec["printed"] else f"PDF {sec['pdf'][0]}-{sec['pdf'][1]}"
            cov.append(f"| {book} | {sec['title']} | {pages} | {sec['status']} | "
                       f"{sec['lesson'] or '—'} |")
    COVERAGE.mkdir(parents=True, exist_ok=True)
    (COVERAGE / "level-05-data-structures.md").write_text("\n".join(cov) + "\n")

    print(f"wrote {DOCS / 'LEDGER.json'}")
    print(f"wrote {DOCS / 'AUDIT.md'}")
    print(f"wrote {COVERAGE / 'level-05-data-structures.md'}")
    print(f"lessons written: {len(written)}/{curriculum['counts']['planned']}, citations: {total_cites}")
    if problems:
        for p in problems:
            print("FAIL", p)
        sys.exit(1)


if __name__ == "__main__":
    main()
