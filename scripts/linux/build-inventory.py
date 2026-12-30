"""Build the level-03 source inventory from the two Linux books.

Everything structural here is extracted from the PDFs' own outlines
(`page.get_toc()`), so a section's page range is the book's, not a guess:

  TLC = The Linux Command Line, 2nd edition (504 PDF pages, printed = PDF - 32)
  HLW = How Linux Works, 3rd edition (524 PDF pages, no page numbers in the text
        layer, so HLW is cited by PDF page throughout — the same convention the
        Git course used for Learning Git)

Every level-2 outline entry (a section) owns the pages from its heading up to the
next heading of the same or a higher tier. The curriculum map assigns each section
to a planned lesson, or records why it is excluded, so the ledger has one row per
section rather than one row per chapter. An unassigned section is a failure.

Run from the repo root:  python3 scripts/linux/build-inventory.py
"""

from __future__ import annotations

import json
import pathlib
import re
import sys

import pymupdf

ROOT = pathlib.Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs/level-03-linux"

BOOKS = {
    "TLC": {"path": "Linux/thelinuxcommandline.pdf", "printed_offset": 32},
    "HLW": {"path": "Linux/How Linux Works - Brian Ward.pdf", "printed_offset": None},
}

# --------------------------------------------------------------------------- curriculum
# One lesson: id, unit, title, note, and the sections it owns, as
# (book, chapter substring, section substring). An empty section substring owns
# every section of that chapter. Chapter substrings must be unique in the book.
C = dict
CURRICULUM = [
    # ---------------------------------------------------------------- Unit 1 · Foundations
    C(id="L01", unit="1 · Foundations", title="What a shell is, and what a terminal is not",
      why="The shell is a program, not the terminal and not the kernel. Everything later assumes this.",
      src=[("TLC", "Introduction", ""),
           
           ("TLC", "Chapter 1:", ""),
           ("HLW", "2. Basic Commands", "2.1 The Bourne Shell"),
           ("HLW", "2. Basic Commands", "2.2 Using the Shell")]),
    C(id="L02", unit="1 · Foundations", title="The machine under the prompt: kernel, user space, users",
      why="HLW's levels-and-layers picture: what the kernel guarantees, what a user process is, why the shell is a user process.",
      src=[("HLW", "1. The Big Picture", ""),
           ("HLW", "2. Basic Commands", "2.21 Looking Forward")]),
    C(id="L03", unit="1 · Foundations", title="Navigation and the filesystem tree",
      why="One tree, one current directory, and the commands that read it.",
      src=[("TLC", "Chapter 2:", ""),
           ("HLW", "2. Basic Commands", "2.4 Navigating Directories"),
           ("HLW", "2. Basic Commands", "2.19 Linux Directory Hierarchy"),
           ("HLW", "2. Basic Commands", "2.5.3 pwd")]),
    C(id="L04", unit="1 · Foundations", title="What a file is: ls in long format, file, less, links",
      why="Read the long listing as data: type, permissions, links, owner, size, time, name.",
      src=[("TLC", "Chapter 3:", ""),
           ("HLW", "2. Basic Commands", "2.3 Basic Commands"),
           ("HLW", "2. Basic Commands", "2.5.5 file")]),
    C(id="L05", unit="1 · Foundations", title="Manipulating files: wildcards, mkdir, cp, mv, rm, ln",
      why="The destructive commands, and the arithmetic of links and overwrites.",
      src=[("TLC", "Chapter 4:", ""),
           ("HLW", "2. Basic Commands", "2.3.2 cp"),
           ("HLW", "2. Basic Commands", "2.3.3 mv"),
           ("HLW", "2. Basic Commands", "2.3.4 touch"),
           ("HLW", "2. Basic Commands", "2.3.5 rm"),
           ("HLW", "2. Basic Commands", "2.3.6 echo")]),
    C(id="L06", unit="1 · Foundations", title="Commands are programs: types, help, aliases, history, editing",
      why="How the shell finds a word you typed, how to ask Gitless tools what they do, and how to stop retyping.",
      src=[("TLC", "Chapter 5:", ""),
           ("TLC", "Chapter 8:", ""),
           ("HLW", "2. Basic Commands", "2.9 The Command Path"),
           ("HLW", "2. Basic Commands", "2.10 Special Characters"),
           ("HLW", "2. Basic Commands", "2.13 Getting Online Help"),
           ("HLW", "2. Basic Commands", "2.11 Command-Line Editing")]),

    # ---------------------------------------------------------- Unit 2 · Streams and text
    C(id="L07", unit="2 · Streams and text", title="Redirection: three streams, files, and /dev/null",
      why="stdout, stderr and stdin are file descriptors; redirection is how you point them somewhere else.",
      src=[("TLC", "Chapter 6:", "Standard Input"),
           ("TLC", "Chapter 6:", "Redirecting Standard Output"),
           ("TLC", "Chapter 6:", "Redirecting Standard Error"),
           ("TLC", "Chapter 6:", "Redirecting Standard Input"),
           ("HLW", "2. Basic Commands", "2.14 Shell Input and Output"),
           ("HLW", "2. Basic Commands", "2.15 Understanding Error Messages")]),
    C(id="L08", unit="2 · Streams and text", title="Pipes and filters: a command line is a pipeline",
      why="Pipelines are the composition rule; every later text tool depends on them.",
      src=[("TLC", "Chapter 6:", "Pipelines"),
           ("TLC", "Chapter 6:", "Summing Up")]),
    C(id="L09", unit="2 · Streams and text", title="Expansion and quoting: what the shell does before the command runs",
      why="Brace, tilde, parameter, arithmetic, command substitution and pathname expansion, then quoting rules that switch them off.",
      src=[("TLC", "Chapter 7:", "")]),
    C(id="L10", unit="2 · Streams and text", title="Regular expressions and grep",
      why="The pattern language under grep, sed, awk and most of what follows.",
      src=[("TLC", "Chapter 19:", ""),
           ("HLW", "2. Basic Commands", "2.5.1 grep")]),
    C(id="L11", unit="2 · Streams and text", title="Text processing: sorting, slicing, joining, comparing",
      why="The workhorses that turn a pipeline into an answer.",
      src=[("TLC", "Chapter 20:", "Applications of Text"),
           ("TLC", "Chapter 20:", "Revisiting Some Old Friends"),
           ("TLC", "Chapter 20:", "Slicing and Dicing"),
           ("TLC", "Chapter 20:", "Comparing Text"),
           ("TLC", "Chapter 20:", "Extra Credit"),
           ("HLW", "2. Basic Commands", "2.5 Intermediate Commands"),
           ("HLW", "2. Basic Commands", "2.5.2 less"),
           ("HLW", "2. Basic Commands", "2.5.4 diff"),
           ("HLW", "2. Basic Commands", "2.5.7 head and tail"),
           ("HLW", "2. Basic Commands", "2.5.8 sort")]),
    C(id="L12", unit="2 · Streams and text", title="Editing on the fly: sed, awk and formatted output",
      why="Stream editors rewrite text without a text editor; printf and column make output legible.",
      src=[("TLC", "Chapter 20:", "Editing on the Fly"),
           ("TLC", "Chapter 21:", "")]),
    C(id="L13", unit="2 · Streams and text", title="Finding files: locate, find and the paths they search",
      why="Searching a filesystem is not searching a file; find is the general tool and its expression language matters.",
      src=[("TLC", "Chapter 17:", ""),
           ("HLW", "2. Basic Commands", "2.5.6 find and locate")]),

    # ------------------------------------------------------------- Unit 3 · The machine
    C(id="L14", unit="3 · The machine", title="Permissions: mode bits, chmod, umask, special bits",
      why="rwx is three groups of three bits; umask decides defaults; setuid/setgid/sticky change who runs what.",
      src=[("TLC", "Chapter 9:", "Owners, Group Members"),
           ("TLC", "Chapter 9:", "Reading, Writing, and Executing"),
           ("HLW", "2. Basic Commands", "2.17 File Modes and Permissions")]),
    C(id="L15", unit="3 · The machine", title="Users, groups and becoming root",
      why="Who you are is a number; su and sudo are how you change it, and /etc/passwd is where it is written.",
      src=[("TLC", "Chapter 9:", "Changing Identities"),
           ("TLC", "Chapter 9:", "Exercising Our Privileges"),
           ("TLC", "Chapter 9:", "Changing Your Password"),
           ("TLC", "Chapter 9:", "Summing Up"),
           ("HLW", "2. Basic Commands", "2.6 Changing Your Password"),
           ("HLW", "2. Basic Commands", "2.20 Running Commands as the Superuser"),
           ("HLW", "7. System Configuration", "7.3 User Management Files"),
           ("HLW", "7. System Configuration", "7.8 Understanding User IDs"),
           ("HLW", "7. System Configuration", "7.9 User Identification"),
           ("HLW", "7. System Configuration", "7.10 PAM")]),
    C(id="L16", unit="3 · The machine", title="Processes: what runs, what ps shows, and signals",
      why="A process is a running program with a PID, a parent, and a state; kill sends signals, not commands.",
      src=[("TLC", "Chapter 10:", ""),
           ("HLW", "2. Basic Commands", "2.16 Listing and Manipulating Processes"),
           ("HLW", "8. A Closer Look", "8.1 Tracking Processes")]),
    C(id="L17", unit="3 · The machine", title="Resource use: CPU time, load, memory, I/O, priorities",
      why="What 'the machine is slow' actually means, measured.",
      src=[("HLW", "8. A Closer Look", "8.2 Finding Open Files"),
           ("HLW", "8. A Closer Look", "8.3 Tracing Program Execution"),
           ("HLW", "8. A Closer Look", "8.4 Threads"),
           ("HLW", "8. A Closer Look", "8.5 Introduction to Resource Monitoring"),
           ("HLW", "8. A Closer Look", "8.6 Measuring CPU Time"),
           ("HLW", "8. A Closer Look", "8.7 Adjusting Process Priorities"),
           ("HLW", "8. A Closer Look", "8.8 Load Averages"),
           ("HLW", "8. A Closer Look", "8.9 Memory"),
           ("HLW", "8. A Closer Look", "8.10 Monitoring CPU and Memory"),
           ("HLW", "8. A Closer Look", "8.11 I/O Monitoring"),
           ("HLW", "8. A Closer Look", "8.12 Per-Process Monitoring"),
           ("HLW", "8. A Closer Look", "8.13 Further Topics")]),
    C(id="L18", unit="3 · The machine", title="Devices and mounts: /dev, /sys, dd, and what attaches where",
      why="Everything is a file, including hardware; a mount is how a filesystem appears in the tree.",
      src=[("TLC", "Chapter 15:", "Mounting and Unmounting"),
           ("TLC", "Chapter 15:", "Moving Data Directly"),
           ("TLC", "Chapter 15:", "Writing CD-ROM Images"),
           ("TLC", "Chapter 15:", "Mounting an ISO Image Directly"),
           ("TLC", "Chapter 15:", "Blanking a Rewritable CD-ROM"),
           ("TLC", "Chapter 15:", "Writing an Image"),
           ("TLC", "Chapter 15:", "Extra Credit"),
           ("TLC", "Chapter 15:", "Summing Up"),
           ("HLW", "3. Devices", "")]),
    C(id="L19", unit="3 · The machine", title="Disks and filesystems: partitions, inodes, swap",
      why="What a filesystem stores, what an inode is, and what happens when you fill a disk.",
      src=[("TLC", "Chapter 15:", "Creating New File Systems"),
           ("TLC", "Chapter 15:", "Testing and Repairing"),
           ("HLW", "4. Disks and Filesystems", "")]),

    # ---------------------------------------------------------------- Unit 4 · The system
    C(id="L20", unit="4 · The system", title="How the machine boots",
      why="Firmware to bootloader to kernel to init: where a service's life begins.",
      note="Book-derived from HLW only: TLCL has no boot chapter, and its one shutdown section belongs to L16.",
      src=[("HLW", "5. How the Linux Kernel Boots", "")]),
    C(id="L21", unit="4 · The system", title="init, systemd and what a service is",
      why="Units, targets, dependencies and logs — the vocabulary a deploy script has to speak.",
      src=[("HLW", "6. How User Space Starts", ""),
           ("HLW", "7. System Configuration", "7.4 getty and login"),
           ("HLW", "10. Network Applications", "10.1 The Basics of Services")]),
    C(id="L22", unit="4 · The system", title="Logs, time and scheduled jobs: journalctl, date, cron, at",
      why="The operational clock: what happened, when, and what runs on a schedule.",
      src=[("HLW", "7. System Configuration", "7.1 The Structure of /etc"),
           ("HLW", "7. System Configuration", "7.2 System Logging"),
           ("HLW", "7. System Configuration", "7.5 Setting the Time"),
           ("HLW", "7. System Configuration", "7.6 Scheduling Recurring Tasks"),
           ("HLW", "7. System Configuration", "7.7 Scheduling One-Time Tasks"),
           ("HLW", "7. System Configuration", "7.11 Looking Forward")]),
    C(id="L23", unit="4 · The system", title="The environment: variables, startup files, PATH and dot files",
      why="Why a command works in your shell and not in cron, and where to write the difference down.",
      src=[("TLC", "Chapter 11:", ""),
           ("HLW", "2. Basic Commands", "2.7 Dot Files"),
           ("HLW", "2. Basic Commands", "2.8 Environment and Shell Variables"),
           ("HLW", "13. User Environments", "")]),

    # --------------------------------------------------------------- Unit 5 · Scripting
    C(id="L24", unit="5 · Scripting", title="Your first script: shebang, executability, PATH",
      why="A script is a text file the kernel agrees to run; the shebang decides with what.",
      src=[("TLC", "Chapter 24:", ""),
           ("HLW", "11. Introduction to Shell Scripts", "11.1 Shell Script Basics")]),
    C(id="L25", unit="5 · Scripting", title="Variables, constants, substitution and here documents",
      why="State in a shell is a string; here documents are how you pass a block of text to a program.",
      src=[("TLC", "Chapter 25:", ""),
           ("HLW", "11. Introduction to Shell Scripts", "11.2 Quoting and Literals"),
           ("HLW", "11. Introduction to Shell Scripts", "11.3 Special Variables"),
           ("HLW", "11. Introduction to Shell Scripts", "11.7 Command Substitution"),
           ("HLW", "11. Introduction to Shell Scripts", "11.9 Here Documents")]),
    C(id="L26", unit="5 · Scripting", title="Functions and top-down design",
      why="How to keep a growing script readable: functions, locals, and a plan written before the code.",
      src=[("TLC", "Chapter 26:", ""),
           ("HLW", "11. Introduction to Shell Scripts", "11.11 Subshells"),
           ("HLW", "11. Introduction to Shell Scripts", "11.12 Including Other Files"),
           ("HLW", "11. Introduction to Shell Scripts", "11.13 Reading User Input"),
           ("HLW", "11. Introduction to Shell Scripts", "11.14 When (Not) to Use Shell Scripts")]),
    C(id="L27", unit="5 · Scripting", title="Branching: if, test, [[ ]] and exit status",
      why="Every command answers with a number; if reads that number.",
      src=[("TLC", "Chapter 27:", ""),
           ("HLW", "11. Introduction to Shell Scripts", "11.4 Exit Codes"),
           ("HLW", "11. Introduction to Shell Scripts", "11.5 Conditionals")]),
    C(id="L28", unit="5 · Scripting", title="Loops: while, until and for",
      why="Iteration over counters, lines and files, and how to stop it cleanly.",
      src=[("TLC", "Chapter 29:", ""),
           ("TLC", "Chapter 33:", ""),
           ("HLW", "11. Introduction to Shell Scripts", "11.6 Loops"),
           ("HLW", "11. Introduction to Shell Scripts", "11.8 Temporary File Management")]),
    C(id="L29", unit="5 · Scripting", title="Reading input, menus and case",
      why="Interactive scripts need validation and a branch on many values, not a chain of ifs.",
      src=[("TLC", "Chapter 28:", ""),
           ("TLC", "Chapter 31:", "")]),
    C(id="L30", unit="5 · Scripting", title="Positional parameters: turning a script into a tool",
      why="Arguments, options, shift and usage — the difference between a snippet and a command.",
      src=[("TLC", "Chapter 32:", ""),
           ("HLW", "11. Introduction to Shell Scripts", "11.10 Important Shell Script Utilities")]),
    C(id="L31", unit="5 · Scripting", title="Strings, numbers, arithmetic and arrays",
      why="Parameter expansion and arithmetic are the shell's only real data types; arrays are the one container.",
      src=[("TLC", "Chapter 34:", ""),
           ("TLC", "Chapter 35:", "")]),
    C(id="L32", unit="5 · Scripting", title="Troubleshooting: syntax, logic, set -x, traps",
      why="How to find the bug when the script is the program, and how to leave the system clean when it fails.",
      src=[("TLC", "Chapter 30:", ""),
           ("TLC", "Chapter 36:", "")]),

    # ------------------------------------------------------ Unit 6 · Network and operations
    C(id="L33", unit="6 · Network and operations", title="Networking: addresses, routes, DNS and diagnostics",
      why="Enough of layers, interfaces and sockets to debug 'it cannot reach the service'.",
      src=[("TLC", "Chapter 16:", "Examining and Monitoring"),
           ("HLW", "9. Understanding your Network", ""),
           ("HLW", "10. Network Applications", "10.5 Diagnostic Tools"),
           ("HLW", "10. Network Applications", "10.9 Sockets"),
           ("HLW", "10. Network Applications", "10.10 Unix Domain Sockets")]),
    C(id="L34", unit="6 · Network and operations", title="SSH: keys, agents, tunnels and remote commands",
      why="The remote shell is the deployment transport; keys and host verification are the security model.",
      src=[("TLC", "Chapter 16:", "Secure Communication"),
           ("TLC", "Chapter 16:", "Summing Up"),
           ("HLW", "10. Network Applications", "10.2 Network Servers"),
           ("HLW", "10. Network Applications", "10.3 Secure Shell"),
           ("HLW", "10. Network Applications", "10.4 The inetd and xinetd Daemons"),
           ("HLW", "10. Network Applications", "10.7 Network Security"),
           ("HLW", "10. Network Applications", "10.8 Looking Forward")]),
    C(id="L35", unit="6 · Network and operations", title="Moving files: scp, rsync, NFS and Samba",
      why="Copying a tree correctly, and the difference between a copy and a shared filesystem.",
      src=[("TLC", "Chapter 16:", "Transporting Files"),
           ("HLW", "10. Network Applications", "10.6 Remote Procedure Call"),
           ("HLW", "12. Moving Files", "")]),
    C(id="L36", unit="6 · Network and operations", title="Archiving and compression: tar, gzip, xz, zip",
      why="Bundling a tree into one file and back, and why the two operations are separate.",
      src=[("TLC", "Chapter 18:", ""),
           ("HLW", "2. Basic Commands", "2.18 Archiving and Compressing Files")]),
    C(id="L37", unit="6 · Network and operations", title="Packages and building from source",
      why="Where software comes from: a package manager, or a tarball and a compiler.",
      src=[("TLC", "Chapter 14:", ""),
           ("TLC", "Chapter 23:", ""),
           ("HLW", "15. Development Tools", ""),
           ("HLW", "16. Introduction to Compiling", "")]),
    C(id="L38", unit="6 · Network and operations", title="The deploy script: provision, run, roll back",
      why="The level's artefact: one script that installs, starts a service, health-checks it, and can undo itself.",
      src=[("HLW", "17. Building on the Basics", ""),
           ("TLC", "Chapter 20:", "Summing Up")]),

    # ------------------------------------------------------------------------ Appendix
    C(id="A1", unit="Appendix A · Optional", title="vi, the prompt, and the interactive shell, in depth",
      optional=True,
      why="Optional: the editor you will meet on every server, and a prompt that tells you where you are.",
      src=[("TLC", "Chapter 12:", ""),
           ("TLC", "Chapter 13:", ""),
           ("HLW", "2. Basic Commands", "2.12 Text Editors")]),
]

