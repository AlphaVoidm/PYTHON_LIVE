"""Build the level-05 (data structures) source inventory from its two books.

Everything structural is extracted from the PDFs' own outlines
(`doc.get_toc()`), so a section's page range is the book's, not a guess:

  GTG  Data Structures and Algorithms in Python, Goodrich/Tamassia/Goldwasser,
       Wiley 2013, 770 PDF pages, printed body page = PDF page - 22, front
       matter roman, printed labels read from the PDF itself.
  TADM The Algorithm Design Manual, 3rd edition, Skiena, Springer 2020,
       800 PDF pages, printed body page = PDF page - 18.

Every outline entry owns the pages from its heading up to the next heading of
the same or a higher tier. `CURRICULUM` below assigns each section number to
exactly one lesson; `DEFERRED` records the material this level deliberately
leaves to level 06; `EXCLUDED` records front and back matter. A row that is
none of those three is a hard failure, which is the machine-checked answer to
"did this level skip part of its sources?".

Run from the repo root:  python3 scripts/data/build-inventory-l5.py
"""

from __future__ import annotations

import json
import pathlib
import re
import sys

import pymupdf

ROOT = pathlib.Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs/level-05-data-structures"

BOOKS = {
    "GTG": {"path": "Data Structures/Data Structures and Algorithms in Python.pdf"},
    "TADM": {"path": "Algorithms/The Algorithm Design Manual.pdf"},
}

