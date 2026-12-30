# Undoing things locally: restore, reset, checkout, rm

This is the first lesson in the course where a command can destroy work. PG opens its source section
with exactly that warning:

> At any stage, you may want to undo something. Here, we'll review a few basic tools for undoing changes
> that you've made. Be careful, because you can't always undo some of these undos. This is one of the few
> areas in Git where you may lose some work if you do it wrong. — PG p. 46

So the lesson is organised by **what gets touched**, because that is what decides whether the operation
is reversible:

| You want to | Command (modern) | Older form | Touches the index? | Touches your files? |
| --- | --- | --- | --- | --- |
| change the last commit | `git commit --amend` | same | writes it | no |
| unstage | `git restore --staged <file>` | `git reset HEAD <file>` | yes | no |
| discard local edits | `git restore <file>` | `git checkout -- <file>` | no | **yes, irreversibly** |
| remove a file | `git rm <file>` | same | yes | yes (deletes) |
| rename a file | `git mv <a> <b>` | `mv`, `git add -A` | yes | yes (moves) |

Everything in the last column is the dangerous column. PG's rule of thumb is in §7.

## 1. Amend: undoing the commit you just made

PG's first undo is the one L07 introduced, and the mechanics matter here:

> If you want to redo that commit, make the additional changes you forgot, stage them, and commit again
> using the --amend option ... This command takes your staging area and uses it for the commit — PG p. 46

and if nothing has changed since, "your snapshot will look exactly the same, and all you'll change is
your commit message" (p. 46). Which means the fix for "I forgot a file" is two commands, not a new
"oops" commit:

```bash
$ git commit -m "Initial commit, incomplete"
$ printf 'second file\n' > extra.txt && git add extra.txt
$ git commit --amend -m "Initial commit"
$ git log --oneline
df5bf15 Initial commit
1e7ead6 plain mv
...
$ git show --stat --oneline HEAD | head -3
df5bf15 Initial commit
 extra.txt     | 1 +
 forgotten.txt | 1 +
```

One commit, containing both files. What actually happened, in PG's words, is a replacement rather than
an edit:

> you're not so much fixing it as replacing it entirely with a new, improved commit that pushes the old
> commit out of the way and puts the new commit in its place ... it's as if the previous commit never
> happened — PG p. 47

The value he names is a clean history: it avoids messages like "Oops, forgot to add a file" (p. 47). The
limit is the one L07 §6 stated from the same book — amend only local commits: "Only amend commits that are
still local and have not been pushed somewhere" (p. 47).

## 2. Removing files

PG's definition separates the two effects people conflate:

> To remove a file from Git, you have to remove it from your tracked files (more accurately, remove it
> from your staging area) and then commit. The git rm command does that, and also removes the file from
> your working directory so you don't see it as an untracked file the next time around. — PG p. 38

Two effects: the index records a deletion, and the file disappears from disk. Demonstrating each half
separately is the fastest way to understand the command. First, deleting the file yourself:

```bash
$ rm PROJECTS.md
$ git status --short
 D PROJECTS.md
```

