# What version control is, and why distributed won

This lesson answers three questions, in order. What is version control, and what exactly does it
promise? What did people use before it, and why did each attempt fall short? And why did the
distributed model — the one Git implements — displace the centralised one that had been the industry
standard for years?

Everything below is either quoted from the two books with a page, or marked as a synthesis of both,
or marked as general knowledge that neither book states on the pages cited.

## 1. The problem: what fails without one

*Pro Git* opens by describing what most people do when they have not adopted a version control system
yet: they copy files into another directory, usually a directory with a date in its name. It calls the
approach "very common because it is so simple" and then "incredibly error prone", because it is easy
to forget which directory you are in and either write to the wrong file or copy over files you did not
mean to (PG p. 10).

That is not a caricature. Run the method on the smallest realistic project — a document edited three
times — and you get a directory like this:

```bash
$ printf 'It was a dark night.\n' > ch1.txt
$ cp ch1.txt ch1-monday.txt
$ printf 'It was a dark and stormy night.\n' > ch1.txt
$ cp ch1.txt ch1-wednesday.txt
$ printf 'It was a dark and stormy night.\nThe ship creaked.\n' > ch1.txt
$ cp ch1.txt ch1-friday.txt
$ ls -1
ch1-friday.txt
ch1-monday.txt
ch1-wednesday.txt
ch1.txt
```

Four files, three versions, one question that the filesystem cannot answer: **which of these is the
project?** There are now three distinct failures, and it is worth naming them separately, because each
generation of tool in §3 was invented to fix a different one.

| Failure | What it means | What the copy method gives you |
| --- | --- | --- |
| **Identity** | Which copy is current, which are old, which are abandoned experiments? | A guess from filenames and timestamps |
| **Provenance** | Why did this line change, who changed it, and what did it say before? | Nothing. `diff` tells you *that* two copies differ, never why |
| **Combination** | Two people edited at once — whose change wins, and what was lost? | Manual copying, and whatever you notice |

The identity failure is the one you feel first. The provenance failure is the one that costs you a day
six months later, when a paragraph turns up wrong and nobody remembers writing it. The combination
failure is the one that makes collaboration impossible rather than merely painful: with copies, every
merge is a hand-edit, and every hand-edit can silently drop someone's work.

It is worth being precise about one thing the filesystem *does* give you: a modification time. That is
a timestamp on a file, not a version of a project. It records when bytes last changed on that disk,
not what the project looked like, not what changed, and not why. Everything a version control system
adds is on top of that gap. *(Synthesis: PG p. 10 states the failure modes of copying; the
timestamp-versus-version distinction is mine.)*

## 2. The definition, and the promise it makes

*Pro Git* defines the subject in one sentence:

> Version control is a system that records changes to a file or set of files over time so that you can
> recall specific versions later. — PG p. 10

*Learning Git* defines it from the other end, from the user's project rather than the machine's
records:

> Git is a technology that can be used to track changes to a project and to help multiple people to
> collaborate on a project. — LG PDF p. 22

and immediately makes the definition concrete: a project version controlled by Git "consists of a
folder with files in it", and Git "tracks the changes that are made to the files in the project"
(LG PDF p. 22).

The two definitions are compatible but not identical, and the difference is instructive. PG's definition
is about **recall**: it is a history machine, and everything else — collaboration, blame, comparison —
is a use of history. LG's definition puts **collaboration** beside history from the first sentence,
because for a reader starting today, the collaboration is the reason they will adopt Git. Both are
right about the same object. The rest of this lesson mostly develops PG's list of capabilities, because
each capability maps onto a command you will learn in a later lesson.

PG's concrete promises (all from PG p. 10):

