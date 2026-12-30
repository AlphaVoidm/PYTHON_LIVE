# Branches are pointers, and HEAD is where you are

This is the lesson that changes how you think about Git. Everything before it — the three areas, the
object model, staging, committing, history, undo — describes a single line of work. Branches are the reason
Git's model is a graph rather than a list, and the surprising part is how little they cost: PG's sentence
"Creating a new branch is as quick and simple as writing 41 bytes to a file (40 characters and a newline)"
(p. 69) is not a metaphor. By the end of this lesson you will have read that file.

PG introduces the chapter with the comparison that matters:

> In many VCS tools, this is a somewhat expensive process, often requiring you to create a new copy of your
> source code directory, which can take a long time for large projects. ... The way Git branches is
> incredibly lightweight, making branching operations nearly instantaneous. — PG p. 63

Learning Git adds the reason branches are worth learning at all: "There are two main reasons to use
branches: To work on the same project in different ways. To help multiple people work on the same project
at the same time" (LG p. 96), and calls a branch "a line of development" (p. 96). Her Book-project example
is the pattern nearly every team uses: one "official primary line of development", plus "secondary
branches, called topic branches or feature branches ... These topic branches are short-lived; they are
ultimately combined or incorporated back into the primary branch and then deleted" (p. 96).

## 1. The three objects, and why a branch is the cheap one

L02 §2 gave you blobs, trees and commits. This section states the linking rule that makes branching
possible.

> When you make a commit, Git stores a commit object that contains a pointer to the snapshot of the content
> you staged. This object also contains the author's name and email address, the message that you typed, and
> pointers to the commit or commits that directly came before this commit (its parent or parents): zero
> parents for the initial commit, one parent for a normal commit, and multiple parents for a commit that
> results from a merge of two or more branches. — PG p. 63

LG makes the same point with a diagram and then a command, `git cat-file -p 7acb333` on her rainbow
repository:

```text
tree 407fe6a858cd7f157405e013a088fdc1c61f0a40
parent c26d0bc371c3634ab49543686b3c8f10e9da63c5
author annaskoulikari <gitlearningjourney@gmail.com> 1645260125 +0100
```

read as: "The parent commit of the orange commit is the red commit; this is why the orange commit points
back to the red commit" (LG p. 108). History is a *chain of commits*, each remembering its predecessor —
never a directory of versions, and never a list of patches.

Which brings the definition:

> A branch in Git is simply a lightweight movable pointer to one of these commits. — PG p. 64

and LG's version, worth having in both wordings: "Branches in Git are movable pointers to commits" (LG
p. 97), with the emphasis on *movable*: the branch is not a container of commits, "the latest commit" is
whatever the pointer currently names.

PG's note on naming kills a common misconception: the default branch

> is not a special branch. It is exactly like any other branch. The only reason nearly every repository has
> one is that the `git init` command creates it by default and most people don't bother to change it. — PG p. 64

