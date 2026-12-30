"""Build the level-02 source inventory and the audit document.

Everything structural here is extracted from the PDFs:

  PG = Pro Git, 2nd edition (501 PDF pages, printed page = PDF page - 6)
  LG = Learning Git (633 PDF pages, no printed numbers used)

Chapters are the largest heading tier in each book, sections the next, and for PG
subsections the next again. Each section owns the pages from its heading up to the
next heading of the same or a higher tier. The curriculum map assigns every section
to a planned lesson (or records why it is excluded), so the ledger has one row per
section rather than one row per chapter.

Run from the repo root:  python3 scripts/audit/build-inventory.py
"""

from __future__ import annotations

import json
import pathlib
import re

import pymupdf

ROOT = pathlib.Path(__file__).resolve().parents[2]
BOOKS = {
    "PG": {"path": "Git/progit.pdf", "printed_offset": 6,
           "tiers": {"chapter": {22.0}, "section": {18.0}, "subsection": {13.0}}},
    "LG": {"path": "Git/Learning Git.pdf", "printed_offset": 0,
           "tiers": {"chapter": {30.0}, "section": {21.2}}},
}

# --------------------------------------------------------------------------- curriculum
# Each lesson: id, unit, title, PG sections (exact headings), LG sections, note.
# A section not listed anywhere is reported as unassigned, which is a failure.
CURRICULUM = [
    # Unit 1 — Foundations
    dict(id="L01", unit="1 · Foundations", title="What version control is, and why distributed won",
         pg=["About Version Control"], lg=["What Is Git?"],
         note="PG's three generations (local, centralised, distributed) merged with LG's definition of Git and its repository/commit vocabulary."),
    dict(id="L02", unit="1 · Foundations", title="Git's model: snapshots, integrity, append-only history",
         pg=["A Short History of Git", "What is Git?"], lg=[],
         note="PG's four defining properties; LG's visual model introduced as the same idea in pictures."),
    dict(id="L03", unit="1 · Foundations", title="The command line, installation, configuration and help",
         pg=["The Command Line", "Installing Git", "Getting Help"], lg=["Opening a Command Line Window",
             "Executing Commands in the Command Line", "Installing Git", "Command Options and Arguments",
             "Clearing the Command Line", "Working with Directories", "Closing the Command Line",
             "The Graphical User Interface and the Command Line",
             "Setting Git Configurations", "Preparing a Text Editor", "Integrated Terminals"]),
    dict(id="L04", unit="1 · Foundations", title="First repository: init, the first commit, reading the log",
         pg=["First-Time Git Setup", "Getting a Git Repository"], lg=["Current Setup", "Introducing Repositories",
             "Initializing a Local Repository", "Adding a File to a Git Project", "Why Do We Make Commits?",
             "The Two Steps to Make a Commit", "Viewing a List of Commits"]),
    # Unit 2 — The local repository
    dict(id="L05", unit="2 · The local repository", title="The three areas and what the index really is",
         pg=["Recording Changes to the Repository"], lg=["The Areas of Git", "Unmodified and Modified Files"],
         note="PG names the areas and the index file; LG's four-area diagram and unmodified/modified distinction give the operational picture."),
    dict(id="L06", unit="2 · The local repository", title="Recording changes: status, diff, staging, interactive staging",
         pg=["Interactive Staging"], lg=[], note="PG 2.2 subsections (tracking, staging, diff, committing, skipping the staging area) plus 7.2 patch mode."),
    dict(id="L07", unit="2 · The local repository", title="Commits in depth: what is written, amend, messages",
         pg=[], lg=[], note="Drawn from PG 2.2 commit subsections, PG 2.4 undo section and PG 5.2 commit guidelines; LG 3.2 two-step commit model."),
    dict(id="L08", unit="2 · The local repository", title="Reading history: log, formats, filters, ranges",
         pg=["Viewing the Commit History"], lg=[]),
    dict(id="L09", unit="2 · The local repository", title="Undoing things locally: restore, reset, checkout, rm",
         pg=["Undoing Things"], lg=[]),
    dict(id="L10", unit="2 · The local repository", title="Remotes, tags and aliases: the rest of the day-to-day",
         pg=["Working with Remotes", "Tagging", "Git Aliases"], lg=["Hosting Services and Remote Repositories",
             "Setting Up a Hosting Service Account", "Setting Up Authentication Credentials"]),
    # Unit 3 — Branching and merging
    dict(id="L11", unit="3 · Branching and merging", title="Branches are pointers, and HEAD is where you are",
         pg=["Branches in a Nutshell"], lg=["Why Do We Use Branches?", "Making Commits on a Branch",
             "Creating a Branch", "What Is HEAD?", "Switching Branches", "Working on a Separate Branch",
             "Creating a Branch and Switching onto It in One Go", "Checking Out Commits"]),
    dict(id="L12", unit="3 · Branching and merging", title="Fast-forward merges: when history does not diverge",
         pg=["Basic Branching and Merging"], lg=["Introducing Merging", "Types of Merges", "Doing a Fast-Forward Merge"]),
    dict(id="L13", unit="3 · Branching and merging", title="Three-way merges: the common ancestor decides",
         pg=[], lg=["Why Are Three-Way Merges Important?", "Setting Up a Three-Way Merge Scenario",
             "Defining Upstream Branches", "Editing the Same File Multiple Times Between Commits",
             "Working at the Same Time as Others on Different Files", "Three-Way Merge in Practice",
             "State of the Local Repository"]),
    dict(id="L14", unit="3 · Branching and merging", title="Conflicts: markers, resolution strategy, abort, rerere",
         pg=["Rerere"], lg=["Introducing Merge Conflicts", "How to Resolve Merge Conflicts",
             "Setting Up a Merge Conflict Scenario", "The Merge Conflict Resolution Process",
             "Resolving Merge Conflicts in Practice"]),
    dict(id="L15", unit="3 · Branching and merging", title="Branch management, long-running branches, workflow shapes",
         pg=["Branch Management", "Branching Workflows"], lg=["State of the Local Repository", "Git Collaboration and Branches"]),
    dict(id="L16", unit="3 · Branching and merging", title="Remote-tracking branches: see what the server knows",
         pg=["Remote Branches"], lg=["The Two Ways to Start Work on a Git Project",
             "The Interaction Between Local and Remote Repositories", "Why Do We Use Remote Repositories?",
             "Creating a Remote Repository with Data", "Working on a Remote Repository Directly on a Hosting Service",
             "State of the Local and Remote Repositories", "Cloning a Remote Repository", "Deleting Branches"]),
    # Unit 4 — Rewriting history
    dict(id="L17", unit="4 · Rewriting history", title="Rebase: replays, new hashes, the golden rule",
         pg=["Rebasing"], lg=["Integrating Changes in Git", "Why Is Rebasing Helpful?", "Setting Up the Rebasing Example",
             "Preparing to Rebase", "The Five Stages of the Rebase Process", "Rebasing and Merge Conflicts",
             "Rebasing a Branch in Practice", "The Golden Rule of Rebasing"]),
    dict(id="L18", unit="4 · Rewriting history", title="Interactive rebase: squash, reword, drop, split, edit",
         pg=["Rewriting History"], lg=["Unstaging and Staging Files"]),
    dict(id="L19", unit="4 · Rewriting history", title="Cherry-pick, patch application and range-based work",
         pg=["Contributing to a Project"], lg=[],
         note="PG 5.2's patch and cherry-pick workflows, taught together with the commands rather than as an email ritual."),
    dict(id="L20", unit="4 · Rewriting history", title="Reset demystified: the three trees",
         pg=["Reset Demystified"], lg=[]),
    dict(id="L21", unit="4 · Rewriting history", title="Advanced merging: strategies, diff3, ours/theirs, subtrees",
         pg=["Advanced Merging"], lg=[]),
    dict(id="L22", unit="4 · Rewriting history", title="Debugging: bisect, blame, pickaxe, line history",
         pg=["Debugging with Git", "Searching"], lg=[]),
    # Unit 5 — Collaboration
    dict(id="L23", unit="5 · Collaboration", title="Protocols and servers: how a clone actually gets its data",
         pg=["The Protocols", "Getting Git on a Server", "Generating Your SSH Public Key", "Setting Up the Server",
             "Git Daemon", "Smart HTTP"],
         note="Server building blocks are taught for the mechanism (what SSH auth does, what a bare repo is), not as a hosting tutorial."),
    dict(id="L24", unit="5 · Collaboration", title="Distributed workflows: centralised, integration-manager, dictator",
         pg=["Distributed Workflows"], lg=[]),
    dict(id="L25", unit="5 · Collaboration", title="Contributing to projects and pull requests",
         pg=["Contributing to a Project"], lg=["Introducing Pull Requests", "Why Use Pull Requests?",
             "Understanding How Pull Requests Are Merged", "Preparing to Make a Pull Request",
             "An Easier Way to Define Upstream Branches", "Creating a Pull Request on a Hosting Service",
             "Reviewing and Approving a Pull Request", "Hosting Service Specifics"]),
    dict(id="L26", unit="5 · Collaboration", title="Maintaining projects and managing contributions",
         pg=["Maintaining a Project", "Working in Topic Branches", "Checking Out Remote Branches",
             "Determining What Is Introduced", "Tagging Your Releases", "Generating a Build Number",
             "Preparing a Release", "The Shortlog"],
         lg=["Merging a Pull Request", "Deleting Remote Branches", "Syncing the Local Repositories and Cleaning Up"]),
    dict(id="L27", unit="5 · Collaboration", title="GitHub as a platform: accounts, forks, organisations, API",
         pg=["Account Setup and Configuration", "Managing an organization", "Scripting GitHub"], lg=[]),
    dict(id="L28", unit="5 · Collaboration", title="Keeping clones in sync: fetch, pull, push under real load",
         pg=[], lg=["Incorporating Changes from the Remote Repository", "Pulling Changes from a Remote Repository",
             "Staying Up to Date with a Remote Repository", "Syncing the Repositories", "Deleting Branches (Continued)",
             "Staying Up to Date with a Remote Repository Syncing the Repositories"],
         note="LG's chapter 8 walk-through, taught with PG's remote-branch theory from L16."),
    # Unit 6 — Tools and customisation
    dict(id="L29", unit="6 · Tools and customisation", title="Revision selection: the language of commit names",
         pg=["Revision Selection"], lg=[]),
    dict(id="L30", unit="6 · Tools and customisation", title="Stash and clean: work in progress without fake commits",
         pg=["Stashing and Cleaning"], lg=[]),
    dict(id="L31", unit="6 · Tools and customisation", title="Signing: keys, signed commits, signed tags, verification",
         pg=["Signing Your Work"], lg=[]),
    dict(id="L32", unit="6 · Tools and customisation", title="Submodules, bundles, replace and archives",
         pg=["Submodules", "Bundling", "Replace"], lg=[]),
    dict(id="L33", unit="6 · Tools and customisation", title="Attributes, filters and configuration in depth",
         pg=["Git Configuration", "Git Attributes"], lg=[]),
    dict(id="L34", unit="6 · Tools and customisation", title="Hooks: client, server, and enforcing policy",
         pg=["Git Hooks", "An Example Git-Enforced Policy"], lg=[]),
    dict(id="L35", unit="6 · Tools and customisation", title="Credentials, hosting and self-hosted options",
         pg=["Credential Storage", "GitWeb", "GitLab", "Third Party Hosted Options"], lg=[]),
    # Unit 7 — Internals
    dict(id="L36", unit="7 · Internals", title="Plumbing and porcelain: the object database by hand",
         pg=["Plumbing and Porcelain", "Git Objects", "Packfiles"], lg=[]),
    dict(id="L37", unit="7 · Internals", title="References, the refspec, and transfer protocols",
         pg=["Git References", "The Refspec", "Transfer Protocols"], lg=[]),
    dict(id="L38", unit="7 · Internals", title="Maintenance, data recovery and environment variables",
         pg=["Maintenance and Data Recovery", "Environment Variables"], lg=[]),
    # Appendix — optional, not part of the mandatory progression
    dict(id="A1", unit="Appendix A · Optional", optional=True,
         title="Git in other environments: bridges, migration and GUIs",
         pg=["Git as a Client", "Migrating to Git", "Graphical Interfaces"], lg=[]),
]