| Promise | What it means in practice | Where the command is taught |
| --- | --- | --- |
| Revert selected files to a previous state | Undo one file without touching the others | L09 |
| Revert the entire project to a previous state | Move the whole tree back to an earlier point | L09, L20 |
| Compare changes over time | See what changed between any two versions | L06, L08 |
| See who last modified something | Attribute a line to a commit and an author | L22 |
| See who introduced an issue and when | Find the commit that broke it | L22 |
| Recover lost files | Get back work you deleted or overwrote | L38 |
| "all this for very little overhead" | Storage and speed stay proportionate to the change, not the project | L36 |

LG adds a warning that is worth keeping: Git is powerful, it has many features, and it "was originally
designed to be used in the command line", which is part of why using it "is a bit more complicated than
just selecting File→Save on your computer" (LG PDF p. 22). That is not a complaint to be fixed by a
GUI; it is a hint about the right mental approach. Git is a small set of concepts applied consistently,
not a menu of features — which is why this course teaches the model first and the commands second.

Two further points from the same passage are easy to skim past and matter later. First, source code is
only the book's running example; PG says explicitly that you can version-control "nearly any type of
file on a computer" (PG p. 10), and LG makes the same move with a book manuscript (LG PDF pp. 22–23).
Second, PG notes the price honestly: version control is not automatic. Someone has to decide what a
version is and record it. That decision is what a **commit** is, and §5 defines it.

## 3. Three generations, and what each one fixed

PG tells the history as a sequence of tools, each invented because the previous one could not do
something its users needed (PG pp. 10–13). The sequence is not decoration: every phrase in it —
"local", "centralised", "distributed" — describes **where the history lives**, and that single fact
determines what the tool can do when the network, the server, or a colleague misbehaves.

### 3.1 Local version control: history on one machine

A local VCS is "a simple database that kept all the changes to files under revision control" (PG
p. 10), living on your own computer. PG's Figure 1 (PG p. 11) draws it, and the drawing is worth
reading carefully because it is the shape all later versions extend: a single box labelled **Local
Computer**; inside it, a **Version Database** holding **Version 1**, **Version 2** and **Version 3**
stacked oldest at the bottom; and, outside the database, one **File** under a heading **Checkout**,
connected by a line to **Version 3** — the latest. *(I looked at the figure image, not only its
caption.)*

The most popular example, and the one PG names, is **RCS**. It stores

> patch sets (that is, the differences between files) in a special format on disk — PG p. 11

and reconstructs any version by starting from a stored file and "adding up all the patches" (PG p. 11).

That storage decision is worth doing the arithmetic on, because it explains why patch-based systems
existed at all. Define:

- **S** = the size of one full copy of the project,
- **n** = the number of versions you keep,
- **d** = the size of a typical change, expressed as a patch.

Keeping *n* full copies costs **n × S**. Keeping one full copy plus the patches costs approximately
**S + (n − 1) × d**. With a 5 MB manuscript, 30 drafts, and a typical change of 3% of the file
(d = 150 KB):

- full copies: 30 × 5 MB = **150 MB**
- one copy plus patches: 5 MB + 29 × 0.15 MB ≈ **9.4 MB**

Sixteen times smaller, for the same recall. That is the whole argument for storing differences.
*(The arithmetic is mine; PG p. 11 states only that RCS keeps patch sets and adds them up.)*

But the local database has one structural limit, and the drawing shows it: the database sits inside
one computer. A colleague on another computer has no access to your versions, and your disk is the only
copy of the history. PG makes the second half of that point later, when it criticises centralised
servers: "whenever you have the entire history of the project in a single place, you risk losing
everything" (PG p. 12). Local VCSs are the purest case of that risk.

One correction worth making now, because this is where people mis-learn the history: modern Git is
**not** a patch-based system. Git stores snapshots, and it compresses and delta-packs them later —
that is L36's subject. The RCS arithmetic above explains why patch storage was attractive; it is not a
description of what `git` does on disk.

### 3.2 Centralised version control: history on one server

