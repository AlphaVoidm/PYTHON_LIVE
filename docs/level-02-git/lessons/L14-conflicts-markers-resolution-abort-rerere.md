# Conflicts: markers, resolution strategy, abort, rerere

A conflict is not a failure. It is Git declining to guess, and the whole skill is: read what it left in the
file, decide, and tell it you decided. This lesson covers the stopped state, the three versions Git keeps
while it is stopped, the two ways out (resolve, or abort), and the one feature that makes repeated conflicts
cheap.

LG's framing sets the contrast with L13: there, you and a colleague "each make changes to different files ...
This meant that you were able to do a three-way merge without any merge conflicts" (LG p. 346). Now the
changes overlap:

> This is one scenario in which I may experience merge conflicts. It occurs when the same file has been edited
> in different ways in the two branches involved in the merge. — LG p. 348

PG's version is the pithier one, and it names the granularity: "If you changed the same part of the same file
differently in the two branches you're merging, Git won't be able to merge them cleanly" (PG p. 76).

## 1. The stopped state

```bash
$ git merge i18n-world
Auto-merging hello.rb
CONFLICT (content): Merge conflict in hello.rb
Automatic merge failed; fix conflicts and then commit the result.
```

Four lines, and all four matter. `Auto-merging` says which file Git *tried* to merge; `CONFLICT (content)`
names the kind — content, not rename or delete; the third line is LG's `Automatic merge failed; fix conflicts
and then commit the result` (p. 369) verbatim; the fourth tells you nothing has been committed.

> Git hasn't automatically created a new merge commit. It has paused the process while you resolve the
> conflict. — PG p. 77

LG's instruction after that output is worth taking literally: "Take a deep brea..." (p. 369) — the state is
stable, no clock is running, and `git status` is the map.

```bash
$ git status
On branch main
You have unmerged paths.
  (fix conflicts and run "git commit")
  (use "git merge --abort" to abort the merge)

Unmerged paths:
  (use "git add <file>..." to mark resolution)
	both modified:   hello.rb

no changes added to commit (use "git add" and/or "git commit -a")
```

`both modified` is PG's term too (p. 77), and in short-format status it is `UU`:

```bash
$ git status --short
UU hello.rb
```

Two letters, two sides: both modified since the ancestor. `AU`/`UD`/`DU`/`AA` are the other combinations
(added/deleted) which L14's exercises will not reach but L19's strategies can.

## 2. What is inside the file

```bash
$ cat hello.rb
#! /usr/bin/env ruby
def hello
<<<<<<< HEAD
  puts "hola world"
=======
  puts "hello mundo"
>>>>>>> i18n-world
end
```

> These markers, called conflict markers, consist of seven left angle brackets (`<<<<<<<`), seven equals signs
> (`=======`), and seven right angle brackets (`>>>>>>>`) — LG p. 349

PG explains the mapping, which is the part people get backwards: the top section is "the version in `HEAD`
(your `master` branch, because that was what you had checked out when you ran your merge command) ... while the
version in your `iss53` branch looks like everything in the bottom part" (PG p. 77). Note that the markers
carry *names* — `HEAD` and the source branch — so you never have to remember which side is which.

"In order to resolve the conflict, you have to either choose one side or the other or merge the contents
yourself" (PG p. 77). All three are legitimate, and LG's example is the third: her colleague keeps both
sentences and orders them deliberately, indigo then violet (LG p. 363), then removes the markers (p. 365).

### The three versions Git is holding

A file in conflict exists three times in the index, and the plumbing makes that visible:

```bash
$ git ls-files -u
100644 420007092c7855b53320c4eee7d9114797932e30 1	hello.rb
100644 9b89a1798476a6a58384c9ac9007da156ca1be64 2	hello.rb
100644 bad57b162a1e8c7fc19455579221007976deb9c2 3	hello.rb
```

> you can use `git ls-files -u` to see the conflicted files and the before, left and right versions — PG p. 291

Stages 1, 2, 3 are base (the common ancestor of L13), ours (`HEAD`), and theirs (the source). That is why the
conflict is resolvable at all, and why "just take mine" is a real operation — you are choosing one of three
blobs that all still exist. This course treats those three stages as the mental model: **a conflict is an
index state, not a broken file.** Delete the markers by hand and the index still knows nothing; only staging
changes it.

## 3. Two steps to resolve, and what "resolved" means to Git

> 1. Decide what to keep, edit the content, and remove the conflict markers. 2. Add the file(s) you have edited
> to the staging area and commit your changes. — LG p. 350

Step two is the mechanical one, and both books insist on it:

> on each file to mark it as resolved. Staging the file marks it as resolved in Git. — PG p. 78

```bash
$ git add hello.rb
$ git status
On branch main
All conflicts fixed but you are still merging.
  (use "git commit" to conclude merge)
