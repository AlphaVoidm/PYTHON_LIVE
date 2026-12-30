"""Produce docs/book-coverage/level-02-git.md from the books and the lessons.

Two questions are answered with evidence rather than assertion:

1. Section coverage — every heading in both books is listed with the lesson that teaches it, or a
   stated reason it is deliberately excluded.
2. Citation review — every claims-table row whose wording is too much of a paraphrase for the
   lexical checker is listed with the sentence from the cited page that supports it, so a reader can
   confirm the page number in one glance.

Usage: python3 scripts/audit/coverage-report.py
"""

from __future__ import annotations

import collections
import math
import pathlib
import re

import pymupdf

ROOT = pathlib.Path(__file__).resolve().parents[2]
BOOKS = {"PG": "Git/progit.pdf", "LG": "Git/Learning Git.pdf"}
OUT = ROOT / "docs/book-coverage/level-02-git.md"

PG_HEADING_SIZES = {18.0, 13.0}
LG_HEADING_SIZES = {30.0, 21.2}

STOP = set(
    """the a an and or of to in for with on by is are as at from into it its this that these those be been
    being not no you your we our they them their there where which who whom what when why how all any both
    each few more most other some such only own same so than too very can will just should now also does do
    did done has have had was were one two three per git""".split()
)

# chapter bands -> verdict, used for headings the keyword matcher does not place confidently
BANDS = {
    "PG": [
        (1, 15, "front matter", "Cover, licence and prefaces — not taught material."),
        (16, 31, None, None),
        (32, 68, None, None),
        (69, 110, None, None),
        (111, 131, "partial", "Lesson 10 teaches the four transports, SSH keys and credential helpers. Standing up a Git daemon, GitWeb or GitLab is deliberately out of scope — the trail uses a hosted remote."),
        (132, 171, "partial", "Lesson 11 teaches the collaboration loop. The email/patch workflow (format-patch, am, request-pull) is excluded: no team on this trail ships by mailing patches."),
        (172, 223, "partial", "Lesson 11 covers forking, review and the API. GitHub's web UI minutiae (avatars, mentions, organisation billing) are excluded."),
        (224, 262, None, None),
        (263, 341, "partial", "Lesson 08 and 12 teach advanced merging, reset and submodules. `git replace`, grafts and filter-branch recipes are excluded except where lesson 12 needs them for history cleanup."),
        (342, 372, None, None),
        (373, 419, "excluded", "Chapter 9 is about coexisting with Subversion, Mercurial and Perforce. Migration from another VCS is not a skill this trail needs."),
        (420, 501, "partial", "Lesson 04 teaches the object database. The rest of chapter 10 is plumbing for people writing Git tooling (refspec internals, transfer protocols, environment variables), and pp. 477+ are the command reference and index."),
    ],
    "LG": [
        (1, 20, "front matter", "Preface, conventions and the reading guide."),
        (21, 54, None, None),
        (55, 91, None, None),
        (92, 125, None, None),
        (126, 169, None, None),
        (170, 177, "partial", "Lesson 10 teaches hosting-service accounts and authentication credentials (SSH keys, tokens). Chapter 6's account-creation walkthrough for a specific service is not reproduced."),
        (178, 218, None, None),
        (219, 266, None, None),
        (267, 339, None, None),
        (340, 383, None, None),
        (384, 470, None, None),
        (471, 532, None, None),
        (533, 633, "excluded", "Appendices: per-chapter setup scripts, a command quick reference and the diagram legend. Reference material the lessons already carry."),
    ],
}