The next problem was collaboration: "they need to collaborate with developers on other systems" (PG
p. 11). The answer was a **centralised VCS** (CVCS) — PG names CVS, Subversion and Perforce — with "a
single server that contains all the versioned files, and a number of clients that check out files from
that central place" (PG p. 11). For many years this was the standard (PG p. 11).

PG's Figure 2 (PG p. 12) shows the change in one glance: a **Central VCS Server** holding the
Version Database, and two client computers — A and B — each holding a single **File**, with arrows
pointing **from the server to the clients**. Clients have no database of their own; they have a
checked-out copy. *(Read from the figure image.)*

The gains are real, and PG lists them (p. 12): everyone knows "to a certain degree what everyone else
on the project is doing"; administrators get fine-grained control over who may do what; and one server
is far easier to administer than a local database on every client. Those are the properties a company
buys a CVCS for: **visibility** and **control**.

The losses are equally real, and PG is blunt about them (p. 12):

- **Single point of failure.** Define it: a component whose failure stops the whole system. If the
  server is down for an hour, "nobody can collaborate at all or save versioned changes" for that hour.
- **Correlated loss.** If the disk holding the central database is corrupted *and* backups are missing,
  "you lose absolutely everything — the entire history of the project except whatever single snapshots
  people happen to have on their local machines".

Notice what kind of failure that is. It is not a bug in CVS or Subversion; it is a consequence of the
architecture: one copy of the history, therefore one accident away from no history.

### 3.3 Distributed version control: history on every clone

The distributed VCS (DVCS) changes exactly one thing, and PG states it precisely: clients "don't just
check out the latest snapshot of the files; rather, they fully mirror the repository, including its
full history" (PG p. 12).

PG's Figure 3 (PG p. 13) draws the result: a **Server Computer** with the Version Database at the top;
below it, **Computer A** and **Computer B**, each with a *File* **and its own full Version Database**
(Version 1–3); arrows run server ↔ A, server ↔ B, and — the detail that matters — **A ↔ B directly**.
*(Read from the figure image.)*

That A ↔ B arrow is the whole lesson in one line. Collaboration no longer has to route through a
server, because each participant already holds the history the other needs. PG draws two conclusions
from the full mirror (p. 13):

- **Recovery.** "if any server dies ... any of the client repositories can be copied back up to the
  server to restore it. Every clone is really a full backup of all the data." (PG p. 12)
- **Workflow freedom.** Multiple remotes let you "collaborate with different groups of people in
  different ways simultaneously within the same project", including hierarchical models that a
  single-server system cannot express.

### 3.4 The generations side by side

| | Local (RCS) | Centralised (CVS, Subversion) | Distributed (Git) |
| --- | --- | --- | --- |
| Where the history lives | One machine | One server | Every clone |
| Work when the network is down | Full | None beyond your checkout | Full, until you need to exchange |
| Recover after the server's disk dies | — | Only from backups | From any clone (PG p. 12) |
| Who controls access | You | The administrator, finely (PG p. 12) | The remote you push to; policy is social |
| Workflow shapes | One | One hub, enforced | Several remotes, hierarchical (PG p. 13) |
| Cost of the model | No sharing | Single point of failure | Full history in every clone |

## 4. Why distributed won — the argument, not the slogan

PG does not say "distributed is better"; it states the properties and lets them imply the conclusion.
Assembled, the argument has four steps, and it is worth being able to reproduce it because the same
reasoning explains Git's command set later.

1. **Failure of one machine stops being failure of the project.** With a CVCS, the server's death stops
   collaboration and risks the history (PG p. 12). With a DVCS, any clone can restore the server (PG
   p. 12). The history is replicated by default rather than by backup policy.
2. **The history is present locally, so working does not depend on a connection.** This is the
   mechanism behind Git's speed and its offline behaviour: because the full history is in your clone,
   inspecting and recording work locally does not need the server. (PG develops this in §1.3; L02
   covers it.)
