# Fast-forward merges: when history does not diverge

L11 ended with two branches pointing at different commits. Merging is how they become one line again, and
the first surprise is that often nothing is merged at all: Git just moves a pointer and says
`Fast-forward`. This lesson is about that case, why it is the common one, and how to recognise it — plus the
habit that makes merging safe, which is knowing which branch you are standing on before you type the command.

Both books open with the two-branch vocabulary, and it is worth getting exactly right because every later
merge question is phrased in it. LG:

> In any merge, there is one branch that you are merging, called the source branch, and one branch that
> you're merging into, called the target branch. The source branch is the branch that contains the changes
> that will be integrated into the target branch. The target branch is the branch that receives the changes
> and is therefore the only one that is altered in this operation. — LG p. 128

PG never names them, but states the same rule operationally: "All you have to do is check out the branch you
wish to merge into and then run the `git merge` command" (p. 75). **You stand on the target.** LG turns that
into two numbered steps (LG p. 141):

1. Switch onto the branch you want to merge into (the target).
2. `git merge <source>`.

## 1. The branch-and-switch habit

PG's example is a workflow you will recognise: work on issue #53, get a production call, hotfix, come back.
The first move is creating the branch, and the shorthand matters:

```bash
$ git checkout -b iss53
Switched to a new branch "iss53"
```

"This is shorthand for `git branch iss53` / `git checkout iss53`" (PG p. 71) — and PG's box on the previous
page lists the 2.23 alternatives: "`git switch testing-branch`", "`git switch -c new-branch` ... you can
also use the full flag: `--create`", and "`git switch -`" to "Return to your previously checked out branch"
(PG p. 70). That last one is worth memorising: `git switch -` is to branches what `cd -` is to directories.

Before switching, PG adds the condition L11 §4 demonstrated: "if your working directory or staging area has
uncommitted changes that conflict with the branch you're checking out, Git won't let you switch branches.
It's best to have a clean working state when you switch branches" (p. 72). LG devotes most of pp. 142–146
to the same guarantee — "Git protects you from losing uncommitted changes" (p. 142) — and has you walk
through the refusal on purpose (p. 145).

## 2. What a fast-forward actually is

The hotfix branch is created from `master`, committed on, and merged back. The output is short:

```bash
$ git merge feature
Updating 0b6f556..c7a4534
Fast-forward
 colors.txt | 1 +
 1 file changed, 1 insertion(+)
```

PG's explanation is the definition:

> You'll notice the phrase "fast-forward" in that merge. Because the commit C4 pointed to by the branch
> `hotfix` you merged in was directly ahead of the commit C2 you're on, Git simply moves the pointer
> forward. To phrase that another way, when you try to merge one commit with a commit that can be reached by
> following the first commit's history, Git simplifies things by moving the pointer forward because there is
> no divergent work to merge together — this is called a "fast-forward." — PG p. 73

LG defines it from the history side, using the parent links of L11 §1:

> a fast-forward merge is a type of merge that occurs when the development histories of the branches
> involved in the merge have not diverged — in other words, when it is possible to reach the target branch by
> following the parent links that make up the commit history of the source branch. — LG p. 131

and gives the test: "If we can reach one branch through the commit history of another branch, we say that the
development histories of the branches have not diverged" (LG p. 134). Her Book-project example moves `main`
from commit B to commit E with no new commit at all, "which is why these kinds of merges are called
'fast-forward' merges" (LG p. 135).

The mechanical proof is that both branch files end up holding the same hash:

```bash
$ git merge feature
Updating 0b6f556..c7a4534
Fast-forward
$ git log --oneline --decorate
c7a4534 (HEAD -> main, feature) yellow
0b6f556 orange
be090cf red
$ cat .git/refs/heads/main
c7a4534ad0590f1961ede85a1c5266a8b5fcaaa5
$ cat .git/refs/heads/feature
c7a4534ad0590f1961ede85a1c5266a8b5fcaaa5
```

The `Updating 0b6f556..c7a4534` line is Git telling you the range it moved across, and LG reads the same
output the way you should: it "tells you that Git updated the commit the main branch points to, and it tells
you that this was a fast-forward merge" (LG p. 157).

Note what a fast-forward leaves behind: no merge commit, no second parent, no record that a branch existed.
That is the property that makes rebasing (L17) and history-shape arguments possible, and the reason some
teams insist on `--no-ff` (L19) — a subject deliberately deferred to the workflow lessons.

## 3. The branch that merged is not deleted

