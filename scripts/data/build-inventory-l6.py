"""Build the level-06 (algorithms) source inventory from its two books.

Everything structural is extracted from the PDFs' own outlines
(`doc.get_toc()`), so a section's page range is the book's, not a guess:

  TADM  The Algorithm Design Manual, 3rd edition, Skiena, Springer 2020,
        800 PDF pages, printed body page = PDF page - 18. The primary text:
        it teaches by war story and catalogue entry, and it says when a
        structure or algorithm is the wrong choice.
  CLRS  Introduction to Algorithms, 4th edition, Cormen et al., MIT Press 2022,
        1312 PDF pages. The secondary text: definitions, correctness proofs,
        and the analyses TADM states without proving.

Every outline entry owns the pages from its heading up to the next heading of
the same or a higher tier. `CURRICULUM` below assigns each section number to
exactly one lesson; `DEFERRED` records material this level deliberately leaves
elsewhere (with the level that owns it); `EXCLUDED` records front and back
matter and the end-of-chapter apparatus. A row that is none of those three is a
hard failure — the machine-checked answer to "did this level skip part of its
sources?".

Run from the repo root:  python3 scripts/data/build-inventory-l6.py
"""

from __future__ import annotations

import json
import pathlib
import re
import sys

import pymupdf

ROOT = pathlib.Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs/level-06-algorithms"

BOOKS = {
    "TADM": {"path": "Algorithms/The Algorithm Design Manual.pdf"},
    "CLRS": {"path": "Algorithms/Introduction to Algorithms.pdf"},
}