```

That sentence — `All conflicts fixed but you are still merging` (LG p. 370 shows the same with a diverged
branch header above it) — is the checkpoint: the index is resolved, the merge commit has not been made. LG
notes the multiple-file case: "it's common to have merge conflicts in multiple files, in which case you have
to add all the modified files to the staging area" (p. 366).

Then the commit, which Git pre-populates with a merge message:

```bash
$ git commit -m "merge commit 2"
[main f10f972] merge commit 2
```

A merge commit made this way has the two parents of L13 — LG's log shows `Merge: 6ad5c15 9b0a614` (p. 371) —
so resolving a conflict does not change the shape of history, only who wrote the final snapshot.

## 4. Abort: the exit that costs nothing

> If at any point during a merge with conflicts you decide that you don't want to continue integrating two
> branches, you can choose to stop or "abort" the merge by using the `git merge` command with the `--abort`
> option. This will return all your files to the state they were in before the merge. — LG p. 368

```bash
$ git merge --abort
$ git status --short
$ git log --oneline -2
4f9cbc4 spanish
8676f27 base
```

Clean, and the merge commit never existed. Two qualifications the books imply but do not spell out:

- **`--abort` is only available mid-merge.** Afterwards, undoing a *completed* merge is L20's `reset` or L21's
  `revert -m` — a different problem with a different answer.
- **It discards your resolution work.** If you have already edited files toward a resolution, aborting throws
  that away; there is no "save partial". (Committing a resolution and improving it later is the alternative.)

## 5. `rerere`: let Git remember how you resolved it

PG's section on rerere is the best argument in either book for one config setting: "With rerere enabled, you
can attempt the occasional merge, resolve the conflicts, then back out of the merge. If you do this
continuously, then the final merge should be easy because rerere can just do everything for you
automatically" (p. 289). The name is "reuse recorded resolution".

```bash
$ git config --global rerere.enabled true
```

or, per repository, "by creating the `.git/rr-cache` directory ... but the config setting is clearer" (PG
p. 289). Then the first conflict gains one line:

```bash
$ git merge i18n-world
Auto-merging hello.rb
CONFLICT (content): Merge conflict in hello.rb
Recorded preimage for 'hello.rb'
Automatic merge failed; fix conflicts and then commit the result.
```

> You should notice the new line `Recorded preimage for FILE` in there. Otherwise it should look exactly like a
> normal merge conflict. — PG p. 290

The preimage is the conflicted state — the markers and all — and it is the key rerere will match against next
time. Two inspection commands: `git rerere status` lists "what it has recorded the pre-merge state for"
(p. 290):

```bash
$ git rerere status
hello.rb
```

and `git rerere diff` shows "the current state of the resolution — what you started with to resolve and
what you've resolved it to" (PG p. 290). Once you commit, the resolution is stored:

> `Recorded resolution for 'hello.rb'.` — PG p. 292

The payoff needs a repeated conflict, and PG's own scenario is the cleanest test — do the merge, then undo it
and rebase instead (L17's operation, but the mechanism is what is being shown here):

```bash
$ git reset --hard HEAD^
$ git merge i18n-world
Auto-merging hello.rb
CONFLICT (content): Merge conflict in hello.rb
Resolved 'hello.rb' using previous resolution.
Automatic merge failed; fix conflicts and then commit the result.
$ cat hello.rb
#! /usr/bin/env ruby
def hello
  puts "hola mundo"
