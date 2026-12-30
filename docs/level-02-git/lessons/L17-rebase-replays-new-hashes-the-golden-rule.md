# Rebase: replays, new hashes, the golden rule

Merging integrates two histories by joining them. Rebasing integrates them by *moving* one: it takes your
commits, re-applies them somewhere else, and throws the originals away. The result is a straight line instead
of a fork — bought at the price of new commit hashes, which is why this lesson has a rule at the end that is
not negotiable.

PG states the choice plainly:

> In Git, there are two main ways to integrate changes from one branch into another: the merge and the rebase.
> — PG p. 95

and LG, after recapping L12–L13's merges, gives the same warning that L16 §8's force-push implies:

> Given that rebasing creates entirely new commits, this means it changes the commit history. It's important to
> be careful when using Git operations that do this. — LG p. 392

## 1. What rebase does, mechanically

> you can take the patch of the change that was introduced in C4 and reapply it on top of C3. In Git, this is
> called rebasing. With the `rebase` command, you can take all the changes that were committed on one branch
> and replay them on a different branch. — PG p. 96

```bash
$ git log --oneline --graph --all
* 9c175cb second experiment
* 3f49b79 added staged command
| * ac2ff45 main moves on
|/
* d5fb0d9 orange
* 4e5a19a red
$ git switch experiment
$ git rebase main
Successfully rebased and updated refs/heads/experiment.
$ git log --oneline --graph --all
* d2d7862 second experiment
* 6eb1052 added staged command
* ac2ff45 main moves on
* d5fb0d9 orange
* 4e5a19a red
```

The three commits above the fork are gone; two new ones sit on top of `main`. PG's output names the same two
phases in prose form — `First, rewinding head to replay your work on top of it...` then `Applying: added staged
command` (p. 96) — and his description of the mechanism is the definition worth keeping:

> This operation works by going to the common ancestor of the two branches (the one you're on and the one
> you're rebasing onto), getting the diff introduced by each commit of the branch you're on, saving those diffs
> to temporary files, resetting the current branch to the same commit as the branch you are rebasing onto, and
> finally applying each change in turn. — PG p. 96

Four steps, and every consequence in the rest of this lesson follows from them. The common ancestor is L13's
`merge-base`; "saving those diffs" is why a rebase is a *sequence of patches* rather than a snapshot
operation; "resetting the current branch" is L20's `reset`; and "applying each change in turn" is why conflicts
during a rebase arrive one commit at a time.

LG renders the same process as five stages, and her list is the better teaching aid because it names what the
diagrams show (LG p. 432 onward; each stage's own sentence is quoted below):

1. **Locate the common ancestor** of the two branches (p. 432).
2. **Store information about the branches** in a temporary area — "which branch you're rebasing onto and where
   it was pointing when you initiated the rebase" (p. 433).
3. **Reset `HEAD`** to the commit the branch you are rebasing onto points at (p. 436).
4. **Apply and commit the changes**, one commit at a time (p. 437).
5. **Switch onto the rebased branch**, so "the branch you rebased" points at "the last commit it reapplies" and
   `HEAD` points to that branch (p. 441).

Stage 2 is why an interrupted rebase can be resumed or aborted at all (L04's `.git` directory grows a
`rebase-merge/` folder during the process); stage 3 is why `git status` during a rebase reports a *detached
HEAD* — you are briefly standing on the new base, not on your branch.

## 2. New hashes, and the apostrophe notation

Both books mark the rewritten commits with a prime: LG's `D'` and `Bl'` / `Ra'`, PG's `C4'`.

> When the branch is rebased, a new `D'` commit will be created ... The apostrophe (`'`) in the identifier
> indicates that this is a rebased commit. — LG p. 399

> The `D'` commit represents the new version of commit `D` that was created during the rebase process. It
> includes all the changes I made in the original `D` commit, but it is an entirely new commit with a new
> commit hash. — LG p. 400

"New commit hash" is not cosmetic. A commit's hash covers its content *and its parents* (L02 §4), and a rebased
commit has a different parent, so the hash must change. In the transcript above, `3f49b79` became `6eb1052` and
`9c175cb` became `d2d7862` — same patches, different commits. The old ones still exist as objects until they
are collected (L38's reflog is how you get them back).

This is also the sentence that makes the golden rule inevitable: if anyone else's repository refers to
`3f49b79`, that reference now points at a commit your branch no longer contains.

## 3. What you get: a straight line, and a free merge

> Now, the snapshot pointed to by `C4'` is exactly the same as the one that was pointed to by `C5` in the merge
> example. There is no difference in the end product of the integration, but rebasing makes for a cleaner
> history. If you examine the log of a rebased branch, it looks like a linear history: it appears that all the
> work happened in series, even when it originally happened in parallel. — PG p. 97

> By rebasing my branch I'm able to maintain a linear commit history and avoid making additional merge commits.
> — LG p. 401

and the follow-up is L12's fast-forward, now available precisely because the branch was replayed:

```bash
$ git switch main
$ git merge --ff-only experiment
Updating ac2ff45..d2d7862
Fast-forward
```

PG's summary distinguishes the two operations by what they do with the *order* of work: "Rebasing replays
changes from one line of work onto another in the order they were introduced, whereas merging takes the
endpoints and merges them together" (p. 97) — and his most practical motivation is the pull request: "Often,
you'll do this to make sure your commits apply cleanly on a remote branch ... That way, the maintainer doesn't
have to do any integration work — just a fast-forward or a clean apply" (p. 97). Note what PG does *not* claim:
the tree is identical. "the snapshot ... is the same snapshot — it's only the history that is different"
(p. 97).

## 4. The two-argument forms and `--onto`

Rebasing does not require checking out the branch you want to move:

> You can rebase the `server` branch onto the `master` branch without having to check it out first by running
> `git rebase <basebranch> <topicbranch>` — which checks out the topic branch (in this case, `server`) for you
> and replays it onto the base branch (`master`) — PG p. 99

and for the case where the branch you are rebasing contains work you do *not* want to carry, `--onto`:

> `$ git rebase --onto master server client`
> This basically says, "Take the `client` branch, figure out the patches since it diverged from the `server`
> branch, and replay these patches in the `client` branch as if it was based directly off the `master` branch
> instead." — PG p. 98

That is the only place in either book where rebase's full three-argument form appears, and the sentence is
worth reading twice: the *middle* argument is what stops the replay. `--onto <newbase> <upstream> <branch>`
means "replay `<branch>`'s commits that are not in `<upstream>` onto `<newbase>`". L18's interactive rebase
uses the same machinery with a different todo list.

## 5. Conflicts during a rebase

Because stage 4 applies commits one at a time, a rebase can stop repeatedly — once per commit that conflicts,
rather than once per merge:

```bash
$ git rebase main
Auto-merging colors.txt
CONFLICT (content): Merge conflict in colors.txt
error: could not apply 79db551... added staged command
hint: Resolve all conflicts manually, mark them as resolved with
hint: "git add/rm <conflicted_files>", then run "git rebase --continue".
hint: You can instead skip this commit: run "git rebase --skip".
hint: To abort and get back to the state before "git rebase", run "git rebase --abort".
Could not apply 79db551... added staged command
```

The status output is the map — LG's has the same shape with her own hashes:

> `interactive rebase in progress; onto 6f2cf36`
> `(fix conflicts and then run "git rebase --continue")` — LG p. 445

```bash
$ git status
interactive rebase in progress; onto 007651b
Last command done (1 command done):
   pick 79db551 added staged command
Next command to do (1 remaining command):
   pick 7283ef3 second experiment
You are currently rebasing branch 'experiment' on '007651b'.
  (fix conflicts and then run "git rebase --continue")
  (use "git rebase --skip" to skip this patch)
  (use "git rebase --abort" to check out the original branch)
```

Four words matter in that block: **continue**, **skip**, **abort**, and the `pick` lines that tell you where
you are in the sequence. The conflict itself is L14's: markers in the file, stages in the index, `git add` to
mark resolved. The difference is the punctuation:

```bash
$ git add colors.txt
$ git rebase --continue
[detached HEAD 8f80a6f] added staged command
 1 file changed, 1 insertion(+)
Rebasing (2/2)
Successfully rebased and updated refs/heads/experiment.
```

LG's transcript is the same three beats — resolve, `git add`, `git rebase --continue`, then
`Successfully rebased and updated refs/heads/main.` (p. 448) — with the Vim `:wq` in the middle because the
rebase re-uses each commit's original message and opens the editor to confirm it.

`git rebase --abort` is L14's guarantee in a different costume: "This will return all your files to the state
they were in before the rebase" (LG p. 443). `--skip` is the rebase-only option: drop this patch and carry on
— the right answer when a commit has become empty or irrelevant on the new base (L18's `drop` does the same
thing deliberately).

`ours` and `theirs` are the trap here. During a rebase, "ours" is the branch you are rebasing *onto* (stage 3
reset `HEAD` to it), and "theirs" is your own commit being applied. PG says as much where L14 left off
(`git checkout --conflict=merge` labels the sides `ours`/`theirs`, p. 294); the practical rule is to read the
hashes in the status, not the words.

## 6. The golden rule

> Ahh, but the bliss of rebasing isn't without its drawbacks, which can be summed up in a single line:
> **Do not rebase commits that exist outside your repository and that people may have based work on.** — PG p. 100

> The golden rule of rebasing states that you should not rebase a branch that other people may have based work
> on. — LG p. 454

LG's operational test is the one to use: "if you have pushed a branch to the remote repository, then it is
considered a public branch" (p. 454) — public means "may have been based on", so the rule reduces to *rebase
before you publish, or not at all*.

PG's walk-through of what breaking it costs is precise (pp. 100–103): you clone, base work on commits that
exist on the server; someone else merges and pushes; then the other person rebases and force-pushes, overwriting
history you have built on. You fetch and pull, and now

> If you run a `git log` when your history looks like this, you'll see two commits that have the same author,
> date, and message, which will be confusing. Furthermore, if you push this history back up to the server,
> you'll reintroduce all those rebased commits to the central server, which can further confuse people. — PG p. 102

The mechanism he describes is exact: rebasing "abandons existing commits and creates new ones that are similar
but different" (p. 100), so the same change exists twice with different hashes and both get merged in.

### The escape hatch: `patch-id`

> It turns out that in addition to the commit SHA-1 checksum, Git also calculates a checksum that is based just
> on the patch introduced with the commit. This is called a "patch-id". — PG p. 102

That is what lets `git pull --rebase` recognise a commit it has already seen and drop the duplicate instead of
merging it again, producing a clean line rather than PG's Figure 47 mess:

> You can also simplify this by running a `git pull --rebase` instead of a normal `git pull`. Or you could do it
> manually with a `git fetch` followed by a `git rebase teamone/master` in this case. — PG p. 103

```bash
$ git config --global pull.rebase true
```

which is L10 §2.2 and L13 §4's configuration question finally answered from the other side. The rule stands
whatever you configure — PG's closing formulation is the whole lesson in one sentence:

> If you only ever rebase commits that have never left your own computer, you'll be just fine. — PG p. 103

## 7. Limits and failure modes

- **Rebase rewrites hashes** (LG p. 400); anything referring to the old commits — a colleague's branch, a CI
  log, a reviewed commit link — now points at nothing on your branch.
- **Never rebase a branch others have pulled** (PG p. 100; LG p. 454); if you must, `--force-with-lease` rather
  than `--force`, and tell people.
- **A rebase can stop many times**, once per conflicting commit (LG p. 442) — it is not one conflict, it is one
  per patch.
- **`ours`/`theirs` invert** relative to a merge (PG p. 294); read the hashes.
- **`--abort` restores the pre-rebase state** (LG p. 443) but `--skip` silently drops a patch; know which you
  typed.
- **Rebasing a shared branch reintroduces duplicate commits** when others pull (PG p. 102), even with
  `patch-id` helping only for near-identical patches.
- **Linear history is a trade, not a virtue**: it hides the fact that work happened in parallel. L19 and L21
  argue both sides.

## 8. Check yourself

1. What four steps does a rebase perform, and which of them creates new commits?
2. Why must a rebased commit have a different hash?
3. The tree after rebasing and after merging is identical. What differs?
4. During a rebase, where does `HEAD` point, and why does that matter for `ours`/`theirs`?
5. `--continue`, `--skip`, `--abort` — what does each do, and when is `--skip` right?
6. State the golden rule, and LG's test for when a branch is public.
7. What does `patch-id` let `git pull --rebase` do that a plain merge cannot?

### Answers

1. Find the common ancestor, save the diffs and branch info, reset to the new base, apply each diff in turn
   (PG p. 96; LG pp. 432, 433, 436, 437, 441). Step four creates the new commits.
2. Because the hash covers the parents, and the parent has changed (LG p. 400).
3. Only the history: same snapshot, linear instead of forked (PG p. 97).
4. On the new base, detached (stage 3, LG p. 436); so "ours" is the upstream you are rebasing onto and "theirs"
   is your own commit being replayed.
5. `--continue` resumes after you stage resolutions, `--skip` drops the current patch, `--abort` restores the
   pre-rebase state (LG pp. 443, 445). `--skip` is right for a commit that no longer applies or is empty.
6. Do not rebase commits that exist outside your repository and that people may have based work on
   (PG p. 100); a branch is public once pushed (LG p. 454).
7. It recognises a re-applied patch by content, so it can drop the duplicate instead of merging it again (PG
   pp. 102–103).

## 9. Exercises

1. **Rebase a branch, compare the two trees.** Create a divergence, note both commit hashes and the tree hash
   (`git rev-parse HEAD^{tree}`) before and after rebasing; confirm the tree matches the merge result while the
   commit hashes do not.
2. **Watch the five stages.** Start a rebase that stops on a conflict and, at that moment, run `git status`,
   `cat .git/HEAD`, and `ls .git/rebase-merge`. Map what you see onto LG's stages 1–5.
3. **Continue versus abort.** Take the same conflict twice: once resolve and `--continue`, once `--abort` and
   confirm the original hashes are back.
4. **Two-argument rebase.** With two topic branches, rebase one onto `main` without checking it out, using
   `git rebase main <topic>`; then try `--onto` to move a branch off another topic branch.
5. **Break the golden rule safely.** In two clones, rebase a pushed branch in one, force-push, then in the other
   try `git pull` and `git pull --rebase` and compare the resulting histories.

## 10. Connections

- **L12–L14** are the merge route; the same conflicts, different punctuation.
- **L16** is the fetch that gives you the base you rebase onto (`origin/main`).
- **L18** is interactive rebase, same machinery with an edited todo list.
- **L20** is `reset`, which is stage 3 made explicit; **L38** is the reflog that recovers the abandoned commits.
- **L23 and L28** are refspecs and the mechanics of `--force`/`--force-with-lease`.
- **L19 and L21** are the history-shape arguments: when a linear history is worth the rewrite.

## 11. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Merge and rebase are the two ways to integrate branches | PG p. 95 | "there are two main ways to integrate changes from one branch into another: the merge and the rebase" |
| Rebase re-applies a patch on top of another commit | PG p. 96 | "you can take the patch of the change that was introduced in C4 and reapply it on top of C3" |
| Rebase replays a branch's commits elsewhere | PG p. 96 | "take all the changes that were committed on one branch and replay them on a different branch" |
| The mechanism saves diffs, resets, then applies each | PG p. 96 | "saving those diffs to temporary files, resetting the current branch to the same commit as the branch you are rebasing onto, and finally applying each change in turn" |
| The rebase output announces the rewind and the apply | PG p. 96 | "First, rewinding head to replay your work on top of it..." |
| The end product is identical to a merge | PG p. 97 | "There is no difference in the end product of the integration, but rebasing makes for a cleaner history." |
| A rebased log looks linear | PG p. 97 | "it looks like a linear history" |
| Only the history differs, not the snapshot | PG p. 97 | "it's only the history that is different" |
| Rebasing replays in order; merging joins endpoints | PG p. 97 | "Rebasing replays changes from one line of work onto another in the order they were introduced" |
| Rebasing makes a maintainer's integration trivial | PG p. 97 | "just a fast-forward or a clean apply" |
| --onto takes a branch off another branch | PG p. 98 | "Take the client branch, figure out the patches since it diverged from the server branch" |
| Rebase can move a branch without checking it out | PG p. 99 | "without having to check it out first by running git rebase <basebranch> <topicbranch>" |
| The golden rule forbids rebasing published commits | PG p. 100 | "Do not rebase commits that exist outside your repository and that people may have based work on." |
| Rebasing abandons commits and creates similar new ones | PG p. 100 | "you're abandoning existing commits and creating new ones that are similar but different" |
| Duplicate commits confuse logs after a rebase | PG p. 102 | "you'll see two commits that have the same author, date, and message" |
| Pushing the duplicate history reintroduces rebased commits | PG p. 102 | "you'll reintroduce all those rebased commits to the central server" |
| patch-id identifies a commit by its patch | PG p. 102 | "This is called a "patch-id"." |
| pull --rebase avoids the duplicate-commit mess | PG p. 103 | "You can also simplify this by running a git pull --rebase instead of a normal git pull." |
| pull.rebase makes rebasing the pull default | PG p. 103 | "git config --global pull.rebase true" |
| Rebasing only local commits is always safe | PG p. 103 | "If you only ever rebase commits that have never left your own computer, you'll be just fine." |
| Reproduced: rebase reports success and rewrites the ref | LG p. 448 | "Successfully rebased and updated refs/heads/main." |
| Rebasing creates entirely new commits | LG p. 392 | "Given that rebasing creates entirely new commits, this means it changes the commit history." |
| rebase takes the branch to reapply onto | LG p. 392 | "git rebase <branch_name>" |
| A prime marks a rebased commit | LG p. 399 | "The apostrophe (') in the identifier indicates that this is a rebased commit." |
| A rebased commit is a new commit with a new hash | LG p. 400 | "it is an entirely new commit with a new commit hash" |
| Rebasing keeps history linear and avoids merge commits | LG p. 401 | "I'm able to maintain a linear commit history and avoid making additional merge commits" |
| Stage 1 finds the common ancestor | LG p. 432 | "Stage 1: Locate the common ancestor of the branches involved in the rebase" |
| Stage 2 saves each commit's changes for replay | LG p. 432 | "Git will save the changes introduced by each commit of the branch you're on" |
| Stage 2 also records which branch is being rebased onto | LG p. 433 | "such as which branch you're rebasing onto and where it was pointing when you initiated the rebase" |
| Stage 3 resets HEAD to the new base | LG p. 436 | "Git will reset HEAD to point to the same commit as the branch you are rebasing onto" |
| Stage 4 applies and commits each change | LG p. 437 | "Git will apply the set of changes from each commit in turn" |
| Stage 5 points the branch at the last replayed commit | LG p. 441 | "Git will make the branch you rebased point to the last commit it reapplies" |
| Conflicts surface during a rebase as patches fail | LG p. 442 | "Git will carry out the entire rebase process indepe" |
| --abort restores the pre-rebase state | LG p. 443 | "This will return all your files to the state they were in before the rebase." |
| --continue resumes after resolution | LG p. 443 | "Continue with the rebase process after having resolved mer" |
| Status during a rebase names the base and the next command | LG p. 445 | "interactive rebase in progress; onto 6f2cf36" |
| Status offers continue, skip and abort | LG p. 445 | "fix conflicts and then run "git rebase --continue"" |
| Recreated markers label the sides ours and theirs | PG p. 294 | "<<<<<<< ours" |
| The golden rule forbids rebasing anything others built on | LG p. 454 | "you should not rebase a branch that other people may have based work on" |
| A pushed branch counts as public | LG p. 454 | "then it is considered a public branch" |
| Breaking the rule is called out explicitly | LG p. 456 | "in violation of the golden rule of rebasing" |
