# Stash and clean: work in progress without fake commits

The situation this lesson exists for:

> Often, when you've been working on part of your project, things are in a messy state and you want to switch
> branches for a bit to work on something else. The problem is, you don't want to do a commit of half-done work
> just so you can get back to this point later. The answer to this issue is the `git stash` command. (PG p. 230)

Two commands share this page of the book and they are opposites with the same shape: `git stash` takes mess *out*
of your working directory and keeps it; `git clean` takes mess out and **destroys** it. Knowing which one you are
about to run is the whole lesson.

## 1. What a stash is

> Stashing takes the dirty state of your working directory — that is, your modified tracked files and staged changes
> — and saves it on a stack of unfinished changes that you can reapply at any time (even on a different branch).
> (p. 230)

Three properties in that sentence, each of which matters:

- **Dirty state only** — tracked files and the index. Untracked files are not included by default (§4).
- **A stack** — entries are numbered from the top, `stash@{0}`, `stash@{1}`, …
- **Reappliable anywhere** — the stash is not tied to the branch you made it on, though that is where it is most
  likely to apply cleanly (§3).

PG also records a rename worth knowing, because older tutorials use the old spelling:

> As of late October 2017, there has been extensive discussion on the Git mailing list, wherein the command
> `git stash save` is being deprecated in favour of the existing alternative `git stash push`. The main reason for
> this is that `git stash push` introduces the option of stashing selected pathspecs, something `git stash save`
> does not support. (p. 230)

## 2. The basic cycle: stash, list, apply, drop

```bash
$ git status
On branch main
Changes to be committed:
	modified:   index.html

Changes not staged for commit:
	modified:   lib/simplegit.rb

$ git stash
Saved working directory and index state WIP on main: 7df3dc4 Create index file
$ git status
On branch main
nothing to commit, working tree clean
```

Two drifts from PG's transcript, both cosmetic: modern Git prints only the `Saved working directory and index
state …` line, where the book also shows `HEAD is now at 049d078 Create index file` and a
`(To restore them type "git stash apply")` hint (p. 231). The state is identical.

The stack:

```bash
$ git stash list
stash@{0}: WIP on main: 7df3dc4 Create index file
stash@{1}: WIP on main: 7df3dc4 Create index file
stash@{2}: WIP on main: 7df3dc4 Create index file
```

> In this case, two stashes were saved previously, so you have access to three different stashed works. You can
> reapply the one you just stashed by using the command shown in the help output of the original stash command:
> `git stash apply`. If you want to apply one of the older stashes, you can specify it by naming it, like this:
> `git stash apply stash@{2}`. If you don't specify a stash, Git assumes the most recent stash and tries to apply
> it. (p. 231)

The message is generated from where you were and what you had: `WIP on main: 7df3dc4 Create index file` is
"work in progress on branch `main`, whose tip was `7df3dc4`". That is why a stash list is readable months later —
and why `-m` (below) is worth using when you have several.

## 3. `apply` and the index

The single most surprising behaviour in this lesson, stated plainly by PG:

> The changes to your files were reapplied, but the file you staged before wasn't restaged. To do that, you must
> run the `git stash apply` command with a `--index` option to tell the command to try to reapply the staged
> changes. (p. 232)

Both runs, side by side, on the same stash:

```bash
$ git stash apply
$ git status -s
 M index.html
 M lib/simplegit.rb

$ git reset --hard && git clean -fd
$ git stash apply --index
$ git status -s
M  index.html
 M lib/simplegit.rb