# --------------------------------------------------------------------------- curriculum
# One lesson: id, unit, title, why, and the section numbers it owns. A selector
# of "7" owns section 7 and every 7.x beneath it; "7.4" owns 7.4 and 7.4.x.
C = dict
CURRICULUM = [
    # ---------------------------------------------------------------- Unit 1 · Ground
    C(id="L01", unit="1 · Ground", title="How these two books argue: the war story and the theorem",
      why="Skiena teaches by failure and estimation, CLRS by definition and proof. A level built on both has to know which kind of claim it is reading — and which one Python can settle by measurement.",
      src=[("TADM", "1.1"), ("TADM", "1.2"), ("TADM", "1.7"), ("TADM", "1.8"), ("TADM", "1.9"),
           ("CLRS", "1.1"), ("CLRS", "1.2")]),
    C(id="L02", unit="1 · Ground", title="The RAM model and Big-O, defined before it is used",
      why="Big-O is a claim about a model of computation. Fix the model, then the notation, or every later 'faster' is unquantified.",
      src=[("TADM", "2.1"), ("TADM", "2.2"), ("TADM", "2.3"), ("TADM", "2.4"),
           ("CLRS", "3.1"), ("CLRS", "3.2")]),
    C(id="L03", unit="1 · Ground", title="Summations, logarithms and the arithmetic of growth",
      why="Most algorithm analysis is algebra of sums and logs. Doing it once, carefully, removes the hand-waving from the rest of the level.",
      src=[("TADM", "2.5"), ("TADM", "2.6"), ("TADM", "2.7"), ("TADM", "2.8"), ("TADM", "2.10"),
           ("CLRS", "3.3"), ("CLRS", "A.1"), ("CLRS", "A.2")]),
    C(id="L04", unit="1 · Ground", title="Correctness: induction, contradiction and the loop invariant",
      why="An algorithm that is fast and wrong is worthless. Three proof shapes cover almost everything in both books, and Python can test the invariant they assume.",
      src=[("TADM", "1.3"), ("TADM", "1.4"), ("TADM", "1.5"), ("TADM", "1.6"),
           ("CLRS", "2.1"), ("CLRS", "2.2")]),
    # ---------------------------------------------------------------- Unit 2 · Recurrence and divide
    C(id="L05", unit="2 · Recurrence and divide", title="Recurrences: substitution, recursion trees, the master method",
      why="Every divide-and-conquer algorithm is a recurrence. Three ways to solve one, and the conditions under which the shortcut applies.",
      src=[("TADM", "5.3"), ("TADM", "5.4"),
           ("CLRS", "4.3"), ("CLRS", "4.4"), ("CLRS", "4.5"), ("CLRS", "4.6"), ("CLRS", "4.7")]),
    C(id="L06", unit="2 · Recurrence and divide", title="Divide and conquer in code: mergesort and binary search",
      why="The pattern's two canonical members, implemented and timed, so the recurrence is checked against the clock rather than trusted.",
      src=[("TADM", "4.5"), ("TADM", "5.1"), ("TADM", "5.2"), ("TADM", "17.2"), ("CLRS", "2.3")]),
    C(id="L07", unit="2 · Recurrence and divide", title="Fast multiplication: when n² stops being fast enough",
      why="Strassen and Karatsuba are the clearest examples of an algorithm beating the obvious bound — and of the constant factor deciding whether it wins in Python.",
      src=[("TADM", "5.5"), ("TADM", "5.8"), ("CLRS", "4.1"), ("CLRS", "4.2")]),
    C(id="L08", unit="2 · Recurrence and divide", title="Largest subrange, closest pair and the two-pointer loop",
      why="The divide-and-conquer idea applied to arrays and points, and the linear two-pointer scan that replaces it when the data is sorted: the pattern interviews call sliding window, read from its source.",
      src=[("TADM", "5.6"), ("TADM", "4.1")]),
    # ---------------------------------------------------------------- Unit 3 · Sorting
    C(id="L09", unit="3 · Sorting", title="Why sort: the applications that pay for it",
      why="Sorting is rarely the goal; it is the preprocessing step that makes the real algorithm possible. Know what each application needs before choosing the sort.",
      src=[("TADM", "4.1"), ("TADM", "4.2"), ("TADM", "4.4"), ("TADM", "17.1")]),
    C(id="L10", unit="3 · Sorting", title="Quicksort, randomisation and the expected case",
      why="The fastest sort in practice is quadratic in theory. Randomisation is what converts a worst case into an unlikely one, and the analysis is the level's first probabilistic argument.",
      src=[("TADM", "4.6"), ("TADM", "4.8"), ("TADM", "6.1"), ("TADM", "6.2"),
           ("CLRS", "5.1"), ("CLRS", "5.2"), ("CLRS", "5.3"), ("CLRS", "5.4"),
           ("CLRS", "7.1"), ("CLRS", "7.2"), ("CLRS", "7.3"), ("CLRS", "7.4")]),
    C(id="L11", unit="3 · Sorting", title="Heapsort and the priority queue behind it",
      why="Level 05 built the heap; here it is analysed. The same array supports an in-place sort and the priority queue that drives later graph algorithms.",
      src=[("TADM", "4.3"), ("CLRS", "6.1"), ("CLRS", "6.2"), ("CLRS", "6.3"),
           ("CLRS", "6.4"), ("CLRS", "6.5")]),
    C(id="L12", unit="3 · Sorting", title="Faster than comparisons: counting, radix and bucket sort",
      why="The n log n bound is a bound on comparison sorts. Knowing which assumption buys the escape — and what it costs when the assumption fails — is the practical lesson.",
      src=[("TADM", "4.7"), ("CLRS", "8.1"), ("CLRS", "8.2"), ("CLRS", "8.3"), ("CLRS", "8.4")]),
    C(id="L13", unit="3 · Sorting", title="Selection and medians",
      why="Finding the k-th element is weaker than sorting and cheaper than it. The worst-case linear algorithm is also the best argument in either book for why 'expected' and 'worst' are different words.",
      src=[("TADM", "17.3"), ("CLRS", "9.1"), ("CLRS", "9.2"), ("CLRS", "9.3")]),
    # ---------------------------------------------------------------- Unit 4 · Graphs
    C(id="L14", unit="4 · Graphs", title="Traversal: what breadth-first and depth-first each discover",
      why="Two traversals, two different notions of distance. Everything later in this unit is a traversal with extra bookkeeping — so the bookkeeping is the lesson.",
      src=[("TADM", "7.1"), ("TADM", "7.2"), ("TADM", "7.3"), ("TADM", "7.4"),
           ("TADM", "7.5"), ("TADM", "7.6"), ("TADM", "7.7"), ("TADM", "7.8"), ("TADM", "7.9"),
           ("CLRS", "20.1"), ("CLRS", "20.2"), ("CLRS", "20.3")]),
    C(id="L15", unit="4 · Graphs", title="Order and components: topological sort and strongly connected components",
      why="Directed graphs carry an order that undirected ones do not. Finishing times from a DFS turn out to answer both questions at once.",
      src=[("TADM", "7.10"), ("TADM", "18.2"), ("CLRS", "20.4"), ("CLRS", "20.5")]),
    C(id="L16", unit="4 · Graphs", title="Minimum spanning trees and the disjoint-set structure",
      why="Kruskal needs a structure that answers 'same component?' almost instantly. Union-find is small enough to implement completely and subtle enough to need the analysis.",
      src=[("TADM", "8.1"), ("TADM", "8.2"), ("TADM", "18.3"),
           ("CLRS", "19.1"), ("CLRS", "19.2"), ("CLRS", "19.3"), ("CLRS", "19.4"),
           ("CLRS", "21.1"), ("CLRS", "21.2")]),
    C(id="L17", unit="4 · Graphs", title="Shortest paths from one source",
      why="Three algorithms, one per assumption the edge weights make. Dijkstra's greedy choice is only correct because no edge is negative, and that is a claim worth testing.",
      src=[("TADM", "8.3"), ("TADM", "8.4"),
           ("CLRS", "22.1"), ("CLRS", "22.2"), ("CLRS", "22.3"), ("CLRS", "22.4"), ("CLRS", "22.5")]),
    C(id="L18", unit="4 · Graphs", title="All-pairs paths, network flow and matching",
      why="The unit's last step: run the single-source idea from every vertex, then meet the first problems in this level where the greedy local choice needs a proof of optimality to survive.",
      src=[("TADM", "8.5"), ("TADM", "8.6"), ("TADM", "8.7"), ("TADM", "18.9"),
           ("CLRS", "23.1"), ("CLRS", "23.2"), ("CLRS", "23.3"),
           ("CLRS", "24.1"), ("CLRS", "24.2"), ("CLRS", "24.3"), ("CLRS", "25.1")]),
    # ---------------------------------------------------------------- Unit 5 · Dynamic programming
    C(id="L19", unit="5 · Dynamic programming", title="Caching versus computation: the DP idea",
      why="Dynamic programming is recursion plus a table, and the table is the whole insight. Start with the recurrence, then decide the order of evaluation.",
      src=[("TADM", "10.1"), ("TADM", "10.4"), ("CLRS", "14.1"), ("CLRS", "14.3")]),
    C(id="L20", unit="5 · Dynamic programming", title="Edit distance and approximate matching",
      why="One table that powers spell check, diff and DNA alignment. Reading the recursion off the problem, rather than memorising the table, is what transfers.",
      src=[("TADM", "10.2"), ("TADM", "21.4"), ("CLRS", "14.4")]),
    C(id="L21", unit="5 · Dynamic programming", title="Longest increasing subsequence, subsets and knapsack",
      why="Three problems where the state, not the recursion, is the difficulty: a sequence, a boolean, a capacity. Get the state right and the code is short.",
      src=[("TADM", "10.3"), ("TADM", "10.5"), ("TADM", "10.6"), ("TADM", "16.10"), ("CLRS", "14.2")]),
    C(id="L22", unit="5 · Dynamic programming", title="Parsing, ordered partition, and the limits of DP",
      why="Where the state space explodes — context-free parsing and the travelling salesman — the method stops being free. The lesson is knowing why before it fails.",
      src=[("TADM", "10.7"), ("TADM", "10.8"), ("TADM", "10.9"), ("TADM", "10.10"), ("CLRS", "14.5")]),
    # ---------------------------------------------------------------- Unit 6 · Greedy
    C(id="L23", unit="6 · Greedy", title="Greedy: taking the best option in front of you",
      why="Greedy is the fastest design technique and the easiest to get wrong. Activity selection is the smallest problem where the exchange argument is unavoidable.",
      src=[("TADM", "1.1"), ("CLRS", "15.1"), ("CLRS", "15.2")]),
    C(id="L24", unit="6 · Greedy", title="Huffman coding and scheduling: greedy that provably wins",
      why="Two problems where the greedy choice is optimal and the proof is short. Huffman also shows a greedy algorithm building another data structure.",
      src=[("TADM", "17.9"), ("TADM", "21.5"), ("CLRS", "15.3")]),
    C(id="L25", unit="6 · Greedy", title="When greedy fails, and the caching problem that proves it",
      why="The robot-tour counterexample, then Belady's offline caching: the same greedy instinct that fails there is exactly optimal here. Both extremes, one unit apart on purpose.",
      src=[("TADM", "1.2"), ("CLRS", "15.4")]),
    # ---------------------------------------------------------------- Unit 7 · Search and heuristics
    C(id="L26", unit="7 · Search and heuristics", title="Backtracking and pruning",
      why="Exhaustive search with an exit condition. Pruning is what turns exponential into practical, and the measurements show which prune earns its keep.",
      src=[("TADM", "9.1"), ("TADM", "9.2"), ("TADM", "9.3"), ("TADM", "9.4"), ("TADM", "9.5")]),
    C(id="L27", unit="7 · Search and heuristics", title="Best-first search and A*",
      why="A priority queue turns enumeration into search towards a goal. The heuristic is a promise about the remaining cost, and A* is only optimal while the promise holds.",
      src=[("TADM", "9.6"), ("TADM", "9.7")]),
    C(id="L28", unit="7 · Search and heuristics", title="Approximation and local search",
      why="When exact is out of reach, the honest move is a guarantee: a ratio, a bound, or a randomised expectation. Then the heuristics that give up the guarantee on purpose.",
      src=[("TADM", "12.1"), ("TADM", "12.2"), ("TADM", "12.3"), ("TADM", "12.4"),
           ("TADM", "12.5"), ("TADM", "12.6"), ("TADM", "12.9"),
           ("CLRS", "35.1"), ("CLRS", "35.2"), ("CLRS", "35.3"), ("CLRS", "35.4")]),
    # ---------------------------------------------------------------- Unit 8 · Hardness and measure
    C(id="L29", unit="8 · Hardness and measure", title="NP-completeness: reductions and what they prove",
      why="The one place in the trail where the answer is 'no fast algorithm is known, and here is why that is a statement about the whole class'. Reductions are the machinery.",
      src=[("TADM", "11.1"), ("TADM", "11.2"), ("TADM", "11.3"), ("TADM", "11.4"),
           ("TADM", "11.5"), ("TADM", "11.6"), ("TADM", "11.9"),
           ("CLRS", "34.1"), ("CLRS", "34.2"), ("CLRS", "34.3"), ("CLRS", "34.4"), ("CLRS", "34.5")]),
    C(id="L30", unit="8 · Hardness and measure", title="Coping with hardness: heuristics, annealing and the honest answer",
      why="Two war stories about failing on real inputs, then the techniques that cope: approximation, simulated annealing, genetic search. Ends with what to tell the person who asked.",
      src=[("TADM", "11.7"), ("TADM", "11.8"), ("TADM", "12.7"), ("TADM", "12.8"),
           ("TADM", "12.10"), ("CLRS", "35.5")]),
    C(id="L31", unit="8 · Hardness and measure", title="The project: one workload, five algorithms, measured",
      why="The level's artefact: a workload, five algorithms chosen from different units, a measurement harness, and a written decision. The roadmaps topic list ends here; the judgement does not.",
      src=[("TADM", "2.9"), ("TADM", "13"), ("CLRS", "1.2")]),
]