The content is gone from the working tree, but the deletion is *unstaged* — the index still has the old
version, so a commit now would record nothing. PG describes the same output ("it shows up under the
'Changes not staged for commit' area", p. 38) and then stages it:

```bash
$ git rm PROJECTS.md
rm 'PROJECTS.md'
$ git status --short
D  PROJECTS.md
```

Now the deletion is in the index, and the next commit will record it.

### 2.1 The `-f` safety

`git rm` refuses to remove a file whose content is not safely recorded somewhere:

```bash
$ printf 'beta changed\n' >> b.txt
$ git rm b.txt
error: the following file has local modifications:
    b.txt
(use --cached to keep the file, or -f to force removal)
```

PG explains why: "If you modified the file or had already added it to the staging area, you must force the
removal with the `-f` option. This is a safety feature to prevent accidental removal of data that hasn't
yet been recorded in a snapshot and that can't be recovered from Git" (p. 38). The error message is also
a menu: `--cached` keeps the file, `-f` removes it anyway. `-f` is the option you should have to think
about before typing.

### 2.2 `--cached`: stop tracking, keep the file

The other half of the same idea, and PG's use case is the one you will meet:

> you may want to keep the file in your working tree but remove it from your staging area ... This is
> particularly useful if you forgot to add something to your `.gitignore` file and accidentally staged
> it, like a large log file — PG pp. 38–39

```bash
$ git rm --cached c.txt
rm 'c.txt'
$ git status --short
D  c.txt
?? c.txt
$ ls
b.txt  c.txt
```

Read the two status lines together, because they are the whole lesson: the index says "deleted"
(`D ` staged), and the working tree says "untracked" (`??`). The file is on disk and Git has stopped
caring about it. That is the correct repair for "I committed something that should have been ignored" —
the file stays, the tracking stops (and L32's filters are for the harder case of rewriting the blob out of
past commits).

### 2.3 Globs, and the backslash

`git rm` takes "files, directories, and file-glob patterns", for example `git rm log/\*.log`, and PG
explains the odd backslash: "This is necessary because Git does its own filename expansion in addition to
your shell's filename expansion" (p. 39). Without it your shell expands the pattern first, and the
command that reaches Git is a list of filenames instead of a pattern. (The same escape habit applies to
`git log -- '*.log'`; the `--` from L08 §5.4 is the other half of path safety.)

## 3. Moving files: renames are detected, not recorded

> Unlike many other VCSs, Git doesn't explicitly track file movement. If you rename a file in Git, no
> metadata is stored in Git that tells it you renamed the file. — PG p. 39

This surprises people coming from systems where "rename" is a recorded operation. Git stores snapshots
(L02 §2), so a rename is simply "this path disappeared, that path appeared, with the same content" — and
it works out the connection when it prints a diff or a status:

```bash
$ git mv b.txt beta.txt
$ git status --short
R  b.txt -> beta.txt
```

PG shows the same line ("`renamed: README.md -> README`", p. 39) and then makes the equivalence explicit:
it "is equivalent to running something like this: `$ mv README.md README` ... `$ git rm README.md` ...
`$ git add README`" (pp. 39–40), because "Git figures out that it's a rename implicitly" (p. 40).

The consequence is liberating once you believe it: "you can use any tool you like to rename a file, and
address the add/rm later, before you commit" (p. 40). Your editor's file browser, `mv`, a refactoring
tool — they all work, because there is no rename metadata to keep in sync. The only difference `git mv`
makes is that it is "one command instead of three — it's a convenience function" (p. 40).

```bash
$ mv beta.txt b2.txt
$ git add -A
$ git status --short
R  beta.txt -> b2.txt
$ git log -1 --stat --oneline
1e7ad6 plain mv
 beta.txt => b2.txt | 0
 1 file changed, 0 insertions(+), 0 deletions(-)
```

`0 insertions, 0 deletions` is the signature of a pure rename: the content is identical, so the
snapshot-based diff sees a move and nothing else.

## 4. Unstaging

PG's scenario is L06's: "you've changed two files and want to commit them as two separate changes, but you
accidentally type `git add *` and stage them both" (p. 47). His observation about the fix is the useful
part:

> The nice part is that the command you use to determine the state of those two areas also reminds you how
> to undo changes to them. — PG p. 47

In his edition, `git status` prints `(use "git reset HEAD <file>...` to unstage)`, so:

```bash
$ git reset HEAD CONTRIBUTING.md
Unstaged changes after reset:
M	CONTRIBUTING.md
```

and PG's reaction — "The command is a bit strange, but it works" (p. 48) — is honest: `reset` here is not
resetting history, only the index entry for one path. He also flags the safety question directly: "in the
scenario described above, the file in your working directory is not touched, so it's relatively safe"
(p. 48). That sentence is doing real work: `git reset` can be destructive, but *this* form cannot touch
your files.

On a current Git the same hint now reads differently, and §5 explains why:

```bash
$ printf 'x\n' >> b2.txt && git add b2.txt
$ git status
On branch main
Changes to be committed:
  (use "git restore --staged <file>..." to unstage)
	deleted:    PROJECTS.md
$ git restore --staged b2.txt
$ git status --short
 M b2.txt