> You merged the feature branch into the main branch, but it still exists; it did not get deleted as part of
> the merge. — LG p. 157

and PG's example closes the loop by hand: "you'll delete the `hotfix` branch, because you no longer need it —
the `master` branch points at the same place" (p. 74):

```bash
$ git branch -d feature
Deleted branch feature (was c7a4534).
```

The `-d` flag is a safety check, not a spelling of delete: Git refuses to delete a branch whose commits are
not merged (L14 covers the message and `-D`). "points at the same place" is the precondition — after a
fast-forward the two refs are identical, so deleting the source loses nothing.

## 4. Reading the result

Two views, both one line:

```bash
$ git log --oneline --decorate
c7a4534 (HEAD -> main, feature) yellow
0b6f556 orange
be090cf red
$ git log --oneline --graph --all
* c7a4534 yellow
* 0b6f556 orange
* be090cf red
```

A straight line, two names on the top commit. If you expect a "merge" to look like a fork and rejoining, this
is the case where it does not — compare L13's `|\` picture. LG's `git log --all` version (p. 154) is the one
to run *before* merging, because it shows you which branch is ahead and by how much:

```bash
$ git log --all --oneline --decorate
c7a4534 (feature) yellow
0b6f556 (HEAD -> main) orange
be090cf red
```

The single fact that decides fast-forward versus three-way is visible right there: `feature` is a descendant
of `main`, so there is nothing to reconcile.

## 5. When it is *not* a fast-forward, and the refusal to force one

If both branches have their own commits since the fork, there is no pointer to slide, and Git says so:

```bash
$ git merge --ff-only diverge
fatal: Not possible to fast-forward, aborting.
```

`--ff-only` is the flag that turns the distinction into a policy: merge if it is a fast-forward, refuse
otherwise. Teams that want linear history use it, or `git pull --ff-only` (L16). PG does not mention the flag,
but the concept is his definition applied as a rule, and L19 discusses when that rule is worth imposing.

## 6. Limits and failure modes

- **You merge into the branch you are standing on** (PG p. 75; LG p. 141). Merging the wrong way round moves
  the wrong pointer; check `git branch` or `git status` first.
- **Uncommitted changes can block the switch that precedes a merge** (PG p. 72; LG p. 145) — commit, stash
  (L30) or discard.
- **A fast-forward is invisible in history afterwards.** After `git merge feature`, nothing in the log records
  that `feature` ever existed; if you need that record, you need `--no-ff` (L19) or a merge commit.
- **Fast-forward needs a descended source.** If both sides committed, you get a three-way merge (L13) or a
  conflict (L14) — the flag `--ff-only` makes the refusal explicit.
- **`git branch -d` protects unmerged work**; it deletes only branches whose commits are already reachable.
- **The default merge strategy's name has changed.** PG p. 75 shows `Merge made by the 'recursive' strategy`;
  modern Git (2.34+) prints `'ort'`. Same algorithm, renamed implementation — do not read old output as a
  different operation.

## 7. Check yourself

1. Which branch is the target, and how does Git know which one it is?
2. State the condition for a fast-forward in terms of parent links.
3. What does a fast-forward merge create?
4. After `git merge feature` fast-forwards, why is `git branch -d feature` safe?
5. What does `git merge --ff-only` do when a fast-forward is impossible?
6. You see `Updating 0b6f556..c7a4534` and `Fast-forward`. How many commits were created?
7. Why might `git log` show no trace that a feature branch ever existed?

### Answers

1. The one you have checked out; `git merge <source>` merges the source into it (PG p. 75; LG p. 128).
2. The source's history must contain the target's tip — the target commit is reachable by following the
   source's parent links (LG p. 131, p. 134).
3. Nothing: the target pointer moves forward (PG p. 73; LG p. 135).
4. Because both refs point at the same commit, so no commits are lost (PG p. 74; LG p. 157).
5. It aborts with `fatal: Not possible to fast-forward, aborting.`
6. None — a fast-forward creates no commit (PG p. 73).
7. A fast-forward records no merge commit and no second parent, so the only artifact was the branch name,
   which you deleted (PG p. 73–74).

## 8. Exercises

1. **Fast-forward, then prove it.** Create a branch, commit twice on it, return to `main`, and merge. Then
   `cat .git/refs/heads/main` and `.git/refs/heads/<branch>` and confirm they match.
2. **Count the commits.** Before and after the merge, run `git rev-list --count HEAD` and `git log --oneline`.
   Explain why the number changes by the number of new commits but the merge itself adds none.