3. **Collaboration topology becomes a choice, not a constraint.** Several remotes and hierarchical
   models (PG p. 13) mean the same tool serves a two-person project, a company with a release manager,
   and the kernel-style chain of lieutenants (that last one is L24's subject).
4. **Every participant can verify the history they hold.** A full mirror is also a full copy of the
   evidence; you are not trusting a server's summary of the past. (PG's integrity argument is §1.3;
   L02 and L36.)

The honest other half — what the model costs — is not in these pages, and it belongs here anyway:

- **Clones are as big as the history.** Mirroring "including its full history" (PG p. 12) means a clone
  of a large project is large, and the first clone is a download of everything. Modern Git has
  shallow and partial clones to soften this; the default is still a full mirror.
- **Distributed does not mean serverless.** In practice teams still agree on one remote as the hub.
  The difference is that the hub is a convention everyone can change, not an architectural necessity —
  which is why a hosting outage degrades coordination rather than stopping work.
- **A full mirror is also a full copy of your mistakes.** Everything ever committed travels with every
  clone, which is why removing something sensitive from history is hard and why history rewriting has
  rules (L17, L18).

## 5. The vocabulary you need before the commands

Four words carry the rest of the level. Define them now, at the precision these pages support, and let
the later lessons sharpen them.

**Project / working tree.** The folder with the files in it, as it exists on your disk right now (LG PDF
p. 22: a project "consists of a folder with files in it"). This is what you edit. In Git's vocabulary
it is the *working tree*.

**Commit.** LG states the definition in its example: "A version of a project in Git is called a
commit" (LG PDF p. 23). Concretely: a saved version of the project, recorded together with who made it,
when, and a message saying why. A project with three saved versions has three commits (LG PDF p. 23).
What a commit *contains* — a snapshot of every file, addressed by a hash — is L02; the hash is what
makes commits citable, and it is why the commands in §6 can name a version by a short code.

**Repository.** The store of all the commits plus the bookkeeping Git needs to find them. It lives in a
hidden `.git` directory beside your files. You do not need its internals yet; you need to know that the
repository is *not* the folder of files. The files are a view; the repository is the history.

**History.** The set of commits and the relationships between them. For now, a line you can walk
backwards; L11 turns it into a graph once branches exist.

One consequence of these definitions deserves stating plainly, because it is the most common
misunderstanding among beginners: **Git records what you commit, not what you edit.** A file you have
edited but not committed is not in any version, and no amount of history will get it back if you
overwrite it. The protection begins at the commit.

## 6. The promises, demonstrated

The capabilities PG lists (p. 10) are abstract until you run them. Here is the book project from LG's
example — three sessions on Monday, Wednesday and Friday (LG PDF p. 23) — version controlled, with real
output.

Set up the project and record the three versions:

```bash
$ mkdir book && cd book && git init
Initialized empty Git repository in /tmp/vc/book/.git/
$ git config user.name "Demo Author"
$ git config user.email "author@example.com"

$ printf 'Chapter 1\n\nIt was a dark night.\n' > ch1.txt
$ git add ch1.txt && git commit -m "Monday: first draft of chapter 1"
$ printf 'Chapter 1\n\nIt was a dark and stormy night.\n' > ch1.txt
$ git commit -am "Wednesday: add the storm"
$ printf 'Chapter 1\n\nIt was a dark and stormy night.\nThe ship creaked.\n' > ch1.txt
$ git commit -am "Friday: the ship creaks"
```

`git init` creates the repository in `.git`; `git add` and `git commit` record a version; `-a` on the
later commits says "include the files I have already tracked". Those commands are L04's and L05's
subject — here they are only the means to three commits.

**Promise: recall a version.** The history is a list you can read:

```bash
$ git log --oneline --decorate
6de5cce (HEAD -> master) Friday: the ship creaks
3aac5f2 Wednesday: add the storm
09488ff Monday: first draft of chapter 1
```