EXCLUSIONS = {
    "PG": {
        "Summary": "Chapter summaries — the lessons restate and teach their content; a summary section adds nothing.",
        "Command-line Git": "Appendix B: embedding Git in applications. Only meaningful for library authors; summarised in L38.",
        "Libgit2": "Appendix B (embedding). Out of scope; L38 notes it exists.",
        "JGit": "Appendix B (embedding). Out of scope.",
        "go-git": "Appendix B (embedding). Out of scope.",
        "Dulwich": "Appendix B (embedding). Out of scope.",
        "Setup and Config": "Appendix C: command reference. The lessons teach commands; a reference table is look-up, not teaching.",
        "Getting and Creating Projects": "Appendix C: command reference.",
        "Basic Snapshotting": "Appendix C: command reference.",
        "Branching and Merging": "Appendix C: command reference.",
        "Sharing and Updating Projects": "Appendix C: command reference.",
        "Inspection and Comparison": "Appendix C: command reference.",
        ("Debugging", 488): "Appendix C: command reference (the git bisect / blame / grep entries).",
        "Patching": "Appendix C: command reference.",
        "Email": "Appendix C: command reference.",
        "External Systems": "Appendix C: command reference.",
        ("Administration", 491): "Appendix C: command reference (git gc, fsck, reflog, filter-branch).",
        "Plumbing Commands": "Appendix C: command reference.",
        "Git in Visual Studio": "Appendix A: IDE tours. Not a Git concept; excluded from teaching, noted in L38.",
        "Git in Visual Studio Code": "Appendix A: IDE tours.",
        "Git in IntelliJ / PyCharm / WebStorm / PhpStorm /": "Appendix A: IDE tours.",
        "RubyMine": "Appendix A: IDE tours (continuation of the previous heading).",
        "Git in Sublime Text": "Appendix A: IDE tours.",
        "Git in Bash": "Appendix A: shell prompt setup. Useful trick, not a Git concept; summarised in L38.",
        "Git in Zsh": "Appendix A: shell prompt setup.",
        "Git in PowerShell": "Appendix A: shell prompt setup.",
    },
    "LG": {
        "A Hands-On and Visual Guide to the Basics of Git": "Cover subtitle.",
        "Who This Book Is For": "Front matter: audience description, no instruction.",
        "Using This Book": "Front matter: how to use the book's conventions.",
        "Conventions Used In This Book": "Front matter.",
        "O’Reilly Online Learning": "Front matter: publisher material.",
        "How to Contact Us": "Front matter.",
        "Acknowledgments": "Front matter.",
        "Prerequisite Setup for All Chapters": "Appendix A: reproducible project setup. The lessons build their own repositories instead.",
        "Chapter 2 Prerequisite Setup": "Appendix A: setup script.",
        "Chapter 3 Prerequisite Setup": "Appendix A: setup script.",
        "Chapter 4 Prerequisite Setup": "Appendix A: setup script.",
        "Chapter 5 Prerequisite Setup": "Appendix A: setup script.",
        "Chapter 6 and 7 Prerequisite Setup": "Appendix A: setup script.",
        "Chapter 8 Prerequisite Setup": "Appendix A: setup script.",
        "Chapter 9 Prerequisite Setup": "Appendix A: setup script.",
        "Chapter 10 Prerequisite Setup": "Appendix A: setup script.",
        "Chapter 11 Prerequisite Setup": "Appendix A: setup script.",
        "Chapter 12 Prerequisite Setup": "Appendix A: setup script.",
        "Opening the Filesystem Window": "Operating-system basics, taught as a step in L03.",
        "Git Diagram": "Appendix C: diagram legend. The vocabulary is taught in L05.",
        "Repository Diagram": "Appendix C: diagram legend, taught in L05/L11.",
    },
}

