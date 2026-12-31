"""Build level-05's curriculum.json from the inventory and the lesson files.

The inventory says what *should* be taught; the lessons directory says what has
been written. This script joins them: every lesson in the plan appears in the
output, with `file` set only when a matching `<id>-*.md` exists and `written`
recording whether it does. The site rail is generated later from the written
subset, so a half-built level never advertises lessons that do not exist.

Run from the repo root:  python3 scripts/data/build-curriculum-l5.py
"""

from __future__ import annotations

import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs/level-05-data-structures"
LESSONS = DOCS / "lessons"

BOOKS = {
    "GTG": "Data Structures and Algorithms in Python (Goodrich, Tamassia, Goldwasser, 2013)",
    "TADM": "The Algorithm Design Manual, 3rd edition (Skiena, 2020)",
}


def slugify(title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.casefold()).strip("-")
    return slug[:72].rstrip("-")


def main() -> None:
    inv = json.loads((DOCS / "inventory.json").read_text())
    files = {p.name[:3]: p for p in LESSONS.glob("*.md") if re.match(r"^L\d+-", p.name)}

    units: dict[str, list[str]] = {}
    lessons = []
    for lesson in inv["curriculum"]:
        rows = [r for r in inv["rows"] if r["lesson"] == lesson["id"] and r["status"] == "taught"]
        sources: dict[str, list[dict]] = {}
        for row in rows:
            sources.setdefault(row["book"], []).append(
                {
                    "title": row["title"],
                    "printed_from": row["printed_from"],
                    "pdf_from": row["pdf_from"],
                    "pdf_to": row["pdf_to"],
                }
            )
        found = files.get(lesson["id"])
        entry = {
            "id": lesson["id"],
            "slug": slugify(lesson["title"]),
            "file": str(found.relative_to(ROOT)) if found else None,
            "title": lesson["title"],
            "unit": lesson["unit"],
            "optional": lesson.get("optional", False),
            "summary": lesson["why"],
            "written": bool(found),
            "volume": lesson["volume"],
            "sources": sources,
        }
        lessons.append(entry)
        units.setdefault(lesson["unit"], []).append(lesson["id"])

    out = {
        "generated_from": "docs/level-05-data-structures/inventory.json",
        "authoritative_source": "docs/level-05-data-structures/lessons/*.md",
        "books": {
            code: {
                "name": BOOKS[code],
                **{k: v for k, v in inv["books"][code].items() if k != "file"},
                "file": inv["books"][code]["file"],
            }
            for code in inv["books"]
        },
        "counts": {
            "planned": len(lessons),
            "written": sum(1 for lesson in lessons if lesson["written"]),
            "units": len(units),
        },
        "units": [{"name": name, "lessons": ids} for name, ids in units.items()],
        "coverage": inv["coverage"],
        "lessons": lessons,
    }
    (DOCS / "curriculum.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"planned {out['counts']['planned']}, written {out['counts']['written']}, units {out['counts']['units']}")
    for entry in lessons:
        mark = "x" if entry["written"] else " "
        print(f"  [{mark}] {entry['id']} {entry['title'][:60]}")


if __name__ == "__main__":
    main()