LG devotes a section to the `master` → `main` history (pp. 101–104) and explains how to set the default for
new repositories; the practical point for this course is that `main` and `master` are conventions, and you
can configure either (`init.defaultBranch`, L04 §5's config levels).

## 2. Where the pointer actually lives: `.git/refs/heads`

A branch is a name for a file. LG has you open it:

```bash
$ cat .git/refs/heads/main
2009dadb22e0acd42c9be1638dbd31267ec07eb8
$ git branch feature
$ cat .git/refs/heads/feature
2009dadb22e0acd42c9be1638dbd31267ec07eb8
$ ls .git/refs/heads
feature
main
```

Both files hold the same 40-character hash, because a new branch points at the commit you were on:

> A new branch will initially point to the commit that you were on when you made the branch. In this case,
> you can say that you "made the feature branch off of the main branch." — LG p. 114

LG's framing of the directory is the one to keep: "The heads directory stores a file for each local branch
in your local repository ... You can think of that file as storing the 'head' of that branch; in other
words, the latest commit on that branch" (LG p. 101). That is where the `refs` in `refs/heads` comes from —
references — and it is the same `refs/` namespace L10 used for tags and L01 for remotes.

Creating a branch, therefore, writes a file. PG's 41 bytes are those 40 hex characters plus a newline
(p. 69), which is why the operation is instantaneous regardless of project size, in contrast to tools that
copy "all of the project's files into a second directory ... which can take several seconds or even
minutes" (p. 69).

## 3. HEAD: which branch you are standing on

> How does Git know what branch you're currently on? It keeps a special pointer called HEAD. — PG p. 65

> In Git, this is a pointer to the local branch you're currently on. — PG p. 65

LG is equally direct: "HEAD is simply a pointer that tells you which branch you are on. The name HEAD is
always in capital letters, but this is simply a convention; it is not an acronym" (LG p. 114). And it, too,
is a file:

```bash
$ cat .git/HEAD
ref: refs/heads/main
$ git switch feature
Switched to branch 'feature'
$ cat .git/HEAD
ref: refs/heads/feature
```

LG describes exactly this: "switching branches changed the contents of the HEAD file in the .git directory"
(p. 122), having had you read `ref: refs/heads/main` on p. 115. Note the shape: HEAD does not contain a
hash, it contains *the name of another ref*. That indirection is why a commit advances the branch without
anyone touching HEAD.

Three ways to see where you are, all cheap:

```bash
$ git branch
  feature
* main
$ git log --oneline --decorate
2009dad (HEAD -> main, feature) orange
3be7ab7 red
```

PG introduces `--decorate` for this purpose — "You can easily see this by running a simple git log command
that shows you where the branch pointers are pointing. This option is called `--decorate`" (p. 66) — and LG
teaches the same reading: "The branch or branches that appear inside the parentheses next to a particular
commit hash in the git log output are the branches that point to that commit" (LG p. 98), with the asterisk
in `git branch` marking the current one (LG p. 117).

LG also draws a distinction that this course has already relied on: HEAD is not the `heads` directory.
"The heads directory stores a file for every local branch ... while HEAD indicates which branch you are on
by referencing one of the files inside the heads directory" (LG p. 117). In recent Git the `-z`/`ref:`
distinction is invisible, but in `git status` output it is the first line you ever see: `On branch main`.

## 4. Switching moves three things

> To switch to an existing branch, you run the `git checkout` command. — PG p. 66

> It moved the HEAD pointer back to point to the `master` branch, and it reverted the files in your working
> directory back to the snapshot that `master` points to. — PG p. 68

LG enumerates the steps: switching a branch "changes the HEAD pointer", "populates the staging area with a
snapshot of the commit", and "copies the contents of the staging area into the working directory" (LG
p. 119). Which is why switching is not free the way branching is: it can rewrite every file you have.

That is the thing beginners find alarming, and PG flags it in a note: "when you switch branches in Git, files
in your working directory will change. If you switch to an older branch, your working directory will be
reverted to look like it did the last time you committed on that branch. If Git cannot do it cleanly, it
will not let you switch at all" (PG p. 68). The refusal is not a bug but the guarantee:

```bash
$ git switch feature
error: Your local changes to the following files would be overwritten by checkout:
	colors.txt
Please commit your changes or stash them before you switch branches.
Aborting
```

LG's reassurance after her own detached-HEAD exercise applies to this too: "It may seem scary that the
contents of the working directory change every time you switch branches ... but remember that you have not
lost anything. All of your commits are safely stored in the commit history" (LG p. 164).

`git switch` versus `git checkout` is worth one paragraph, because the books differ by age. PG (2nd edition)
uses `checkout` throughout; LG notes that "if you have a version of Git that is older than version 2.23, then
you won't have access to the `git switch` command and you must use the `git checkout` command" and that
"the only purpose of the `git switch` command is to switch branches, while the `git checkout` command can do
more things" (LG p. 118). This course uses `switch` for branch changes and reserves `checkout` for the
file-level operations of L09, because that split is the reason `switch` was added at all.

## 5. Commits move the pointer, and only the current one

> Every time you commit, the `master` branch pointer moves forward automatically. — PG p. 64

The demonstration is one command long:

```bash
$ git switch feature
Switched to branch 'feature'
$ git commit -am "yellow"
$ git log --oneline --decorate
4ddbc7d (HEAD -> feature) yellow
2009dad (main) orange
3be7ab7 red
$ git switch main
$ git log --oneline --decorate
2009dad (HEAD -> main) orange
3be7ab7 red
```

Both books describe the same result in the same terms: "now your `testing` branch has moved forward, but
your `master` branch still points to the commit you were on when you ran `git checkout` to switch branches"
(PG p. 67); in LG, after the yellow commit, "`HEAD -> feature`" appears next to yellow and `main` still sits
next to orange (LG p. 123).

And the warning that follows immediately, which explains the `git log` output above:

> If you were to run `git log` right now, you might wonder where the "testing" branch you just created went,
> as it would not appear in the output. The branch hasn't disappeared ... by default, `git log` will only
> show commit history below the branch you've checked out. To show commit history for the desired branch you
> have to explicitly specify it: `git log testing`. To show all of the branches, add `--all`. — PG p. 68

The full picture is one command, and it is the one to run whenever you feel lost:

```bash
$ git log --oneline --decorate --graph --all
* 4ddbc7d (feature) yellow
* 2009dad (HEAD -> main) orange
* 3be7ab7 red
```

PG shows the same option set producing a forked picture once both branches have commits (p. 69) — the `|`
and `/` characters are the graph, not decoration, and L08's `--graph` section is the fuller version.

## 6. Detached HEAD: reading history without standing on it

Everything so far assumed HEAD points at a branch. It can instead point *directly at a commit*, and that
state has a name.

```bash
$ git checkout 2009dadb22e0acd42c9be1638dbd31267ec07eb8
Note: switching to '2009dadb22e0acd42c9be1638dbd31267ec07eb8'.

You are in 'detached HEAD' state. You can look around, make experimental
changes and commit them, and you can discard any commits you make in this
state without impacting any branches by switching back to a branch.
...
$ cat .git/HEAD
2009dadb22e0acd42c9be1638dbd31267ec07eb8
$ git branch
* (HEAD detached at 2009dad)
  feature
  main
```