# --------------------------------------------------------------------------- curriculum
# One lesson: id, unit, title, why, and the section numbers it owns. A selector
# of "5" owns section 5 and every 5.x beneath it; "5.3" owns 5.3 and 5.3.x.
C = dict
CURRICULUM = [
    # ---------------------------------------------------------------- Unit 1 · Ground
    C(id="L01", unit="1 · Ground", title="The Python these books assume, read for cost",
      why="The book's own dialect of Python — names, objects, scopes, iterators — looked at through the one question this level asks: what does this cost in memory and time?",
      src=[("GTG", "1")]),
    C(id="L02", unit="1 · Ground", title="Objects, inheritance and copying: the protocol a container must honour",
      why="A container is a class with promises. Before writing one, know how attribute lookup, inheritance and shallow-vs-deep copy actually behave.",
      src=[("GTG", "2")]),
    C(id="L03", unit="1 · Ground", title="Algorithm analysis: measuring growth before claiming it",
      why="Asymptotics are a claim about how a measurement scales. Fit the curve, don't recite it.",
      src=[("GTG", "3"), ("TADM", "2")]),
    C(id="L04", unit="1 · Ground", title="Recursion: the call frame as a data structure",
      why="Every recursive algorithm builds a stack. Seeing the frame is what stops 'RecursionError: maximum recursion depth' being a mystery.",
      src=[("GTG", "4")]),
    # ---------------------------------------------------------------- Unit 2 · Contiguous storage
    C(id="L05", unit="2 · Contiguous storage", title="Python's sequences and the low-level array underneath",
      why="A list is not an array and an array is not a list. Get the two layers straight and the rest of this level's complexity claims become checkable.",
      src=[("GTG", "5.1"), ("GTG", "5.2")]),
    C(id="L06", unit="2 · Contiguous storage", title="Dynamic arrays and amortised append",
      why="Why append is O(1) 'on average' and what that average is averaging over — the level's first amortised argument, verified by counting growth events.",
      src=[("GTG", "5.3")]),
    C(id="L07", unit="2 · Contiguous storage", title="What list really costs, measured",
      why="Insert, pop, extend, index, contains: the documented big-O compared against timings on the machine you are actually using.",
      src=[("GTG", "5.4"), ("GTG", "5.5")]),
    C(id="L08", unit="2 · Contiguous storage", title="Multidimensional data and the row-major trap",
      why="Nested lists are pointers to pointers. Building a matrix the obvious way costs O(n²) memory in a way row-major arrays do not.",
      src=[("GTG", "5.6"), ("GTG", "5.7")]),
    C(id="L09", unit="2 · Contiguous storage", title="Stacks, queues and deques",
      why="The two ADTs every algorithm reaches for, the array-vs-list decisions behind them, and why Python's deque exists at all.",
      src=[("GTG", "6"), ("TADM", "3.2")]),
    # ---------------------------------------------------------------- Unit 3 · Linked storage
    C(id="L10", unit="3 · Linked storage", title="Singly linked lists: the pointer that replaces an index",
      why="One indirection changes everything about insert cost — and adds a cache miss per step that big-O hides.",
      src=[("GTG", "7.1"), ("GTG", "7.2"), ("TADM", "3.1")]),
    C(id="L11", unit="3 · Linked storage", title="Doubly linked lists and the positional list ADT",
      why="Positions as first-class objects: the interface that makes insertion O(1) without leaking node internals to the caller.",
      src=[("GTG", "7.3"), ("GTG", "7.4"), ("GTG", "7.5")]),
    C(id="L12", unit="3 · Linked storage", title="Link-based versus array-based, decided by measurement",
      why="Skiena's stripping-triangulations war story is the case where the asymptotically better structure lost; measure both instead of trusting the table.",
      src=[("GTG", "7.6"), ("GTG", "7.7"), ("GTG", "7.8"), ("TADM", "3.6")]),
    # ---------------------------------------------------------------- Unit 4 · Trees and heaps
    C(id="L13", unit="4 · Trees and heaps", title="General trees and binary trees",
      why="The vocabulary that makes every later tree chapter readable, and the two ways Python expresses a tree node.",
      src=[("GTG", "8.1"), ("GTG", "8.2"), ("GTG", "8.3")]),
    C(id="L14", unit="4 · Trees and heaps", title="Traversals: preorder, postorder, inorder, breadth-first, Euler tours",
      why="Traversal order is the algorithm. Recursive and explicit-stack versions must agree, which makes them testable against each other.",
      src=[("GTG", "8.4")]),
    C(id="L15", unit="4 · Trees and heaps", title="Expression trees: a case study in building the right structure",
      why="Parse, build, evaluate, print — a complete workflow where the tree is the program.",
      src=[("GTG", "8.5"), ("GTG", "8.6")]),
    C(id="L16", unit="4 · Trees and heaps", title="Priority queues and the heap invariant",
      why="The heap property is a partial order stored in an array; once seen, heaps stop being a trick.",
      src=[("GTG", "9.1"), ("GTG", "9.2"), ("GTG", "9.3"), ("TADM", "3.5")]),
    C(id="L17", unit="4 · Trees and heaps", title="Heaps in use: heapsort, adaptable queues and heapq",
      why="What Python's heapq gives and withholds, and what it costs to add the operations it lacks.",
      src=[("GTG", "9.4"), ("GTG", "9.5"), ("GTG", "9.6"), ("TADM", "15.2")]),
    # ---------------------------------------------------------------- Unit 5 · Maps and hashing
    C(id="L18", unit="5 · Maps and hashing", title="The map ADT and the dict contract",
      why="Every mapping you write is judged against dict: insertion order, key equality, hash-ability. Know the contract before implementing it.",
      src=[("GTG", "10.1"), ("TADM", "3.3"), ("TADM", "15.1")]),
    C(id="L19", unit="5 · Maps and hashing", title="Hash tables: chaining, open addressing and the load factor",
      why="Collisions are the whole design. Build both schemes, measure them at the same load factor, and watch the stranger's theory become your numbers.",
      src=[("GTG", "10.2"), ("TADM", "3.7")]),
    C(id="L20", unit="5 · Maps and hashing", title="Hash functions, universal hashing and Bloom filters",
      why="Why hashing is a randomised algorithm, what a bad hash does to a good table, and the structure that trades exactness for space.",
      src=[("TADM", "6.3"), ("TADM", "6.4"), ("TADM", "6.5")]),
    C(id="L21", unit="5 · Maps and hashing", title="Sorted maps, skip lists, sets and multisets",
      why="When order in the key matters, the hash table stops helping; skip lists are the randomised answer, and sets are the map specialisation everyone uses.",
      src=[("GTG", "10.3"), ("GTG", "10.4"), ("GTG", "10.5"), ("GTG", "10.6"), ("TADM", "15.5")]),
    # ---------------------------------------------------------------- Unit 6 · Search trees
    C(id="L22", unit="6 · Search trees", title="Binary search trees",
      why="The structure with the best average case and the worst worst case: insert ordered keys and watch it degenerate to a list.",
      src=[("GTG", "11.1"), ("TADM", "3.4")]),
    C(id="L23", unit="6 · Search trees", title="AVL trees and the rotation that keeps the promise",
      why="Height balance restored locally: rotations, the four cases, and a test that the invariant survives a random workload.",
      src=[("GTG", "11.2"), ("GTG", "11.3")]),
    C(id="L24", unit="6 · Search trees", title="Splay trees and amortised cost",
      why="A tree with no balance condition at all that is still competitive — the second amortised argument of the level, and a contrast with AVL.",
      src=[("GTG", "11.4")]),
    C(id="L25", unit="6 · Search trees", title="(2,4) trees and red-black trees",
      why="Multi-way nodes, then the binary encoding of the same idea — the structure behind Python's own sorted containers in other languages.",
      src=[("GTG", "11.5"), ("GTG", "11.6"), ("GTG", "11.7")]),
    # ---------------------------------------------------------------- Unit 7 · Text, graphs, memory
    C(id="L26", unit="7 · Text, graphs, memory", title="Tries, suffix trees and text structures",
      why="Keyed by prefix rather than by hash: the structures that make autocomplete and substring search cheap.",
      src=[("GTG", "13.5"), ("TADM", "3.9"), ("TADM", "15.3")]),
    C(id="L27", unit="7 · Text, graphs, memory", title="Graphs as data: adjacency lists versus matrices",
      why="Representation decides which algorithms are even expressible. Measure memory per edge for both before writing any traversal.",
      src=[("GTG", "14.1"), ("GTG", "14.2"), ("TADM", "3.8"), ("TADM", "15.4")]),
    C(id="L28", unit="7 · Text, graphs, memory", title="Reference counts, cycles and fragmentation",
      why="Python's memory management is part of the data-structure story: what a container actually holds, when it is freed, and why cycles need a collector.",
      src=[("GTG", "15.1")]),
    C(id="L29", unit="7 · Text, graphs, memory", title="Memory hierarchies, caching and B-trees",
      why="Past a certain size the constant factor is the algorithm. Block-oriented structures exist because RAM is not uniform.",
      src=[("GTG", "15.2"), ("GTG", "15.3"), ("GTG", "15.4"), ("TADM", "15.6")]),
    # ---------------------------------------------------------------- Unit 8 · Decide and measure
    C(id="L30", unit="8 · Decide and measure", title="Choosing the container: the decision map",
      why="The level's payoff, and the roadmap's stated point: picking the wrong container is the most common performance bug. One map, every structure on it, each edge backed by a measurement from an earlier lesson.",
      src=[("GTG", "7.7"), ("TADM", "3.10"), ("TADM", "15.5")]),
    C(id="L31", unit="8 · Decide and measure", title="The benchmark project: five containers, one workload",
      why="The level's project: list, dict, set, heap and a purpose-built structure raced on a real workload, with the profile and the decision written up.",
      src=[("GTG", "15.5")]),
]

