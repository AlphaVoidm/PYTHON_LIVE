"""Build the level-04 source inventory from the two data-analysis books.

Everything structural here is extracted from the PDFs' own outlines
(`page.get_toc()`), so a section's page range is the book's, not a guess:

  PDA = Python for Data Analysis, 3rd edition (Wes McKinney, 582 PDF pages,
        printed body page = PDF page - 18, front matter roman; the printed
        labels are read from the PDF itself)
  PCB = Pandas Cookbook (William Ayd & Matthew Harrison, 405 PDF pages,
        printed body page = PDF page - 19, front matter roman)

Every outline entry owns the pages from its heading up to the next heading of the
same or a higher tier. The curriculum map below assigns each section to exactly
one lesson, or records why a whole chapter is not taught, so the ledger has one
row per outline entry and an unassigned section is a hard failure. That is the
machine-checked answer to "did this level skip part of its sources?".

Run from the repo root:  python3 scripts/data/build-inventory.py
"""

from __future__ import annotations

import json
import pathlib
import re
import sys

import pymupdf

ROOT = pathlib.Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs/level-04-data-analysis"

BOOKS = {
    "PDA": {"path": "Data Analysis/Python-for-Data-Analysis.pdf", "printed_offset": 18},
    "PCB": {"path": "Data Analysis/Pandas Cookbook -- William Ayd Matthew Harrison.pdf", "printed_offset": 19},
}