Three commits, newest first, each with a short code and the message that says *why*. The short codes
are the first characters of a hash — a content-derived name for the version, which is what makes the
next commands possible without ambiguity (L02 explains the hash; L29 the full naming language).

**Promise: compare changes over time.** Ask what changed between Monday and Friday:

```bash
$ git diff HEAD~2 HEAD -- ch1.txt
diff --git a/ch1.txt b/ch1.txt
index 00311ea..eeb3a74 100644
--- a/ch1.txt
+++ b/ch1.txt
@@ -1,3 +1,4 @@
 Chapter 1
 
-It was a dark night.
+It was a dark and stormy night.
+The ship creaked.
```

`HEAD` is the version you are on; `HEAD~2` is two versions before it. The `-` line is what Monday had,
the `+` lines are what Friday has. This is the comparison PG promises on p. 10 — and notice what it
gives you that the copy-files method did not: not just "these files differ" but *which lines*, attributed
to a direction in time.

**Promise: see who last modified something.** Attribute every line:

```bash
$ git blame ch1.txt
^09488ff (Demo Author 2026-12-30 12:01:51 +0000 1) Chapter 1
^09488ff (Demo Author 2026-12-30 12:01:51 +0000 2)
3aac5f26 (Demo Author 2026-12-30 12:01:51 +0000 3) It was a dark and stormy night.
6de5cce5 (Demo Author 2026-12-30 12:01:51 +0000 4) The ship creaked.
```

Line 3 came in with the Wednesday commit, line 4 with Friday's. The `^` prefix on the first two lines
marks them as originating in the *boundary* commit of the range shown — here, the root commit, the
project's first version. `git blame` is L22's subject; the point here is that the information existed
to be asked for.

**Promise: recover lost work.** Delete the chapter by accident, then get it back:

```bash
$ git rm ch1.txt && git commit -m "Saturday: oops, deleted chapter 1"
$ ls
$ git log --oneline --all -- ch1.txt | head -3
b86f910 Saturday: oops, deleted chapter 1
6de5cce Friday: the ship creaks
3aac5f2 Wednesday: add the storm
$ git checkout 6de5cce -- ch1.txt
$ ls
ch1.txt
$ head -1 ch1.txt
Chapter 1
$ git status --short
A  ch1.txt
```