# Material these books contain that belongs to level 06 (algorithms), not here.
DEFERRED = [
    ("GTG", "12", "Sorting and selection: merge-sort, quick-sort, the comparison lower bound"),
    ("GTG", "13.1", "Digitised-text statistics: motivation for level 06's string algorithms"),
    ("GTG", "13.2", "Pattern-matching algorithms: brute force, Boyer-Moore, KMP"),
    ("GTG", "13.3", "Dynamic programming"),
    ("GTG", "13.4", "Text compression and the greedy method"),
    ("GTG", "13.6", "Exercises for the text chapter"),
    ("GTG", "14.3", "Graph traversals: DFS, BFS and their applications"),
    ("GTG", "14.4", "Transitive closure"),
    ("GTG", "14.5", "Directed acyclic graphs and topological order"),
    ("GTG", "14.6", "Shortest paths"),
    ("GTG", "14.7", "Minimum spanning trees"),
    ("GTG", "14.8", "Exercises for the graph chapter"),
    ("TADM", "1", "Introduction to algorithm design: correctness, induction, modelling"),
    ("TADM", "4", "Sorting"),
    ("TADM", "5", "Divide and conquer"),
    ("TADM", "6.1", "Probability review"),
    ("TADM", "6.2", "Balls and bins"),
    ("TADM", "6.6", "Minwise hashing"),
    ("TADM", "6.7", "Efficient string matching"),
    ("TADM", "6.8", "Primality testing"),
    ("TADM", "6.9", "War story: giving Knuth the middle initial"),
    ("TADM", "6.10", "Where random numbers come from"),
    ("TADM", "6.11", "Exercises for the hashing chapter"),
    ("TADM", "7", "Graph traversal"),
    ("TADM", "8", "Weighted graph algorithms"),
    ("TADM", "9", "Combinatorial search"),
    ("TADM", "10", "Dynamic programming"),
    ("TADM", "11", "NP-completeness"),
    ("TADM", "12", "Dealing with hard problems"),
    ("TADM", "13", "How to design algorithms"),
    ("TADM", "16", "Catalog: numerical problems"),
    ("TADM", "17", "Catalog: combinatorial problems"),
    ("TADM", "18", "Catalog: polynomial-time graph problems"),
    ("TADM", "19", "Catalog: NP-hard graph problems"),
    ("TADM", "20", "Catalog: computational geometry"),
    ("TADM", "21", "Catalog: set and string problems"),
    ("TADM", "22", "Catalog: algorithmic resources"),
]