# --------------------------------------------------------------------------- curriculum
# One lesson: id, unit, title, why, and the sections it owns, as
# (book, chapter substring, section substring). An empty section substring owns
# every section of that chapter. Chapter substrings must be unique in the book.
C = dict
CURRICULUM = [
    # ---------------------------------------------------------------- Unit 1 · Foundations
    C(id="L01", unit="1 · Foundations", title="What data analysis is, and how this level works",
      why="The workflow every later lesson follows — load, inspect, clean, reshape, aggregate, model, report — and why pandas exists at all.",
      src=[("PDA", "Chapter 1.", ""),
           ("PCB", "Chapter 1:", "Importing pandas")]),
    C(id="L02", unit="1 · Foundations", title="IPython, Jupyter and the Python the books assume",
      why="The interactive loop the books are written in, plus the language features data code leans on every day.",
      src=[("PDA", "Chapter 2.", "The Python Interpreter"),
           ("PDA", "Chapter 2.", "IPython Basics"),
           ("PDA", "Chapter 2.", "Python Language Basics"),
           ("PDA", "Chapter 2.", "Conclusion")]),
    C(id="L03", unit="1 · Foundations", title="Built-in data structures: tuples, lists, dicts, sets",
      why="A DataFrame is built out of these; knowing their costs and semantics explains pandas' behaviour.",
      src=[("PDA", "Chapter 3.", "Data Structures and Sequences")]),
    C(id="L04", unit="1 · Foundations", title="Functions, files and the operating system",
      why="The function shapes that map, apply and agg demand, and the file system the data arrives from.",
      src=[("PDA", "Chapter 3.", "Functions"),
           ("PDA", "Chapter 3.", "Files and the Operating System"),
           ("PDA", "Chapter 3.", "Conclusion")]),

    # ---------------------------------------------------------------- Unit 2 · NumPy
    C(id="L05", unit="2 · NumPy", title="The ndarray: shape, dtype, and vectorised arithmetic",
      why="pandas columns are ndarrays; the dtype and the shape explain every later performance and correctness surprise.",
      src=[("PDA", "Chapter 4.", "4.1")]),
    C(id="L06", unit="2 · NumPy", title="Randomness, ufuncs and array-oriented thinking",
      why="Replace loops with whole-array expressions, and generate reproducible random data to test with.",
      src=[("PDA", "Chapter 4.", "Pseudorandom"),
           ("PDA", "Chapter 4.", "Universal Functions"),
           ("PDA", "Chapter 4.", "Array-Oriented Programming")]),
    C(id="L07", unit="2 · NumPy", title="Array files, linear algebra, and a random walk",
      why="Getting arrays to and from disk, the algebra pandas hides, and a simulation that shows why vectorising pays.",
      src=[("PDA", "Chapter 4.", "File Input and Output"),
           ("PDA", "Chapter 4.", "Linear Algebra"),
           ("PDA", "Chapter 4.", "Random Walks"),
           ("PDA", "Chapter 4.", "Conclusion")]),

    # ---------------------------------------------------------------- Unit 3 · pandas core
    C(id="L08", unit="3 · pandas core", title="Series and DataFrame: the three objects",
      why="Series, DataFrame and Index, built by hand and by pandas, and what each one actually is.",
      src=[("PDA", "Chapter 5.", "5.1"),
           ("PCB", "Chapter 1:", "Series"),
           ("PCB", "Chapter 1:", "DataFrame"),
           ("PCB", "Chapter 1:", "Index")]),
    C(id="L09", unit="3 · pandas core", title="Selection and assignment: loc, iloc, masks and filter",
      why="The one skill that causes the most silent bugs: which rows and columns an expression really returns, and whether it is a view.",
      src=[("PDA", "Chapter 5.", "5.2"),
           ("PCB", "Chapter 2:", "Basic selection from a"),
           ("PCB", "Chapter 2:", "Position-based"),
           ("PCB", "Chapter 2:", "Label-based"),
           ("PCB", "Chapter 2:", "Mixing position-based"),
           ("PCB", "Chapter 2:", "DataFrame.filter"),
           ("PCB", "Chapter 2:", "Selection by data type"),
           ("PCB", "Chapter 2:", "Boolean arrays"),
           ("PCB", "Chapter 2:", "Item assignment"),
           ("PCB", "Chapter 2:", "DataFrame column assignment")]),
    C(id="L10", unit="3 · pandas core", title="Summarising a column: describe, counts, correlation",
      why="What a single number about a column means, which ones are robust, and how to ask a DataFrame 'what is in you?'",
      src=[("PDA", "Chapter 5.", "Summarizing"),
           ("PDA", "Chapter 5.", "5.4")]),

    # ---------------------------------------------------------------- Unit 4 · Types
    C(id="L11", unit="4 · Types", title="Data types: numpy dtypes, nullable types, Arrow, strings",
      why="dtype=object is the root of most slowness and half the bugs; pandas 3's type system is the fix.",
      src=[("PDA", "Chapter 7.", "Extension Data Types"),
           ("PCB", "Chapter 3:", "Integral types"),
           ("PCB", "Chapter 3:", "Floating point types"),
           ("PCB", "Chapter 3:", "Boolean types"),
           ("PCB", "Chapter 3:", "String types"),
           ("PCB", "Chapter 3:", "NumPy type system"),
           ("PCB", "Chapter 3:", "PyArrow List types"),
           ("PCB", "Chapter 3:", "PyArrow decimal types")]),
    C(id="L12", unit="4 · Types", title="Missing data: NaN, NA, NaT and what to do about them",
      why="Three different nothings, three different behaviours, and the difference between dropping and lying.",
      src=[("PDA", "Chapter 7.", "Handling Missing Data"),
           ("PCB", "Chapter 3:", "Missing value handling")]),
    C(id="L13", unit="4 · Types", title="Categorical data",
      why="Strings repeated a million times are a dictionary waiting to happen.",
      src=[("PDA", "Chapter 7.", "Categorical Data"),
           ("PCB", "Chapter 3:", "Categorical types")]),
    C(id="L14", unit="4 · Types", title="Time types: Timestamp, Timedelta, DateOffset",
      why="The three temporal types, what each resolves, and the arithmetic that is legal between them.",
      src=[("PDA", "Chapter 11.", "Date and Time Data Types"),
           ("PCB", "Chapter 3:", "Temporal")]),

    # ---------------------------------------------------------------- Unit 5 · Data in and out
    C(id="L15", unit="5 · Data in and out", title="Text and CSV: reading it without lying to yourself",
      why="dtype inference, NA sentinels, thousands separators and chunking — the four ways a CSV lies.",
      src=[("PDA", "Chapter 6.", "Reading and Writing Data in Text Format"),
           ("PCB", "Chapter 4:", "CSV")]),
    C(id="L16", unit="5 · Data in and out", title="Spreadsheets, JSON and HTML tables",
      why="The three formats data actually arrives in from other people, and the bookkeeping they demand.",
      src=[("PCB", "Chapter 4:", "Microsoft Excel"),
           ("PCB", "Chapter 4:", "JSON"),
           ("PCB", "Chapter 4:", "HTML")]),
    C(id="L17", unit="5 · Data in and out", title="Binary formats: pickle, HDF5, Parquet and Arrow",
      why="Why a columnar file beats a CSV, what pickle costs you, and how to keep dtypes across a round trip.",
      src=[("PDA", "Chapter 6.", "Binary Data Formats"),
           ("PCB", "Chapter 4:", "Pickle"),
           ("PCB", "Chapter 4:", "Apache Parquet"),
           ("PCB", "Chapter 4:", "Third-party I/O libraries")]),
    C(id="L18", unit="5 · Data in and out", title="Web APIs and SQL databases",
      why="Data that lives behind HTTP or a database, and the pandas calls that pull it into a DataFrame.",
      src=[("PDA", "Chapter 6.", "Interacting with Web APIs"),
           ("PDA", "Chapter 6.", "Interacting with Databases"),
           ("PDA", "Chapter 6.", "6.5"),
           ("PCB", "Chapter 4:", "SQL")]),

    # ---------------------------------------------------------------- Unit 6 · Cleaning
    C(id="L19", unit="6 · Cleaning", title="Transforming columns: map, replace, binning, dummies",
      why="Turning messy values into analysable ones without a Python loop, and without changing the original by accident.",
      src=[("PDA", "Chapter 7.", "Data Transformation"),
           ("PCB", "Chapter 5:", "Basic pd.Series arithmetic"),
           ("PCB", "Chapter 5:", "Basic pd.DataFrame arithmetic"),
           ("PCB", "Chapter 5:", "Aggregations"),
           ("PCB", "Chapter 5:", "Transformations"),
           ("PCB", "Chapter 5:", "Map"),
           ("PCB", "Chapter 5:", "Apply"),
           ("PCB", "Chapter 5:", "Summary statistics"),
           ("PCB", "Chapter 5:", "Binning algorithms"),
           ("PCB", "Chapter 5:", "One-hot encoding"),
           ("PCB", "Chapter 5:", "Chaining with .pipe")]),
    C(id="L20", unit="6 · Cleaning", title="String manipulation with .str",
      why="Text is data: splitting, extracting, regex and the vectorised string methods that keep it fast.",
      src=[("PDA", "Chapter 7.", "String Manipulation"),
           ("PDA", "Chapter 7.", "7.6")]),

    # ---------------------------------------------------------------- Unit 7 · Wrangling
    C(id="L21", unit="7 · Wrangling", title="Hierarchical indexing: MultiIndex",
      why="Two-level indexes, how to select into them, and when they save you a merge.",
      src=[("PDA", "Chapter 8.", "Hierarchical Indexing"),
           ("PCB", "Chapter 2:", "Selection with a MultiIndex")]),
    C(id="L22", unit="7 · Wrangling", title="Merging and joining datasets",
      why="The database join, its how= modes, its key pathologies, and its suffixes.",
      src=[("PDA", "Chapter 8.", "Combining and Merging"),
           ("PCB", "Chapter 7:", "Merging DataFrames"),
           ("PCB", "Chapter 7:", "Joining DataFrames")]),
    C(id="L23", unit="7 · Wrangling", title="Concat, stack, melt, pivot and explode",
      why="Long versus wide is the single most common reshaping question, and pandas gives you six answers.",
      src=[("PDA", "Chapter 8.", "Reshaping and Pivoting"),
           ("PDA", "Chapter 8.", "8.4"),
           ("PCB", "Chapter 7:", "Concatenating"),
           ("PCB", "Chapter 7:", "stack and pd.DataFrame.unstack"),
           ("PCB", "Chapter 7:", "melt"),
           ("PCB", "Chapter 7:", "wide_to_long"),
           ("PCB", "Chapter 7:", "pivot"),
           ("PCB", "Chapter 7:", "explode"),
           ("PCB", "Chapter 7:", "Transposing")]),

    # ---------------------------------------------------------------- Unit 8 · Aggregation
    C(id="L24", unit="8 · Aggregation", title="GroupBy mechanics and aggregation",
      why="Split-apply-combine, the object that does nothing until you ask, and the agg vocabulary.",
      src=[("PDA", "Chapter 10.", "How to Think About Group Operations"),
           ("PDA", "Chapter 10.", "Data Aggregation"),
           ("PCB", "Chapter 8:", "Group by basics"),
           ("PCB", "Chapter 8:", "Grouping and calculating multiple columns")]),
    C(id="L25", unit="8 · Aggregation", title="apply, transform and window operations",
      why="Three ways to compute per group and get three different shapes back — the shape is the point.",
      src=[("PDA", "Chapter 10.", "Apply"),
           ("PDA", "Chapter 10.", "Group Transforms"),
           ("PCB", "Chapter 8:", "Group by apply"),
           ("PCB", "Chapter 8:", "Window operations")]),
    C(id="L26", unit="8 · Aggregation", title="Pivot tables and cross-tabulation",
      why="The spreadsheet pivot rebuilt in pandas, and the honest two-way table behind it.",
      src=[("PDA", "Chapter 10.", "Pivot Tables"),
           ("PDA", "Chapter 10.", "10.6")]),

    # ---------------------------------------------------------------- Unit 9 · Time series
    C(id="L27", unit="9 · Time series", title="Date ranges, frequencies and shifting",
      why="Regular time indexes, the frequency vocabulary, and what shifting does (and does not) mean.",
      src=[("PDA", "Chapter 11.", "Time Series Basics"),
           ("PDA", "Chapter 11.", "Date Ranges"),
           ("PCB", "Chapter 9:", "DateOffsets"),
           ("PCB", "Chapter 9:", "Datetime selection")]),
    C(id="L28", unit="9 · Time series", title="Time zones and period arithmetic",
      why="Localisation versus conversion, DST's missing hour, and the difference between a timestamp and a period.",
      src=[("PDA", "Chapter 11.", "Time Zone"),
           ("PDA", "Chapter 11.", "11.5"),
           ("PCB", "Chapter 9:", "Timezone handling")]),
    C(id="L29", unit="9 · Time series", title="Resampling and frequency conversion",
      why="Downsampling, upsampling and the aggregation that decides what the number means.",
      src=[("PDA", "Chapter 11.", "11.6"),
           ("PCB", "Chapter 9:", "Resampling"),
           ("PCB", "Chapter 9:", "Aggregating weekly"),
           ("PCB", "Chapter 9:", "year-over-year"),
           ("PCB", "Chapter 9:", "sensor-collected")]),
    C(id="L30", unit="9 · Time series", title="Moving windows: rolling, expanding, exponentially weighted",
      why="Smoothed series, the window that leaks the future, and how to state what a moving average is.",
      src=[("PDA", "Chapter 11.", "Moving Window"),
           ("PDA", "Chapter 11.", "11.8")]),

    # ---------------------------------------------------------------- Unit 10 · Visualisation
    C(id="L31", unit="10 · Visualisation", title="The matplotlib object model",
      why="Figures, axes and artists: the three objects that explain every plotting call you will ever write.",
      src=[("PDA", "Chapter 9.", "matplotlib API Primer"),
           ("PCB", "Chapter 6:", "Further plot customization")]),
    C(id="L32", unit="10 · Visualisation", title="Plotting from pandas and seaborn",
      why="The one-liner plots, what they choose for you, and where seaborn's statistical defaults help or mislead.",
      src=[("PDA", "Chapter 9.", "Plotting with pandas and seaborn"),
           ("PDA", "Chapter 9.", "Other Python Visualization"),
           ("PDA", "Chapter 9.", "9.4"),
           ("PCB", "Chapter 6:", "Using seaborn")]),
    C(id="L33", unit="10 · Visualisation", title="Exploring data visually: distributions, scatter, categories",
      why="Choosing a chart from the question, not from the API, and reading it honestly.",
      src=[("PCB", "Chapter 6:", "Creating charts from aggregated data"),
           ("PCB", "Chapter 6:", "Plotting distributions"),
           ("PCB", "Chapter 6:", "Exploring scatter"),
           ("PCB", "Chapter 6:", "Exploring categorical"),
           ("PCB", "Chapter 6:", "Exploring continuous")]),

    # ---------------------------------------------------------------- Unit 11 · Performance and craft
    C(id="L34", unit="11 · Performance and craft", title="Performance: memory, dtypes, and cutting loops",
      why="Measure first, then change the dtype or the algorithm — the two levers that actually matter.",
      src=[("PCB", "Chapter 10:", "Avoid dtype=object"),
           ("PCB", "Chapter 10:", "Be cognizant"),
           ("PCB", "Chapter 10:", "Use vectorized"),
           ("PCB", "Chapter 10:", "Avoid mutating"),
           ("PCB", "Chapter 10:", "Dictionary-encode"),
           ("PDA", "Appendix A.", "Performance Tips")]),
    C(id="L35", unit="11 · Performance and craft", title="Testing data code",
      why="Assertions on frames, fixtures for data, and why a pipeline without tests is a rumour.",
      src=[("PCB", "Chapter 10:", "Test-driven development")]),
    C(id="L36", unit="11 · Performance and craft", title="From DataFrame to model: statsmodels and scikit-learn",
      why="The boundary between pandas and modelling code, design matrices, and what each library expects.",
      src=[("PDA", "Chapter 12.", "")]),

    # ---------------------------------------------------------------- Unit 12 · Capstone
    C(id="L37", unit="12 · Capstone", title="An end-to-end analysis, from raw file to answer",
      why="The level's artefact: one dataset, one reproducible script, and a written answer with its evidence.",
      src=[("PDA", "Chapter 13.", ""),
           ("PCB", "Chapter 5:", "Selecting the lowest-budget movies"),
           ("PCB", "Chapter 5:", "Calculating a trailing stop"),
           ("PCB", "Chapter 5:", "Finding the baseball players"),
           ("PCB", "Chapter 5:", "Understanding which position"),
           ("PCB", "Chapter 8:", "Selecting the highest rated movies"),
           ("PCB", "Chapter 8:", "Comparing the best hitter")]),
    C(id="L38", unit="12 · Capstone", title="The pandas ecosystem: what to reach for next",
      why="Where pandas ends: validation, plotting, other DataFrames, and the tools that fill the gaps.",
      src=[("PCB", "Chapter 11:", "")]),

    # ------------------------------------------------------------------------ Appendix
    C(id="A1", unit="Appendix A · Optional", title="Advanced NumPy: internals, broadcasting, structured arrays",
      why="Optional: what an ndarray is in memory, and the operations that make the rest of the ecosystem fast.",
      optional=True,
      src=[("PDA", "Appendix A.", "A.1"), ("PDA", "Appendix A.", "A.2"),
           ("PDA", "Appendix A.", "A.3"), ("PDA", "Appendix A.", "A.4"),
           ("PDA", "Appendix A.", "A.5"), ("PDA", "Appendix A.", "A.6"),
           ("PDA", "Appendix A.", "A.7"), ("PDA", "Appendix A.", "A.8")]),
    C(id="A2", unit="Appendix A · Optional", title="IPython in depth: magics, history and the debugger",
      why="Optional: the interactive environment's own tooling, which the books use and rarely explain.",
      optional=True,
      src=[("PDA", "Appendix B.", "")]),
]