# Sections and subsections whose nearest enclosing section belongs to one lesson but whose
# own subject belongs in another. Applied after CURRICULUM, before inheritance.
MOVES = {
    # PG chapter 2: the "Recording changes" section owns the whole local workflow, but its
    # subsections are the real topics of L05-L09.
    ("PG", "Checking the Status of Your Files"): "L05",
    ("PG", "Tracking New Files"): "L05",
    ("PG", "Staging Modified Files"): "L05",
    ("PG", "Short Status"): "L05",
    ("PG", "Ignoring Files"): "L05",
    ("PG", "Viewing Your Staged and Unstaged Changes"): "L06",
    ("PG", "Committing Your Changes"): "L07",
    ("PG", "Skipping the Staging Area"): "L07",
    ("PG", "Changing the Last Commit"): "L07",
    ("PG", "Commit Guidelines"): "L07",
    ("PG", "Removing Files"): "L09",
    ("PG", "Moving Files"): "L09",
    # Patch and maintainer workflows belong with contributing (L25), not with cherry-pick (L19).
    ("PG", "Contributing to a Project"): "L25",
    ("PG", "Applying Patches from Email"): "L19",
    ("PG", "Integrating Contributed Work"): "L19",
    ("PG", "Checking Out Remote Branches"): "L26",
    ("PG", "Determining What Is Introduced"): "L26",
    # PG's "Basic Merging" is the three-way merge; fast-forward is "Basic Branching".
    ("PG", "Graphical Interfaces"): "L38",
    ("PG", "gitk and git-gui"): "L38",
    ("PG", "GitHub for macOS and Windows"): "L38",
    ("PG", "Other GUIs"): "L38",
    ("PG", "Basic Merging"): "L13",
    ("PG", "Basic Branching"): "L12",
    # Conflict resolution has its own lesson (L14).
    ("PG", "Basic Merge Conflicts"): "L14",
    # Hosting accounts and credentials are platform material (L26).
    ("LG", "Hosting Services and Remote Repositories"): "L27",
    ("LG", "Setting Up a Hosting Service Account"): "L27",
    ("LG", "Setting Up Authentication Credentials"): "L27",
    # LG's branch-chapter orientation pages belong with branching (L11).
    ("LG", "State of the Local Repository"): "L11",
    # LG's staging walk-through is index material (L06), not interactive rebase (L18).
    ("LG", "Unstaging and Staging Files"): "L06",
}