EXCLUDED = {
    "Cover": "cover.",
    "Title Page": "front matter.",
    "Copyright Page": "front matter.",
    "Preface": "front matter; the level's framing is written in L01 instead.",
    "Contents": "table of contents.",
    "Bibliography": "reference list, not teaching text.",
    "Index": "index.",
    "A Character Strings in Python": "string methods are Python reference, used on demand rather than taught here.",
    "B Useful Mathematical Facts": "mathematical reference consulted on demand.",
    "To the Reader": "front matter.",
    "To the Instructor": "front matter.",
    "Acknowledgments": "front matter.",
    "Caveat": "front matter.",
    "Part I Practical Algorithm Design": "divider.",
    "Part II The Hitchhiker's Guide to Algorithms": "divider.",
}

TIERS = ("part", "chapter", "section", "subsection")
RANK = {t: i for i, t in enumerate(TIERS)}

NUMBERED = re.compile(r"^(\d+(?:\.\d+)*)\b")


def tier_of(title: str, level: int) -> str:
    """Classify an outline entry, since the two books nest differently."""
    if title.startswith("Part "):
        return "part"
    if title.startswith("Chapter "):
        return "chapter"
    m = NUMBERED.match(title)
    if m:
        depth = m.group(1).count(".")
        return ("chapter", "section", "subsection")[min(depth, 2)]
    return "section" if level >= 2 else "chapter"


def number_of(title: str) -> str | None:
    """The section number an outline entry is keyed by, e.g. '5.3' or '3'."""
    if title.startswith("Chapter "):
        m = re.match(r"^Chapter (\d+)", title)
        return m.group(1) if m else None
    m = NUMBERED.match(title)
    return m.group(1) if m else None


def outline(code: str) -> list[dict]:
    doc = pymupdf.open(ROOT / BOOKS[code]["path"])
    rows = []
    for level, title, page in doc.get_toc():
        rows.append(
            {
                "book": code,
                "tier": tier_of(title, level),
                "title": title.replace("\u000e", "ffi").strip(),
                "number": number_of(title),
                "page": page,
            }
        )
    return rows


def spans(rows: list[dict]) -> dict[int, int]:
    """Each row's last page: the page before the next heading of same or higher tier."""
    out: dict[int, int] = {}
    for i, row in enumerate(rows):
        last = None
        for nxt in rows[i + 1:]:
            if nxt["tier"] == "part" and row["tier"] != "part":
                last = nxt["page"] - 1
                break
            if nxt["page"] >= row["page"] and RANK[nxt["tier"]] <= RANK[row["tier"]]:
                last = nxt["page"] - 1
                break
        last = last if last is not None else rows[-1]["page"]
        out[i] = max(last, row["page"])
    return out