# Whole chapters that are deliberately not taught, with the reason recorded.
# Every excluded chapter must appear here; every chapter not here must be assigned.
EXCLUDE = [
    ("PDA", "Cover", "cover."),
    ("PDA", "Copyright", "front matter."),
    ("PDA", "Table of Contents", "front matter — the book's own table of contents."),
    ("PDA", "Preface", "front matter."),
    ("PDA", "Index", "index — no instructional content."),
    ("PDA", "About the Author", "front matter."),
    ("PDA", "Colophon", "front matter."),
    ("PCB", "Cover", "cover."),
    ("PCB", "Copyright", "front matter."),
    ("PCB", "Foreword", "front matter."),
    ("PCB", "Contributors", "front matter."),
    ("PCB", "Table of Contents", "front matter — the book's own table of contents."),
    ("PCB", "Preface", "front matter."),
    ("PCB", "Packt Page", "publisher's back matter."),
    ("PCB", "Other BooksYou May Enjoy", "publisher's advertising."),
    ("PCB", "Index", "index — no instructional content."),
]


def norm(text: str) -> str:
    return re.sub(r"[\s\u00a0\u2003]+", " ", text.replace("’", "'")).strip().casefold()


def outline(book: str) -> list[dict]:
    doc = pymupdf.open(ROOT / BOOKS[book]["path"])
    rows = []
    for level, title, page in doc.get_toc(simple=True):
        rows.append({"tier": {1: "chapter", 2: "section"}.get(level, "subsection"),
                     "title": title.strip(), "page": page})
    return rows


