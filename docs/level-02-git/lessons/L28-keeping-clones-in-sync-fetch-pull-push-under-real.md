# Keeping clones in sync: fetch, pull, push under real load

Everything up to here assumed one clone talking to one remote. Real work is three or more copies of the same
project, each moving at its own pace, and the entire difficulty is remembering which copy updates when. LG's
statement of the rule is the place to start:

> The reason the local `main` branch and `origin/main` remote-tracking branch in the `rainbow` repository still
> point to the yellow commit is because local repositories do not automatically update with new data from remote
> repositories. Just as you need to take explicit actions to update a remote repository with changes in a local
> repository, you need to take explicit actions to update local branches and remote-tracking branches with changes
> from a remote repository. (LG p. 253)

> Incorporating changes from a remote branch into a local branch is a two-step process: first you fetch the
> changes from the remote repository, then you integrate those changes into the local branch in the local
> repository. (LG p. 253)

Two steps, and `git pull` is both of them stapled together. This lesson separates them so you can see what each
does, then shows what happens when they are fused.

## 1. `git fetch` downloads; that is all

> In Git, we use the term fetch or fetching to refer to the process of downloading data from a remote repository
> to a local repository, and the command we use to do this is `git fetch`. (p. 253)

Which remote? The rules are the ones from L05 tightened by tracking:

> When no remote repository shortname is provided as an argument to the `git fetch` command, by default the remote
> repository with shortname `origin` will be used, unless there's an upstream branch defined for the current
> branch. (p. 254)

And the crucial restriction:

> The `git fetch` command affects only remote-tracking branches. It does not affect local branches. In other words,
> it only fetches (downloads) data; it doesn't actually integrate the data into any local branches. Thus, nothing
> in your working directory will change when you fetch data from a remote repository. (p. 254)

Watched, with the file unchanged and the refs moved:

```bash
$ cat rainbowcolors.txt
red
orange
yellow
$ git log --all --oneline --decorate
66be3e9 (origin/feature, feature) feature work
b7e9b0f (HEAD -> main, origin/main, origin/HEAD) yellow

$ git fetch
From /tmp/vc/sync/remote
   b7e9b0f..ce8ba4c  main       -> origin/main

$ cat rainbowcolors.txt
red
orange
yellow
$ git log --all --oneline --decorate
66be3e9 (origin/feature, feature) feature work
b7e9b0f (HEAD -> main) yellow
ce8ba4c (origin/main, origin/HEAD) green
$ git branch -vv
  feature 66be3e9 [origin/feature] feature work
* main    b7e9b0f [origin/main: behind 1] yellow
```

This is LG's Follow Along 8-8 exactly — "The `origin/main` remote-tracking branch is pointing to the green commit.
○The local `main` branch is still pointing to the yellow commit" (p. 256) — plus one detail LG's transcript does
not print: `[origin/main: behind 1]` in `git branch -vv`. That marker is computed from the *already fetched*
tracking ref, which is why it appears only after a fetch and why it is stale before one.

`--all` is doing the work in that log. A plain `git log` would show only `main`, and the whole point of the
exercise is that the green commit is present in your object database but not reachable from your branch. Fetching
moves objects and refs; it does not move *you*.

## 2. Integrating: merge the tracking branch

> In this section, you are going to merge the `origin/main` remote-tracking branch into the local `main` branch in
> the `rainbow` repository. The types of branches involved in the merge are different, but the process of
> executing the merge is the same. (p. 258)

```bash
$ git switch main
Switched to branch 'main'
$ git merge origin/main
Updating b7e9b0f..ce8ba4c
Fast-forward
 rainbowcolors.txt | 1 +
 1 file changed, 1 insertion(+)
$ git log --oneline --decorate
ce8ba4c (HEAD -> main, origin/main, origin/HEAD) green
b7e9b0f yellow
```

> In the fast-forward merge you carried out in Chapter 5, you merged a branch called `feature` into `main`. ...
> This will once again be a fast-forward merge. (p. 258)

The mechanics are L11's; the only novelty is that a remote-tracking branch is a perfectly good merge source.
`Updating b7e9b0f..ce8ba4c` is the same `<old>..<new>` shape as a push (L25 §3), and the decorations collapsing onto
one commit is the visual signature of a fast-forward.

Note what the merge is *not*: it is not a fetch. If you merge before fetching, you merge stale data. The order
matters and Git cannot tell you it is wrong.

## 3. Pruning: refs to branches that no longer exist

Somebody else deletes a branch on the remote. Your clone keeps a remote-tracking ref for it forever, until you ask:

> to delete the `origin/feature` remote-tracking branch in the `rainbow` repository you can use the `git fetch`
> command with the `-p` option (which stands for "prune"). This command with this option will delete any
> remote-tracking branches that correspond to remote branches that have been deleted in the remote repository.
> (p. 262)

```bash
$ git branch --all
  feature
* main
  remotes/origin/HEAD -> origin/main
  remotes/origin/feature
  remotes/origin/main
$ git fetch -p
From /tmp/vc/sync/remote
 - [deleted]         (none)     -> origin/feature
$ git branch --all
  feature
* main
  remotes/origin/HEAD -> origin/main
  remotes/origin/main
```

LG's transcript is identical down to the `(none)` (`- [deleted] (none) -> origin/feature`, p. 263). The local
`feature` branch survives, because pruning is about tracking refs, not your branches. Then:

```bash
$ git branch -d feature
Deleted branch feature (was fc8139c).
```

which only works if the branch is merged. In my reproduction the branch was *not* merged, and Git refused:

```bash
$ git branch -d feature
error: The branch 'feature' is not fully merged.
If you are sure you want to delete it, run 'git branch -D feature'.
```

That refusal is the feature, not the obstacle: `-d` is the "this work is safe somewhere else" check, and `-D` is
the "I mean it" variant. Both paths, side by side:

```bash
$ git branch -d notes          # merged into main
Deleted branch notes (was 4a73b8f).
$ git branch -D feature        # never merged
Deleted branch feature (was 66be3e9).
```

After that, `git branch --all` shows exactly the branches that exist somewhere you care about — which is LG's
stated purpose: "let's carry out some more branch deletions to declutter the `rainbow` repository" (p. 262).

## 4. `git pull`: the two steps in one command

> In Git, we use the term pull or pulling to refer to the process of fetching data from a remote repository and
> integrating it into a branch in a local repository in one go, and the command we use to do it is `git pull`.
> (p. 327)

Two forms:

```bash
$ git pull <shortname> <branch_name>   # no upstream defined
$ git pull                             # upstream defined for the current branch
```

> If you don't have an upstream branch defined for your local branch, then you must specify the shortname of the
> remote repository and the name of the branch that you want to update. If you do have an upstream branch defined,
> you can just use `git pull` without any arguments. (p. 327)

And one rule about *how* it integrates, which is where people get hurt:

> • If the development histories of the local branch and remote branch in a `git pull` have not diverged, then by
> default a fast-forward merge will occur.
> • If the development histories of the local branch and the remote branch in a `git pull` have diverged, then you
> must tell Git whether you want to integrate the changes by merging or rebasing (otherwise, you'll get an error).
> To tell Git to integrate the changes by merging, you must pass in the `--no-rebase` option. To tell Git to
> integrate the changes by rebasing, you must pass in the `--rebase` option. (p. 328)

Reproduced, both halves. First the simple case, where the output literally shows fetch then fast-forward:

```bash
$ git pull
From /tmp/vc/sync/remote2
   0ce3190..2624747  main       -> origin/main
Updating 0ce3190..2624747
Fast-forward
 remote.txt | 1 +
 1 file changed, 1 insertion(+)
```

LG reads that output for you: "The first half of the `git pull` output ... shows the data is being fetched or
downloaded. The second half of the output indicates that a Fast-forward merge was carried out" (p. 332).

Then the diverged case, which modern Git refuses rather than guessing:

```bash
$ git pull
From /tmp/vc/sync/remote2
   0ce3190..2624747  main       -> origin/main
hint: You have divergent branches and need to specify how to reconcile them.
...
fatal: Need to specify how to reconcile divergent branches.
(exit 128)
```

Note that the fetch *succeeded* before the failure — you now have the remote's commits and refs, and only the
integration is missing. That is why the recovery is to choose a strategy, not to fetch again. LG's description
("otherwise, you'll get an error", p. 328) is exactly this, and their suggestion table is the same as the hint's:

```bash
$ git pull --no-rebase
Merge made by the 'ort' strategy.
 remote.txt | 1 +
 1 file changed, 1 insertion(+)
$ git log --oneline --graph -4
*   9ce737c Merge branch 'main' of /tmp/vc/sync/remote2
|\
| * 2624747 remote work
* | 64738d2 local work
|/
* 0ce3190 base
```

versus, in a second clone of the same repository at the same state:

```bash
$ git pull --rebase
From /tmp/vc/sync/remote2
   0ce3190..2624747  main       -> origin/main
Successfully rebased and updated refs/heads/main.
$ git log --oneline --graph -4
* 2ab33bb local work
* 2624747 remote work
* 0ce3190 base
```

Same inputs, two different histories: merge preserves the fact that work happened in parallel; rebase presents it
as if it had happened in sequence, at the cost of a new commit id for `local work`.

### Fetch-then-merge, or pull?

LG gives the practice most experienced users settle on:

> It is common for Git users to use the `git pull` command when the development histories of the local and remote
> branches have not diverged, and therefore a simple fast-forward merge will happen. If the development histories
> of the local and remote branches have diverged, Git users often prefer to use the `git fetch` command then choose
> whether to rebase or merge in a separate step. By carrying out the process in two steps, they give themselves
> more time to look at what is going to change in their local branch and to prepare for the integration process.
> (p. 329)

The two-step version buys exactly one thing: a moment in which you can run `git log HEAD..origin/main` (L25 §3)
and `git diff HEAD...origin/main` (L26 §4) before anything happens. That is a cheap habit with a high payoff.

## 5. Push, and the order that keeps everyone sane

Pushing is the same problem in reverse, and the same discipline:

> your friend will need to push the new commits on their local `main` branch to the remote repository, and you will
> need to pull down all the changes into your local `main` branch in the `rainbow` repository. (p. 375)

```bash
$ git push
To /tmp/vc/sync/remote2.git
   2624747..2ab33bb  main -> main
```

Read the range: the remote moved from `2624747` to `2ab33bb`. If instead you see `! [rejected] ... (fetch first)`
(L24 §2), the remote has work you do not; the cure is always pull-then-push, never `--force`.

LG's "staying up to date" section is the piece of advice that prevents most of these collisions:

> Staying up to date with changes made on relevant branches in a remote repository is important because it can
> help limit the number of potential merge conflicts you may have to resolve later down the road. (p. 374)

Three concrete habits follow: "Whenever you create a new branch, it is recommended that you base it off the most
up-to-date version of the relevant remote branch" (p. 374); if you work alone on an existing branch, merge the
remote's changes into it regularly; and "if you find yourself in a situation where you're working on the same
branch as someone else, then you must always make sure to fetch and merge any changes that have been made on that
branch in the remote repository" (p. 374) before you push.

## 6. When the two strategies meet

A cautionary result from the reproduction, because it happens in real teams. Two clones diverged. One pulled with
`--rebase` and pushed. The other, still merge-minded, tried to push its merge commit:

```bash
$ git push
 ! [rejected]        main -> main (fetch first)
```

It pulled again (with `--no-rebase`, matching its own policy) and pushed. The resulting history contains the same
work twice:

```bash
*   43c52b9 Merge branch 'main' of /tmp/vc/sync/remote2
|\
| * 2ab33bb local work        <- rebased copy
* | 9ce737c Merge branch 'main' of /tmp/vc/sync/remote2
|\|
| * 2624747 remote work
* | 64738d2 local work        <- original
|/
* 0ce3190 base
```

Nothing is broken — `64738d2` and `2ab33bb` make the same change, so the final tree is right — but a patch applied
twice is a hazard: reverting "the change" now requires reverting two commits, and blame (L22) splits the credit.
The moral is not "rebase is bad" or "merge is bad": it is that **a team has to pick one policy for shared
branches**, and LG's practice (pull only for fast-forwards; otherwise fetch and decide) makes that choice explicit
every time it matters.

## 7. Limits and failure modes

- **`fetch` never touches the working tree** (p. 254), so it is always safe — and `git log --all` is how you see
  what it brought.
- **`[origin/main: behind 1]` is only as fresh as your last fetch.** Before fetching, `branch -vv`, `status` and
  any "ahead/behind" UI are reporting history, not truth.
- **`git pull` on diverged branches now fails by default** (exit 128) instead of merging; you must pass
  `--no-rebase`, `--rebase` or `--ff-only`, or set `pull.rebase` once.
- **A failed `pull` is a successful `fetch`.** Diagnose with the range commands, then integrate.
- **`git pull --rebase` rewrites your local commits**; if they were already pushed, you have a force-push and a
  shared-history problem (L17).
- **`-p` prunes tracking refs, not your branches** (p. 262); `git branch -d` refuses unmerged work by design.
- **Fast-forward pulls are the only kind that never create a commit**, so `pull` output `Fast-forward` versus
  `Merge made by ...` tells you whether your clone had diverged.
- **The three clones in LG's project are one hop apart;** real projects have forks and PR merges (L27) in between,
  so "in sync" is never a global property — it is per-remote and per-ref.

## 8. Check yourself

1. What does `git fetch` change, and what does it leave alone?
2. Which remote does a bare `git fetch` use?
3. After a fetch, which branch has moved and which has not, and how do you see both at once?
4. What does `[origin/main: behind 1]` mean, and why can it be stale?
5. What does `-p` do, and what does it not delete?
6. Why does `git branch -d` sometimes refuse, and what are your two options?
7. Give the two forms of `git pull` and when each applies.
8. What happens if you `git pull` on diverged branches, and what are your three ways out?
9. Which pull strategy creates a merge commit, and which creates a new commit id for your own work?
10. Why does LG recommend two steps when histories have diverged?
11. How can the same change end up in history twice, and what is the cost?

### Answers

1. Remote-tracking branches and objects; not local branches and not the working tree (p. 254).
2. `origin`, "unless there's an upstream branch defined for the current branch" (p. 254).
3. The tracking branch moves; the local branch does not; `git log --all --decorate` shows both (p. 256).
4. Your local branch is one commit behind its upstream, as of the last fetch; before fetching it is out of date.
5. Prunes remote-tracking refs whose remote branch is gone; it does not delete your local branches (p. 262).
6. Because the branch is not merged; use `-D` if you mean it, or merge it first.
7. `git pull <shortname> <branch>` without an upstream; `git pull` with one (p. 327).
8. It errors (exit 128) after fetching; use `--no-rebase`, `--rebase`, or `--ff-only` (p. 328).
9. Merge (`--no-rebase`) creates a merge commit; rebase (`--rebase`) replays your commits with new ids.
10. To inspect `HEAD..origin/main` and `HEAD...origin/main` before integrating (p. 329).
11. One side rebases work that the other side later merges; the cost is duplicate commits for revert and blame.

## 9. Exercises

1. **Fetch blind.** With two clones, make a commit in one, push, then in the other run `git fetch` and record
   `git log --all --decorate`, `git branch -vv` and `git status`. Explain why the working tree is untouched.
2. **Prune discipline.** Delete a remote branch, then in a second clone list `git branch --all` before and after
   `git fetch -p`. Then delete the local branch and note which flag you needed.
3. **Two strategies.** From one diverged state, produce a merge-based reconciliation in one clone and a
   rebase-based one in another. Compare `git log --graph` and count the commits for the same change.
4. **Pull refusal.** Provoke `fatal: Need to specify how to reconcile divergent branches`, then fix it three ways
   (`--no-rebase`, `--rebase`, `--ff-only`) and write down what each does to the graph.
5. **Measure the range.** Before every pull for a day, run `git log --oneline HEAD..@{u}` — or
   `HEAD..origin/main` — and see whether the preview changes your decision to pull.
6. **Collision.** Reproduce §6 deliberately: rebase-pull and push in one clone, then push from a merge-based clone.
   Count the duplicate commits and describe the revert order you would need.
7. **Stale markers.** Without fetching, compare `git status -sb` against `git ls-remote origin` and explain the
   difference in one sentence.

## 10. Connections

- **L05** is remotes, `fetch` and `push` in their simplest form; this lesson is the same commands with three
  participants.
- **L06** is fast-forward versus three-way merges, which decides what a pull produces.
- **L11–L12** are the merge mechanics behind `git merge origin/main`.
- **L17** is rebase; `pull --rebase` is that machinery behind a friendlier name.
- **L24** is the rejected push and the centralized workflow these habits protect.
- **L25–L26** are the contributor/maintainer sides that these syncs feed.
- **L27** is the hosted platform whose fork/upstream pair makes multi-remote sync the norm.
- **L29** is revision syntax, including `@{u}`, `HEAD..origin/main` and the reflog names used above.

## 11. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Local repositories do not update themselves | LG p. 253 | "local repositories do not automatically update with new data from remote repositories" |
| Updating a local branch is two steps | LG p. 253 | "In Git, we use the term fetch or fetching to refer to the process of downloading data" |
| Integration follows fetching | LG p. 253 | "first you fetch the changes from the remote repository, then you integrate those changes" |
| Fetch downloads data | LG p. 253 | "the command we use to do this is git fetch" |
| Fetch updates the tracked remote branches | LG p. 254 | "to reflect the state of the remote branches in the remote repository that is specified" |
| origin is the default remote | LG p. 254 | "by default the remote repository with shortname origin will be used" |
| An upstream branch overrides the default | LG p. 254 | "unless there's an upstream branch defined for the current branch" |
| Fetch can take a shortname | LG p. 254 | "git fetch <shortname>" |
| Fetch does not touch local branches | LG p. 254 | "The git fetch command affects only remote-tracking branches. It does not affect local branches." |
| Fetch does not change the working directory | LG p. 254 | "nothing in your working directory will change when you fetch data from a remote repository" |
| Fetch moves the tracking branch | LG p. 255 | "fc8139c..6987cd2 main -> origin/main" |
| The log shows the new tracking position | LG p. 256 | "The origin/main remote-tracking branch is pointing to the green commit." |
| The local branch stays put | LG p. 256 | "The local main branch is still pointing to the yellow commit" |
| A merged tracking branch fast-forwards | LG p. 258 | "This will once again be a fast-forward merge." |
| The merge needs the right branch checked out | LG p. 258 | "when you execute a merge you must be on the branch you're merging into" |
| The merge output names the old and new commits | LG p. 259 | "Updating fc8139c..6987cd2" |
| Main then points at the new commit | LG p. 259 | "the local main branch points to the green commit" |
| The ratio of branch types does not matter | LG p. 258 | "The types of branches involved in the merge are different, but the process of executing the merge is the same." |
| Local branches are decluttered after merging | LG p. 262 | "let's carry out some more branch deletions to declutter the rainbow repository" |
| -p means prune | LG p. 262 | "the -p option (which stands for "prune")" |
| Prune deletes tracking refs of deleted remotes | LG p. 262 | "will delete any remote-tracking branches that correspond to remote branches that have been deleted" |
| The prune output shows a deletion | LG p. 263 | "- [deleted] (none) -> origin/feature" |
| Pruning leaves the local branch alone | LG p. 263 | "feature" |
| Deleting the local branch names its last commit | LG p. 263 | "Deleted branch feature (was fc8139c)." |
| --all lists local and remote branches | LG p. 263 | "git branch --all" |
| Pull fetches and integrates at once | LG p. 327 | "fetching data from a remote repository and integrating it into a branch in a local repository in one go" |
| Pull takes the remote and branch when untracked | LG p. 328 | "git pull <shortname> <branch_name>" |
| Pull with no arguments needs an upstream | LG p. 328 | "If an upstream branch is defined for the current branch" |
| A non-diverged pull fast-forwards | LG p. 328 | "then by default a fast-forward merge will occur" |
| Diverged branches need a strategy | LG p. 328 | "you must tell Git whether you want to integrate the changes by merging or rebasing" |
| --no-rebase means merge | LG p. 328 | "To tell Git to integrate the changes by merging, you must pass in the --no-rebase option" |
| --rebase means rebase | LG p. 328 | "To tell Git to integrate the changes by rebasing, you must pass in the --rebase option" |
| Skipping the strategy is an error | LG p. 328 | "otherwise, you'll get an error" |
| Pull is fetch plus merge or rebase | LG p. 328 | "the git pull command effectively combines the git fetch command and either the git merge or the git rebase command" |
| Pull is used for fast-forwards | LG p. 329 | "use the git pull command when the development histories of the local and remote branches have not diverged" |
| Two steps give time to inspect | LG p. 329 | "they give themselves more time to look at what is going to change in their local branch" |
| Book practice: pull only for fast-forwards | LG p. 329 | "you will use only the git pull command when a fast-forward merge will update your local branch" |
| Pull output has two halves | LG p. 332 | "The first half of the git pull output in step 1 shows the data is being fetched" |
| The second half shows the merge kind | LG p. 332 | "The second half of the output indicates that a Fast-forward merge was carried out" |
| Conflicts cost more than syncing often | LG p. 374 | "it can help limit the number of potential merge conflicts you may have to resolve later down the road" |
| New branches should start from fresh upstream | LG p. 374 | "it is recommended that you base it off the most up-to-date version of the relevant remote branch" |
| Shared branches must be fetched before pushing | LG p. 374 | "you must always make sure to fetch and merge any changes that have been made on that branch in the remote repository" |
| Sync is push from one side, pull from the other | LG p. 375 | "your friend will need to push the new commits" |
| The pull side completes the sync | LG p. 375 | "you will need to pull down all the changes into your local main branch" |
| Push output names the moved ref | LG p. 376 | "9b0a614..f10f972 main -> main" |
| A pull can fast-forward past a merge commit | LG p. 377 | "Updating 9b0a614..f10f972" |
| All three repositories end in sync | LG p. 377 | "All three repositories in the Rainbow project are now in sync" |
