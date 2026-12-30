# Three-way merges: the common ancestor decides

L12's fast-forward happens when one branch is simply ahead. The interesting case — and the normal one on a
team — is when both branches have moved since they parted. Then Git cannot slide a pointer: it has to build
a new snapshot, and to do that it needs a third version of the project to compare against. That third version
is the **common ancestor**, and the whole lesson is about why it is the thing that makes merging a decision
rather than a guess.

LG's chapter 9 opens by naming the shift: "All of the merges you have done up until this point in the Rainbow
project have been fast-forward merges. In this chapter, you will learn how to carry out a three-way merge"
(LG p. 267). PG reaches the same point at the end of his branching example (p. 75).

## 1. Divergence, restated as a graph fact

The condition is the negation of L12 §2's: "Since it is not possible to follow the development history of the
`chapter_five` branch to reach the `main` branch, this means the development histories of these branches have
diverged" (LG p. 279). LG's Book example makes the cause concrete: two authors branch at the same time, one
finishes first and pushes, the other finishes later — "my coauthor lets me know that they've already added
work to the remote `main` branch, so I first need to update my local `main` branch" (LG p. 278).

```bash
$ git log --graph --oneline --decorate --all
* ac66c0c (chapter_six) yellow
| * 52f2999 (HEAD -> main) notes
|/
* 0d4066b orange
* e8d9f1e red
$ git merge-base main chapter_six
0d4066be195a82e8039f6b11e3f39af40ea37a0e
```

`git merge-base` answers the only question that matters: which commit do both branches still agree on? Here it
is `0d4066b orange`. Everything after that commit is work done in parallel, and the merge's job is to combine
two independent sets of changes to the same starting point.

## 2. Why "three-way"

> The reason that this kind of merge is called a three-way merge is because in order to carry out the merge,
> Git will take a look at the two commits that the branches involved in the merge are pointing to ... as well
> as the commit that is the common ancestor of these two commits. — LG p. 139

PG states the same thing in terms of snapshots rather than branches:

> In this case, Git does a simple three-way merge, using the two snapshots pointed to by the branch tips and
> the common ancestor of the two. — PG p. 75

Three snapshots, not two. This is the detail that explains everything people find unintuitive about merges:

- **A change is "mine" or "theirs" only relative to the ancestor.** If line 3 differs between the two tips but
  equals the ancestor on one side, that side did not change it — the other side wins silently.
- **If both sides changed the same region differently**, there is no way to choose, and the merge stops
  (L14).
- **If a file exists on one side only** and was untouched by the other, it is simply carried over — which is
  why a merge can add files without anyone having asked it to.

Without the ancestor you could only ask "which version is newer", and that is exactly the question that gives
the wrong answer when two people edit different parts of the same file.

## 3. The merge commit

The output is one line, and the difference from L12 is the absence of `Fast-forward`:

```bash
$ git merge chapter_six
Merge made by the 'ort' strategy.
 colors.txt | 1 +
 1 file changed, 1 insertion(+)
```

> Instead of just moving the branch pointer forward, Git creates a new snapshot that results from this
> three-way merge and automatically creates a new commit that points to it. This is referred to as a merge
> commit, and is special in that it has more than one parent. — PG p. 76

```bash
$ git log --graph --oneline --decorate --all
*   ca2b5e7 (HEAD -> main) Merge branch 'chapter_six'
|\
| * ac66c0c (chapter_six) yellow
* | 52f2999 notes
|/
* 0d4066b orange
* e8d9f1e red
```

The `Merge:` line in a non-oneline log is the same fact, and LG points at it precisely: the log "lists the
two parent commits in the `Merge` field: 342bbfc (the blue commit) and 7f0a87a (the brown commit)" (LG p. 320).
In the plumbing you already know from L11:

```bash
$ git cat-file -p HEAD | head -5
tree 9183a004ba13ea34384216b0c48d9e7e01e1a09a
parent 52f2999916f01b603fcc9d7ed70af5d083838394
parent ac66c0c854574ffcfe8871506848e765e9991177
author Ann Author <ann@example.com> 1798634771 +0000
```