def spans(rows: list[dict]) -> dict[int, int]:
    """Each row's last page: the page before the next heading of same or higher tier."""
    rank = {"chapter": 1, "section": 2, "subsection": 3}
    end: dict[int, int] = {}
    for i, row in enumerate(rows):
        last = None
        for nxt in rows[i + 1:]:
            # The outline is not always page-sorted (some front matter is emended
            # after the fact), so only a heading at or after this one, and at the
            # same or a higher tier, can close the range.
            if nxt["page"] >= row["page"] and rank[nxt["tier"]] <= rank[row["tier"]]:
                last = nxt["page"] - 1
                break
        end[i] = last
    return end


def first_line(book: str, page: int) -> str:
    """The first line of a page, for the ledger's eyeball check. Some pages are
    image-only (the books' cover art), so an empty string is a legitimate value."""
    doc = pymupdf.open(ROOT / BOOKS[book]["path"])
    if page > doc.page_count:
        return ""
    lines = doc[page - 1].get_text().strip().splitlines()
    return lines[0][:120] if lines else ""


def measure(book: str, a: int, b: int) -> dict:
    doc = pymupdf.open(ROOT / BOOKS[book]["path"])
    chars = commands = figrefs = 0
    images = set()
    for p in range(a - 1, min(b, doc.page_count)):
        page = doc[p]
        text = page.get_text()
        chars += len(text)
        commands += len(re.findall(r"^\$ ", text, re.M))
        figrefs += len(re.findall(r"Figure \d", text))
        images.update(page.get_images(full=True))
    return {"chars": chars, "commands": commands, "figrefs": figrefs, "images": len(images)}