The file is back from the Friday commit. `git status` reports `A`, meaning "added to the next commit" —
restoring an old version stages it as a new file rather than pretending the deletion never happened
(staging is L05's subject). What matters here: the deletion did not destroy the content, because the
content existed in the history, and the history existed in the repository.

Compare that with the copy-files method: after `cp` there is no way to ask "what did this look like on
Wednesday?" without guessing which file is which, and after an accidental overwrite there is nothing to
ask at all. That difference is what PG means by recall (p. 10).

## 7. When you want a version control system, and when you do not

**Adopt one when** any of these is true:

- You will edit the same material more than once and might need to undo, compare, or explain a change.
- More than one person touches it, even sequentially.
- You need to know *why* something is the way it is, months later.
- You want to experiment without risking the working version (branches, L11).
- The thing must be reproducible: a build, a document, a data pipeline. (PG p. 10: any file type.)

**Skip it when** the file is genuinely disposable — a scratch note, a one-off script you will delete —
or when the material is a generated artifact that can be rebuilt from source. Versioning build output
is the classic beginner mistake: it is large, it changes constantly, and its history has no meaning.

Two cases need care rather than a rule:

- **Large binary files** (video, images, datasets). Git can store them, but diffs are meaningless and
  history grows with every version (L32 covers attributes that change how Git treats them). If the
  material is central to the project and large, that is a storage-design question, not a Git question.
- **Secrets.** Keys and passwords should never enter a repository: history is copied to every clone
  (PG p. 12), and removing something from history afterwards is invasive (L18). This is general
  practice; neither book states it on the pages cited here.

## 8. Limits of the idea itself

Version control is not magic, and the model has edges worth knowing before you rely on it.

1. **Only committed work is protected.** Edits in the working tree are not versions. This is the single
   most important limit, and the cause of most "Git lost my work" reports. *(Synthesis: follows from
   LG p. 23's definition of a commit as the saved version.)*
2. **It is not a backup on its own.** A DVCS replicates history across clones (PG p. 12), which is
   genuinely backup-like — but only if the clones are in different failure domains. Three clones on the
   same laptop protect against nothing. PG's warning about "the entire history ... in a single place"
   (p. 12) applies to any arrangement that ends up being one place.
3. **History is not an audit log unless you make it one.** Commits can be rewritten, amended and
   rebased (L17, L18). Once history is shared, rewriting it has rules; but the mechanism exists, so
   "it is in the history" is a statement about recording, not about immutability.
4. **Text merges; binary collides.** Line-based comparison and merging work because text has lines.
   Two edits to a binary file cannot be merged; one must win (L13, L14 discuss merging, L32 the binary
   case).
5. **The tool does not decide what a version is.** You do. A project committed once a month has monthly
   versions; the tool cannot recover the granularity you did not record.

## 9. Check yourself

1. State PG's definition of version control and name the three failures that the copy-files method
   cannot fix.
2. In one sentence each: where does the history live in a local, a centralised and a distributed VCS?
3. Why is a centralised server a *single point of failure*, and what does a DVCS do differently
   (PG p. 12–13)?
4. RCS stores patches. With S = 20 MB, n = 10 versions and d = 2 MB, which is cheaper: full copies or
   one copy plus patches, and by how much?
5. What is a commit, according to LG, and what does Git record that the working tree does not protect?
6. Name two costs of the distributed model.

### Answers

*Work the questions before reading on; the answers below are the standard you should be able to
reproduce.*

1. "A system that records changes to a file or set of files over time so that you can recall specific
   versions later" (PG p. 10). The three failures: identity (which copy is current), provenance (why a
   line changed), combination (two people editing at once).
2. Local: one machine. Centralised: one server, clients hold checkouts. Distributed: every clone holds
   the full history (PG pp. 11–13).
3. Because one component's failure stops collaboration and risks the only copy of the history (PG
   p. 12). A DVCS mirrors the full history into every clone, so any clone can restore the server
   (PG p. 12).
4. Copies: 10 × 20 MB = 200 MB. One copy plus patches: 20 + 9 × 2 = 38 MB. Patches are cheaper by
   162 MB, about 5.3× here.
5. "A version of a project in Git is called a commit" (LG PDF p. 23); it is the saved version. Edits
   that were never committed are in no version and are not protected.
6. Any two of: clones carry the whole history, so they are as large as the history and the first clone
   downloads all of it; the hub is still a convention teams rely on; everything ever committed travels
   to every clone, so removing data later is hard.

## 10. Exercises

Do these in a throwaway directory. They are designed so that failure teaches something.

1. **Feel the copy method.** Create a text file, edit it three times, saving a copy each time. Then try
   to answer, using only the filesystem: which line changed on the second edit, and what did the file
   look like after the first? Write down what you had to guess.
2. **Make three commits.** Turn the same file into a repository with three commits, one per edit
   (`git init`, then `git add` / `git commit` per version). Run `git log --oneline` and compare the
   answer you can now give to exercise 1's questions.
3. **Destroy and recover.** With the repository from exercise 2, delete the file and commit the
   deletion. Then find the commit that still has it and restore it with
   `git checkout <commit> -- <file>`. Check `git status` afterwards and explain the `A`.
4. **Measure the mirror.** Clone the repository into another directory (`git clone book book2`), delete
   the original, and confirm the clone still has the whole history with `git log --oneline`. That is PG
   p. 13's "every clone is really a full backup" in one command.

## 11. Where this goes

- **L02** opens the commit: why a snapshot rather than a diff, what a hash is, and why integrity
  follows from addressing content by its own content.
