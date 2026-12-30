# Git's model: snapshots, integrity, append-only history

L01 established what version control is for. This lesson is about the thing Git actually is —
because Git is not "Subversion with different commands", and the difference is not cosmetic. PG is
explicit that the underlying model has to be learned, not assumed:

> As you learn Git, try to clear your mind of the things you may know about other VCSs, such as CVS,
> Subversion or Perforce — doing so will help you avoid subtle confusion when using the tool. Even
> though Git's user interface is fairly similar to these other VCSs, Git stores and thinks about
> information in a very different way — PG p. 14

Four properties carry that model, and every later lesson is a consequence of one of them:

1. **Snapshots, not differences** — a commit is a picture of the whole project, not a patch.
2. **Nearly everything is local** — the full history is on your disk, so operations do not wait on
   a network.
3. **Everything is checksummed** — content is named by the hash of itself, so corruption is visible
   and a name cannot quietly point at different content.
4. **Git generally only adds** — the default direction of the design is to write history, not to
   destroy it.

This lesson takes them one at a time, shows each one in a real repository, and then combines them into
the three-state picture (working tree, staging area, Git directory) that the rest of level 02 uses.

## 1. Where Git came from, because it explains the design

PG tells the origin in a paragraph (p. 14), and the details are not trivia: they are the requirements
that produced the four properties.

From 1991 to 2002, changes to the Linux kernel were "passed around as patches and archived files"; in
2002 the project adopted a proprietary distributed VCS called BitKeeper. In 2005 the relationship
between the kernel community and BitKeeper's vendor broke down and "the tool's free-of-charge status
was revoked". The community — "in particular Linus Torvalds, the creator of Linux" — therefore wrote
its own tool, carrying over the lessons learned. PG lists the goals (p. 14):

- **Speed**
- **Simple design**
- **Strong support for non-linear development (thousands of parallel branches)**
- **Fully distributed**
- **Able to handle large projects like the Linux kernel efficiently (speed and data size)**

Read that list against the four properties and the mapping is exact. "Thousands of parallel branches"
is why snapshots beat deltas (§2); "fully distributed" plus "speed" is why operations are local (§3);
"data size" is why content is stored once and shared (§2, §3); "simple design" is why there is one
object model rather than a family of file formats. Git's shape was not invented for elegance; it was
engineered to version a project of that scale in that social arrangement. *(The mapping is my
synthesis; PG states the goals on p. 14 without connecting them to the later sections.)*

## 2. Snapshots, not differences

### 2.1 The model Git rejected

Most version control systems before Git store information "as a list of file-based changes": they think
of their data "as a set of files and the changes made to each file over time", which PG says "is
commonly described as delta-based version control" (PG p. 14).

PG's Figure 4 (p. 15) draws that model, and it is worth describing precisely because the shape is the
argument. Across the top runs an arrow labelled **Checkins Over Time**, with five versions, 1 to 5.
Below it, one row per file. In the **File A** row, a small box **Δ1** sits between versions 1 and 2,
then nothing, then **Δ2** between versions 3 and 4; in **File B**, **Δ1** then **Δ2**; in **File C**,
**Δ1**, **Δ2**, **Δ3**. Each row is a chain of differences. To see what version 4 looked like, you take
the base and add the deltas up to it. *(Read from the page image.)*

That is exactly RCS's idea from L01, applied to every file, and it follows from it that **reconstructing
a version costs work proportional to its distance from a base**. It also means the "state of the
project at version 4" is not a stored thing at all: it is a computation.

### 2.2 The model Git chose

> Git thinks of its data more like a series of snapshots of a miniature filesystem. — PG p. 15

The verbs in PG's sentence are the ones to keep: Git "takes a picture of what all your files look like
at that moment and stores a reference to that snapshot" (p. 15). So a commit is not a diff; it is a
*name for a complete state of the project*, and the diff you are shown later is computed on demand by
comparing two states.

The efficiency objection answers itself, and PG answers it in the same breath:

> To be efficient, if files have not changed, Git doesn't store the file again, just a link to the
> previous identical file it has already stored. — PG p. 15

PG's Figure 5 (p. 15) draws this, and the dashed outlines are the whole story. Under the same
**Checkins Over Time** arrow, the five versions each hold **three** boxes — files A, B and C — so every
version is a complete project state. In version 1 the boxes read **File A**, **File B**, **File C**. In
version 2 they read **A1**, **B**, **C1** — and B is dashed. In version 3, **A1** and **B** are dashed
and **C2** is solid. In version 4, **A2**, **B1** and **C2** (dashed). In version 5, **A2**, **B2**,
**C3**. A dashed box means *unchanged, therefore a link to the identical content already stored*, which
is exactly PG's "just a link" sentence in picture form. *(Read from the page image.)*

### 2.3 Seeing it in a repository

You can watch the link being made without knowing anything about Git's internals. Two files, two
commits, only one file edited:

```bash
$ git init -b main
$ printf 'Chapter 1\nIt was a dark night.\n' > ch1.txt
$ printf 'Chapter 2\nA map of the coast.\n' > ch2.txt
$ git add . && git commit -m "Two chapters"
$ printf 'Chapter 1\nIt was a dark and stormy night.\n' > ch1.txt
$ git add ch1.txt && git commit -m "Chapter 1: the storm"

$ git ls-tree HEAD~1
100644 blob 12ea07f962d428438b1e70eddd37ead2d86e5c78	ch1.txt
100644 blob 0e4c623f7f4a8c4b3444739b5db05a495b9aab42	ch2.txt
$ git ls-tree HEAD
100644 blob e6b1ed7d0954c2aafec20e26d61fd2cc1a8fb45f	ch1.txt
100644 blob 0e4c623f7f4a8c4b3444739b5db05a495b9aab42	ch2.txt
```

Each line is one entry in a **tree**: a name, a mode, a type, and the identifier of the content.
`ch1.txt` got a new identifier in the second commit because its content changed; `ch2.txt` has the
**same** identifier — `0e4c623f…` — in both commits, because Git stored that content once and the second
snapshot points at it. That is Figure 5's dashed box, printed by a command.

Two consequences, both of which later lessons cash in:

- **Branching is cheap** (L11). A branch is a pointer to a commit; making one copies no files,
  because a commit is a state you can name, not a pile of deltas to replay.
- **"What changed?" is a comparison, not a log** (L06, L08). Git computes the difference between two
  snapshots when you ask, which is why `git diff` can compare *any* two commits, not only adjacent ones.

PG also draws the design conclusion: this makes Git "more like a mini filesystem with some incredibly
powerful tools built on top of it, rather than simply a VCS" (p. 15). That framing is why Git can store
trees, blobs, tags and commits in one object database (L36).

## 3. Nearly every operation is local

Because the whole history is in your clone (L01 §3.3), Git's ordinary commands read local data:

> Most operations in Git need only local files and resources to operate — generally no information is
> needed from another computer on your network. — PG p. 15

PG then makes the contrast concrete (p. 15–16): to browse history, Git "doesn't need to go out to the
server"; to see what changed since a month ago, it looks up that version locally and computes the
difference itself. And it names the operational consequence that people coming from a CVCS find hardest
to believe: "In Perforce, for example, you can't do much when you aren't connected to the server; in
Subversion and CVS, you can edit files, but you can't commit changes to your database" (p. 16). In Git
you can commit on a train, because the database you commit to is on the train.

The property is about *latency*, not about isolation. A handful of operations genuinely reach the
network — `fetch`, `pull`, `push`, `clone` — and they are exactly the ones that exchange objects
(L23, L28). Everything else is a local read. That is why `git log` on a repository with 500,000 commits
feels instantaneous and why a Subversion log of 500 revisions did not: the comparison is not speed of
code, it is the absence of a round trip.

## 4. Everything is checksummed

> Everything in Git is checksummed before it is stored and is then referred to by that checksum. This
> means it's impossible to change the contents of any file or directory without Git knowing about it.
> — PG p. 16