Two `parent` lines. LG has you run exactly this — "Recall that in Chapter 4, you used the command `git
cat-file -p <commit_hash>` to view the parent commits of a commit" (LG p. 323) — and PG's Figure 20 pair is
the diagram of the same two lines.

A merge commit is therefore an ordinary commit in every respect: a snapshot (already combined, already
materialised in the working tree), a tree, an author, and a message. Only the parent count differs. That is
what `git rev-list --parents -1 HEAD` shows without any prose:

```bash
$ git rev-list --parents -1 HEAD
ca2b5e7ac63b2b0b4bff94bf6ba33f588ccf4be3 52f2999916f01b603fcc9d7ed70af5d083838394 ac66c0c854574ffcfe8871506848e765e9991177
```

### The strategy name is not the concept

PG's output reads `Merge made by the 'recursive' strategy.` (p. 75); the same command in Git 2.34 or later
prints `'ort'`. Same job — the recursive-merge rewrite was renamed — and this is a case where reading old
output as a different operation is a real trap. Both names mean "the default strategy for two heads", and
neither is something you usually choose (L19).

## 4. Reaching the situation: upstream branches and a rejected push

A three-way merge is easy to produce on one machine (branch, commit on both sides), but the *reason* it exists
is collaboration, and LG's route is the honest one. First, the local branch must know which remote branch it
belongs to:

> when you push work from a local branch to a remote branch, Git needs a way to know which remote branch you
> want to push the work to. — LG p. 285

> To set up the upstream branch you will use the `git branch` command with the `-u` option, which is short for
> `--set-upstream-to`. — LG p. 286

```bash
$ git branch -vv
* main 881a3c2 [origin/main] red
$ git branch -u origin/main
branch 'main' set up to track 'origin/main'.
$ git commit -am "blue"
$ git branch -vv
* main bd07f05 [origin/main: ahead 1, behind 1] blue
```

`ahead 1, behind 1` is the divergence made visible in one line, and it is the state that produces the push
rejection you saw in L10 §2.2 — LG reproduces the same message (p. 308) and draws the conclusion:

> The development histories of the local `main` branch and the remote `main` branch have diverged, and Git is
> not able to merge changes from one into the other with a simple fast-forward merge. — LG p. 309

The two-step remedy is her chapter 8 rule: "1. First, you fetch the changes from the remote repository. 2.
Second, you integrate the changes into the local branch in the local repository" (LG p. 313), where "at step
2, they'll end up carrying out a three-way merge instead of a fast-forward merge" (p. 313).

```bash
$ git pull --no-rebase
Merge made by the 'ort' strategy.
 othercolors.txt | 1 +
 1 file changed, 1 insertion(+)
 create mode 100644 othercolors.txt