```

`M ` versus ` M` is the whole difference (L09's two columns): the first apply flattened everything to
"modified but unstaged", the second restored the split between index and working tree. If you had staged a
carefully selected subset before stashing, only `--index` gets it back.

Where a stash can be applied:

> Having a clean working directory and applying it on the same branch aren't necessary to successfully apply a
> stash. You can save a stash on one branch, switch to another branch later, and try to reapply the changes. You can
> also have modified and uncommitted files in your working directory when you apply a stash — Git gives you merge
> conflicts if anything no longer applies cleanly. (pp. 231–232)

Watched, deliberately: a conflicting `apply` leaves the file unmerged and **keeps** the stash:

```bash
$ git stash apply
Auto-merging index.html
CONFLICT (content): Merge conflict in index.html
$ git status -s
UU index.html
$ git stash list
stash@{0}: On testchanges: only the html
```

`UU` is L13's unmerged state. Nothing was lost, which is the point: `apply` is non-destructive by design —
"the apply option only tries to apply the stashed work — you continue to have it on your stack" (p. 232).

### `drop` and `pop`

> To remove it, you can run `git stash drop` with the name of the stash to remove (p. 232):

```bash
$ git stash drop stash@{0}
Dropped refs/stash@{0} (eecd1438a22810d61e758fc6122d88e9f1e6d47c)
```

> You can also run `git stash pop` to apply the stash and then immediately drop it from your stack. (p. 232)

And here modern Git is *safer* than the book's description, which is worth knowing if you are following along in
an old tutorial:

```bash
$ git stash pop
CONFLICT (content): Merge conflict in index.html
...
The stash entry is kept in case you need it again.
$ git status -s
UU index.html
```

So `pop` only drops on a clean apply. If you see that line, the stash is still `stash@{0}` and you are free to
abort the mess with `git reset --hard` and try a different base.

## 4. The variants that pay for themselves

**Keep what you staged** so you can test exactly what is about to be committed:

> The first option that is quite popular is the `--keep-index` option to the `git stash` command. This tells Git to
> not only include all staged content in the stash being created, but simultaneously leave it in the index. (p. 232)

```bash
$ git status -s
M  index.html
 M lib/simplegit.rb
$ git stash --keep-index
Saved working directory and index state WIP on main: 7df3dc4 Create index file
$ git status -s
M  index.html
```

The unstaged half disappeared into the stash; the staged half is still staged. That is a pre-commit sanity check in
two commands: stash the rest, run the tests, and you have tested *the commit*, not the working tree.

**Include untracked files** — off by default, and this is the trap:

> By default, `git stash` will stash only modified and staged tracked files. If you specify `--include-untracked` or
> `-u`, Git will include untracked files in the stash being created. However, including untracked files in the stash
> will still not include explicitly ignored files; to additionally include ignored files, use `--all` (or just
> `-a`). (p. 233)

Proved, because the plain form lies about what it took:

```bash
$ printf 'built\n' > test.o          # ignored by .gitignore (*.o)
$ git status -s
 M index.html
$ git stash -a
$ git status -s                      # empty: test.o is gone from the tree
$ git stash show --name-only 'stash@{0}'
index.html
$ git stash show --include-untracked --name-only 'stash@{0}'
index.html
test.o
```

`git stash show` lists only tracked changes unless you pass `--include-untracked` — so the second command is the
one that proves `-a` did its job. Same for `-u` with `new-file.txt`.

**Stash part of a file** with `--patch`:

> if you specify the `--patch` flag, Git will not stash everything that is modified but will instead prompt you
> interactively which of the changes you would like to stash and which you would like to keep in your working
> directory. (p. 233)

```bash
$ git stash --patch
...
Stash this hunk [y,n,q,a,d,/,e,?]? y
```

That prompt is L09's hunk language, applied to a different destination.

**Stash selected paths** — the reason `save` was retired — plus a message you will thank yourself for:

```bash
$ git stash push -m "only the html" index.html
Saved working directory and index state On testchanges: only the html
$ git status -s
 M lib/simplegit.rb
$ git stash list
stash@{0}: On testchanges: only the html
```

Note the message shape: `On <branch>: <your message>` replaces `WIP on <branch>: <sha> <subject>` when you supply
`-m`.

## 5. `git stash branch`: when a stash no longer applies

> If you stash some work, leave it there for a while, and continue on the branch from which you stashed the work,
> you may have a problem reapplying the work. If the apply tries to modify a file that you've since modified, you'll
> get a merge conflict and will have to try to resolve it. If you want an easier way to test the stashed changes
> again, you can run `git stash branch <new branchname>`, which creates a new branch for you with your selected
> branch name, checks out the commit you were on when you stashed your work, reapplies your work there, and then
> drops the stash if it applies successfully. (pp. 233–234)

```bash
$ git stash branch testchanges
Switched to a new branch 'testchanges'
On branch testchanges
Changes not staged for commit:
	modified:   index.html