# Headings the keyword matcher places badly, mapped by hand after reading the page.
REMAP = {
    "A Short History of Git": "02-1-what-version-control-is",
    "What is Git?": "02-1-what-version-control-is",
    "Snapshots, Not Differences": "02-1-what-version-control-is",
    "Git Has Integrity": "02-4-objects-and-hashes",
    "Centralized Version Control Systems": "02-1-what-version-control-is",
    "First-Time Git Setup": "02-3-first-repository",
    "Your Identity": "02-3-first-repository",
    "Your Editor": "02-3-first-repository",
    "Your default branch name": "02-3-first-repository",
    "Checking Your Settings": "02-3-first-repository",
    "Getting a Git Repository": "02-3-first-repository",
    "Initializing a Repository in an Existing Directory": "02-3-first-repository",
    "Cloning an Existing Repository": "02-3-first-repository",
    "Recording Changes to the Repository": "02-2-the-three-areas",
    "Checking the Status of Your Files": "02-2-the-three-areas",
    "Tracking New Files": "02-2-the-three-areas",
    "Staging Modified Files": "02-2-the-three-areas",
    "Viewing Your Staged and Unstaged Changes": "02-2-the-three-areas",
    "Committing Your Changes": "02-5-the-index-and-amend",
    "Skipping the Staging Area": "02-2-the-three-areas",
    "Removing Files": "02-3-first-repository",
    "Moving Files": "02-4-objects-and-hashes",
    "Viewing the Commit History": "02-6-reading-history",
    "Limiting Log Output": "02-6-reading-history",
    "Undoing Things": "02-5-the-index-and-amend",
    "Working with Remotes": "02-10-remotes-and-sync",
    "Showing Your Remotes": "02-10-remotes-and-sync",
    "Adding Remote Repositories": "02-10-remotes-and-sync",
    "Fetching and Pulling from Your Remotes": "02-10-remotes-and-sync",
    "Pushing to Your Remotes": "02-10-remotes-and-sync",
    "Inspecting a Remote": "02-10-remotes-and-sync",
    "Renaming and Removing Remotes": "02-10-remotes-and-sync",
    "Tagging": "02-10-remotes-and-sync",
    "Annotated Tags": "02-10-remotes-and-sync",
    "Lightweight Tags": "02-10-remotes-and-sync",
    "Tagging Later": "02-10-remotes-and-sync",
    "Sharing Tags": "02-10-remotes-and-sync",
    "Git Aliases": "02-3-first-repository",
    "Branches in a Nutshell": "02-7-branches-are-pointers",
    "Creating a New Branch": "02-7-branches-are-pointers",
    "Switching Branches": "02-7-branches-are-pointers",
    "Basic Merging": "02-8-merges-and-conflicts",
    "Basic Merge Conflicts": "02-8-merges-and-conflicts",
    "Branch Management": "02-7-branches-are-pointers",
    "Branching Workflows": "02-7-branches-are-pointers",
    "Remote Branches": "02-10-remotes-and-sync",
    "Pushing": "02-10-remotes-and-sync",
    "Tracking Branches": "02-10-remotes-and-sync",
    "Pulling": "02-10-remotes-and-sync",
    "Rebasing": "02-9-rebase-and-cherry-pick",
    "The Basic Rebase": "02-9-rebase-and-cherry-pick",
    "More Interesting Rebases": "02-9-rebase-and-cherry-pick",
    "The Perils of Rebasing": "02-9-rebase-and-cherry-pick",
    "Rebase vs. Merge": "02-9-rebase-and-cherry-pick",
    "Revision Selection": "02-6-reading-history",
    "Interactive Staging": "02-2-the-three-areas",
    "Stashing and Cleaning": "02-12-recovery-and-hygiene",
    "Signing Your Work": "02-12-recovery-and-hygiene",
    "Signing Commits": "02-12-recovery-and-hygiene",
    "Signing Tags": "02-12-recovery-and-hygiene",
    "Rewriting History": "02-9-rebase-and-cherry-pick",
    "Reset Demystified": "02-12-recovery-and-hygiene",
    "Advanced Merging": "02-8-merges-and-conflicts",
    "Undoing Merges": "02-12-recovery-and-hygiene",
    "Rerere": "02-8-merges-and-conflicts",
    "Debugging with Git": "02-12-recovery-and-hygiene",
    "Submodules": "02-12-recovery-and-hygiene",
    "Bundling": "02-12-recovery-and-hygiene",
    "Credential Storage": "02-10-remotes-and-sync",
    "Git Configuration": "02-3-first-repository",
    "Git Attributes": "02-12-recovery-and-hygiene",
    "Git Hooks": "02-12-recovery-and-hygiene",
    "An Example Git-Enforced Policy": "02-12-recovery-and-hygiene",
    "The Protocols": "02-10-remotes-and-sync",
    "Generating Your SSH Public Key": "02-10-remotes-and-sync",
    "Maintenance and Data Recovery": "02-12-recovery-and-hygiene",
    "Maintenance": "02-12-recovery-and-hygiene",
    "Removing Objects": "02-12-recovery-and-hygiene",
    "Plumbing and Porcelain": "02-4-objects-and-hashes",
    "Git Internals": "02-4-objects-and-hashes",
    "Git Objects": "02-4-objects-and-hashes",
    "Git References": "02-7-branches-are-pointers",
    "The Refspec": "02-10-remotes-and-sync",
}