# Material these books contain that belongs to another level, or to no lesson here.
# (book, selector, reason, destination)
DEFERRED = [
    ("TADM", "3", "Data structures: contiguous vs linked, dictionaries, BSTs, heaps, hashing — taught from GTG and this same chapter in level 05", "level 05"),
    ("TADM", "6.3", "Why hashing is a randomised algorithm — level 05's hashing lesson", "level 05"),
    ("TADM", "6.4", "Bloom filters — level 05", "level 05"),
    ("TADM", "6.5", "The birthday paradox and perfect hashing — level 05", "level 05"),
    ("TADM", "6.6", "Minwise hashing: a similarity-estimation technique outside this level's scope", "later levels"),
    ("TADM", "6.7", "Efficient string matching — level 05's text structures and a later string level", "later levels"),
    ("TADM", "6.8", "Primality testing: number theory, not algorithm design", "later levels"),
    ("TADM", "6.9", "War story: giving Knuth the middle initial", "level 05"),
    ("TADM", "6.10", "Where random numbers come from", "later levels"),
    ("TADM", "6.11", "Exercises for the hashing chapter", "level 05"),
    ("TADM", "5.7", "Parallel algorithms: Python's GIL makes the measurements this level would need misleading", "later levels"),
    ("TADM", "5.9", "Convolution and fast polynomial multiplication: the FFT material belongs to a later level", "later levels"),
    ("TADM", "15", "Catalog: data structures — level 05's catalogue material", "level 05"),
    ("TADM", "16.1", "Solving linear equations: numerical methods, not this level", "later levels"),
    ("TADM", "16.2", "Bandwidth reduction", "later levels"),
    ("TADM", "16.3", "Matrix multiplication (catalogue entry)", "later levels"),
    ("TADM", "16.4", "Determinants and permanents", "later levels"),
    ("TADM", "16.5", "Constrained optimisation", "later levels"),
    ("TADM", "16.6", "Linear programming (catalogue entry)", "later levels"),
    ("TADM", "16.7", "Random number generation", "later levels"),
    ("TADM", "16.8", "Factoring and primality testing", "later levels"),
    ("TADM", "16.9", "Arbitrary-precision arithmetic", "later levels"),
    ("TADM", "16.11", "Discrete Fourier transform", "later levels"),
    ("TADM", "17.4", "Generating permutations", "later levels"),
    ("TADM", "17.5", "Generating subsets", "later levels"),
    ("TADM", "17.6", "Generating partitions", "later levels"),
    ("TADM", "17.7", "Generating graphs", "later levels"),
    ("TADM", "17.8", "Calendrical calculations", "later levels"),
    ("TADM", "17.10", "Satisfiability (catalogue entry): the survey belongs with level 06's NP lesson but the entry is reference", "later levels"),
    ("TADM", "18.1", "Connected components (catalogue entry; taught in L14/L15 from chapter 7)", "later levels"),
    ("TADM", "18.4", "Shortest path (catalogue entry; taught from chapter 8)", "later levels"),
    ("TADM", "18.5", "Transitive closure", "later levels"),
    ("TADM", "18.6", "Matching (catalogue entry; the algorithm is taught from CLRS 25.1)", "later levels"),
    ("TADM", "18.7", "Eulerian cycle and the Chinese postman", "later levels"),
    ("TADM", "18.8", "Edge and vertex connectivity", "later levels"),
    ("TADM", "18.10", "Drawing graphs nicely", "later levels"),
    ("TADM", "18.11", "Drawing trees", "later levels"),
    ("TADM", "18.12", "Planarity detection and embedding", "later levels"),
    ("TADM", "19", "Catalog of NP-hard graph problems: reference entries, not teaching text", "later levels"),
    ("TADM", "20", "Catalog of computational geometry: outside this level's scope", "later levels"),
    ("TADM", "21.1", "Set cover (catalogue entry; the algorithm is taught from TADM 12.5 and CLRS 35.3)", "later levels"),
    ("TADM", "21.2", "Set packing", "later levels"),
    ("TADM", "21.3", "String matching (catalogue entry)", "later levels"),
    ("TADM", "21.6", "Cryptography", "later levels"),
    ("TADM", "21.7", "Finite state machine minimisation", "later levels"),
    ("TADM", "21.8", "Longest common substring/subsequence (catalogue entry; taught from CLRS 14.4)", "later levels"),
    ("TADM", "21.9", "Shortest common superstring", "later levels"),
    ("TADM", "22", "Catalog: algorithmic resources — a reading list, not teaching text", "later levels"),
    ("CLRS", "10", "Elementary data structures — level 05", "level 05"),
    ("CLRS", "11", "Hash tables — level 05", "level 05"),
    ("CLRS", "12", "Binary search trees — level 05", "level 05"),
    ("CLRS", "13", "Red-black trees — level 05", "level 05"),
    ("CLRS", "16", "Amortised analysis — level 05, where dynamic arrays, splaying and B-trees supply the examples", "level 05"),
    ("CLRS", "17", "Augmenting data structures — level 05's ordered structures", "level 05"),
    ("CLRS", "18", "B-trees — level 05", "level 05"),
    ("CLRS", "25.2", "The stable-marriage problem: matching with preferences, outside this level", "later levels"),
    ("CLRS", "25.3", "The Hungarian algorithm for the assignment problem: outside this level", "later levels"),
    ("CLRS", "26", "Parallel algorithms: a later level, and Python's GIL makes the measurements misleading here", "later levels"),
    ("CLRS", "27", "Online algorithms: competitive analysis, outside this level", "later levels"),
    ("CLRS", "28", "Matrix operations: linear algebra, a later level", "later levels"),
    ("CLRS", "29", "Linear programming: a later level", "later levels"),
    ("CLRS", "30", "Polynomials and the FFT: a later level", "later levels"),
    ("CLRS", "31", "Number-theoretic algorithms: a later level", "later levels"),
    ("CLRS", "32", "String matching: level 05's text structures and a later string level", "later levels"),
    ("CLRS", "33", "Machine-learning algorithms: the trail's applied levels, not this one", "later levels"),
    ("CLRS", "B", "Appendix B, sets and relations: consulted on demand, not taught", "reference"),
    ("CLRS", "C.1", "Counting: consulted on demand; TADM 6.1 carries the probability this level needs", "reference"),
    ("CLRS", "C.2", "Probability: consulted on demand", "reference"),
    ("CLRS", "C.3", "Discrete random variables: consulted on demand", "reference"),
    ("CLRS", "C.4", "The geometric and binomial distributions: consulted on demand", "reference"),
    ("CLRS", "C.5", "Tails of the binomial distribution: consulted on demand", "reference"),
    ("CLRS", "D", "Appendix D, matrices: consulted on demand", "reference"),
]