PAGE_STATS: dict[str, dict[int, tuple[int, int, int, int]]] = {}


def page_stats(code: str) -> dict[int, tuple[int, int, int, int]]:
    """Per-page (chars, shell commands, figure refs, images) counted once per book."""
    if code not in PAGE_STATS:
        doc = pymupdf.open(ROOT / BOOKS[code]["path"])
        stats = {}
        for p in range(doc.page_count):
            text = doc[p].get_text("text")
            stats[p + 1] = (
                len(text),
                len(re.findall(r"^\$ ", text, re.M)),
                len(re.findall(r"Figure \d", text)),
                len(doc[p].get_images(full=True)),
            )
        PAGE_STATS[code] = stats
    return PAGE_STATS[code]


def metrics(code: str, a: int, b: int) -> dict:
    stats = page_stats(code)
    chars = commands = figrefs = images = 0
    for p in range(a, b + 1):
        c, k, f, i = stats[p]
        chars += c
        commands += k
        figrefs += f
        images += i
    return {"chars": chars, "commands": commands, "figrefs": figrefs, "images": images}


def covers(number: str | None, selector: str) -> bool:
    if number is None:
        return False
    return number == selector or number.startswith(selector + ".")


def main() -> None:
    failures: list[str] = []
    all_rows: list[dict] = []
    meta: dict[str, dict] = {}

    for code in BOOKS:
        rows = outline(code)
        ends = spans(rows)
        doc = pymupdf.open(ROOT / BOOKS[code]["path"])
        first_arabic = next(
            (i + 1 for i in range(doc.page_count) if (doc[i].get_label() or "").isdigit()), None
        )
        meta[code] = {
            "file": BOOKS[code]["path"],
            "pages": doc.page_count,
            "printed_offset": (first_arabic - 1) if first_arabic else 0,
            "chapters": len([r for r in rows if r["tier"] == "chapter"]),
            "sections": len([r for r in rows if r["tier"] == "section"]),
            "subsections": len([r for r in rows if r["tier"] == "subsection"]),
            "cited_by": "printed page",
        }
        for i, row in enumerate(rows):
            a, b = row["page"], ends[i]
            label = doc[a - 1].get_label() or None
            entry = {
                "book": code,
                "tier": row["tier"],
                "title": row["title"],
                "number": row["number"],
                "pdf_from": a,
                "pdf_to": b,
                "printed_from": label,
                "lesson": None,
                "status": None,
                "reason": None,
            }
            entry.update(metrics(code, a, b))
            entry["first"] = " ".join(doc[a - 1].get_text("text").split())[:60]
            all_rows.append(entry)

    # pass 1: section and subsection rows take their lesson from the map.
    # pass 2: chapter and part rows inherit from the rows beneath them, so a
    # chapter's intro pages land in the first lesson that teaches its content
    # instead of disappearing as a divider.
    leaves = [r for r in all_rows if r["tier"] in ("section", "subsection")]
    heads = [r for r in all_rows if r["tier"] in ("chapter", "part")]
    for row in leaves:
        for lesson in CURRICULUM:
            if any(row["book"] == code and covers(row["number"], sel) for code, sel in lesson["src"]):
                row["lesson"] = lesson["id"]
                row["status"] = "taught"
                break
        else:
            if row["title"] in EXCLUDED or row["number"] is None and row["tier"] in ("part", "chapter"):
                row["status"] = "excluded"
                row["reason"] = EXCLUDED.get(row["title"], "front/back matter or divider.")
                continue
            for code, sel, reason in DEFERRED:
                if row["book"] == code and covers(row["number"], sel):
                    row["status"] = "deferred"
                    row["lesson"] = "L06"
                    row["reason"] = reason
                    break
            else:
                row["status"] = "unassigned"
                failures.append(f"{row['book']} p.{row['pdf_from']} {row['title']!r} ({row['number']})")

    order = {lesson["id"]: i for i, lesson in enumerate(CURRICULUM)}
    for row in heads:
        if row["title"] in EXCLUDED:
            row["status"] = "excluded"
            row["reason"] = EXCLUDED[row["title"]]
            continue
        children = [
            r for r in leaves
            if r["book"] == row["book"] and row["number"] and covers(r["number"], row["number"])
        ]
        taught = [r for r in children if r["status"] == "taught"]
        if taught:
            row["lesson"] = min((r["lesson"] for r in taught), key=lambda i: order[i])
            row["status"] = "taught"
            continue
        if any(r["status"] == "deferred" for r in children):
            row["status"] = "deferred"
            row["lesson"] = "L06"
            row["reason"] = "chapter whose sections all belong to level 06."
            continue
        if children:
            row["status"] = "excluded"
            row["reason"] = "divider: its sections are assigned individually."
            continue
        row["status"] = "excluded"
        row["reason"] = "divider or reference section with no sections of its own."

    # volume per lesson
    for lesson in CURRICULUM:
        mine = [
            r
            for r in all_rows
            if r["lesson"] == lesson["id"]
            and r["status"] == "taught"
            and r["tier"] in ("section", "subsection")
        ]
        lesson["optional"] = False
        pages = {
            code: {p for r in mine if r["book"] == code for p in range(r["pdf_from"], r["pdf_to"] + 1)}
            for code in BOOKS
        }
        vol = {"pages_gtg": len(pages["GTG"]), "pages_tadm": len(pages["TADM"]),
               "chars": 0, "commands": 0, "figrefs": 0, "images": 0}
        for code, ps in pages.items():
            stats = page_stats(code)
            for p in ps:
                c, k, f, i = stats[p]
                vol["chars"] += c
                vol["commands"] += k
                vol["figrefs"] += f
                vol["images"] += i
        lesson["volume"] = vol

    priority = {"taught": 0, "deferred": 1, "excluded": 2}

    def buckets(code: str) -> dict[str, int]:
        """Every page in exactly one bucket: the highest-priority status covering it.

        Chapter dividers span pages their sections also cover, so counting rows
        would double count; a part divider must not swallow the chapters inside
        it either.
        """
        owner: dict[int, str] = {}
        for r in all_rows:
            if r["book"] != code:
                continue
            for p in range(r["pdf_from"], r["pdf_to"] + 1):
                if p not in owner or priority[r["status"]] < priority[owner[p]]:
                    owner[p] = r["status"]
        totals = {"assigned": 0, "deferred": 0, "excluded": 0}
        for status in owner.values():
            totals["assigned" if status == "taught" else status] += 1
        totals["unowned"] = page_stats(code).__len__() - len(owner)
        return totals

    coverage = {
        "pages": {code: buckets(code) for code in BOOKS},
        "unassigned": len(failures),
    }

    out = {
        "_note": "Generated by scripts/data/build-inventory-l5.py from the two books' outlines and the curriculum map in that script. Do not edit by hand.",
        "books": meta,
        "curriculum": CURRICULUM,
        "rows": all_rows,
        "unassigned": failures,
        "coverage": coverage,
    }
    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / "inventory.json").write_text(json.dumps(out, indent=1) + "\n")

    print(f"rows: {len(all_rows)}")
    for code in BOOKS:
        c = coverage["pages"][code]
        print(
            f"  {code}: {c['assigned']} taught, {c['deferred']} deferred to L06, "
            f"{c['excluded']} front/back matter, {c['unowned']} outside every outline entry"
        )
    print(f"lessons: {len(CURRICULUM)}")
    for lesson in CURRICULUM:
        v = lesson["volume"]
        print(f"  {lesson['id']} {lesson['title'][:58]:58} GTG {v['pages_gtg']:3} TADM {v['pages_tadm']:3} pages")
    if failures:
        print(f"\nUNASSIGNED {len(failures)}:")
        for f in failures[:25]:
            print("  ", f)
        sys.exit(1)
    print("\nevery outline entry is taught, deferred or excluded")


if __name__ == "__main__":
    main()