The mechanism PG names is a **SHA-1 hash**: "a 40-character string composed of hexadecimal characters
(0–9 and a–f) and calculated based on the contents of a file or directory structure in Git" (p. 16).
His example value is `24b9da6552252987aa493b52f8696cd6d3b00373`. Define the words, because the
property depends on them:

- A **hash function** maps any input to a fixed-length output. SHA-1 always produces 160 bits, written
  as 40 hex characters.
- It is **deterministic**: same input, same output, forever, on every machine.
- It is **one-way** in practice: you cannot work backwards from a hash to content.
- A small input change produces an unrelated output — the **avalanche** effect. This is what makes
  tampering visible rather than merely different.

Demonstrate all four in two lines:

```bash
$ printf 'It was a dark night.'  | git hash-object --stdin
51346dc2d62bdc12719de40c1e07527333d5a42b
$ printf 'It was a dark night!'  | git hash-object --stdin
f85900832d44913e317b7ea5223d85cc09acdbd0
```

One character — `.` to `!` — and the name changes completely. There is no way to edit content and keep
its name, which is the sentence PG means by "impossible to change the contents ... without Git knowing
about it" (p. 16).

And the reason this is not a nice extra but the core: **the name is the content**. PG puts it plainly:
Git "stores everything in its database not by file name but by the hash value of its contents" (p. 16).
Consequences worth internalising now:

- A commit's name is a hash of the commit's content, including its parents and its tree. Two identical
  commits cannot have two names, and one name cannot mean two contents. History is therefore
  **tamper-evident**: silently rewriting a commit changes every name downstream (which is why rebase
  produces new hashes — L17).
- Corruption, whether from a bad disk or a truncated transfer, changes content without changing the
  name it is stored under, so Git can detect it: "You can't lose information in transit or get file
  corruption without Git being able to detect it" (p. 16).
- Identical content is stored once, wherever it appears — that is the mechanism behind §2's shared
  `ch2.txt` entry and behind deduplication between files that happen to be identical.