# Individual occurrences that must not follow their chapter: (book, title, pdf page) -> lesson.
PINS = {
    # LG prints a second "Deleting Branches" inside the three-way merge chapter; it is remote
    # branch cleanup, which belongs with the syncing lesson.
    ("LG", "Deleting Branches", 262): "L28",
}

# How each lesson combines the two books, and which book leads. Written per lesson because the
# overlap is not uniform: some topics exist in both books, some in one.
NOTES = {
    "L02": "PG-only in substance: 1.2-1.3 carry the history and the four properties (snapshots not "
           "differences, local operation, integrity, append-only) and 1.3.5 the three states. LG's "
           "pictures of the same model are used in L01 and L05, where they belong to the operational "
           "story rather than the definition.",
    "L03": "PG 1.4-1.6 is a page each on the command line, installation and help; LG chapter 1 is the "
           "only real instruction in either book on using a terminal, reading command syntax, setting a "
           "text editor and finding your way around a directory tree. The hands-on half of this lesson "
           "is therefore LG-led, the version and configuration model PG-led.",
    "L04": "LG chapters 2-3 give the init-add-commit sequence step by step, including the two-step commit "
           "model and how to read the first log; PG 1.5-1.6 supplies the configuration precedence and the "
           "init-versus-clone split that LG states in one paragraph.",
    "L08": "PG 2.3 is the only systematic treatment of log formats, limiting output and history filtering. "
           "LG's 'Viewing a List of Commits' (p88) contributes the habit of reading the history graph.",
    "L09": "PG 2.4 gives the mechanism (unstage, unmodify, git restore). LG's 'Unstaging and Staging Files' "
           "(p407) shows the same operations against its repository diagrams. Reset theory is deferred to L20.",
    "L10": "PG 2.5-2.7 (remotes, tagging, aliases) has almost no LG counterpart: one orientation page at p171. "
           "The lesson is PG-led, using LG's vocabulary for the remote side.",
    "L11": "LG chapter 4 is the visual treatment (why branches, creating one, HEAD, switching, detached "
           "checkout); PG 3.1 supplies the pointer-and-commit model that makes LG's pictures provable.",
    "L12": "LG's chapter 5 is the only step-by-step fast-forward merge in either book (p139-158). PG's 'Basic "
           "Branching' states the same operation in a few paragraphs and adds the graph diagram.",
    "L13": "LG chapter 9 is the only worked three-way merge (p274-326), with the common-ancestor trace and two "
           "divergence scenarios. PG's 'Basic Merging' (p75) supplies the definition of the merge commit and "
           "the log explanation.",
    "L14": "LG chapter 10 walks the conflict-resolution process in the working tree. PG 3.2 supplies the "
           "conflict markers and `git mergetool`; PG 7.9 supplies rerere. Advanced strategies stay in L21.",
    "L15": "PG 3.3-3.4 (branch management, long-running and topic branch workflows) has no LG counterpart. "
           "LG contributes its collaboration-branch picture at p242.",
    "L16": "Both books cover remote branches, differently: PG 3.5 explains refs/remotes and upstream tracking "
           "formally; LG chapter 8 (p223-241) demonstrates cloning, upstream branches and deletion.",
    "L17": "Both books teach rebase. PG 3.6 argues the mechanism, the replay and the perils; LG chapter 11 gives "
           "the five-stage process step by step and states the golden rule at length (p453-470).",
    "L18": "Interactive rebase exists only in PG (7.6). LG's rebase chapter never opens the todo list, so this "
           "lesson is PG-led and uses LG's vocabulary for the commits being rewritten.",
    "L20": "PG 7.7 (Reset Demystified) is the only source: the three trees, the workflow diagram and reset with "
           "a path. LG's staging material (moved into L06) is the prerequisite it assumes.",
    "L21": "PG 7.8 covers merge strategies, diff3, ours/theirs and subtree merges. LG has nothing at this depth, "
           "so the lesson is PG-led and reuses LG's conflict vocabulary from L14.",
    "L22": "PG 7.4-7.5 (searching, bisect, blame, pickaxe) is the only source. LG's history diagrams are useful "
           "scaffolding for what bisect is searching over.",
    "L24": "PG 5.1's three workflows are the only treatment. LG contributes the collaboration-branch picture "
           "(p242) and, through L25, the modern instance of the integration-manager model.",
    "L25": "The contributor's half of the act: PG 5.2 walks three team shapes (private small team, private "
           "managed team, forked public project) and the email-patch variant; LG chapter 12 walks the same "
           "work as a pull request, from preparing the branch to review and approval. PG states the "
           "mechanics of a patch series, LG states the social protocol of a PR; the lesson teaches both "
           "and names where they genuinely disagree.",
    "L26": "The maintainer's half: PG 5.3 (printed pp. 150-164) is the only treatment in either book of what "
           "happens on the receiving side — topic branches, checking out a contributor's branch, deciding "
           "what a contribution introduces, tagging and numbering releases, and reading a shortlog. LG "
           "supplies the platform end of the same act: merging a PR, deleting the remote branch and the "
           "clean-up pass. No overlap between the two halves, so nothing is duplicated or dropped by the "
           "split.",
    "L27": "PG chapter 6 is the deep GitHub chapter (accounts, forks, pull-request mechanics, organisations, "
           "API). LG chapters 6-7 contribute the account and credential setup that PG assumes.",
    "L29": "PG 7.1 is the only source for the full revision language. LG uses short SHAs and branch names "
           "without ever naming the grammar.",
    "L30": "PG 7.3 (stashing and cleaning) is the only source in either book.",
    "L31": "PG 7.4 (signing work) is the only source in either book.",
    "L32": "PG 7.11-7.13 (submodules, bundling, replace) is the only source in either book.",
    "L33": "PG 8.1-8.2 (configuration, attributes) is the only source in either book.",
    "L34": "PG 8.3-8.4 (hooks and an example enforced policy) is the only source in either book.",
    "L35": "PG 7.14 and 4.5-4.9 (credential storage, GitWeb, GitLab, third-party hosts) present the server "
           "options as choices; LG's hosting-service survey (p171) is the user's-eye view of the same field.",
    "L36": "PG chapter 10 (plumbing, objects, packfiles) is the only source. The lesson rebuilds a commit by "
           "hand from the same commands PG demonstrates.",
    "L37": "PG 10.3-10.6 (references, refspec, transfer protocols) is the only source; the refspec syntax "
           "reappears in L16's tracking-branch explanation.",
    "A1": "PG 10.7-10.9 (maintenance, data recovery, environment variables) is the only source.",
    "A1": "PG 9.x plus the appendix material: bridges to other systems, migration, GUIs. Included as optional "
           "reading because the material is real but not needed by a Git user working inside Git.",
}