$ git log --oneline --decorate --graph
*   76101b6 (HEAD -> main) Merge branch 'main' of /tmp/vc/up/origin
|\
| * 2afc7e4 (origin/main) brown
* | bd07f05 blue
|/
* 881a3c2 red
```

Two things in that transcript are worth more than the diagram.

**The `--no-rebase` flag is necessary on a modern Git.** A bare `git pull` in this state stops instead:

```text
hint: You have divergent branches and need to specify how to reconcile them.
hint: You can do so by running one of the following commands sometime before
hint: your next pull:
hint:   git config pull.rebase false  # merge
hint:   git config pull.rebase true   # rebase
hint:   git config pull.ff only       # fast-forward only
```

That is L10 §2.2's `pull.rebase` note arriving in person, and it is why LG's book-era `git pull` (p. 318) now
needs a decision. This course defers the choice to L17 but insists you notice it: the two branches do not have
a "correct" reconciliation, only a chosen one.

**The default message names the remote, not the branch.** `Merge branch 'main' of /tmp/vc/up/origin` (and LG's
`Merge remote-tracking branch 'refs/remotes/origin/main'`, p. 319) are generated, not written. Which brings the
one editor interaction this chapter requires: Git opens the commit message in `vim`, and LG's pp. 314–316 walk
through it — "press the Escape key, type a colon (`:`), then press the `W` key, the `Q` key, and the Enter key
one after another", where "`w` stands for 'write' in Vim, which means save, and the `q` stands for 'quit'"
(LG p. 315). Two facts to keep: the merge is complete *before* the editor opens (the merge commit's content is
already decided), and closing the editor with a non-empty message records it. Empty the message and the merge
aborts, exactly as L05's commit-message lesson showed.

## 5. What the merged tree contains

The point PG and LG both make with their diagrams is easy to miss in prose: a merge commit's snapshot is the
*combination*, so a merge can bring in changes nobody made in this repository.

```bash
$ cat colors.txt
red
orange
yellow
$ ls
colors.txt  notes.txt
```

`yellow` came from `chapter_six` and `notes.txt` came from `main`; the merge needed neither author to re-do
anything. This is why merges are safe in the trivial case and only risky where changes *overlap* — and where
they overlap, the merge stops (L14).

PG's example also closes the loop: "Now that your work is merged in, you have no further need for the `iss53`
branch" (p. 76), followed by `git branch -d iss53`. After a three-way merge `-d` is safe because the branch's
commits are now ancestors of the merge commit.

## 6. Limits and failure modes

- **You still stand on the target** (PG p. 75; LG p. 141 in L12). `git merge <source>` on the wrong branch
  produces the mirror-image merge commit.
- **A merge commit has two parents, so "the previous commit" is ambiguous.** `HEAD^1` is your side, `HEAD^2`
  the other (L29's revision syntax).
- **Merge commits complicate `git log`** — LG's own note: "Some people don't like three-way merges because
  they find that merge commits make the commit history more complicated. To avoid three-way merges you may use
  the process of rebasing" (LG p. 281). L17 is that trade-off.
- **A bare `git pull` on divergent branches now refuses** until you configure `pull.rebase` / `pull.ff`
  (modern Git; LG p. 318 predates this).
- **A merge can stop mid-way** on a conflict, leaving a half-done state — that is L14's whole subject.
- **"Merge" is not "resolve".** A three-way merge resolves only what the ancestor makes unambiguous; the rest
  is handed to you.
- **The strategy name is version-dependent** (`recursive` → `ort`); do not read it as a different merge.

## 7. Check yourself

1. What three snapshots does a three-way merge compare, and which one is the "third"?
2. How do you ask Git for the common ancestor of two branches?
3. What is different about a merge commit's *content*, and about its *parents*?
4. Two branches both change line 3 differently, and one of them equals the ancestor on that line. What
   happens?
5. What does `[origin/main: ahead 1, behind 1]` in `git branch -vv` tell you?
6. Why does a modern `git pull` refuse on diverged branches, and what are the three settings it offers?
7. After merging `chapter_six` into `main`, why is `git branch -d chapter_six` safe?

### Answers

1. The two tips and the common ancestor (PG p. 75; LG p. 139); the ancestor is the third.
2. `git merge-base <a> <b>` prints its hash.
3. Its snapshot is the combination of both sides' changes; it has more than one parent (PG p. 76).
4. Only one side changed it relative to the ancestor, so the changed side wins silently; no conflict.
5. The local branch has one commit the remote lacks and the remote has one the local lacks — the histories
   have diverged (LG p. 309).
6. Because merging and rebasing are different choices and Git no longer assumes one; `pull.rebase false`
   (merge), `pull.rebase true` (rebase), `pull.ff only` (fast-forward only).
7. Their commits are now reachable from the merge commit, so no work can be lost by deleting the name (PG
   p. 76).

## 8. Exercises

1. **Count the parents.** Produce a merge commit and run `git cat-file -p HEAD`, `git rev-list --parents -1
   HEAD`, and `git log -1 --format='%p'`. Confirm all three say the same thing.
2. **Find the ancestor.** Before merging, run `git merge-base` on the two branches and `git log
   --oneline <base>..<branch>` for each side. Predict which files will survive untouched.
3. **Silent change, then conflict.** In one repository, have each branch edit a *different* line of the same
   file and merge (silent); then edit the *same* line and merge (stopped). Write down what the ancestor's
   version of that line was in each case.
4. **Divergence by remote.** Clone twice, commit in both, push one, and try to push the other. Then follow LG's
   two steps (fetch, then merge `origin/main`) and copy the generated merge message.
5. **Decide the pull policy.** On a throwaway clone, run `git pull` with no config and read the hint; then set
   `pull.rebase false`, pull again, and compare the resulting history with `--ff-only`'s refusal.

## 9. Connections

- **L12** is the fast-forward case; the difference between the two outputs is one word and one parent.
- **L14** is the merge that stops: conflict markers, `git status`'s `both modified`, `merge --abort`, `rerere`.
- **L11**'s two-parent commits are the object; `git cat-file -p` is the same command as there.
- **L10 §2.2** is the rejected push that starts this scenario; **L16** is `fetch`/`pull` in full, including
  upstream configuration.
- **L17** is rebasing, the alternative to merge commits, and LG p. 281's escape hatch.
- **L19** is strategies and `--no-ff`; **L20–L21** are the workflows that decide how many merge commits you
  want.

## 10. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| A merge begins by switching onto the target branch | LG p. 141 | "Switch onto the branch that you want to merge into (the target branch)." |
| The fetch moves the remote-tracking branch, not the local one | LG p. 318 | "6987cd2..7f0a87a main -> origin/main" |
| Until chapter 9 the Rainbow merges were all fast-forwards | LG p. 267 | "All of the merges you have done up until this point in the Rainbow project have been fast-forward merges." |
| Two authors branching at the same time creates the divergent case | LG p. 278 | "I first need to update my local main branch" |
| Divergence is the impossibility of following history across | LG p. 279 | "this means the development histories of these branches have diverged" |
| Three-way merges produce merge commits with more than one parent | LG p. 281 | "three-way merges produce merge commits, which are commits that can have more than one parent commit" |
| Some people avoid merge commits by rebasing | LG p. 281 | "Some people don't like three-way merges because they find that merge commits make the commit history more complicated." |
| Pushing needs to know which remote branch to target | LG p. 285 | "Git needs a way to know which remote branch you want to push the work to" |
| branch -u sets the upstream and -u means --set-upstream-to | LG p. 286 | "which is short for --set-upstream-to" |
| An upstream makes argument-free pull possible | LG p. 286 | "you can also use other commands, such as git pull, without arguments" |
| Setting upstream reports what it tracked | LG p. 287 | "branch 'main' set up to track 'origin/main'." |
| branch -vv shows ahead and behind counts | LG p. 287 | "[origin/main: ahead 1]" |
| A diverged push is rejected with fetch first | LG p. 308 | "! [rejected] main -> main (fetch first)" |
| Divergence prevents a simple fast-forward merge | LG p. 309 | "Git is not able to merge changes from one into the other with a simple fast-forward merge" |
| Incorporating remote work is fetch then integrate | LG p. 313 | "First, you fetch the changes from the remote repository." |
| The integrate step here becomes a three-way merge | LG p. 313 | "they'll end up carrying out a three-way merge instead of a fast-forward merge" |
| Git opens an editor for the merge commit message | LG p. 314 | "Git will draft a default commit message for the merge commit and Vim will present it to you" |
| Saving and quitting Vim is Escape, colon, w, q, Enter | LG p. 315 | "press the Escape key, type a colon (:), then press the W key, the Q key, and the Enter key" |
| Fetch updates the remote-tracking branch only | LG p. 317 | "This will update the origin/main remote-tracking branch." |
| The generated merge message names the remote-tracking branch | LG p. 319 | "Merge remote-tracking branch 'refs/remotes/origin/main'" |
| The log's Merge field lists both parents | LG p. 320 | "lists the two parent commits in the Merge field" |
| A merge commit has two parent commits | LG p. 323 | "The M1 merge commit has two parent commits." |
| After the merge and push all repositories agree | LG p. 335 | "All three repositories in the Rainbow project are now in sync." |
| Three-way merges compare both tips and the common ancestor | LG p. 139 | "as well as the commit that is the common ancestor of these two commits" |
| Git does a simple three-way merge of two tips and their ancestor | PG p. 75 | "Git does a simple three-way merge, using the two snapshots pointed to by the branch tips and the common ancestor of the two" |
| The recursive strategy is what performs the merge | PG p. 75 | "Merge made by the 'recursive' strategy." |
| A merge commit is a new snapshot with more than one parent | PG p. 76 | "This is referred to as a merge commit, and is special in that it has more than one parent." |
| The merged branch can then be deleted | PG p. 76 | "Now that your work is merged in, you have no further need for the iss53 branch" |