Two honest qualifications, neither of which is on these pages: SHA-1 is a hash, not encryption — anyone
with the repository can read the content, and hashes do not hide secrets. And because SHA-1 has known
practical collision attacks, Git hardened its SHA-1 implementation and can use SHA-256 instead; the
object model is unchanged, only the function and the length of the names change. (L36 goes into storage;
L38 into what to do when a repository's integrity is in doubt.)

## 5. Git generally only adds data

> When you do actions in Git, nearly all of them only add data to the Git database. It is hard to get
> the system to do anything that is not undoable or to make it erase data in any way. — PG p. 16

The sentence continues with the exception that matters, and it is the same one L01 ended on: "you can
lose or mess up changes you haven't committed yet, but after you commit a snapshot into Git, it is very
difficult to lose" (p. 16) — especially if you push (PG's phrasing), because then a second repository
holds the objects.

Why is it true? Because of §4. If objects are named by their content, then *writing* an object is
harmless (a new object cannot overwrite an old one; a different content is a different name), and most
"changes" in Git are really *new objects plus a moved pointer*. Committing, for example, adds a tree,
adds a commit object, and moves a branch pointer — nothing existing is edited. That is also why undo
operations in Git are usually another forward step (L09: `restore`, `reset`), not a rollback.

This is a strong default, not a guarantee. It is worth knowing the exceptions now, so that "Git never
loses anything" never becomes a reason to be careless:

- **Uncommitted work is not in the object database.** Deleted or overwritten files that were never
  committed are outside the protection entirely.
- **Objects can be removed.** Git has garbage collection, and objects that nothing references can be
  pruned; history rewriting followed by GC is how data really does leave a repository (L17, L20, L38).
- **Nothing here is a backup.** "Only adds" protects against your own mistakes, not against the disk
  dying. PG's advice — push to another repository (p. 16) — is the replication part of L01 §8.

## 6. The three states, and the three places

Here is the sentence PG flags as the one to remember:

> Git has three main states that your files can reside in: modified, staged, and committed — PG p. 16

and their definitions, one per line on the same and the following page:

| State | PG's definition | Where the content is |
| --- | --- | --- |
| **Modified** | "you have changed the file but have not committed it to your database yet" (p. 17) | The working tree only |
| **Staged** | "you have marked a modified file in its current version to go into your next commit snapshot" (p. 17) | The staging area, plus the working tree |
| **Committed** | "the data is safely stored in your local database" (p. 17) | The Git directory |

Those three states correspond to three places: "the working tree, the staging area, and the Git
directory" (PG p. 17). PG's Figure 6 (p. 17) is the map, and it is worth describing exactly because
most confusion in the first week of Git is really confusion about this picture. Three boxes sit in a
row: **Working Directory** (left), **Staging Area** (middle), **.git directory (Repository)** (right).
Three arrows connect them: **Checkout the project**, pointing from the repository back to the working
directory; **Stage Fixes**, pointing from the working directory into the staging area; and **Commit**,
pointing from the staging area into the repository. *(Read from the page image.)*

Two details in that figure are worth noticing. The text calls the left box the *working tree* while the
figure labels it *Working Directory* — the same thing under two names, which is why both phrases turn up
in documentation. And the arrow marked **Stage Fixes** is the one beginners skip: writing a file does
not stage it, and staging is the step that decides what the next commit will contain. The three places
and the four commands that move between them are L05's subject; here they are only the shape of the
model.

PG's workflow, in three numbered steps (p. 17):

1. "You modify files in your working tree."
2. "You selectively stage just those changes you want to be part of your next commit."
3. "You do a commit, which takes the files as they are in the staging area and stores that snapshot
   permanently to your Git directory."

### 6.1 The states, visible in `git status`

The shortest way to make the three states concrete is the two-character status code. In a repository
whose file is committed and then edited:

```bash
$ git status
On branch main
nothing to commit, working tree clean
$ printf 'Chapter 1\nIt was a dark and stormy night.\n' > ch1.txt
$ git status --short
 M ch1.txt
$ git add ch1.txt
$ git status --short
M  ch1.txt
```

Read the columns, not the letters: the **left** column is the staging area, the **right** column is the
working tree. ` M` means "the working tree differs from the staging area, and nothing is staged"; `M `
means "the staging area differs from the last commit, and the working tree matches the staging area".
The same letter, moved one character, is a move between two of Figure 6's boxes. After `git commit`,
`git status` reports "nothing to commit, working tree clean" — all three places agree again.

That is also the practical reason the staging area exists. Without it, the commit would be "whatever is
in the folder now", and a commit that mixes two unrelated changes would be unavoidable. With it, step 2
of PG's workflow is a decision you make, which is what makes history readable later (L06, L07).

## 7. The four properties are one design

Assembled, the four properties are not a list; they are a single decision seen from four sides.

**Content is addressed by its own hash.** From that: identical content has one name (§2's link, §4's
deduplication); a name cannot lie about its content (§4's integrity); writing is safe and cheap because
a write is a new name, not an edit (§5's append-only feel); and a commit can name a whole project state
cheaply (§2), which is what makes branching and merging tractable (L11–L16).

**History is a graph of commits in your own clone.** From that: operations are local and fast (§3), and
collaboration is the exchange of objects rather than the requesting of pages (L23, L28).

**Nothing is deleted by ordinary work.** From that: experiments are cheap (§5), and recovery is
usually an operation on history rather than a restore from backup (L38).

## 8. Limits, and the confusions this model causes

- **The staging area is the most common source of surprise** for people arriving from Subversion, where
  `commit` takes what is in the folder. Here it takes what is in the index. If a change is missing from
  a commit, the question is almost always "was it staged?" — not "did Git lose it?".
- **"Snapshot" does not mean "full copy on disk".** Unchanged files are links (§2), and storage is
  further compressed and packed (L36). The model is snapshots; the storage is cleverer than that.
- **Hashes name content, not people or intent.** A commit's hash tells you nothing about whether the
  change was a good idea; it only proves the content is what it is. Authorship and messages are data
  *inside* the commit, and are only as trustworthy as the people who wrote them (L31, L35).
- **"Only adds" is a default, not a law.** `git gc`, `git prune`, rewritten history and force-pushes
  can all remove things; the protection you have is the commitments you made — commits and pushes.
- **The model does not remove the need to think about what a version is.** A snapshot per commit is only
  as useful as your commits are coherent (L07).

## 9. Check yourself

1. Why is a commit described as a snapshot rather than a set of changes, and what makes that affordable?
2. In the demo of §2.3, why do the two `ch2.txt` lines carry the same 40-character identifier?
3. State the three properties in PG p. 16's own terms (integrity, locality, append-only) and give one
   command behaviour that each explains.
4. What are the three states of a file, and which of PG's three places does each live in?
5. `git status --short` shows ` M` for one file and `M ` for another. What is the difference, and which
   column is which place?
6. Name two ways data can genuinely leave a Git repository despite §5.

### Answers

1. Because PG describes a commit as a picture of the whole project state ("a series of snapshots",
   PG p. 15), with unchanged files stored once and linked (PG p. 15). Affordability comes from content
   addressing: identical content keeps one name, so a new snapshot adds only the entries that changed.
2. Because the content of `ch2.txt` did not change between the commits, and Git stores content by the
   hash of itself, so the second tree points at the same object (PG p. 15, p. 16).
3. Integrity: "impossible to change the contents ... without Git knowing about it" — a corrupted file
   fails its hash check. Locality: "most operations ... need only local files" — `git log` reads the
   local database. Append-only: "nearly all of them only add data" — undoing a commit is a new commit
   or a moved pointer, not an erasure (all PG p. 16).
4. Modified, staged, committed (PG p. 16). Modified lives in the working tree, staged in the staging
   area (the index), committed in the Git directory (PG p. 17).
5. Left column = staging area, right column = working tree. ` M` is modified but not staged; `M ` is
   staged and unchanged since (PG p. 17's three places, and L05 for the operations).
6. Any two of: uncommitted work (PG p. 16's own exception), garbage collection of unreferenced
   objects, or history rewriting followed by GC (L17, L20, L38).

## 10. Exercises

1. **Prove the link.** Make a repository with two files, commit, change only one, commit again. Run
   `git ls-tree HEAD~1` and `git ls-tree HEAD`. Which identifier stayed the same, and what does that
   prove about what Git stored?
2. **Feel the avalanche.** Hash two strings that differ by one character with
   `git hash-object --stdin`. Then hash the same string twice and confirm the output is identical.
   Which of §4's four properties did each experiment show?
3. **Move a file through the three states.** Edit a file, run `git status --short`, stage it, run it
   again, commit, run it a third time. Write one sentence per output naming the state and the place.
4. **Break the assumption.** Edit a file, do *not* stage or commit it, then overwrite it with
   `printf '' > file`. Can any Git command recover the content? Explain using §5.

## 11. Connections

- **L03–L05** turn Figure 6 into commands: install and configure, then `init`, then the three places
  and the index.
- **L06–L08** are the reading half of the snapshot model: status, diff, log.
- **L11–L16** are the payoff of "a commit is a state you can name": branches as pointers, merges as
  three-state comparisons.
- **L17–L20** are where hashes bite: rewriting history produces new names, and the three trees behind
  `reset` are the same three places this lesson mapped.
- **L36–L38** open the object database: blobs, trees, commits, packs, integrity checks and recovery.

## 12. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Kernel changes were circulated as patches and archived files before 2002 | PG p. 14 | "changes to the software were passed around as patches and archived files" |
| BitKeeper was adopted in 2002 and its free status later revoked | PG p. 14 | "In 2002, the Linux kernel project began using a proprietary DVCS called BitKeeper" |
| The forced rewrite set the project's goals | PG p. 14 | "Strong support for non-linear development (thousands of parallel branches)" |
| Being fully distributed was one of those goals | PG p. 14 | "Fully distributed" |
| Readers are told to set aside their CVCS assumptions | PG p. 14 | "try to clear your mind of the things you may know about other VCSs, such as CVS, Subversion or Perforce" |
| Git stores and reasons about data differently from those systems | PG p. 14 | "Git stores and thinks about information in a very different way" |
| Other systems store a list of file-based changes | PG p. 14 | "Conceptually, most other systems store information as a list of file-based changes" |
| That approach is called delta-based version control | PG p. 14 | "(this is commonly described as delta-based version control)" |
| Git's data is a series of snapshots of a miniature filesystem | PG p. 15 | "Git thinks of its data more like a series of snapshots of a miniature filesystem" |
| A commit stores a picture of every file plus a reference to the snapshot | PG p. 15 | "Git basically takes a picture of what all your files look like at that moment and stores a reference to that snapshot" |
| Unchanged files are stored once and linked | PG p. 15 | "if files have not changed, Git doesn't store the file again, just a link to the previous identical file it has already stored" |
| Figure 4 shows the delta model and Figure 5 the snapshot model | PG p. 15 | "Figure 5. Storing data as snapshots of the project over time" |
| Git behaves like a mini filesystem with tools on top | PG p. 15 | "more like a mini filesystem with some incredibly powerful tools built on top of it, rather than simply a VCS" |
| Most operations need only local resources | PG p. 15 | "Most operations in Git need only local files and resources to operate" |
| History browsing does not contact a server | PG p. 16 | "to browse the history of the project, Git doesn't need to go out to the server to get the history and display it for you" |
| Some CVCSs cannot commit offline, which Git can | PG p. 16 | "In Perforce, for example, you can't do much when you aren't connected to the server" |
| Everything is checksummed and referred to by its checksum | PG p. 16 | "Everything in Git is checksummed before it is stored and is then referred to by that checksum" |
| Changes to content cannot escape the checksum | PG p. 16 | "it's impossible to change the contents of any file or directory without Git knowing about it" |
| Corruption in transit or storage is detectable | PG p. 16 | "You can't lose information in transit or get file corruption without Git being able to detect it" |
| The checksum is a SHA-1 hash of 40 hexadecimal characters | PG p. 16 | "This is a 40-character string composed of hexadecimal characters (0–9 and a–f)" |
| Git stores objects under the hash of their content, not a file name | PG p. 16 | "Git stores everything in its database not by file name but by the hash value of its contents" |
| Ordinary actions only add data | PG p. 16 | "nearly all of them only add data to the Git database" |
| Uncommitted changes are the exception that can be lost | PG p. 16 | "you can lose or mess up changes you haven't committed yet" |
| Files have three states: modified, staged, committed | PG p. 16 | "Git has three main states that your files can reside in: modified, staged, and committed" |
| Modified means changed but not committed | PG p. 17 | "Modified means that you have changed the file but have not committed it to your database yet" |
| Staged means marked to go into the next commit | PG p. 17 | "Staged means that you have marked a modified file in its current version to go into your next commit snapshot" |
| Committed means stored in the local database | PG p. 17 | "Committed means that the data is safely stored in your local database" |
| The three places are the working tree, staging area and Git directory | PG p. 17 | "This leads us to the three main sections of a Git project: the working tree, the staging area, and the Git directory" |
| Figure 6 maps the three places with three arrows | PG p. 17 | "Figure 6. Working tree, staging area, and Git directory" |
| The working tree is one checkout of one version | PG p. 17 | "The working tree is a single checkout of one version of the project" |
| The staging area is also called the index | PG p. 17 | "Its technical name in Git parlance is the "index", but the phrase "staging area" works just as well" |
| The Git directory holds metadata and the object database | PG p. 17 | "The Git directory is where Git stores the metadata and object database for your project" |
| Staging is selective | PG p. 17 | "You selectively stage just those changes you want to be part of your next commit" |
| A commit stores the staged snapshot permanently | PG p. 17 | "which takes the files as they are in the staging area and stores that snapshot permanently to your Git directory" |