Compare that `.git/HEAD` with §3's: a raw hash instead of `ref: refs/heads/...`. That is the whole
difference, and it explains both the power (you can view any version of the project — "This allows you to
look at any commit—or, in other words, any version of your project—in your entire repository", LG p. 160)
and the risk.

The risk, in PG's words: a commit made here "won't belong to any branch and will be unreachable, except by
the exact commit hash" (PG p. 60). In practice:

```bash
$ git commit -am "experiment"
$ git log --oneline --decorate -2
ebd42d8 (HEAD) experiment
2009dad (main) orange
$ git switch main
Warning: you are leaving 1 commit behind, not connected to
any of your branches:

  ebd42d8 experiment
```

The commit still exists as an object; nothing has been deleted. But no ref names it, so ordinary commands
cannot find it — only its hash, or (L38) the reflog. Two ways to keep it:

```bash
$ git switch -c experiment ebd42d8
Switched to a new branch 'experiment'
$ git log --oneline --decorate -2
ebd42d8 (HEAD -> experiment) experiment
2009dad (topic, main) orange
```

Nothing was copied; a 41-byte file was written, and the abandoned commit became the head of a branch.

LG calls the state by its scary name once and then defuses it: "you will be in something that Git (scarily)
calls detached HEAD state" (LG p. 160), and after her Follow Along, "go to Follow Along 5-7 to switch back
onto the main branch and exit detached HEAD state" (LG p. 164), where `git switch main` reports "Previous
HEAD position was 7acb333 orange" (p. 165). That message is worth recognising: it is Git telling you the
detached position has been remembered, not lost.

## 7. Creating and switching in one go

Two commands become one, and the flags differ by verb:

> it is actually possible to use the `git switch` or `git checkout` command to create a branch and switch
> onto it in one go. If you use the `git switch` command you must use the `-c` option (which stands for
> "create"), and if you use the `git checkout` command you must use the `-b` option. — LG p. 168

```bash
$ git switch -c topic main
Switched to a new branch 'topic'
$ git branch
  experiment
  feature
  main
* topic
```

`git switch -c topic main` is "create `topic` at `main` and switch to it" — the same as `git branch topic
main` followed by `git switch topic`, which is what PG's `branch`-then-`checkout` sequence does in two steps
(pp. 65–66). In daily use the one-liner is what you type, and specifying the start point (`main`, a tag, a
hash) is what makes it precise.

## 8. Limits and failure modes

- **A branch name cannot contain spaces** (LG p. 110), and branch names live in the same ref namespace as
  tags, so `v1.0` and `heads/v1.0` can coexist but confusing yourself is easy.
- **`git branch <name>` does not switch** — PG: "The `git branch` command only created a new branch — it
  didn't switch to that branch" (pp. 65–66).
- **Switching rewrites your working tree**, so uncommitted work can block it (PG p. 68) — and, with
  `checkout --force`, can be destroyed by it.
- **`git log` shows one branch by default** (PG p. 68); `--all` is the cure, and `--graph` the picture.
- **Detached HEAD is not corruption**, but commits made there are only findable by hash or reflog (PG p. 60,
  L38). Branch before you commit if you intend to keep the work.
- **`checkout <file>` and `checkout <branch>` share a verb** (L09 §5). That ambiguity is why `git switch`
  and `git restore` exist; using them keeps you from the wrong kind of checkout.
- **A branch is not a backup.** It is a name for a commit; deleting the name does not delete commits, and
  losing the name can make them hard to find (L09, L38).

## 9. Check yourself

1. What is in `.git/refs/heads/main`, and what changed there when you made a commit?
2. What is in `.git/HEAD`, and what is different about it in detached HEAD state?
3. `git branch testing` — what did it create, and did you move?
4. You committed on `feature` and `git log` on `main` does not show it. Is the commit gone?
5. Why is creating a branch cheap when switching branches is not?
6. What are two ways to keep a commit you made in detached HEAD state?
7. `git switch -c` versus `git checkout -b` — and which one can also restore a file?

### Answers

1. A 40-character commit hash plus a newline (PG p. 69; LG p. 101). A commit on that branch rewrites the
   file with the new hash (PG p. 64).
2. `ref: refs/heads/<branch>` (LG p. 115). Detached, it holds a commit hash directly (LG p. 160; PG p. 60).
3. A pointer to the commit you were on; you stayed on the original branch (PG p. 65; LG p. 111).
4. No. `git log` shows only the checked-out branch's history by default; `git log --all` shows the rest
   (PG p. 68).
5. A branch is a 41-byte file, so creation is instant regardless of project size (PG p. 69); switching
   rewrites the staging area and working directory to another snapshot (PG p. 68; LG p. 119).
6. Create a branch at that hash (`git switch -c name <hash>`, PG p. 60) or find it later with the reflog
   (L38).
7. They do the same thing with different flags (LG p. 168); `checkout` also restores files, `switch` does
   not (LG p. 118, L09 §5).

## 10. Exercises

1. **Read the plumbing.** Create two branches at the same commit and `cat` both files under
   `.git/refs/heads`. Then commit on one and `cat` again. Confirm only one file changed.
2. **Watch HEAD move.** After each of `git branch`, `git switch`, `git commit`, and `git checkout <hash>`,
   print `cat .git/HEAD`. Write one sentence per command saying what changed.
3. **Prove `git log` is scoped.** Commit different files on two branches, then compare `git log --oneline`,
   `git log --oneline --all`, and `git log --oneline --graph --all --decorate`.
4. **Get stuck on purpose.** Edit a tracked file, then try to switch to a branch where it differs. Copy the
   refusal, then commit or stash and switch again.
5. **Abandon and rescue.** Detach at an older commit, commit something, switch away and copy the "leaving 1
   commit behind" warning. Then branch at that hash and confirm the commit is on a branch again.

## 11. Connections

- **L01 §3.1** is why this is cheap: snapshots plus parent pointers, not deltas.
- **L02 §2** is the object model a branch points into; `git cat-file -p` here is `git cat-file -t` there.
- **L04 §5**'s `refs/` and `HEAD` are the files this lesson edits by hand.
- **L09** is the file-level `checkout` and `restore` that `git switch` was introduced to disambiguate.
- **L12** is merging these divergent lines; **L13** is what happens when they conflict.
- **L16** is remote branches, which are the same refs under `refs/remotes/`.
- **L20–L21** are the strategies — Git Flow and trunk-based — that decide *which* branches you make.
- **L38** is the reflog, the safety net for detached HEAD and deleted branches.

## 12. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Branching elsewhere requires copying the source directory | PG p. 63 | "often requiring you to create a new copy of your source code directory" |
| Git's branches are lightweight and near-instantaneous | PG p. 63 | "The way Git branches is incredibly lightweight, making branching operations nearly instantaneous" |
| A commit points at a snapshot, an author, a message and its parents | PG p. 63 | "pointers to the commit or commits that directly came before this commit (its parent or parents)" |
| The first commit has no parent | PG p. 63 | "zero parents for the initial commit" |
| A branch is a lightweight movable pointer to a commit | PG p. 64 | "A branch in Git is simply a lightweight movable pointer to one of these commits." |
| The default branch is not special | PG p. 64 | "The "master" branch in Git is not a special branch." |
| Committing moves the current branch pointer forward | PG p. 64 | "Every time you commit, the master branch pointer moves forward automatically." |
| git branch creates a pointer to the current commit | PG p. 65 | "This creates a new pointer to the same commit you're currently on." |
| HEAD records the branch you are on | PG p. 65 | "this is a pointer to the local branch you're currently on" |
| git branch does not switch branches | PG p. 65 | "The git branch command only created a new branch" |
| --decorate shows where branch pointers are | PG p. 66 | "This option is called --decorate." |
| checkout switches branches and moves HEAD | PG p. 66 | "This moves HEAD to point to the testing branch." |
| A commit advances only the checked-out branch | PG p. 67 | "now your testing branch has moved forward, but your master branch still points to the commit you were on" |
| git log shows only the checked-out branch by default | PG p. 68 | "by default, git log will only show commit history below the branch you've checked out" |
| --all shows every branch's history | PG p. 68 | "To show all of the branches, add --all to your git log command." |
| Switching changes working directory files | PG p. 68 | "when you switch branches in Git, files in your working directory will change" |
| Git refuses a switch it cannot do cleanly | PG p. 68 | "If Git cannot do it cleanly, it will not let you switch at all." |
| A branch is a 41-byte file | PG p. 69 | "Creating a new branch is as quick and simple as writing 41 bytes to a file (40 characters and a newline)." |
| Divergent history is visible with graph, decorate and all | PG p. 69 | "it will print out the history of your commits, showing where your branch pointers are" |
| Two reasons to use branches | LG p. 96 | "To work on the same project in different ways." |
| Topic branches are short-lived and later combined | LG p. 96 | "These topic branches are short-lived; they are ultimately combined or incorporated back" |
| Branches are movable pointers to commits | LG p. 97 | "Branches in Git are movable pointers to commits." |
| Branches in parentheses point at that commit | LG p. 98 | "are the branches that point to that commit" |
| refs/heads holds one file per local branch | LG p. 101 | "The heads directory stores a file for each local branch in your local repository." |
| Branch names cannot contain spaces | LG p. 110 | "Note that branch names cannot contain spaces." |
| A new branch points at the commit you were on | LG p. 114 | "made the feature branch off of the main branch" |
| HEAD tells you which branch you are on | LG p. 114 | "HEAD is simply a pointer that tells you which branch you are on." |
| The HEAD file contains a ref to a branch | LG p. 115 | "The contents should be ref: refs/heads/main." |
| A parent link is what makes history a chain | LG p. 108 | "The parent commit of the orange commit is the red commit" |
| A listing shows the current branch with an asterisk | LG p. 111 | "commit 7acb333f08e12020efb5c6b563b285040c9dba93 (HEAD -> main, feature)" |
| The heads directory is not HEAD | LG p. 117 | "HEAD (in capital letters) should not be confused with the heads directory" |
| An asterisk marks the current branch | LG p. 117 | "the branch you are currently on will have an asterisk next to it" |
| git switch arrived in 2.23; checkout can do more | LG p. 118 | "The only purpose of the git switch command is to switch branches, while the git checkout command can do more things." |
| Switching changing the branch updates HEAD and the areas | LG p. 119 | "It changes the HEAD pointer to point to the branch you are switching onto." |
| Switching populates the staging area from the commit | LG p. 119 | "It populates the staging area with a snapshot of the commit you are switching onto." |
| Switching can change which commit you are looking at | LG p. 119 | "you end up changing the commit that you're looking at" |
| Switching rewrites the HEAD file | LG p. 122 | "switching branches changed the contents of the HEAD file in the .git directory" |
| After a commit on a branch, HEAD points at that branch | LG p. 123 | "commit fc8139cbf8442cdbb5e469285abaac6de919ace6 (HEAD -> feature)" |
| Detached HEAD can view any commit | LG p. 160 | "This allows you to look at any commit—or, in other words, any version of your project—in your entire repository." |
| The detached-HEAD notice appears on checkout of a hash | LG p. 161 | "You are in 'detached HEAD' state." |
| Detached HEAD loses nothing permanently | LG p. 164 | "remember that you have not lost anything" |
| Switching back exits detached HEAD | LG p. 165 | "Previous HEAD position was 7acb333 orange" |
| switch -c and checkout -b create and switch at once | LG p. 168 | "If you use the git switch command you must use the -c option" |
| A commit made detached is reachable only by hash | PG p. 60 | "will be unreachable, except by the exact commit hash" |