3. **Break the fast-forward.** Add a commit on `main` after the fork, then try `git merge --ff-only`. Copy the
   refusal, then merge normally and compare the output with the fast-forward case.
4. **Merge order matters.** With two branches, merge A into B, then check whether B into A would have been a
   fast-forward. Write down which pointer moved and which did not.
5. **Delete safely and unsafely.** Try `git branch -d` on an unmerged branch, read the refusal, then (on a
   throwaway branch) try `-D` and note the difference.

## 9. Connections

- **L11** is the pointer model this lesson moves; `cat .git/refs/heads/*` is the same file read twice.
- **L13** is the other kind of merge: when histories have diverged and a merge commit is required.
- **L14** is what happens when the three-way merge cannot decide — conflicts, markers, abort, `rerere`.
- **L17** is rebasing, the alternative that avoids merge commits — and why a fast-forward makes history
  rewriting safe.
- **L19** is `--no-ff` and merge strategies; **L20–L21** are the workflows that decide which you use.
- **L16** is `git pull`, which is a fetch followed by one of these merges.

## 10. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| checkout -b creates and switches in one operation | PG p. 70 | "this can be done in one operation with git checkout -b" |
| git switch -c creates and switches; - is the previous branch | PG p. 70 | "Return to your previously checked out branch: git switch -." |
| checkout -b is shorthand for branch plus checkout | PG p. 71 | "This is shorthand for:" |
| Switching resets the working directory to that branch's last commit | PG p. 72 | "Git resets your working directory to look like it did the last time you committed on that branch" |
| Git refuses a switch that would lose uncommitted work | PG p. 72 | "Git won't let you switch branches" |
| A merge reports Fast-forward when the source is ahead | PG p. 73 | "You'll notice the phrase "fast-forward" in that merge" |
| Fast-forward moves the pointer instead of merging | PG p. 73 | "Git simply moves the pointer forward" |
| Fast-forward applies when one commit is reachable from the other | PG p. 73 | "when you try to merge one commit with a commit that can be reached by following the first commit's history" |
| There is no divergent work in a fast-forward | PG p. 73 | "there is no divergent work to merge together" |
| A merged branch can be deleted when the refs match | PG p. 74 | "the master branch points at the same place" |
| branch -d reports the deleted commit | PG p. 74 | "Deleted branch hotfix (3a0874c)." |
| You check out the target branch, then merge the source | PG p. 75 | "check out the branch you wish to merge into and then run the git merge command" |
| The third merge example uses the recursive strategy | PG p. 75 | "Merge made by the 'recursive' strategy." |
| The source branch holds the changes being integrated | LG p. 128 | "The source branch is the branch that contains the changes that will be integrated into the target branch." |
| The target is the only branch altered by a merge | LG p. 128 | "The target branch is the branch that receives the changes and is therefore the only one that is altered in this operation." |
| There are two types of merge: fast-forward and three-way | LG p. 129 | "There are two types of merges:" |
| The type of merge depends on divergence | LG p. 129 | "whether the development histories of the two branches have diverged" |
| A fast-forward happens when the histories have not diverged | LG p. 131 | "when it is possible to reach the target branch by following the parent links" |
| Reachability of one branch from the other defines non-divergence | LG p. 134 | "we say that the development histories of the branches have not diverged" |
| In a fast-forward the target pointer simply moves forward | LG p. 135 | "the main branch pointer simply moved forward from commit B to commit E" |
| That pointer movement is why it is called fast-forward | LG p. 135 | "This is why these kinds of merges are called "fast-forward" merges." |
| The diverged case produces a merge commit instead | LG p. 138 | "a merge commit (represented by commit M) will be created to tie the two development histories together" |
| A merge commit has more than one parent | LG p. 138 | "A merge commit is a commit that has more than one parent." |
| Merging is two steps: switch to the target, merge the source | LG p. 141 | "Switch onto the branch that you want to merge into (the target branch)." |
| git merge takes the source branch name | LG p. 141 | "git merge <branch_name>" |
| Git protects uncommitted changes when switching | LG p. 142 | "Git protects you from losing uncommitted changes" |
| The refusal names the file and suggests stash or commit | LG p. 145 | "Your local changes to the following files would be overwritten by checkout" |
| The merge output names the range and Fast-forward | LG p. 156 | "Updating 7acb333..fc8139c" |
| The output tells you which commit the target now points to | LG p. 157 | "Git updated the commit the main branch points to" |
| Merging does not delete the source branch | LG p. 157 | "You merged the feature branch into the main branch, but it still exists" |