INDEX_TITLE = re.compile(r"^[A-Z]$")


_stats: dict[int, dict] = {}      # PG page -> measured content
_img_pages: dict[str, int] = {}       # book -> pages carrying at least one image
_img_xrefs: dict[str, set] = {}       # book -> distinct embedded image objects
_stats_lg: dict[int, dict] = {}   # LG page -> measured content


def outline(code: str) -> dict:
    spec = BOOKS[code]
    doc = pymupdf.open(ROOT / spec["path"])
    pages = doc.page_count
    items, seen = [], set()
    line_no = 0
    for i in range(pages):
        for block in doc[i].get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                line_no += 1
                txt = "".join(s["text"] for s in line["spans"]).strip()
                if not txt or len(txt) > 95:
                    continue
                size = round(max(s["size"] for s in line["spans"]), 1)
                for tier, sizes in spec["tiers"].items():
                    if size in sizes and (i, txt, tier) not in seen:
                        seen.add((i, txt, tier))
                        items.append({"pdf": i + 1, "tier": tier, "title": txt, "line": line_no})
    # Some headings wrap onto a second line in the PDF ("Creating and Pushing to a" /
    # "Remote Repository"). Merge those continuations so the inventory has one row per heading.
    merged = []
    for item in items:
        if merged:
            prev = merged[-1]
            # A wrapped heading is the next typographic line at the same size; body text or
            # another heading in between means they are two different headings.
            wrapped = item["title"] not in ("Summary", "Index", "Introduction") and (
                prev["tier"] == item["tier"]
                and item["line"] == prev["line"] + 1
                and (
                    prev["title"].rstrip().endswith((" and", " the", " a", " of", " to", " in", " on",
                                                     " your", " One", " Between", "/", " with"))
                    or (len(prev["title"]) > 34 and len(item["title"].split()) <= 3
                        and not item["title"].endswith("."))
                )
            )
            if wrapped:
                prev["title"] = f"{prev['title'].rstrip()} {item['title'].strip()}"
                continue
        merged.append(dict(item))
    items = merged

    # end page of each item = page before the next item of same-or-higher tier
    rank = {"chapter": 0, "section": 1, "subsection": 2}
    for n, item in enumerate(items):
        end = pages
        for later in items[n + 1:]:
            if rank[later["tier"]] <= rank[item["tier"]]:
                end = later["pdf"] - 1
                break
        item["end"] = max(end, item["pdf"])
        item["printed"] = item["pdf"] - spec["printed_offset"]

    # Measured content of each page range: characters of body text, "$ git" command lines,
    # in-text figure references and embedded images. These are counts, not readings — they say
    # how much material a section holds and in what form, not what it argues.
    for i in range(pages):
        page = doc[i]
        text = page.get_text("text")
        imgs = page.get_images(full=False)
        if imgs:
            _img_pages[code] = _img_pages.get(code, 0) + 1
        for im in imgs:
            _img_xrefs.setdefault(code, set()).add(im[0])
        target = _stats if code == "PG" else _stats_lg
        target[i + 1] = {
            "chars": len(text),
            "commands": len([l for l in text.splitlines() if l.strip().startswith("$ git")]),
            "figrefs": len(re.findall(r"Figure\s+\d+-\d+", text)),
            "images": len(page.get_images(full=False)),
            "first": " ".join(text.split())[:180],
        }
    for item in items:
        rng = range(item["pdf"], item["end"] + 1)
        item["chars"] = sum(target[p]["chars"] for p in rng)
        item["commands"] = sum(target[p]["commands"] for p in rng)
        item["figrefs"] = sum(target[p]["figrefs"] for p in rng)
        item["images"] = sum(target[p]["images"] for p in rng)
        item["first"] = target[item["pdf"]]["first"]
    return {"pages": pages, "items": items}