def main() -> None:
    trees = {book: outline(book) for book in BOOKS}
    ends: dict[str, dict[int, int]] = {}
    for book, rows in trees.items():
        last = rows[-1]["page"]
        end = spans(rows)
        for i in range(len(rows)):
            end[i] = max(end[i] or last, rows[i]["page"])
        ends[book] = end

    # ---- resolve the curriculum map into concrete section rows
    assigned: dict[tuple[str, int], str] = {}
    for lesson in CURRICULUM:
        for book, chapter_sub, section_sub in lesson["src"]:
            rows = trees[book]
            ci = next((i for i, r in enumerate(rows) if r["tier"] == "chapter"
                       and norm(chapter_sub) in norm(r["title"])), None)
            if ci is None:
                sys.exit(f"{lesson['id']}: no chapter matching {chapter_sub!r} in {book}")
            a, b = rows[ci]["page"], ends[book][ci]
            picked = [(i, r) for i, r in enumerate(rows)
                      if r["tier"] != "chapter" and a <= r["page"] <= b
                      and (not section_sub or norm(section_sub) in norm(r["title"]))]
            if not picked:
                sys.exit(f"{lesson['id']}: no section matching {section_sub!r} in {book} {chapter_sub!r}")
            for i, r in picked:
                key = (book, i)
                if key in assigned and assigned[key] != lesson["id"]:
                    sys.exit(f"{book} {r['title']!r} assigned twice: {assigned[key]} and {lesson['id']}")
                assigned[key] = lesson["id"]

    # Subsections inherit the section (and so the lesson) that encloses them; the
    # book's own outline nests them, so containment by page range is the rule.
    for book, rows in trees.items():
        for i, row in enumerate(rows):
            if (book, i) in assigned or row["tier"] != "subsection":
                continue
            parent = next((j for j in range(i - 1, -1, -1) if rows[j]["tier"] == "section"), None)
            if parent is not None and (book, parent) in assigned:
                assigned[(book, i)] = assigned[(book, parent)]

    excluded_chapters = {(book, norm(sub)) for book, sub, _ in EXCLUDE}
    excluded_reason = {(book, norm(sub)): reason for book, sub, reason in EXCLUDE}

    rows_out = []
    unassigned = []
    for book, rows in trees.items():
        for i, row in enumerate(rows):
            a, b = row["page"], ends[book][i]
            lesson = assigned.get((book, i))
            status, reason = "assigned", None
            if row["tier"] == "chapter":
                hit = next((sub for b2, sub in excluded_chapters
                            if b2 == book and sub in norm(row["title"])), None)
                if hit:
                    status, reason = "excluded", excluded_reason[(book, hit)]
                else:
                    status = "container"
            elif not lesson:
                parent = next((j for j in range(i - 1, -1, -1) if rows[j]["tier"] == "chapter"), None)
                hit = next((sub for b2, sub in excluded_chapters
                            if b2 == book and parent is not None and sub in norm(rows[parent]["title"])), None)
                if hit:
                    status, reason = "excluded", excluded_reason[(book, hit)]
                else:
                    status = "unassigned"
                    unassigned.append(f"{book} p{a} {row['title']}")
            vol = measure(book, a, b)
            printed = (a - BOOKS[book]["printed_offset"]) if BOOKS[book]["printed_offset"] else None
            # Front matter is numbered in roman numerals by the book, so a negative
            # arithmetic page means "read the printed label instead".
            label = None
            if printed is not None and printed < 1:
                label = pymupdf.open(ROOT / BOOKS[book]["path"])[a - 1].get_label() or None
                printed = None
            rows_out.append({
                "book": book,
                "tier": row["tier"],
                "title": row["title"],
                "pdf_from": a,
                "pdf_to": b,
                "printed_from": printed,
                "label": label,
                "lesson": lesson,
                "status": status,
                "reason": reason,
                **vol,
                "first": first_line(book, a),
            })

    if unassigned:
        print("UNASSIGNED SECTIONS (fix the curriculum map):")
        for line in unassigned:
            print("  ", line)
        sys.exit(1)

    curriculum = []
    for lesson in CURRICULUM:
        vol = {"pages_pda": 0, "pages_pcb": 0, "chars": 0, "commands": 0, "figrefs": 0, "images": 0}
        for row in rows_out:
            if row["lesson"] != lesson["id"]:
                continue
            vol["chars"] += row["chars"]
            vol["commands"] += row["commands"]
            vol["figrefs"] += row["figrefs"]
            vol["images"] += row["images"]
            pages = row["pdf_to"] - row["pdf_from"] + 1
            vol["pages_pda" if row["book"] == "PDA" else "pages_pcb"] += pages
        curriculum.append({
            "id": lesson["id"], "unit": lesson["unit"], "title": lesson["title"],
            "optional": bool(lesson.get("optional")), "why": lesson["why"], "volume": vol,
        })

    books = {}
    for book, rows in trees.items():
        books[book] = {
            "file": BOOKS[book]["path"],
            "pages": pymupdf.open(ROOT / BOOKS[book]["path"]).page_count,
            "printed_offset": BOOKS[book]["printed_offset"],
            "chapters": len([r for r in rows if r["tier"] == "chapter"]),
            "sections": len([r for r in rows if r["tier"] == "section"]),
            "subsections": len([r for r in rows if r["tier"] == "subsection"]),
            "cited_by": "printed page" if BOOKS[book]["printed_offset"] else "PDF page",
        }

    coverage = {"pages": {}, "excluded_pages": {}, "duplicate_titles": 0}
    for book, rows in trees.items():
        assigned_pages = sum(r["pdf_to"] - r["pdf_from"] + 1 for r in rows_out
                             if r["book"] == book and r["status"] in {"assigned", "container"})
        excluded_pages = sum(r["pdf_to"] - r["pdf_from"] + 1 for r in rows_out
                             if r["book"] == book and r["status"] == "excluded")
        coverage["pages"][book] = {"assigned": assigned_pages, "excluded": excluded_pages}
    titles = [norm(r["title"]) for r in rows_out]
    coverage["duplicate_titles"] = sum(1 for t in set(titles) if titles.count(t) > 1)

    DOCS.mkdir(parents=True, exist_ok=True)
    payload = {
        "_note": "Generated by scripts/data/build-inventory.py from the two book PDFs' outlines "
                 "and the curriculum map in that script. Do not edit by hand.",
        "books": books,
        "curriculum": curriculum,
        "rows": rows_out,
        "unassigned": [],
        "coverage": coverage,
    }
    (DOCS / "inventory.json").write_text(json.dumps(payload, indent=1, ensure_ascii=False))
    print(f"wrote {DOCS / 'inventory.json'}: {len(rows_out)} rows, {len(curriculum)} lessons")
    for book, info in coverage["pages"].items():
        print(f"  {book}: {info['assigned']} assigned pages, {info['excluded']} excluded pages")


if __name__ == "__main__":
    main()
