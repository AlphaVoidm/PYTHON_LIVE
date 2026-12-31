"""Where each course's lessons live, and which book PDFs its citations name.

One entry per level that teaches from books. The verifier and the audit builders
read this table instead of hard-coding a single level, so adding a course means
adding one entry here and nothing else.

Book paths are relative to the repository root. A course's book is looked up by
its exact path first; if that file is not there, the containing folder is scanned
for a single PDF whose filename matches the book, so a differently-named copy of
the same edition still resolves. The edition matters, not the filename: page
labels are read from the PDF itself, so a 2nd-edition copy will verify against
2nd-edition citations and fail, loudly, against 3rd-edition ones. That is the
point.
"""

from __future__ import annotations

import pathlib
import re
from dataclasses import dataclass

ROOT = pathlib.Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Course:
    """A level's lessons directory and its book codes."""

    id: str
    lessons: str
    # code -> (exact relative path, filename fragment used for the folder scan)
    books: dict[str, tuple[str, str]]

    @property
    def lessons_dir(self) -> pathlib.Path:
        return ROOT / self.lessons


COURSES: dict[str, Course] = {
    "level-04-data-analysis": Course(
        id="level-04-data-analysis",
        lessons="docs/level-04-data-analysis/lessons",
        books={
            "PDA": ("Data Analysis/Python-for-Data-Analysis.pdf", "pythonfordataanalysis"),
            "PCB": ("Data Analysis/Pandas Cookbook -- William Ayd Matthew Harrison.pdf", "pandascookbook"),
        },
    ),
    # Level 05 - Data Structures. Primary Goodrich/Tamassia/Goldwasser (Python),
    # secondary Skiena (engineering judgement + the problem catalog).
    "level-05-data-structures": Course(
        id="level-05-data-structures",
        lessons="docs/level-05-data-structures/lessons",
        books={
            "GTG": ("Data Structures/Data Structures and Algorithms in Python.pdf", "goodrich"),
            "TADM": ("Algorithms/The Algorithm Design Manual.pdf", "algorithmdesignmanual"),
        },
    ),
    # Level 06 - Algorithms. Primary Skiena, secondary CLRS (theorems and proofs).
    "level-06-algorithms": Course(
        id="level-06-algorithms",
        lessons="docs/level-06-algorithms/lessons",
        books={
            "TADM": ("Algorithms/The Algorithm Design Manual.pdf", "algorithmdesignmanual"),
            "CLRS": ("Algorithms/Introduction to Algorithms.pdf", "introductiontoalgorithms"),
        },
    ),
}


class MissingBook(Exception):
    """A book is not on disk; the message says exactly where to put it."""


def _slug(name: str) -> str:
    """Lower-case alphanumerics only, so 'The Algorithm Design Manual.pdf' matches."""
    return re.sub(r"[^a-z0-9]+", "", name.casefold())


def book_path(code: str, spec: tuple[str, str]) -> pathlib.Path:
    """Resolve a book's PDF, or raise MissingBook naming the folder to drop it in."""
    exact, fragment = spec
    path = ROOT / exact
    if path.exists():
        return path

    folder = (ROOT / exact).parent
    if folder.is_dir():
        candidates = [p for p in folder.glob("*.pdf") if fragment in _slug(p.name)]
        if len(candidates) == 1:
            return candidates[0]
        if len(candidates) > 1:
            names = ", ".join(sorted(p.name for p in candidates))
            raise MissingBook(
                f"{code}: {len(candidates)} PDFs in {folder.relative_to(ROOT)}/ could be the "
                f"book ({names}); keep one, or name it {pathlib.Path(exact).name}"
            )
    raise MissingBook(
        f"{code}: no PDF at {exact} and no '{fragment}' PDF in "
        f"{folder.relative_to(ROOT)}/ - copy the edition you are citing there"
    )


def course_ids() -> list[str]:
    """Course ids whose lessons directory exists, in level order."""
    return [c.id for c in COURSES.values() if c.lessons_dir.is_dir()]