```

Same outcome, clearer name. Both forms are in this lesson's table at the top, and L06 §5 covered the
mechanism (the index entry is replaced by the version in `HEAD`; the file is untouched).

## 5. `git restore`: the modern split

> Git version 2.23.0 introduced a new command: git restore. It's basically an alternative to git reset
> which we just covered. From Git version 2.23.0 onwards, Git will use git restore instead of git reset
> for many undo operations. — PG p. 49

The design reason is legible from the two forms: `git reset` did several unrelated jobs depending on
flags, and `restore` was split off to do exactly one — restore a path's content from somewhere. Which
"somewhere" is chosen by the flag:

- `git restore --staged <file>` → replace the **index** entry with the committed version (unstage);
- `git restore <file>` → replace the **working tree** file with the index version (discard edits).

PG demonstrates the first with the status hint doing the teaching ("Right below the 'Changes to be
committed' text, it says use `git restore --staged <file>…` to unstage", p. 49). The second is the one
with teeth.

## 6. Discarding local changes

> What if you realize that you don't want to keep your changes to the CONTRIBUTING.md file? How can you
> easily unmodify it — revert it back to what it looked like when you last committed — PG p. 48

The sentence immediately before that question is the good news about the hint in `git status`: "It tells
you pretty explicitly how to discard the changes you've made" (p. 48). The old form, and PG's warning
about it:

```bash
$ git checkout -- CONTRIBUTING.md
```

> It's important to understand that `git checkout -- <file>` is a dangerous command. Any local changes you
> made to that file are gone — Git just replaced that file with the last staged or committed version. —
> PG p. 48

The modern equivalent does the same thing with a less alarming name, which is arguably worse:

```bash
$ printf 'y\n' >> b2.txt
$ git restore b2.txt
$ git status --short
$ cat b2.txt
beta
```

Nothing in that transcript hints that a line was destroyed. That is the point of the warning: neither
command asks, neither makes a backup, and neither is undoable from Git's side, because the content was
never in the object database. The only safety nets are your editor's undo history and your own attention
(L30's `git stash` is the way to move changes aside *without* destroying them — PG points at stashing
here too, p. 49).

## 7. What is recoverable, and what is not

The single most useful paragraph in this whole area, and it explains the shape of every rule above:

> Remember, anything that is committed in Git can almost always be recovered. Even commits that were on
> branches that were deleted or commits that were overwritten with an --amend commit can be recovered ...
> However, anything you lose that was never committed is likely never to be seen again. — PG p. 49

So the mental model has three tiers of safety:

| State of the content | If you destroy it |
| --- | --- |
| Committed | Recoverable — reflog, branch tips, `fsck` (L38) |
| Staged but not committed | Recoverable *while the blob still exists*, but not reliably (L38) |
| Only ever in the working tree | Gone. No command can bring it back |

Which is why §6's commands are the dangerous ones and §4's are not: `restore --staged` moves content that
is still in the index and `HEAD`; `restore` without it deletes the only copy.

## 8. Failure modes to recognise

- **`git rm` refusing** (§2.1) is a safety feature; `-f` says "I mean it", and Git does not keep a copy.
- **`git rm --cached` leaves `D ` and `??` for the same path** (§2.2) — correct, not a glitch.
- **A rename that shows as delete + add** rather than `R`: the content changed too much for the similarity
  threshold, or you are looking at a diff that did not enable rename detection (L21). The commit is still
  fine.
- **`git reset` without a path is a different command** from `git reset HEAD <file>`. The pathless form
  moves `HEAD`, which is L20's subject; only the path form is taught here.
- **`--hard` anywhere** means "and overwrite my files too". It is not in this lesson's table for that
  reason; L20 shows it with the appropriate fear.
- **The discarded edit is not in the reflog** — the reflog records commits, not working-tree content.

## 9. Check yourself

1. Which of the five operations in the table at the top can destroy content that Git cannot recover?
2. What are the two effects of `git rm`, and which of them does a plain `rm` not perform?
3. Why does `git rm` refuse to remove a modified file, and what are the two flags it suggests?
4. If renames are not recorded, how does `git status` know to print `R b.txt -> beta.txt`?
5. What do `git restore --staged <file>`, `git reset HEAD <file>` and `git restore <file>` each change?
6. State PG's recovery rule in one sentence, and explain what it implies about `git restore` without a
   flag.

### Answers

1. `git restore <file>` and `git rm -f` (and `git checkout -- <file>`): the working-tree content, which was
   never committed (PG pp. 48–49).
2. It stages the deletion and deletes the file from the working tree (PG p. 38). A plain `rm` only does
   the second, leaving the deletion unstaged.
3. Because the file's content is not recorded in a snapshot and would be unrecoverable; `--cached` keeps
   the file and drops tracking, `-f` forces the removal (PG p. 38).
4. It compares snapshots: the same content under a different path is reported as a rename — "Git figures
   out that it's a rename implicitly" (PG p. 40).
5. First two: replace the index entry with `HEAD`'s version (PG pp. 47–49). The third: replace the
   working-tree file with the index version, discarding edits (PG p. 48).
6. "Anything that is committed ... can almost always be recovered ... anything you lose that was never
   committed is likely never to be seen again" (PG p. 49). So `git restore <file>` destroys the only copy
   of uncommitted work, and there is no Git-side undo.

## 10. Exercises

1. **Delete two ways.** Create a tracked file. Run `rm` on it and look at `git status --short`; restore it
   from the index (`git restore <file>`), then use `git rm` and look again. Explain the two status codes.
2. **Stop tracking without deleting.** Commit a file, then `git rm --cached` it. Show that the file is on
   disk and that status reports both a staged deletion and an untracked file. Then re-add it.
3. **Rename three ways.** Rename a file with `git mv`; rename another with `mv` then `git add -A`; rename a
   third with your editor. Confirm that all three produce `R` status entries and that `--stat` shows zero
   line changes.
4. **Unstage and discard, safely.** Stage a change, unstage it with `git restore --staged`, then stage it
   again and discard the working copy with `git restore`. Before the last step, copy the file's contents
   somewhere — and afterwards, verify that only your copy has them.

## 11. Connections

- **L06** covers `--staged` unstaging through LG's story; this lesson adds the older `reset` form and the
  danger analysis.
- **L07** introduced `--amend`; here it is the first undo, with PG's "replaces, not fixes" warning.
- **L20** explains what `git reset` really does when it is *not* given a path, and why `--hard` is a
  different animal.
- **L30** is the escape hatch these commands lack: `git stash` moves work aside without destroying it.
- **L38** is the recovery lesson: reflog, `fsck`, and what can be rescued after a bad undo.
- **L32** is where a file that should never have been committed is removed from history properly.

## 12. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Undo commands can lose work if used wrongly | PG p. 46 | "you may lose some work if you do it wrong" |
| Redoing a commit means staging the fix and amending | PG p. 46 | "make the additional changes you forgot, stage them, and commit again using the --amend option" |
| Amend uses the staging area for the commit | PG p. 46 | "This command takes your staging area and uses it for the commit" |
| If nothing changed, amend only changes the message | PG p. 46 | "all you'll change is your commit message" |
| Amend replaces the previous commit rather than editing it | PG p. 47 | "the second commit replaces the results of the first" |
| The old commit looks as if it never happened | PG p. 47 | "it's as if the previous commit never happened" |
| Amend avoids clutter like 'oops, forgot a file' | PG p. 47 | "without cluttering your repository history with commit messages of the form" |
| Only local, unpushed commits should be amended | PG p. 47 | "Only amend commits that are still local and have not been pushed somewhere" |
| git status tells you how to unstage | PG p. 47 | "it says use git reset HEAD <file>… to unstage" |
| The unstage command looks odd but works | PG p. 48 | "The command is a bit strange, but it works" |
| Unstaging with a path leaves the working file untouched | PG p. 48 | "the file in your working directory is not touched, so it's relatively safe" |
| Unmodifying means reverting a file to its committed version | PG p. 48 | "revert it back to what it looked like when you last committed" |
| Status tells you how to discard changes | PG p. 48 | "It tells you pretty explicitly how to discard the changes you've made" |
| Discarding with checkout is dangerous | PG p. 48 | "It's important to understand that git checkout -- <file> is a dangerous command" |
| Discarded local changes are gone | PG p. 48 | "Any local changes you made to that file are gone" |
| Stashing is the alternative when you want to keep changes | PG p. 49 | "If you would like to keep the changes you've made to that file but still need to get it out of the way for now" |
| Committed work is almost always recoverable; uncommitted work is not | PG p. 49 | "anything you lose that was never committed is likely never to be seen again" |
| git restore arrived in 2.23.0 | PG p. 49 | "Git version 2.23.0 introduced a new command: git restore" |
| restore replaces reset for many undo operations | PG p. 49 | "Git will use git restore instead of git reset for many undo operations" |
| Status advertises the restore form for unstaging | PG p. 49 | "it says use git restore --staged <file>… to unstage" |
| Removing a file means removing it from tracking and committing | PG p. 38 | "To remove a file from Git, you have to remove it from your tracked files (more accurately, remove it from your staging area) and then commit" |
| git rm removes the file from the working directory too | PG p. 38 | "The git rm command does that, and also removes the file from your working directory" |
| A plain deletion shows as unstaged | PG p. 38 | "it shows up under the "Changes not staged for commit"" |
| Modified or staged files need -f to remove | PG p. 38 | "you must force the removal with the -f option" |
| -f exists to prevent losing unrecorded data | PG p. 38 | "This is a safety feature to prevent accidental removal of data that hasn't yet been recorded in a snapshot" |
| --cached keeps the file but stops tracking it | PG p. 39 | "To do this, use the --cached option" |
| Ignoring a forgotten file is the usual reason for --cached | PG p. 38 | "This is particularly useful if you forgot to add something to your .gitignore" |
| Glob patterns need escaping because Git expands them itself | PG p. 39 | "This is necessary because Git does its own filename expansion in addition to your shell's filename expansion" |
| Git does not record renames as metadata | PG p. 39 | "Git doesn't explicitly track file movement" |
| A rename appears in status as renamed | PG p. 39 | "renamed: README.md -> README" |
| git mv is equivalent to mv plus rm plus add | PG p. 40 | "Git figures out that it's a rename implicitly" |
| Any tool may be used to rename, with add/rm later | PG p. 40 | "you can use any tool you like to rename a file, and address the add/rm later, before you commit" |
| git mv is only a convenience wrapper | PG p. 40 | "it's a convenience function" |