Dropped refs/stash@{0} (0467c10b89fa985576c1d9b5e91d6776f3568697)
```

The trick is the *base*: it branches from the commit the stash was taken on, not from your current tip, which is
why the apply succeeds when a plain `apply` would conflict. And it spends the stash — `Dropped refs/stash@{0}` — so
this is a recovery move, not a rehearsal.

## 6. `git clean`: the destructive one

> Finally, you may not want to stash some work or files in your working directory, but simply get rid of them;
> that's what the `git clean` command is for. (p. 234)

> You'll want to be pretty careful with this command, since it's designed to remove files from your working directory
> that are not tracked. If you change your mind, there is often no retrieving the content of those files. A safer
> option is to run `git stash --all` to remove everything but save it in a stash. (p. 234)

That sentence is the trade: `clean` deletes, `stash -a` moves. If the files might matter, stash them.

The command itself needs force, by design:

> To remove all the untracked files in your working directory, you can run `git clean -f -d`, which removes any files
> and also any subdirectories that become empty as a result. The `-f` means 'force' or "really do this," and is
> required if the Git configuration variable `clean.requireForce` is not explicitly set to false. (p. 234)

And always dry-run first:

> If you ever want to see what it would do, you can run the command with the `--dry-run` (or `-n`) option (p. 234)

```bash
$ git status -s
 M src.c
?? build.TMP
?? tmp/
$ git clean -n -d
Would remove build.TMP
Would remove tmp/
$ git clean -f -d
Removing build.TMP
Removing tmp/
$ git status -s
 M src.c
```

Ignored files need `-x`, and this is the pair of transcripts that explains why `-n` is not optional:

```bash
$ git clean -n -d
Would remove build.TMP
Would remove tmp/
$ git clean -n -d -x
Would remove build.TMP
Would remove test.o
Would remove tmp/
```

> By default, the `git clean` command will only remove untracked files that are not ignored. Any file that matches a
> pattern in your `.gitignore` or other ignore files will not be removed. If you want to remove those files too, such
> as to remove all `.o` files generated from a build so you can do a fully clean build, you can add a `-x` to the
> clean command. (p. 235)

Which is exactly the "clean build" workflow: `-x` is how you delete the compiler's output that `.gitignore` was
protecting you from accidentally committing.

> If you don't know what the `git clean` command is going to do, always run it with a `-n` first to double check
> before changing the `-n` to a `-f` and doing it for real. The other way you can be careful about the process is to
> run it with the `-i` or "interactive" flag. (p. 235)

The interactive mode lists candidates and offers `1: clean 2: filter by pattern 3: select by numbers 4: ask each
5: quit 6: help` (p. 235) — the one to reach for when the list is long.

Finally, the nested-repository oddity, reproduced:

> There is a quirky situation where you might need to be extra forceful in asking Git to clean your working directory.
> If you happen to be in a working directory under which you've copied or cloned other Git repositories (perhaps as
> submodules), even `git clean -fd` will refuse to delete those directories. In cases like that, you need to add a
> second `-f` option for emphasis. (p. 235)

```bash
$ git status -s
 M src.c