EXCLUDED = {
    "Cover": "cover.",
    "Title Page": "front matter.",
    "Copyright Page": "front matter.",
    "Preface": "front matter; the level's framing is written in L01 instead.",
    "Contents": "table of contents.",
    "Bibliography": "reference list, not teaching text.",
    "Index": "index.",
    "To the Reader": "front matter.",
    "To the Instructor": "front matter.",
    "Acknowledgments": "front matter.",
    "Caveat": "front matter.",
    "Part I Practical Algorithm Design": "divider.",
    "Part II The Hitchhiker's Guide to Algorithms": "divider.",
    "Part I Foundations": "divider.",
    "Part II Sorting and Order Statistics": "divider.",
    "Part III Data Structures": "divider.",
    "Part IV Advanced Design and Analysis Techniques": "divider.",
    "Part V Advanced Data Structures": "divider.",
    "Part VI Graph Algorithms": "divider.",
    "Part VII Selected Topics": "divider.",
    "Part VIII Appendix: Mathematical Background": "divider.",
    "Introduction": "part divider text; each lesson opens with its own framing.",
    "Problems": "end-of-chapter problems: not transcribed, because every lesson carries its own measurements instead.",
    "Chapter notes": "bibliographic notes: reference, not teaching text.",
    "Appendix notes": "bibliographic notes: reference, not teaching text.",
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
    if re.match(r"^[A-D] ", title):
        return "chapter"
    return "section" if level >= 2 else "chapter"


def number_of(title: str) -> str | None:
    """The section number an outline entry is keyed by, e.g. '5.3', '3' or 'A.1'."""
    if title.startswith("Chapter "):
        m = re.match(r"^Chapter (\d+)", title)
        return m.group(1) if m else None
    m = re.match(r"^([A-D]\.\d+|[A-D])\b", title)
    if m:
        return m.group(1)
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
                "dest": None,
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
            if row["title"] in EXCLUDED or row["title"].endswith("Exercises"):
                row["status"] = "excluded"
                row["reason"] = EXCLUDED.get(
                    row["title"],
                    "end-of-chapter exercises: not transcribed, because every lesson carries its own measurements instead.",
                )
                continue
            for code, sel, reason, dest in DEFERRED:
                if row["book"] == code and covers(row["number"], sel):
                    row["status"] = "deferred"
                    row["dest"] = dest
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
        deferred = [r for r in children if r["status"] == "deferred"]
        if deferred:
            row["status"] = "deferred"
            row["dest"] = deferred[0]["dest"]
            row["reason"] = f"chapter whose sections all belong to {row['dest']}."
            continue
        if children:
            row["status"] = "excluded"
            row["reason"] = "divider: its sections are assigned individually."
            continue
        row["status"] = "excluded"
        row["reason"] = "divider or reference section with no sections of its own."

    # volume per lesson
    for lesson in CURRICULUM:
        rows = [r for r in all_rows if r["lesson"] == lesson["id"]]
        lesson["volume"] = {
            "pages_tadm": sum(r["pdf_to"] - r["pdf_from"] + 1 for r in rows if r["book"] == "TADM"),
            "pages_clrs": sum(r["pdf_to"] - r["pdf_from"] + 1 for r in rows if r["book"] == "CLRS"),
            "chars": sum(r["chars"] for r in rows),
            "commands": sum(r["commands"] for r in rows),
            "figrefs": sum(r["figrefs"] for r in rows),
            "images": sum(r["images"] for r in rows),
        }

    # page accounting: every page of both books must land somewhere
    coverage = {"pages": {}, "unassigned": len(failures)}
    for code in BOOKS:
        pages = meta[code]["pages"]
        # Priority, not order: a chapter divider spanning 40 pages must not claim them
        # over the sections inside it that are actually taught.
        PRIORITY = {"taught": 3, "deferred": 2, "excluded": 1, None: 0}
        owned: dict[int, str] = {}
        best: dict[int, int] = {}
        for row in all_rows:
            if row["book"] != code:
                continue
            state = {"taught": "assigned", "deferred": "deferred", "excluded": "excluded"}.get(
                row["status"], "unowned"
            )
            rank = PRIORITY.get(row["status"], 0)
            for p in range(row["pdf_from"], row["pdf_to"] + 1):
                if rank >= best.get(p, -1):
                    best[p] = rank
                    owned[p] = state
        counts = {"assigned": 0, "deferred": 0, "excluded": 0, "unowned": 0}
        for p in range(1, pages + 1):
            counts[owned.get(p, "unowned")] += 1
        coverage["pages"][code] = counts

    inventory = {
        "level": "06",
        "title": "Algorithms and Big-O",
        "books": meta,
        "curriculum": [
            {k: v for k, v in lesson.items() if k != "volume"} | {"volume": lesson["volume"]}
            for lesson in CURRICULUM
        ],
        "coverage": coverage,
        "unassigned": failures,
        "rows": all_rows,
    }

    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / "inventory.json").write_text(json.dumps(inventory, indent=1) + "\n")

    taught = [r for r in all_rows if r["status"] == "taught"]
    deferred = [r for r in all_rows if r["status"] == "deferred"]
    excluded = [r for r in all_rows if r["status"] == "excluded"]
    print(f"rows: {len(all_rows)} ({len(taught)} taught, {len(deferred)} deferred, {len(excluded)} excluded)")
    print(f"lessons: {len(CURRICULUM)}")
    print("page coverage:", json.dumps(coverage["pages"]))
    if failures:
        print(f"\nUNASSIGNED ({len(failures)}):")
        for f in failures:
            print(" ", f)
        sys.exit(1)
    print("wrote", DOCS / "inventory.json")


if __name__ == "__main__":
    main()