end
```

> Now, we got the same merge conflict like we expected, but take a look at the `Resolved FILE using previous
> resolution` line. If we look at the file, we'll see that it's already been resolved, there are no merge
> conflict markers in it. — PG p. 293

Note the subtlety that trips people up: rerere resolves the *file*, but the merge still "failed" — Git leaves
the commit to you. `git add` and `git commit` are still your move, which is exactly the right division of
labour: the machine recalls your decision, you confirm it.

### Putting the markers back

> You can also recreate the conflicted file state with `git checkout --conflict=merge hello.rb` — PG p. 294

which produces `<<<<<<< ours` / `=======` / `>>>>>>> theirs` — the same three sections with different labels.
Then `git rerere` alone "re-resolved the file automatically using the rerere cached resolution" (p. 294).
The labels `ours`/`theirs` are the rebase-flavoured names for what §2 called `HEAD`/branch: during a rebase
(L17) "ours" is the upstream you are replaying onto, not your own work — one of the few places Git's wording
is genuinely misleading.

## 6. Merge tools, in one paragraph

`git mergetool` fires up "an appropriate visual merge tool and walks you through the conflicts" (PG p. 78),
and PG's transcript shows Git's own apology when nothing is configured: `This message is displayed because
'merge.tool' is not configured.` then a list of candidates (`opendiff kdiff3 tkdiff ... vimdiff emerge`). It is
a convenience over the same two steps: the tool edits the file, and when it exits Git asks whether the merge
succeeded and stages the file if you say yes (p. 78). Nothing about the model changes; if you are learning,
resolving by hand once is worth more than any tool.

## 7. Limits and failure modes

- **A conflict is not an error and not a lost merge** (PG p. 77); nothing is committed until you commit.
- **Removing markers is not resolving.** The index still holds three stages until `git add` (PG p. 78).
- **Never resolve by deleting the whole block** unless that is genuinely the answer; the other side's work is
  in stage 3 and easy to lose by accident.
- **`--abort` is one-way and only mid-merge** (LG p. 368); your partial edits go with it.
- **`rerere` does not commit for you**, and it matches on the preimage text — a slightly different conflict in
  the same file may not match (PG p. 292).
- **In a rebase, `ours` and `theirs` are swapped relative to intuition** (PG p. 294); trust the commit hashes,
  not the words, when unsure.
- **Merge tools require configuration** (PG p. 78), and a mis-set `merge.tool` is a support ticket, not a Git
  bug.

## 8. Check yourself

1. Give the precise condition for a content conflict, and one situation that looks like a conflict but is not.
2. What are the two markers, and what does each side of `=======` hold?
3. What does `UU` mean, and what does `git ls-files -u` add to that?
4. Git says `All conflicts fixed but you are still merging`. What is left to do, and why does Git not do it?
5. What exactly does `git merge --abort` restore?
6. What are the two lines `rerere` adds, and at which moments?
7. After a rerere replay there are no markers, yet the merge still reports failure. Why?

### Answers

1. The same part of the same file changed differently on both sides (PG p. 76; LG p. 348). Changes to
   different files merge without conflict (LG p. 346).
2. `<<<<<<<` and `>>>>>>>` with `=======` between them; the top is `HEAD` (yours), the bottom is the branch
   being merged (PG p. 77; LG p. 349).
3. Both sides modified the file; `ls-files -u` shows the base, ours and theirs blobs as stages 1, 2, 3 (PG
   p. 291).
4. Commit. Git has paused the merge and will not create the merge commit until you do (PG p. 77; LG p. 370).
5. The pre-merge state of the working tree and index (LG p. 368).
6. `Recorded preimage for 'x'` when the conflict appears, and `Recorded resolution for 'x'` when you commit
   the resolution (PG pp. 290, 292).
7. Because rerere resolves the file content, not the merge: Git still expects you to stage and commit (PG
   p. 292-293).

## 9. Exercises

1. **Produce a conflict on purpose.** Two branches, same line, different text; merge; copy the four-line output
   and the marker block. Then `git ls-files -u` and match each stage to a blob with `git cat-file -p`.
2. **Resolve three ways.** Take the same conflict three times (reset between): keep ours, keep theirs, and
   combine both with an edit. Note that all three are one `git add` away from the same commit shape.
3. **Abort and prove it.** Start a merge, resolve one of two files, then `--abort` and confirm with `git status`
   and `git log` that nothing survived — including your resolution.
4. **Teach rerere a resolution.** Enable it, conflict, resolve, commit, `reset --hard HEAD^`, and re-merge.
   Capture `Recorded preimage`, `Recorded resolution`, and `Resolved ... using previous resolution`.
5. **Inspect with the plumbing.** With a conflict in progress, run `git rerere status`, `git rerere diff`, and
   `git status --short`. Explain what each reports that the others do not.

## 10. Connections

- **L13** is the three-way merge that sometimes stops here; the common ancestor is stage 1 of §2.
- **L12** is the merge that never stops, because there is nothing to disagree about.
- **L17** is rebase, where conflicts recur per commit and `rerere` earns its keep — and where `ours`/`theirs`
  invert (PG p. 294).
- **L19** is merge strategies; `-Xours`/`-Xtheirs` turn resolution into a policy rather than an edit.
- **L20–L21** are `reset` and `revert`, the tools for undoing a merge that *completed*.
- **L29** is `HEAD^1`/`HEAD^2` and the other ways to name the two parents of a merge commit.

## 11. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Changes to different files merge without conflict | LG p. 346 | "you were able to do a three-way merge without any merge conflicts" |
| A conflict occurs when the same file is edited differently on both sides | LG p. 348 | "It occurs when the same file has been edited in different ways in the two branches involved in the merge." |
| Git must be told the final content when it cannot merge | LG p. 348 | "It needs me to go in and decide exactly what the final version of the chapter_three.txt file" |
| Conflict markers are seven <, seven =, seven > | LG p. 349 | "seven left angle brackets (<<<<<<<), seven equals signs (=======), and seven right angle brackets (>>>>>>>)" |
| Resolution is edit and remove markers, then add and commit | LG p. 350 | "Decide what to keep, edit the content, and remove the conflict markers." |
| Conflicting the same region differently produces the conflict | PG p. 76 | "If you changed the same part of the same file differently in the two branches you're merging" |
| The merge stops instead of creating a commit | PG p. 77 | "Git hasn't automatically created a new merge commit. It has paused the process while you resolve the conflict." |
| git status lists conflicted files as unmerged | PG p. 77 | "Anything that has merge conflicts and hasn't been resolved is listed as unmerged." |
| Both-modified is the status label | PG p. 77 | "both modified: index.html" |
| The top section is HEAD, the bottom the merged branch | PG p. 77 | "is the top part of that block" |
| You choose a side or merge the contents yourself | PG p. 77 | "you have to either choose one side or the other or merge the contents yourself" |
| Staging a file marks it resolved | PG p. 78 | "Staging the file marks it as resolved in Git." |
| mergetool walks through conflicts with a visual tool | PG p. 78 | "which fires up an appropriate visual merge tool and walks you through the conflicts" |
| mergetool needs merge.tool configured | PG p. 78 | "This message is displayed because 'merge.tool' is not configured." |
| rerere makes repeated merges of evolving topics cheap | PG p. 289 | "you can attempt the occasional merge, resolve the conflicts, then back out of the merge" |
| rerere lets you resolve once and reuse the resolution | PG p. 289 | "the final merge should be easy because rerere can just do everything for you automatically" |
| rerere is enabled by config or the rr-cache directory | PG p. 289 | "git config --global rerere.enabled true" |
| rerere records a preimage at conflict time | PG p. 290 | "Recorded preimage for 'hello.rb'" |
| Only that one line is new compared with a normal conflict | PG p. 290 | "Otherwise it should look exactly like a normal merge conflict." |
| rerere status lists recorded pre-merge files | PG p. 290 | "git rerere will also tell you what it has recorded the pre-merge state for with git rerere status" |
| rerere diff shows the resolution in progress | PG p. 290 | "show the current state of the resolution" |
| Committing records the resolution | PG p. 292 | "Recorded resolution for 'hello.rb'." |
| A repeated conflict is resolved automatically | PG p. 293 | "Resolved 'hello.rb' using previous resolution." |
| The recalled resolution leaves no markers | PG p. 293 | "it's already been resolved, there are no merge conflict markers in it" |
| checkout --conflict=merge recreates the markers | PG p. 294 | "git checkout --conflict=merge hello.rb" |
| The recreated markers label sides ours and theirs | PG p. 294 | "<<<<<<< ours" |
| git rerere alone re-applies the cached resolution | PG p. 294 | "re-resolved the file automatically using the rerere cached resolution" |
| ls-files -u shows base, ours and theirs blobs | PG p. 291 | "see the conflicted files and the before, left and right versions" |
| The automatic failure message asks you to fix and commit | LG p. 369 | "Automatic merge failed; fix conflicts and then commit the result." |
| Status shows both unmerged paths and the abort hint | LG p. 369 | "use \"git merge --abort\" to abort the merge" |
| After staging, status says the merge is still in progress | LG p. 370 | "All conflicts fixed but you are still merging." |
| Several conflicted files all need staging | LG p. 366 | "you have to add all the modified files to the staging area" |
| The conflict-resolution commit has two parents | LG p. 371 | "Merge: 6ad5c15 9b0a614" |
| Abort returns files to the pre-merge state | LG p. 368 | "This will return all your files to the state they were in before the merge." |
| Keeping both sides in a chosen order is a valid resolution | LG p. 363 | "they will put the sentence about indigo first" |