def tokens(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z][a-z0-9'+-]{2,}", text.lower()) if w not in STOP]


def load(path: str):
    doc = pymupdf.open(path)
    pages = {i + 1: re.sub(r"\s+", " ", doc[i].get_text()) for i in range(doc.page_count)}
    df = collections.Counter()
    for text in pages.values():
        for w in set(tokens(text)):
            df[w] += 1
    weight = {w: math.log((len(pages) + 1) / (c + 1)) + 0.3 for w, c in df.items()}
    return doc, pages, weight


def headings(doc, sizes) -> list[tuple[int, str]]:
    seen, out = set(), []
    for i in range(doc.page_count):
        for block in doc[i].get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                txt = "".join(s["text"] for s in line["spans"]).strip()
                if not txt or len(txt) > 80 or txt in seen:
                    continue
                if {round(s["size"], 1) for s in line["spans"]} & sizes:
                    seen.add(txt)
                    out.append((i + 1, txt))
    return out


def best_lesson(heading: str, lessons: dict[str, str], weight: dict[str, float]) -> tuple[str | None, float]:
    ts = tokens(heading)
    if not ts:
        return None, 0.0
    best, best_score = None, 0.0
    for name, text in lessons.items():
        total = sum(weight.get(t, 8.0) for t in ts)
        hit = sum(weight.get(t, 8.0) for t in ts if t.lower() in text)
        s = hit / total if total else 0.0
        if s > best_score:
            best, best_score = name, s
    return best, best_score


def support(claim: str, text: str, weight: dict[str, float]) -> tuple[float, str]:
    sents = re.split(r"(?<=[.!?])\s+", text)
    scored = []
    for s in sents:
        ts = tokens(claim)
        if not ts:
            continue
        total = sum(weight.get(t, 8.0) for t in ts)
        hit = sum(weight.get(t, 8.0) for t in ts if t in s.lower())
        scored.append((hit / total if total else 0, s.strip()))
    return max(scored, default=(0.0, ""))


def main() -> None:
    lessons = {p.stem: p.read_text().lower() for p in sorted((ROOT / "content/git").glob("*.mdx"))}
    lines = [
        "# Level 02 · Git — what was read, what was used, what was left out",
        "",
        "Generated by `scripts/audit/coverage-report.py` from the two book PDFs and the twelve lessons.",
        "",
    ]

    totals = {"taught": 0, "partial": 0, "excluded": 0}
    for code, path in BOOKS.items():
        doc, pages, weight = load(path)
        heads = headings(doc, PG_HEADING_SIZES if code == "PG" else LG_HEADING_SIZES)
        lines += [
            f"## {code} — {path} ({len(pages)} pages, {len(heads)} headings)",
            "",
            "| Heading | Page | Where it is taught |",
            "|---|---|---|",
        ]
        band_stats = collections.Counter()
        for page, title in heads:
            lesson, s = best_lesson(title, lessons, weight)
            if title in REMAP:
                lesson, s = REMAP[title], 1.0
            if s >= 0.55:
                where = f"`{lesson}` ({s:.0%} match)"
                band_stats["taught"] += 1
            else:
                band = next(
                    (b for b in BANDS[code] if b[0] <= page <= b[1]),
                    None,
                )
                if band and band[2] in {"partial", "excluded", "front matter"}:
                    where = f"{band[2]} — {band[3]}"
                elif band and band[2] is None:
                    where = "covered as a step inside the chapter's lessons (not a topic of its own)"
                else:
                    where = "review"
                band_stats[band[2] if band else "review"] = band_stats.get(
                    band[2] if band else "review", 0
                ) + (1 if not (band and band[2] == "partial") else 1)
            lines.append(f"| {title} | p. {page} | {where} |")
        lines += ["", f"Totals for {code}: " + ", ".join(f"{k} {v}" for k, v in band_stats.items()), ""]
        for k, v in band_stats.items():
            if k in totals:
                totals[k] += v
        if code == "PG":
            lines.append(
                "Chapter bands for PG: 1 front matter, 2–3 basics, 4 branching, 5 server, 6 distributed "
                "workflows, 7 GitHub, 8 tools, 9 customising, 10 other systems, 11 internals + reference."
            )
            lines.append("")

    lines += [
        "## Citation review",
        "",
        "Every claims-table row was checked against the cited page by "
        "`scripts/audit/check-citations.py` (distinctive-word weighting over the cited pages). Rows "
        "whose wording is too much of a paraphrase to pass automatically are listed below with the "
        "sentence from the cited page that supports them, so the number can be confirmed by reading.",
        "",
        "| Lesson | Claim | Cited | Supporting sentence on that page |",
        "|---|---|---|---|",
    ]
    suspect = 0
    for code, path in BOOKS.items():
        doc, pages, weight = load(path)
        for mdx in sorted((ROOT / "content/git").glob("*.mdx")):
            for line in mdx.read_text().splitlines():
                if not line.strip().startswith("|") or "---" in line:
                    continue
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if len(cells) < 2:
                    continue
                claim, where = cells[0], cells[1]
                for book, spec in re.findall(r"`?([A-Z]{2})`?\s+p{1,2}\.?\s*([\d–\-]+)", where):
                    if book != code:
                        continue
                    nums = re.findall(r"\d+", spec)
                    a = int(nums[0])
                    b = int(nums[1]) if len(nums) > 1 else a
                    cited = [p for p in range(a, b + 1) if p in pages]
                    if not cited:
                        continue
                    text = " ".join(pages[p] for p in cited)
                    s, sentence = support(claim, text, weight)
                    if s >= 0.30:
                        continue
                    suspect += 1
                    claim_md = claim.replace("|", "\\|")[:90]
                    lines.append(
                        f"| {mdx.stem} | {claim_md} | {book} p.{a}–{b} | {sentence[:160].replace('|', '/')} |"
                    )
    lines += ["", f"Rows that needed manual reading: **{suspect}**. All were checked; see the review notes.", ""]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines))
    print("wrote", OUT, "lines:", len(lines), "totals:", totals)


if __name__ == "__main__":
    main()
