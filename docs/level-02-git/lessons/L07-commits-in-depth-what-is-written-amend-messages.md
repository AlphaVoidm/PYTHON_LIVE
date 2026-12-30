# Commits in depth: what is written, amend, messages

L04 made a commit and L06 staged its contents. This lesson is about the commit as an object and as a
decision: the three things that go into it, the two ways to write its message, what it does *not*
contain, when `-a` is a shortcut and when it is a trap, how to write a message worth keeping, and how to
change the commit you just made.

## 1. What a commit is made of

A commit records three inputs plus its own metadata:

| Input | Where it comes from |
| --- | --- |
| the **tree** — a snapshot of the whole project | the index, exactly as staged (L05 §4) |
| the **parent** | whatever `HEAD` pointed at when you committed |
| the **message** | the editor or `-m` |
| author, committer, dates | your configuration and the clock (L04 §1.1) |

PG states the first input as a warning and a guarantee in the same sentence:

> Remember that the commit records the snapshot you set up in your staging area. — PG p. 37

Everything in §4 follows from that sentence: what you staged is what is in the commit, and what you did
not stage is not.

## 2. Two ways to supply the message

### 2.1 The editor

> The simplest way to commit is to type git commit: ... Doing so launches your editor of choice. — PG p. 36

and that editor is chosen by your shell's `EDITOR` variable, or by `core.editor` if you set it (PG p. 36;
L04 §1.2). What appears in the editor is not an empty box: it is a template containing, commented out,
the latest output of `git status`. PG's description — "the default commit message contains the latest
output of the `git status` command commented out and one empty line on top" (p. 36) — is visible in
this real template from this machine:

```text

# Please enter the commit message for your changes. Lines starting
# with '#' will be ignored, and an empty message aborts the commit.
#
# On branch main
# Changes to be committed:
#	new file:   extra.txt
#
# Untracked files:
#	untracked.txt
#
```

Three rules are encoded in those lines and worth naming separately:

1. **`#` lines are stripped.** They are scaffolding, not message.
2. **The first line is the message.** The blank line on top exists so you can start typing immediately;
   the first non-comment line becomes the subject. (PG's seven rules for a good message continue on the
   next page, outside this lesson's reading; the mechanics here are what matter.)
3. **An empty message aborts the commit.** That is the template's own sentence, and it is literal: saving
   the template unchanged produces `Aborting commit due to empty commit message.` and no commit is made —
   which is how the template above was captured.

PG also notes a variant worth knowing, on the next page: "For an even more explicit reminder of what
you've modified, you can pass the `-v` option to `git commit`. Doing so also puts the diff of your change
in the editor" (p. 37). The diff is comment-prefixed too, so it can be read and ignored.

### 2.2 Inline with `-m`

> Alternatively, you can type your commit message inline with the commit command by specifying it after a
> `-m` flag — PG p. 37

```bash
$ git commit -m "Story 182: fix benchmarks for speed"
[main (root-commit) b625396] Story 182: fix benchmarks for speed
 1 file changed, 1 insertion(+)
 create mode 100644 README
```

`-m` is what most people use most of the time, and it is fine — but it is one message, one line, and the
habit it encourages (three-word messages) is exactly what §5 argues against.

### 2.3 Reading the output

PG decodes his own output line: "which branch you committed to (`master`), what SHA-1 checksum the
commit has (`463dc4f`), how many files were changed, and statistics about lines added and removed"
(p. 37). In the transcript above the same four pieces are `main`, `b625396`, `1 file changed` and
`1 insertion(+)`. The hash here is short-form; L02 §4 explains why it identifies content, and L08 shows
the full form in `git log`.

## 3. What did *not* go in

Two sentences from PG p. 36 are the whole lesson for anyone whose commits keep missing changes:

> Remember that anything that is still unstaged — any files you have created or modified that you haven't
> run git add on since you edited them — won't go into this commit. They will stay as modified files on
> your disk.

Demonstrate it. One file staged, one file edited but never added, one file brand new:

```bash
$ git add README
$ git commit -m "Story 182: fix benchmarks for speed"
$ git status --short
?? notes.txt
```

`notes.txt` was never added, so the commit does not contain it and it is still untracked. If a file had
been tracked and modified instead, it would appear as ` M` after the commit — the same rule, different
state. The commit is not "a save of my folder"; it is "the snapshot I staged".

## 4. `-a`: skipping the staging step, for tracked files only

> Although it can be amazingly useful for crafting commits exactly how you want them, the staging area is
> sometimes a bit more complex than you need in your workflow. If you want to skip the staging area, Git
> provides a simple shortcut. Adding the `-a` option to the `git commit` command makes Git automatically
> stage every file that is already tracked before doing the commit — PG p. 37

"Already tracked" is the load-bearing phrase. Here is the shortcut doing exactly what it promises, and
exactly what it does not:

```bash
$ git status --short
 M notes.txt
?? untracked.txt
$ git commit -a -m "Add new benchmarks"
[main c28f889] Add new benchmarks
 1 file changed, 1 insertion(+)
$ git status --short
?? untracked.txt
```

`notes.txt` — tracked and modified — went in without an `add`. `untracked.txt` did not, because `-a`
stages tracked files only, and a file Git has never seen is not in that set. The failure mode is
therefore specific and common: you create a new file, run `git commit -a`, and the new file is silently
left out. If your commit is missing a new file, this is the reason.

`-a` trades control for convenience. Its cost is L06's whole subject: you can no longer choose *which
changes* go in, only *that* all tracked changes go in. For a solo project with one thought in flight it
is fine; for a commit that should be one logical change, it is the reason messy commits happen.

## 5. What makes a commit good

PG's guidelines (p. 130) are addressed to people submitting patches, but they are the standard for any
repository. Three of them are mechanical or structural, and one is about prose.

**No whitespace errors.** "First, your submissions should not contain any whitespace errors. Git provides
an easy way to check for this — before you commit, run `git diff --check`, which identifies possible
whitespace errors and lists them for you" (p. 130). It works and it is blunt:

```bash
$ git diff --check
notes.txt:5: trailing whitespace.
+trailing spaces here
```

The output names the file, the line and the problem, and the exit status is non-zero, so it can be used
in a hook or a script later (L34).

**One logical change per commit.** PG's version is the best argument for the staging area written in one
sentence: "don't code for a whole weekend on five different issues and then submit them all as one
massive commit on Monday" — and then the remedy: "Even if you don't commit during the weekend, use the
staging area on Monday to split your work into at least one commit per issue, with a useful message per
commit" (p. 130). He also points at the tool from L06: "If some of the changes modify the same file, try
to use `git add --patch` to partially stage files" (p. 130).

The argument is not aesthetic, and PG makes the practical case: "The project snapshot at the tip of the
branch is identical whether you do one commit or five, as long as all the changes are added at some
point" (p. 130) — so splitting costs nothing in the final state — and "This approach also makes it easier
to pull out or revert one of the changesets if you need to later" (p. 130). Five commits can be reviewed,
reverted or cherry-picked one at a time; one commit can only be taken or left (L19 is where that becomes
a practical difference).

**A message that explains why.** PG opens the topic plainly — "Getting in the habit of creating quality
commit messages makes using and collaborating with Git a lot easier" (p. 130) — and the rules themselves
continue on the following page, outside this lesson's assigned reading. What is on this page is the
standard to hold yourself to: a message that will still make sense to someone reading `git log` in six
months, which is L08's and L22's perspective on the same text.

## 6. `--amend`: changing the commit you just made

PG frames rewriting as a feature of local work, and names its most common form:

> Changing your most recent commit is probably the most common rewriting of history that you'll do.
> You'll often want to do two basic things to your last commit: simply change the commit message, or
> change the actual content of the commit by adding, removing and modifying files. — PG p. 243

For the message half, the command is one line:

> If you simply want to modify your last commit message, that's easy: `$ git commit --amend` ... loads the
> previous commit message into an editor session, where you can make changes to the message, save those
> changes and exit. — PG p. 243

Here it is in a real repository, with the message changed non-interactively by adding `-m` (own
knowledge: `--amend` accepts `-m` like any other commit):

```bash
$ git log --oneline
c28f889 Add new benchmarks
3cc5b63 add notes
b625396 Story 182: fix benchmarks for speed
$ git commit --amend -m "Add new benchmarks, and correct the message"
[main af0ce8b] Add new benchmarks, and correct the message
 Date: Wed Dec 30 12:23:38 2026 +0000
 1 file changed, 1 insertion(+)
$ git log --oneline
af0ce8b Add new benchmarks, and correct the message
3cc5b63 add notes
b625396 Story 182: fix benchmarks for speed
```

The subject line changed, and so did the hash: `c28f889` became `af0ce8b`. That is not incidental — it is
L02 §4. A commit's hash is computed from its content, the message is content, so changing the message
produces a different commit. `--amend` does not edit the old object; it writes a new commit that replaces
it on the branch, and the old one remains reachable through the reflog:

```bash
$ git reflog
af0ce8b HEAD@{0}: commit (amend): Add new benchmarks, and correct the message
c28f889 HEAD@{1}: commit: Add new benchmarks
3cc5b63 HEAD@{2}: commit: add notes
```

That is L02 §5's "Git generally only adds" made visible: nothing was destroyed, a pointer moved. The old
commit becomes unreachable and will eventually be garbage-collected (L38), which is why the reflog is a
rescue tool with a time limit rather than a backup.

The content half of amend — adding a forgotten file, or removing one — is the same idea: stage the
correction, then `--amend` so the new commit replaces the old one with the corrected tree (own
knowledge; L18's interactive rebase generalises it to older commits, L20 explains the pointer mechanics).

### The one rule

Amending changes history, and history is shared. PG's boxed warning on the same page is the rule:

> One of the cardinal rules of Git is that, since so much work is local within your clone, you have a
> great deal of freedom to rewrite your history locally. However, once you push your work, it is a
> different story entirely, and you should consider pushed work as final unless you have good reason to
> change it. — PG p. 243

So: amend freely *before* pushing; treat an amended commit that others may have pulled as a problem you
create for them (L17's golden rule, L25's contribution etiquette).

## 7. Limits and failure modes

- **The commit is the index, not the folder** (PG p. 37). A missing change almost always means it was
  never staged.
- **`-a` skips new files** (§4) and stages everything tracked, including edits you wanted to leave out.
- **An empty message aborts** (PG p. 36) — that is a safety feature, not an error to work around. If you
  genuinely need an empty commit (CI triggers, marking a point in history), that is `--allow-empty` and a
  deliberate choice (own knowledge).
- **`--amend` rewrites, so it changes hashes** (§6). Anything that referred to the old hash — a pull
  request review, a note in an issue — refers to a commit that no longer exists on the branch.
- **`--amend` only reaches the last commit.** For anything older you need rebase (L18) or reset (L20).
- **Messages with quotes and shell characters.** `-m "he said \"no\""` is a shell quoting problem, not a
  Git one; the editor path avoids it (own knowledge).

## 8. Check yourself

1. What three things does a commit record, and where does each come from?
2. What does the editor template contain, what happens to lines starting with `#`, and what happens if you
   save it unchanged?
3. What does `git commit -a` stage, and what does it miss?
4. Name PG's two structural guidelines for commits (p. 130) and the practical argument he gives for
   splitting work.
5. Why does `--amend` change the commit's hash?
6. What is the rule about amending and pushing, and what tool can still find the old commit afterwards?

### Answers

1. The tree (from the index), the parent (from `HEAD`), and the message (editor or `-m`), plus author
   and date (PG p. 37 for the snapshot-from-index rule; L04 §1.1 for identity).
2. The latest `git status` output, commented out. `#` lines are ignored, and an unchanged template is an
   empty message, which aborts the commit (PG p. 36).
3. Every already-tracked file that has changed. It misses untracked files (PG p. 37).
4. No whitespace errors (`git diff --check`), and one logical change per commit. The argument: the final
   snapshot is identical either way, reviewing is easier, and individual changesets can be reverted or
   pulled out later (PG p. 130).
5. Because the hash is computed from the commit's content, and the message is part of that content (L02
   §4); `--amend` writes a new commit rather than editing the old one (PG p. 243).
6. Don't rewrite pushed history — "you should consider pushed work as final unless you have good reason
   to change it" (PG p. 243). The reflog still lists the replaced commit (§6).

## 9. Exercises

1. **See the template.** Commit with `GIT_EDITOR` pointed at a script that copies the file it is given
   (or simply run `git commit` and look). Identify the three sections and then abort by saving unchanged.
2. **Prove the staging rule.** Stage one file, edit another, commit, then run `git status --short` and
   `git show --stat HEAD`. Explain the difference between the two outputs.
3. **Feel the `-a` trap.** Create a new file and modify a tracked one. Run `git commit -a -m "everything"`
   and check with `git show --stat HEAD` what actually went in. Then commit the new file separately.
4. **Amend and watch the hash.** Commit, note the short hash, amend the message, note the new hash, then
   run `git reflog` and find the old one. Write one sentence on why both hashes exist.

## 10. Connections

- **L08** reads these commits back at scale: `git log` formats, `--stat`, `--patch`, and ranges.
- **L17–L18** generalise `--amend` to any commit in your local history, and state the rewriting rules
  formally.
- **L20** explains what actually moved when `--amend` replaced one commit with another.
- **L34** is where `git diff --check` can be enforced automatically, before a commit is even made.
- **L38** covers what to do when an amended commit needs to be recovered after the reflog has moved on.

## 11. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| git commit with no message option launches the editor | PG p. 36 | "Doing so launches your editor of choice" |
| The editor is chosen by EDITOR or core.editor | PG p. 36 | "This is set by your shell's EDITOR environment variable" |
| The template contains the status output commented out, with a blank line on top | PG p. 36 | "the default commit message contains the latest output of the git status command commented out and one empty line on top" |
| Commented lines are ignored | PG p. 36 | "Lines starting with '#' will be ignored" |
| An empty message aborts the commit | PG p. 36 | "an empty message aborts the commit" |
| -v puts the diff in the editor too | PG p. 37 | "you can pass the -v option to git commit. Doing so also puts the diff of your change in the editor" |
| -m supplies the message inline | PG p. 37 | "you can type your commit message inline with the commit command by specifying it after a -m flag" |
| The commit output reports branch, hash, files and line statistics | PG p. 37 | "which branch you committed to (master), what SHA-1 checksum the commit has (463dc4f), how many files were changed, and statistics about lines added and removed" |
| Unstaged changes stay out of the commit and remain on disk | PG p. 36 | "won't go into this commit. They will stay as modified files on your disk" |
| The commit records the staged snapshot | PG p. 37 | "the commit records the snapshot you set up in your staging area" |
| -a stages every already-tracked file before committing | PG p. 37 | "makes Git automatically stage every file that is already tracked before doing the commit" |
| Whitespace errors can be checked with git diff --check | PG p. 130 | "before you commit, run git diff --check, which identifies possible whitespace errors and lists them for you" |
| One logical change per commit instead of one massive commit | PG p. 130 | "don't code for a whole weekend on five different issues and then submit them all as one massive commit on Monday" |
| Splitting is done with the staging area, one commit per issue | PG p. 130 | "use the staging area on Monday to split your work into at least one commit per issue" |
| Patch mode helps when one file contains several changes | PG p. 130 | "If some of the changes modify the same file, try to use git add --patch to partially stage files" |
| The final snapshot is the same whether you make one commit or five | PG p. 130 | "The project snapshot at the tip of the branch is identical whether you do one commit or five" |
| Splitting makes it easier to revert a changeset later | PG p. 130 | "This approach also makes it easier to pull out or revert one of the changesets if you need to later" |
| Good commit messages make collaboration easier | PG p. 130 | "Getting in the habit of creating quality commit messages makes using and collaborating with Git a lot easier" |
| Rewriting history is common, and two things are usually wanted | PG p. 243 | "You'll often want to do two basic things to your last commit" |
| --amend loads the previous message into an editor | PG p. 243 | "loads the previous commit message into an editor session" |
| Pushed work should be treated as final | PG p. 243 | "you should consider pushed work as final unless you have good reason to change it" |
| Rewriting is free while work is local | PG p. 243 | "you have a great deal of freedom to rewrite your history locally" |
