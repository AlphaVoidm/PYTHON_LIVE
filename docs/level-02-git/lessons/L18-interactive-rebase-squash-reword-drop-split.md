# Interactive rebase: squash, reword, drop, split, edit

L17 rebased a branch onto a new base without asking you anything. `git rebase -i` asks: it opens a list of
the commits it is about to replay and lets you edit the list first. That one text file is the interface to every
history-rewriting operation Git has short of a filter, and this lesson is about reading and editing it
correctly.

PG frames the capability and the caution together:

> you can rewrite commits that already happened so they look like they happened in a different way. This can
> involve changing the order of the commits, changing messages or modifying files in a commit, squashing
> together or splitting apart commits, or removing commits entirely — all before you share your work with
> others. — PG p. 243

and the rule that makes all of it safe is a heading in the same section: **"Don't push your work until you're
happy with it."** Everything below rewrites hashes, so everything below is a local-only operation
(L17 §6's golden rule, applied at commit granularity).

## 1. The one already-known case: `--amend`

Before the interactive tool, PG ties the small case to the big one. `git commit --amend` "writes a new commit
containing that updated commit message and makes it your new last commit" (p. 244), and:

> You need to be careful with this technique because amending changes the SHA-1 of the commit. It's like a very
> small rebase — don't amend your last commit if you've already pushed it. — PG p. 244

"It's like a very small rebase" is the sentence that makes the rest of the lesson unsurprising: interactive
rebase is `--amend` repeated over a list. PG also adds the flag that avoids an editor when the message is still
correct: `git commit --amend --no-edit` (p. 244).

## 2. The todo list

> To modify a commit that is farther back in your history, you must move to more complex tools. Git doesn't have
> a modify-history tool, but you can use the rebase tool to rebase a series of commits onto the `HEAD` that they
> were originally based on — PG p. 244

```bash
$ git log --oneline
65296de Add cat-file
271ea26 Update README formatting and add blame
5b89f92 Change my name a bit
ce0a389 Initial commit
$ git rebase -i HEAD~3
```

which opens:

```text
pick 5b89f92 Change my name a bit
pick 271ea26 Update README formatting and add blame
pick 65296de Add cat-file

# Rebase ce0a389..65296de onto ce0a389 (3 commands)
#
# Commands:
# p, pick <commit> = use commit
# r, reword <commit> = use commit, but edit the commit message
# e, edit <commit> = use commit, but stop for amending
# s, squash <commit> = use commit, but meld into previous commit
# f, fixup [-C | -c] <commit> = like "squash" but keep only the previous
# x, exec <command> = run command (the rest of the line) using shell
# d, drop <commit> = remove commit
```

Four facts about that file, all of which PG states and all of which matter:

1. **The order is reversed.** "It's important to note that these commits are listed in the opposite order than
   you normally see them using the `log` command" (p. 245) — oldest first, because "These lines can be
   re-ordered; they are executed from top to bottom" (p. 245).
2. **Every line is an instruction**, not just a hash: `pick`, `reword`, `edit`, `squash`, `fixup`, `drop`, plus
   `exec`, `break`, `label`, `reset`, `merge` for scripted use (p. 245).
3. **Deleting a line deletes the commit.** "If you remove a line here THAT COMMIT WILL BE LOST" (p. 245).
4. **Deleting everything aborts.** "However, if you remove everything, the rebase will be aborted" (p. 245) —
   a useful escape: empty the file to cancel.

`HEAD~3` names the *parent* of the oldest commit you want to touch, which is why the range in the comment reads
`ce0a389..65296de`: everything after the base (L08's range syntax doing real work, L29 for more).

## 3. `reword`: change a message

```text
reword 5b89f92 Change my name a bit
pick 271ea26 Update README formatting and add blame
pick 65296de Add cat-file
```

Save and exit; Git stops with the message PG quotes (p. 246):

```text
Stopped at 5b89f92...  Change my name a bit
You can amend the commit now, with

  git commit --amend
```

(the identical text appears for `edit`), you rewrite the message in your editor, then `git rebase --continue`.
The result:

```bash
$ git log --oneline
bb9944e Add cat-file
86d9625 Update README formatting and add blame
8a92bc3 Change the author name, not the message
ce0a389 Initial commit
```

Note what moved: **every commit after the reworded one changed hash**, even though their content is identical.
Parent hashes are part of a commit's identity (L02 §4, L17 §2), so rewriting one commit rewrites the chain above
it. That is the mechanical reason PG gives for caution at the top of the section.

## 4. `edit`: stop, then do anything

`edit` is `reword` generalised: it replays the commit and then hands you the repository with that commit as
`HEAD`, mid-rebase, so you can amend it, split it, or inspect it. PG's description: "When you save and exit the
editor, Git rewinds you back to the last commit in that list and drops you on the command line with the
following message" (p. 246) — and then: "If you change `pick` to `edit` on more lines, you can repeat these
steps for each commit you change to `edit`. Each time, Git will stop, let you amend the commit, and continue when
you're finished" (p. 246).

## 5. Reordering and `drop`

Reordering is literally reordering lines: PG changes the script so that `310154e` comes before `f7f3f6d` and the
`Add cat-file` line is gone, and "When you save and exit the editor, Git rewinds your branch to the parent of
these commits, applies `310154e` and then `f7f3f6d`, and then stops. You effectively change the order of those
commits and remove the 'Add cat-file' commit completely" (p. 247).

Deleting has a word for it, and the lesson's distinction is deliberate:

```text
pick 461cb2a This commit is OK
drop 5aecc10 This commit is broken
```

> Because of the way Git builds commit objects, deleting or altering a commit will cause the rewriting of all the
> commits that follow it. The further back in your repo's history you go, the more commits will need to be
> recreated. This can cause lots of merge conflicts if you have many commits later in the sequence that depend on
> the one you just deleted. — PG p. 249

```bash
$ git log --oneline
271ea26 Update README formatting and add blame
5b89f92 Change my name a bit
ce0a389 Initial commit
```

Three commits, and `cat-file.txt` is gone from the working tree with them — the same observable outcome as
L15 §2's `git branch -D`, reached differently: there the branch name died, here the commit leaves the chain.

## 6. `squash` and `fixup`: meld into the previous commit

```text
pick 5b89f92 Change my name a bit
squash 271ea26 Update README formatting and add blame
pick 65296de Add cat-file
```

> `squash <commit>` = use commit, but meld into previous commit
> `fixup <commit>` = like "squash", but discard this commit's log message — PG p. 245

Squash stops to let you edit the combined message; the template it offers is where PG's `# This is the 2nd
commit message:` lines come from (p. 248), and "When you save that, you have a single commit that introduces the
changes of all three previous commits" (p. 248). In this reproduction the acceptance is silent because the
editor writes nothing:

```bash
$ git log --oneline
75807b1 Add cat-file
a279880 Change my name a bit
ce0a389 Initial commit
```

Three commits became two. `fixup` is the same operation with the message thrown away — the right choice when
the commit being absorbed was a "fix typo" or "wip" that should never have had a message of its own. That use
case is why `git commit --fixup=<hash>` and `git rebase -i --autosquash` exist: mark the commit at creation
time, let the todo list reorder itself later.

## 7. `split`: one commit into two

Splitting is not a verb in the todo list; it is `edit` plus `reset` plus two commits, and PG's recipe is exact:

> Splitting a commit undoes a commit and then partially stages and commits as many times as commits you want to
> end up with. ... you can do that in the `rebase -i` script by changing the instruction on the commit you want
> to split to "edit" ... There, you can do a mixed reset of that commit with `git reset HEAD^`, which effectively
> undoes that commit and leaves the modified files unstaged. Now you can stage and commit files until you have
> several commits, and run `git rebase --continue` when you're done — PG p. 248

```text
edit 271ea26 Update README formatting and add blame
```

then:

```bash
$ git reset HEAD^
$ git status --short
?? README
$ git add README
$ git commit -m "Update README formatting"
$ git add README
$ git commit -m "Add blame"
$ git rebase --continue
Successfully rebased and updated refs/heads/main.
$ git log --oneline
4cce64b Add cat-file
5ef327b Add blame
6a2aa1e Update README formatting
5b89f92 Change my name a bit
ce0a389 Initial commit
```

The split worked — one commit became two — and note the honest detail in the status: because that commit had
*added* the file, `reset HEAD^` made it untracked (`?? README`) rather than modified (` M`). PG's example splits
a commit that modified files, so his staging step looks different; the mechanism is identical. `git reset HEAD^`
here is L20's subject (and L09's unstaging `restore --staged` is the gentler cousin), which is why this lesson
points at it rather than explaining it.

PG also notes the ripple, and it is the best place to see the hash rule in practice: this "changes the SHA-1s of
the three most recent commits in your list" and yet "the last commit (`f7f3f6d`) in the list is unchanged.
Despite this commit being shown in the script, because it was marked as 'pick' and was applied prior to any
rebase changes, Git leaves the commit unmodified" (p. 249).

## 8. Undoing a rewrite: `--abort`, then the reflog

> If you get partway through a rebase like this and decide it's not a good idea, you can always stop. Type `git
> rebase --abort`, and your repo will be returned to the state it was in before you started the rebase. — PG p. 249

```bash
$ git status
interactive rebase in progress; onto ce0a389
$ git rebase --abort
$ git status --short
```

And if you *finished* a rebase you regret:

> If you finish a rebase and decide it's not what you want, you can use `git reflog` to recover an earlier
> version of your branch. — PG p. 249

```bash
$ git cat-file -t 65296de
commit
$ git log --oneline -1 65296de
65296de Add cat-file
$ git reset --hard 65296de
$ git log --oneline
65296de Add cat-file
271ea26 Update README formatting and add blame
5b89f92 Change my name a bit
ce0a389 Initial commit
```

The squashed commits are still objects; the branch simply stopped pointing at them. `git reflog` is how you find
the hash after you have forgotten it (L38), and this is the practical reason "rewriting history" is not
"destroying history" — only the *names* move.

## 9. The nuclear option, and its replacement

> `filter-branch` is the tool you probably want to use to scrub your entire history. To remove a file named
> `passwords.txt` from your entire history, you can use the `--tree-filter` option:
> `$ git filter-branch --tree-filter 'rm -f passwords.txt' HEAD` — PG p. 250

PG's output (`Rewrite 6b9b3cf... (21/21)` / `Ref 'refs/heads/master' was rewritten`) and his advice are worth
keeping: "It's generally a good idea to do this in a testing branch and then hard-reset your `master` branch
after you've determined the outcome is what you really want" (p. 250), and `--all` to cover every branch.

Two modern notes this course adds, because the book predates them:

- **`git filter-branch` is deprecated** and slow; `git filter-repo` is the maintained replacement (not shipped
  with Git, installed separately).
- **Removing a file from history does not remove it from existing clones or from a hosting service's cache.**
  If the file held a credential, rotate the credential — rewriting history is not a revocation.

## 10. Limits and failure modes

- **Everything here changes hashes** (PG p. 244, p. 249); never do it on a branch others have (L17 §6).
- **The todo list is oldest-first** and executes top to bottom (PG p. 245); reading it like `git log` is the
  classic mistake.
- **Deleting a line loses the commit** (PG p. 245); emptying the file aborts instead.
- **A rebase that stops is not a rebase that failed** — `--continue` after you finish, `--abort` to leave.
- **Empty commits vanish silently** ("Note that empty commits are commented out", PG p. 245), which is correct
  for squashes and surprising for scripted history.
- **`--abort` and the reflog are different rescues** (PG p. 249): the first is mid-flight, the second after.
- **`filter-branch` is deprecated**; do not start new work with it.

## 11. Check yourself

1. Why is the todo list in the opposite order to `git log`, and in which order are lines executed?
2. `HEAD~3` — what exactly does it name, and why is the comment's range `ce0a389..65296de`?
3. You reword the oldest of three commits. How many hashes change, and why?
4. `squash` versus `fixup` — what is the only difference, and when does it matter?
5. Describe the four commands that split one commit into two.
6. What are the two rescues for a rewriting gone wrong, and which applies mid-rebase?
7. What does `filter-branch --tree-filter` do per commit, and why is it deprecated?

### Answers

1. It is a replay plan executed oldest-first (PG p. 245), the reverse of `log`'s newest-first display.
2. The parent of the oldest commit in the range, so the range covers the three commits to be replayed (PG p. 245).
3. All three: the reworded commit and every descendant, because a commit's hash includes its parent (PG p. 249).
4. `fixup` discards the absorbed commit's message; `squash` opens the editor to combine them (PG p. 245). It
   matters whenever the absorbed commit's message is worth keeping.
5. Mark it `edit`, `git reset HEAD^`, then stage and commit the pieces, then `git rebase --continue`
   (PG p. 248).
6. `git rebase --abort` mid-rebase (p. 249); `git reflog` plus `reset` after it finished (p. 249).
7. It checks out each snapshot, runs the command, and recommits the result (p. 250); it is slow and unsafe, and
   `filter-repo` replaced it.

## 12. Exercises

1. **Read a todo list without running it.** Set `GIT_SEQUENCE_EDITOR=cat` and rebase, then explain each line of
   the comment block. Note which hashes changed even though you edited nothing.
2. **Reword the oldest commit.** Do it, then `git log --oneline` before and after and mark which hashes moved.
3. **Squash three into one.** Capture the combined message template, then repeat with `fixup` and compare the
   resulting messages.
4. **Split a commit that modified two files** (not one that added a file) and stage the two halves separately;
   explain the difference from the untracked-file case.
5. **Break a rebase and restore it twice.** Once with `--abort` mid-flight, once with `git reflog` after
   completion. Confirm the tree is identical both times.

## 13. Connections

- **L17** is the machinery: interactive rebase is the same replay with an edited plan.
- **L05–L07** are commit messages and `--amend`, which `reword` and `squash` generalise.
- **L09** is `restore --staged`; **L20** is `reset HEAD^`, the split's key step.
- **L15** is branch deletion, the other way a commit leaves your history.
- **L38** is the reflog, the reason rewriting is recoverable.
- **L28** is `--force-with-lease`, needed if you ever push a rewritten branch.

## 14. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| History rewriting covers reordering, messages, content, squash, split and deletion | PG p. 243 | "This can involve changing the order of the commits, changing messages or modifying files in a commit, squashing together or splitting apart commits, or removing commits entirely" |
| Rewriting is meant to happen before sharing | PG p. 243 | "all before you share your work with others" |
| The cardinal rule is not to push until you are happy | PG p. 243 | "Don't push your work until you're happy with it" |
| --amend replaces the last commit with a new one | PG p. 244 | "writes a new commit containing that updated commit message and makes it your new last commit" |
| Amending changes the commit's hash | PG p. 244 | "amending changes the SHA-1 of the commit" |
| Amending is like a very small rebase | PG p. 244 | "It's like a very small rebase" |
| Do not amend a commit you have already pushed | PG p. 244 | "don't amend your last commit if you've already pushed it" |
| --no-edit keeps the existing message | PG p. 244 | "git commit --amend --no-edit" |
| Older commits need the rebase tool | PG p. 244 | "you must move to more complex tools" |
| The todo list shows commits in the opposite order to log | PG p. 245 | "these commits are listed in the opposite order than you normally see them using the log command" |
| Lines execute from top to bottom | PG p. 245 | "These lines can be re-ordered; they are executed from top to bottom." |
| pick uses the commit unchanged | PG p. 245 | "p, pick <commit> = use commit" |
| reword edits the message | PG p. 245 | "r, reword <commit> = use commit, but edit the commit message" |
| edit stops for amending | PG p. 245 | "e, edit <commit> = use commit, but stop for amending" |
| squash melds into the previous commit | PG p. 245 | "s, squash <commit> = use commit, but meld into previous commit" |
| fixup discards the melded commit's message | PG p. 245 | "like "squash", but discard this commit's log message" |
| Exec runs a shell command per line | PG p. 245 | "x, exec <command> = run command (the rest of the line) using shell" |
| drop removes a commit | PG p. 245 | "d, drop <commit> = remove commit" |
| Removing a line loses that commit | PG p. 245 | "If you remove a line here THAT COMMIT WILL BE LOST." |
| Removing every line aborts the rebase | PG p. 245 | "However, if you remove everything, the rebase will be aborted." |
| Empty commits are commented out | PG p. 245 | "Note that empty commits are commented out" |
| A stop reports the commit and the two commands | PG p. 246 | "Stopped at f7f3f6d... Change my name a bit" |
| edit can be repeated for several commits | PG p. 246 | "you can repeat these steps for each commit you change to edit" |
| Reordering the list reorders the commits | PG p. 247 | "You effectively change the order of those commits and remove the "Add cat-file" commit completely." |
| Squashing yields one commit with all the changes | PG p. 248 | "you have a single commit that introduces the changes of all three previous commits" |
| Splitting undoes a commit then commits in pieces | PG p. 248 | "Splitting a commit undoes a commit and then partially stages and commits as many times as commits you want to end up with." |
| A mixed reset leaves the changes unstaged | PG p. 248 | "which effectively undoes that commit and leaves the modified files unstaged" |
| continue finishes the split | PG p. 248 | "run git rebase --continue when you're done" |
| Rewriting a commit rewrites all later commits | PG p. 249 | "deleting or altering a commit will cause the rewriting of all the commits that follow it" |
| Later commits may conflict when an earlier one is deleted | PG p. 249 | "This can cause lots of merge conflicts" |
| --abort restores the pre-rebase state | PG p. 249 | "your repo will be returned to the state it was in before you started the rebase" |
| The reflog recovers a finished rewrite | PG p. 249 | "you can use git reflog to recover an earlier version of your branch" |
| filter-branch scrubs a file from all history | PG p. 250 | "git filter-branch --tree-filter" |
| tree-filter runs a command per checked-out snapshot | PG p. 250 | "runs the specified command after each checkout of the project and then recommits the results" |
| filter-branch rewrites the branch ref | PG p. 250 | "Ref 'refs/heads/master' was rewritten" |
| Try it on a test branch first | PG p. 250 | "It's generally a good idea to do this in a testing branch" |
| --all covers every branch | PG p. 250 | "To run filter-branch on all your branches, you can pass --all" |