?? vendor/
$ git clean -f -d
Skipping repository vendor/nested
$ git clean -f -f -d
Removing vendor/
```

Modern Git explains itself (`Skipping repository vendor/nested`) instead of failing silently, but the requirement is
the same: two `-f`s to delete a directory containing a repository. That guard exists because cloning something into
your tree and then deleting it is usually a mistake (L32 is submodules proper).

## 7. What a stash actually is

Not in PG's pages, but useful now that you know the plumbing exists (L36): a stash is a commit object with parents,
reachable through the ref `refs/stash`.

```bash
$ git rev-parse --short 'stash@{0}'
2ec2a4e
$ git cat-file -p 'stash@{0}' | head -4
tree c641d633916b762884d0115357eb61ecd1120deb
parent 7df3dc47c3864ab82a4f24c6906fdde6693e7a5a
parent 740500ba392a324c50555db62f442285c0caa085
```

Two parents: the commit you were on, and a commit holding the index state. That is *why* `--index` can restore the
staged/unstaged split — the information was recorded as a separate tree, not inferred. It is also why a dropped
stash is still recoverable for a while: the commit exists until `gc` reaps it, and the reflog (L29) or
`git fsck --lost-found` can find it (L38).

## 8. Limits and failure modes

- **Stash is not per-branch, and it is not pushed.** A stash lives in your clone only; `git push` sends nothing, and
  a colleague cannot see it. For sharing work in progress, commit to a topic branch and push that (L25).
- **Untracked files are not stashed by default** (p. 233). A stash that "lost" a new file lost nothing — you never
  asked for it. Use `-u`, or `-a` for ignored files too.
- **`apply` never drops**, so it is safe to try repeatedly; `pop` drops only on a clean apply in modern Git, and
  says `The stash entry is kept in case you need it again` otherwise.
- **Without `--index`, staging is flattened** (p. 232).
- **Stashes go stale.** A stash made weeks ago can conflict with everything; `git stash branch` is the escape hatch
  (pp. 233–234).
- **`git clean` deletes untracked files irreversibly** (p. 234). `-n` first, `-i` if unsure, `git stash -a` if the
  files have any value.
- **`-x` deletes ignored files**, including build output you might have wanted to keep; `-d` decides whether
  directories go.
- **A nested repository needs `-ff`** (p. 235).
- **`stash save` is deprecated in favour of `push`** (p. 230); scripts should use `push`, especially to name
  pathspecs.

## 9. Check yourself

1. What exactly does `git stash` save, and what does it leave in place?
2. After `git stash`, what does `git status` show?
3. What does `stash@{1}` mean, and which entry does a bare `git stash apply` use?
4. Why does a staged file come back unstaged, and what flag fixes it?
5. Does `apply` remove the stash? Does `pop`? What happens to a conflicting `pop` in modern Git?
6. What does `--keep-index` leave behind, and what is it for?
7. Which flag includes untracked files, and which includes ignored files as well?
8. What does `git stash branch` do that `git stash apply` cannot, and what does it cost you?
9. Why does `git clean` require `-f`, and what does `-n` show you?
10. What is the difference between `git clean -fd` and `git clean -fdx`?
11. Why would `git clean -fd` skip a directory, and what gets past it?

### Answers

1. Modified tracked files and staged changes; the working directory is left clean (p. 230).
2. `nothing to commit, working tree clean` (p. 231).
3. The second-newest stash on the stack; a bare `apply` uses `stash@{0}`, the newest (p. 231).
4. Because `apply` restores the working tree only; `--index` also restores the staged changes (p. 232).
5. `apply` keeps it; `pop` drops it, but only after a clean apply — a conflicted `pop` keeps it and says so
   (p. 232 and the transcript).
6. The staged content stays in the index, so you can test exactly the commit you are about to make (p. 232).
7. `-u`/`--include-untracked`; `-a`/`--all` (p. 233).
8. It branches from the commit the stash was taken on and drops the stash when it succeeds (pp. 233–234).
9. Because it deletes untracked files irreversibly; `-f` is required unless `clean.requireForce` is false, and `-n`
   lists what would be removed (p. 234).
10. `-x` also removes ignored files such as build output (p. 235).
11. Because it contains a nested repository; a second `-f` (`git clean -ffd`) removes it (p. 235).

## 10. Exercises

1. **Two-column stash.** Stage one of two modified files, stash, then apply twice — once plain, once with
   `--index` — and compare `git status -s` each time.
2. **Stack discipline.** Make three stashes, apply the middle one by name, drop it, and list what remains. Then
   recover a dropped stash with `git fsck --lost-found` (L38 preview).
3. **Pre-commit rehearsal.** Use `--keep-index` to run your tests against exactly what is staged, then commit and
   re-apply the stash.
4. **Untracked trap.** Create an ignored file and an untracked file, stash with no flags, and explain what stayed
   behind. Repeat with `-u` and with `-a`, using `git stash show --include-untracked` as evidence.
5. **Divergence.** Stash on a branch, move the branch on, and try to apply: read the conflict, then redo the job with
   `git stash branch`.
6. **Clean audit.** In a scratch repository, generate build output, an empty-ish temp directory and a nested clone,
   then run `git clean -n -d`, `-n -d -x`, `-f -d` and `-ff -d` in that order and record what each removes.
7. **Stash anatomy.** `git cat-file -p stash@{0}` and identify the two parents; then delete `.git/refs/stash` in a
   scratch copy and see what a stash list and `git fsck` say.

## 11. Connections

- **L09** is the index and the `M `/` M` distinction that `--index` restores.
- **L13** is the `UU` conflict state a conflicting stash apply leaves behind.
- **L17** is rebase, whose `--autostash` is this machinery used invisibly.
- **L18** is interactive staging, whose hunk prompt is reused by `git stash --patch`.
- **L29** is the reflog, which is how a dropped stash is recovered.
- **L32** is submodules, which is how nested repositories get into your tree legitimately.
- **L36** is the object database, where `stash@{0}` turns out to be an ordinary commit.
- **L38** is recovery for the files `git clean` already deleted — usually nothing, occasionally `fsck`.

## 12. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Half-done work is the motivating problem | PG p. 230 | "you don't want to do a commit of half-done work just so you can get back to this point later" |
| Stash is the answer to that | PG p. 230 | "The answer to this issue is the git stash command" |
| Stash saves modified tracked files | PG p. 230 | "that is, your modified tracked files and staged changes" |
| Stash saves onto a stack | PG p. 230 | "saves it on a stack of unfinished changes that you can reapply at any time" |
| A stash can be reapplied elsewhere | PG p. 230 | "even on a different branch" |
| stash save is deprecated for push | PG p. 230 | "the command git stash save is being deprecated in favour of the existing alternative git stash push" |
| push added pathspec support | PG p. 230 | "git stash push introduces the option of stashing selected pathspecs" |
| Stashing leaves a clean tree | PG p. 231 | "nothing to commit, working directory clean" |
| The stash line names the branch and tip | PG p. 231 | "Saved working directory and index state" |
| Stashes are listed by number | PG p. 231 | "stash@{0}: WIP on master" |
| Older stashes can be applied by name | PG p. 231 | "git stash apply stash@{2}" |
| A bare apply uses the newest | PG p. 231 | "Git assumes the most recent stash and tries to apply it" |
| Apply works on other branches and dirty trees | PG p. 231 | "Having a clean working directory and applying it on the same branch aren't necessary to successfully apply a stash" |
| Apply can conflict | PG p. 231 | "Git gives you merge conflicts if anything" |
| Apply does not restage | PG p. 232 | "the file you staged before wasn't restaged" |
| --index restores the staged changes | PG p. 232 | "with a --index option to tell the command to try to reapply the staged changes" |
| Apply keeps the stash | PG p. 232 | "The apply option only tries to apply the stashed work — you continue to have it on your stack" |
| Drop removes a named stash | PG p. 232 | "you can run git stash drop with the name of the stash to remove" |
| Dropped stashes report a hash | PG p. 232 | "Dropped stash@{0} (364e91f3f268f0900bc3ee613f9f733e82aaed43)" |
| Pop applies then drops | PG p. 232 | "run git stash pop to apply the stash and then immediately drop it from your stack" |
| --keep-index keeps the staged content | PG p. 232 | "simultaneously leave it in the index" |
| The option is popular | PG p. 232 | "The first option that is quite popular is the --keep-index option" |
| Only tracked files are stashed by default | PG p. 233 | "By default, git stash will stash only modified and staged tracked files" |
| -u adds untracked files | PG p. 233 | "If you specify --include-untracked or -u" |
| -u still skips ignored files | PG p. 233 | "will still not include explicitly ignored files" |
| -a adds ignored files too | PG p. 233 | "to additionally include ignored files, use --all (or just -a)" |
| --patch selects hunks | PG p. 233 | "Git will not stash everything that is modified but will instead prompt you interactively" |
| The hunk prompt asks per change | PG p. 233 | "Stash this hunk [y,n,q,a,d,/,e,?]? y" |
| Long-lived stashes can conflict | PG p. 234 | "you may have a problem reapplying the work" |
| stash branch bases on the stash commit | PG p. 234 | "checks out the commit you were on when you stashed your work" |
| It drops the stash on success | PG p. 234 | "drops the stash if it applies successfully" |
| It is a shortcut for recovering work | PG p. 234 | "This is a nice shortcut to recover stashed work easily" |
| Clean exists for untracked cruft | PG p. 234 | "that's what the git clean command is for" |
| Clean removes untracked files | PG p. 234 | "designed to remove files from your working directory that are not tracked" |
| Clean content is often unrecoverable | PG p. 234 | "there is often no retrieving the content of those files" |
| stash --all is the safer alternative | PG p. 234 | "A safer option is to run git stash --all to remove everything but save it in a stash" |
| clean -f -d removes files and emptied dirs | PG p. 234 | "removes any files and also any subdirectories that become empty as a result" |
| -f is required unless configured off | PG p. 234 | "required if the Git configuration variable clean.requireForce is not explicitly set to false" |
| -n previews the deletion | PG p. 234 | "you can run the command with the --dry-run (or -n) option" |
| The preview says Would remove | PG p. 235 | "Would remove tmp/" |
| Ignored files are skipped by default | PG p. 235 | "will only remove untracked files that are not ignored" |
| -x also removes ignored files | PG p. 235 | "you can add a -x to the clean command" |
| -n first is the standing advice | PG p. 235 | "always run it with a -n first to double check" |
| -i is the interactive guard | PG p. 235 | "run it with the -i or "interactive" flag" |
| Nested repositories are skipped | PG p. 235 | "even git clean -fd will refuse to delete those directories" |
| A second -f overrides the guard | PG p. 235 | "you need to add a second -f option for emphasis" |