# Whole chapters that are deliberately not taught, with the reason recorded.
# Every excluded chapter must appear here; every chapter not here must be assigned.
EXCLUDE = [
    ("TLC", "Brief Contents", "front matter — the book's own table of contents."),
    ("TLC", "Contents in Detail", "front matter — the book's own table of contents."),
    ("TLC", "Acknowledgments", "front matter."),
    ("TLC", "Index", "index — no instructional content."),
    ("TLC", "Chapter 22:", "printing on paper: a real skill, but outside a server-focused command-line level."),
    ("HLW", "Preface", "front matter."),
    ("HLW", "Acknowledgments", "front matter."),
    ("HLW", "Bibliography", "bibliography."),
    ("HLW", "Updates", "release notes for the book."),
    ("HLW", "Index", "index — no instructional content."),
    ("HLW", "About the Author", "front matter."),
    ("HLW", "Copyright", "front matter."),
    ("HLW", "Praise", "front matter."),
    ("HLW", "How Linux Works: What Every", "cover."),
    ("HLW", "14. A Brief Survey", "desktop survey: the level is about servers and the shell, and this chapter is the one part of HLW that is not."),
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
                "first": pymupdf.open(ROOT / BOOKS[book]["path"])[a - 1].get_text().strip().splitlines()[0][:120]
                if a <= pymupdf.open(ROOT / BOOKS[book]["path"]).page_count else "",
            })

    if unassigned:
        print("UNASSIGNED SECTIONS (fix the curriculum map):")
        for line in unassigned:
            print("  ", line)
        sys.exit(1)

    curriculum = []
    for lesson in CURRICULUM:
        vol = {"pages_tlc": 0, "pages_hlw": 0, "chars": 0, "commands": 0, "figrefs": 0, "images": 0}
        for row in rows_out:
            if row["lesson"] != lesson["id"]:
                continue
            vol["chars"] += row["chars"]
            vol["commands"] += row["commands"]
            vol["figrefs"] += row["figrefs"]
            vol["images"] += row["images"]
            pages = row["pdf_to"] - row["pdf_from"] + 1
            vol["pages_tlc" if row["book"] == "TLC" else "pages_hlw"] += pages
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
        "_note": "Generated by scripts/linux/build-inventory.py from the two book PDFs' outlines "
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