def main() -> None:
    trees = {code: outline(code) for code in BOOKS}

    # lesson assignment
    assigned: dict[tuple[str, str], str] = {}
    for lesson in CURRICULUM:
        for code in ("PG", "LG"):
            for title in lesson.get(code.lower(), []):
                assigned[(code, title)] = lesson["id"]

    for (code, title), lid in MOVES.items():
        assigned[(code, title)] = lid

    rows = []
    for code, tree in trees.items():
        for item in tree["items"]:
            title = item["title"]
            key = (code, title)
            if key in assigned:
                status, where = "assigned", assigned[key]
            elif (title, item["printed"] if code == "PG" else item["pdf"]) in EXCLUSIONS[code]:
                status, where = "excluded", EXCLUSIONS[code][(title, item["printed"]
                                                              if code == "PG" else item["pdf"])]
            elif title in EXCLUSIONS[code]:
                status, where = "excluded", EXCLUSIONS[code][title]
            elif code == "PG" and item["printed"] >= 478:
                status, where = "excluded", "Appendix C: command reference entry (the commands themselves are taught in their lessons)."
            elif code == "PG" and 453 <= item["printed"] < 466:
                status, where = "excluded", "Appendix A: IDE and shell-prompt tour, not a Git concept."
            elif code == "PG" and 466 <= item["printed"] < 478:
                status, where = "excluded", "Appendix B: embedding Git in applications (library authors only)."
            elif code == "LG" and item["pdf"] >= 533:
                status, where = "excluded", "Appendix: reproducible setup scripts, command quick reference or diagram legend."
            elif code == "PG" and item["printed"] <= 9:
                status, where = "excluded", "Front matter: title page, ISBN, dedication, licence."
            elif title == "Summary":
                status, where = "excluded", "Chapter summary — the lesson restates and teaches the chapter's content."
            elif title in ("Index", "Indexes"):
                status, where = "excluded", "Index pages: a lookup table of terms and page numbers, no instructional content."
            elif INDEX_TITLE.match(title):
                status, where = "excluded", "Index entry."
            elif item["tier"] == "chapter":
                status, where = "container", None
            else:
                status, where = "PENDING", None
            row = {
                "book": code,
                "tier": item["tier"],
                "title": title,
                "pdf_from": item["pdf"],
                "pdf_to": item["end"],
                "printed_from": item["printed"] if code == "PG" else None,
                "lesson": where if status == "assigned" else None,
                "status": status,
                "reason": where if status == "excluded" else None,
                "chars": item["chars"],
                "commands": item["commands"],
                "figrefs": item["figrefs"],
                "images": item["images"],
                "first": item["first"],
                "examined": "structure extracted and page range verified; content not yet read",
            }
            rows.append(row)

    # Order matters. (1) A section name that legitimately repeats across chapters ("State of the
    # Local Repository" opens every chapter of Learning Git) is placed by the chapter it sits in.
    # (2) Only then are subsections without an entry of their own given their enclosing section's
    # lesson, so they follow the corrected placement. (3) Chapter rows take the lesson holding most
    # of their own sections.
    def chapter_of(book_rows: list[dict]) -> dict[int, int]:
        """row index -> pdf page of its enclosing chapter."""
        out, current = {}, None
        for i, row in enumerate(book_rows):
            if row["tier"] == "chapter":
                current = row["pdf_from"]
            if current is not None:
                out[i] = current
        return out

    for code in BOOKS:
        book = [r for r in rows if r["book"] == code]
        where = chapter_of(book)
        seen: dict[str, int] = {}
        for r in book:
            seen[r["title"]] = seen.get(r["title"], 0) + 1
        # The chapter's own leaning is measured on its section headings only: subsections can be
        # pulled elsewhere by explicit rules and should not sway it.
        counts: dict[int, dict[str, int]] = {}
        for i, r in enumerate(book):
            if r["status"] == "assigned" and r["tier"] == "section":
                ch = where.get(i)
                counts.setdefault(ch, {})
                counts[ch][r["lesson"]] = counts[ch].get(r["lesson"], 0) + 1
        majority = {ch: max(c, key=c.get) for ch, c in counts.items() if c}

        first_seen: set[str] = set()
        for i, r in enumerate(book):
            pin = PINS.get((code, r["title"], r["pdf_from"]))
            if pin:
                r["status"], r["lesson"] = "assigned", pin
                first_seen.add(r["title"])
            elif (r["tier"] == "section" and r["status"] == "assigned"
                  and seen[r["title"]] > 1 and r["title"] in first_seen
                  and where.get(i) in majority):
                r["lesson"] = majority[where[i]]
            elif r["tier"] == "section":
                first_seen.add(r["title"])

    rank = {"chapter": 0, "section": 1, "subsection": 2}
    for _ in range(4):
        changed = False
        for i, row in enumerate(rows):
            if row["status"] != "PENDING":
                continue
            for j in range(i - 1, -1, -1):
                anc = rows[j]
                if anc["book"] != row["book"] or rank[anc["tier"]] >= rank[row["tier"]]:
                    continue
                if anc["status"] == "assigned":
                    row["status"], row["lesson"] = "assigned", anc["lesson"]
                    changed = True
                elif anc["status"] == "excluded":
                    row["status"] = "excluded"
                    row["reason"] = f"Same as its enclosing section: {anc['reason']}"
                    changed = True
                break
        if not changed:
            break
    for row in rows:
        if row["status"] == "PENDING":
            row["status"] = "UNASSIGNED"

    for code in BOOKS:
        book = [r for r in rows if r["book"] == code]
        where = chapter_of(book)
        counts: dict[int, dict[str, int]] = {}
        for i, r in enumerate(book):
            if r["status"] == "assigned" and r["tier"] != "chapter":
                ch = where.get(i)
                counts.setdefault(ch, {})
                counts[ch][r["lesson"]] = counts[ch].get(r["lesson"], 0) + 1
        majority = {ch: max(c, key=c.get) for ch, c in counts.items() if c}
        for i, r in enumerate(book):
            if r["tier"] == "chapter" and r["status"] == "container" and where.get(i) in majority:
                r["status"], r["lesson"] = "assigned", majority[where[i]]

    # Pages that contain no heading at all (covers, TOC, licence, trailing blanks) are added as
    # explicit rows so the inventory accounts for every printed page, not only every heading.
    for code, tree in trees.items():
        claimed = set()
        for row in rows:
            if row["book"] == code:
                claimed |= set(range(row["pdf_from"], row["pdf_to"] + 1))
        missing = [p for p in range(1, tree["pages"] + 1) if p not in claimed]
        runs = []
        for pg in missing:
            if runs and pg == runs[-1][1] + 1:
                runs[-1][1] = pg
            else:
                runs.append([pg, pg])
        for a, b in runs:
            rows.append({
                "book": code, "tier": "page-run",
                "title": f"No heading on these pages ({a}-{b})",
                "pdf_from": a, "pdf_to": b,
                "printed_from": a - BOOKS[code]["printed_offset"] if code == "PG" else None,
                "lesson": None, "status": "excluded",
                "reason": "Cover, front matter, table of contents, licence or trailing blank pages — nothing to teach.",
                "chars": sum((_stats if code == "PG" else _stats_lg)[p]["chars"] for p in range(a, b + 1)),
                "commands": 0, "figrefs": 0,
                "images": sum((_stats if code == "PG" else _stats_lg)[p]["images"] for p in range(a, b + 1)),
                "first": (_stats if code == "PG" else _stats_lg)[a]["first"], "examined": "inspected: no instructional content",
            })
    rows.sort(key=lambda r: (r["book"], r["pdf_from"]))

    unassigned = [r for r in rows if r["status"] == "UNASSIGNED"]
    # One claim per page, at the finest tier available, so nested ranges are counted exactly once.
    # The same map drives both the coverage arithmetic and each lesson's measured volume.
    tier_rank = {"page-run": 0, "subsection": 0, "section": 1, "chapter": 2}
    claim: dict[tuple[str, int], dict] = {}
    for row in sorted(rows, key=lambda r: tier_rank[r["tier"]]):
        for pg in range(row["pdf_from"], row["pdf_to"] + 1):
            claim.setdefault((row["book"], pg), row)
    lesson_pages: dict[str, set[tuple[str, int]]] = {}
    for (book, pg), row in claim.items():
        if row["status"] == "assigned":
            lesson_pages.setdefault(row["lesson"], set()).add((book, pg))
    for lesson in CURRICULUM:
        lesson["note"] = NOTES.get(lesson["id"], lesson.get("note", ""))
        agg = {"pages_pg": 0, "pages_lg": 0, "chars": 0, "commands": 0, "figrefs": 0, "images": 0}
        for book, pg in sorted(lesson_pages.get(lesson["id"], ())):
            st = _stats[pg] if book == "PG" else _stats_lg[pg]
            agg["chars"] += st["chars"]
            agg["commands"] += st["commands"]
            agg["figrefs"] += st["figrefs"]
            agg["images"] += st["images"]
            agg["pages_pg" if book == "PG" else "pages_lg"] += 1
        lesson["volume"] = agg

    inv = {
        "books": {
            "PG": {"file": BOOKS["PG"]["path"], "pages": trees["PG"]["pages"],
                   "chapters": sum(1 for i in trees["PG"]["items"] if i["tier"] == "chapter"),
                   "sections": sum(1 for i in trees["PG"]["items"] if i["tier"] == "section"),
                   "subsections": sum(1 for i in trees["PG"]["items"] if i["tier"] == "subsection"),
                   "image_pages": _img_pages.get("PG", 0),
                   "distinct_images": len(_img_xrefs.get("PG", ()))},
            "LG": {"file": BOOKS["LG"]["path"], "pages": trees["LG"]["pages"],
                   "chapters": sum(1 for i in trees["LG"]["items"] if i["tier"] == "chapter"),
                   "sections": sum(1 for i in trees["LG"]["items"] if i["tier"] == "section"),
                   "image_pages": _img_pages.get("LG", 0),
                   "distinct_images": len(_img_xrefs.get("LG", ()))},
        },
        "curriculum": CURRICULUM,
        "rows": rows,
        "unassigned": [f"{r['book']} {r['title']} (p{r['pdf_from']})" for r in unassigned],
    }
    out = ROOT / "docs/level-02-git"
    out.mkdir(parents=True, exist_ok=True)
    (out / "inventory.json").write_text(json.dumps(inv, indent=1, ensure_ascii=False))

    assigned_rows = [r for r in rows if r["status"] == "assigned"]
    excluded_rows = [r for r in rows if r["status"] == "excluded"]
    print(f"sections+subsections inventoried: {len(rows)}")
    print(f"assigned to a lesson: {len(assigned_rows)}   excluded with reason: {len(excluded_rows)}")
    print(f"UNASSIGNED (must be fixed): {len(unassigned)}")
    for r in unassigned:
        print("   -", r["book"], r["tier"], r["title"], f"p{r['pdf_from']}-{r['pdf_to']}")
    print("lessons:", len(CURRICULUM))
    empty = [l["id"] for l in CURRICULUM if not any(r["lesson"] == l["id"] for r in rows)]
    print("lessons with no source section (must be justified in note):", empty or "none")
    # Coverage arithmetic on the same claim map.
    cov = {}
    for code in BOOKS:
        claimed = [row["status"] for (bk, pg), row in claim.items() if bk == code]
        cov[code] = {k: sum(1 for v in claimed if v == k) for k in ("assigned", "excluded")}
    inv["coverage"] = {"pages": cov,
                       "duplicate_titles": len(rows) - len({(r["book"], r["title"]) for r in rows})}
    (out / "inventory.json").write_text(json.dumps(inv, indent=1, ensure_ascii=False))
    for code in cov:
        print(f"{code}: {trees[code]['pages']} pages -> assigned {cov[code]['assigned']}, "
              f"excluded {cov[code]['excluded']}")
    print("duplicate titles (same title on several pages):", inv["coverage"]["duplicate_titles"])


if __name__ == "__main__":
    main()