- **L05–L09** turn the promises of §6 into commands: the three areas, staging, reading history,
  undoing.
- **L11–L16** turn the single line of history into a graph: branches, merges, conflicts.
- **L24** takes PG's hierarchical workflows (p. 13) and shows the tool shapes they produce.
- **L36–L38** explain how Git actually stores history, why packs exist, and how recovery works when
  the thing you lost was never committed.

## 12. Claims and where they come from

Every page cited above, with the sentence it rests on. Quotes are verbatim; the checker compares each
one against the page it names.

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Copying files into timestamped directories is simple but error-prone | PG p. 10 | "Many people's version-control method of choice is to copy files into another directory" |
| A VCS records changes over time so versions can be recalled | PG p. 10 | "Version control is a system that records changes to a file or set of files over time so that you can recall specific versions later" |
| The capabilities include reverting files or a whole project, and comparing over time | PG p. 10 | "revert selected files back to a previous state, revert the entire project back to a previous state, compare changes over time" |
| Attribution and root-cause questions are part of the promise | PG p. 10 | "see who last modified something that might be causing a problem, who introduced an issue and when" |
| Most file types can be versioned, not only source code | PG p. 10 | "you can do this with nearly any type of file on a computer" |
| Local VCSs kept a database of revisions | PG p. 10 | "a simple database that kept all the changes to files under revision control" |
| RCS stores patch sets and rebuilds versions by adding them | PG p. 11 | "RCS works by keeping patch sets (that is, the differences between files) in a special format on disk" |
| Figure 1 places the Version Database, a Checkout file and Versions 1–3 inside one computer | PG p. 11 | "Figure 1. Local version control diagram" |
| A CVCS has one server holding all versioned files, with clients checking out | PG p. 11 | "have a single server that contains all the versioned files, and a number of clients that check out files from that central place" |
| CVS, Subversion and Perforce are named as centralised systems | PG p. 11 | "such as CVS, Subversion, and Perforce" |
| Centralisation gives visibility and fine-grained access control | PG p. 12 | "everyone knows to a certain degree what everyone else on the project is doing" |
| The centralised server is a single point of failure | PG p. 12 | "the single point of failure that the centralized server represents" |
| Losing the central database without backups loses the whole history | PG p. 12 | "you lose absolutely everything — the entire history of the project except whatever single snapshots people happen to have on their local machines" |
| Figure 2 shows a central server feeding checkouts to two computers | PG p. 12 | "Figure 2. Centralized version control diagram" |
| A DVCS mirrors the repository including its full history | PG p. 12 | "they fully mirror the repository, including its full history" |
| Any clone can restore the server; every clone is a full backup | PG p. 12 | "Every clone is really a full backup of all the data" |
| Several remotes allow different collaborations and hierarchical workflows | PG p. 13 | "you can collaborate with different groups of people in different ways simultaneously within the same project" |
| Figure 3 shows full databases on both clients plus a direct client-to-client link | PG p. 13 | "Figure 3. Distributed version control diagram" |
| Git tracks changes to a project and helps people collaborate | LG PDF p. 22 | "Git is a technology that can be used to track changes to a project and to help multiple people to collaborate on a project" |
| A Git project is a folder with files in it | LG PDF p. 22 | "consists of a folder with files in it" |
| Git began as Linus Torvalds's version control for the Linux kernel | LG PDF p. 22 | "Git was created by Linus Torvalds to version control the work done on a large software development project called the Linux kernel" |
| Git is more involved than File→Save | LG PDF p. 22 | "using it is a bit more complicated than just selecting File→Save on your computer" |
| A saved version of a project is called a commit | LG PDF p. 23 | "A version of a project in Git is called a commit" |
| Commits can be compared with one another | LG PDF p. 23 | "Git also allows me to compare any of those commits (or saved versions of my project) to one another" |
| Collaboration and review both integrate through the same history | LG PDF p. 23 | "we can integrate those changes into the main version of the book as well" |
