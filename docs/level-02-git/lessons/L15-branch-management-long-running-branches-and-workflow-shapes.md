# Branch management, long-running branches, workflow shapes

Twelve lessons in, branches exist and merges work. This lesson is the housekeeping and the strategy: how to
see what branches you have, which are safe to delete, how to rename one without breaking everyone, and — the
part that matters for the next five lessons — what shapes people keep their branches in over months rather
than minutes.

PG frames it as tools you need "when you begin using branches all the time" (p. 79). LG frames the same thing
socially: "Now that you're going to start collaborating with others on the Rainbow project, you may want to
discuss what some of your Git conventions should be. For example, in Chapter 3 I mentioned that some teams may
have rules about what to include in a commit message, and in Chapter 4 you learned that some teams may also
have conventions about how they name their branches" (LG p. 242). Both are right: branch management is
mechanical and conventional at once.

## 1. Listing: `git branch` and `-v`

> If you run it with no arguments, you get a simple listing of your current branches ... Notice the `*`
> character that prefixes the `master` branch: it indicates the branch that you currently have checked out
> (i.e., the branch that `HEAD` points to). — PG p. 79

```bash
$ git branch
  iss53
* main
  topicA
```

Everything here is L11 §3: the asterisk is `HEAD`'s target, nothing more. The useful upgrade adds the tip of
each branch:

```bash
$ git branch -v
  iss53   e41d2fa Fix javascript issue
* main    e41d2fa [ahead 1] Fix javascript issue
  testing 46c1d61 testing work
  topicA  4c9508b topic A
```

> To see the last commit on each branch, you can run `git branch -v` — PG p. 79

The `[ahead 1]` is an upstream annotation, and LG's `-vv` ("which stands for 'very verbose'") is the flag that
makes it reliable, along with the fact that "this command also tells you whether a local branch is ahead of or
behind an upstream branch" (LG p. 248). Her transcript shows the same information from the other side:
`* main 6987cd2 [origin/main: ahead 1] green` and `Your branch is ahead of 'origin/main' by 1 commit.`
(LG p. 249). This is also how you check whether a branch has an upstream at all — LG's point that "when you
clone a repository, upstream branches are automatically set up for the branches that exist in the cloned
repository" (p. 248) explains why some branches carry no bracket.

## 2. Which branches are safe to delete

Two questions, two flags, one sentence each:

```bash
$ git branch --merged
  iss53
* main
$ git branch --no-merged
  testing
  topicA
```

> Because you already merged in `iss53` earlier, you see it in your list. Branches on this list without the `*`
> in front of them are generally fine to delete with `git branch -d`; you've already incorporated their work
> into another branch, so you're not going to lose anything. — PG p. 80

`--no-merged` is the list to look at before any cleanup, and `-d` refuses on it — which is the good kind of
friction:

```bash
$ git branch -d testing
error: The branch 'testing' is not fully merged.
If you are sure you want to delete it, run 'git branch -D testing'.
```

> Because it contains work that isn't merged in yet, trying to delete it with `git branch -d` will fail ... If
> you really do want to delete the branch and lose that work, you can force it with `-D`, as the helpful
> message points out. — PG p. 80

```bash
$ git branch -D testing
Deleted branch testing (was 46c1d61).
```

Note what `-D` costs and does not cost: the branch name is gone, the commits are not — they are still objects,
findable by hash (L11 §6) or reflog (L38) until garbage collection. That is why `-D` is a real decision rather
than a catastrophe, and why the safety check exists in the first place.

Both flags take an optional argument, which is the detail that makes them useful in a repository with more
than one long-lived branch:

> The options described above, `--merged` and `--no-merged` will, if not given a commit or branch name as an
> argument, show you what is, respectively, merged or not merged into your current branch. — PG p. 80

```bash
$ git branch --no-merged main
  topicA
```

"what is not merged into the master branch?" is PG's phrasing (p. 80) — and being able to ask it *without
checking out `main`* is the point.

## 3. Renaming a branch, locally and on the remote

A rename is one command locally and three steps in the world:

> Rename the branch locally with the `git branch --move` command:
> `$ git branch --move bad-branch-name corrected-branch-name`
> This replaces your `bad-branch-name` with `corrected-branch-name`, but this change is only local for now.
> — PG p. 81

```bash
$ git branch -m topicA topic-a-better-name
$ git push --set-upstream origin topic-a-better-name
$ git branch --all
  iss53
* main
  topic-a-better-name
  remotes/origin/main
  remotes/origin/topic-a-better-name
```

`-m` is `--move`; after pushing, `--all` (or `-a`) shows the local branch and its remote counterpart side by
side. The old remote name is now the problem:

> However, the branch with the bad name is also still present there but you can delete it by executing the
> following command: `$ git push origin --delete bad-branch-name` — PG p. 81

```bash
$ git push origin --delete topic-a-better-name
To /tmp/vc/bm/origin.git
 - [deleted]         topic-a-better-name
```

(The transcript above deletes the *new* name, since in this demonstration it was created rather than renamed
on the server; the shape of the command is the point, and L10 §3.5 showed the same null-source form for tags.)

### Renaming a branch other people use

> Do not rename branches that are still in use by other collaborators. — PG p. 80

and the specific case gets its own warning, because `master`/`main` rename is not a Git operation but a
project migration:

> Changing the name of a branch like `master`/`main`/`mainline`/`default` will break the integrations,
> services, helper utilities and build/release scripts that your repository uses. Before you do this, make
> sure you consult with your collaborators. — PG p. 81

PG's checklist for the switch is the honest part (p. 82): update dependent projects, "update any test-runner
configuration files", adjust build and release scripts, change the host's default branch and merge rules,
"update references to the old branch in documentation", and close or merge open pull requests targeting the
old name. Only then is it safe to `git push origin --delete master`.

There is a distributed trap worth stating plainly, since LG's chapter 8 shows it in action: **deleting a
branch is local**. "The fact that your friend deleted the `feature` and `origin/feature` branches in their
`friend-rainbow` repository does not affect your `rainbow` repository" (LG p. 242). A rename is the same: your
rename is yours until you push, and everyone else's clone keeps the old name until they fetch and adjust.

## 4. Long-running branches: a ladder of stability

PG's "Branching Workflows" section starts from the shapes rather than the ceremonies, which is why it is
still useful. The first shape is progressive stability:

> Many Git developers have a workflow that embraces this approach, such as having only code that is entirely
> stable in their `master` branch — possibly only code that has been or will be released. They have another
> parallel branch named `develop` or `next` that they work from or use to test stability — it isn't
> necessarily always stable, but whenever it gets to a stable state, it can be merged into `master`. It's used
> to pull in topic branches (short-lived branches, like your earlier `iss53` branch) when they're ready, to
> make sure they pass all the tests and don't introduce bugs. — PG p. 83

Two views of the same thing, and both are in the book: "In reality, we're talking about pointers moving up the
line of commits you're making. The stable branches are farther down the line in your commit history, and the
bleeding-edge branches are farther up the history" and, more usefully for humans, "It's generally easier to
think about them as work silos, where sets of commits graduate to a more stable silo when they're fully
tested" (p. 83). Larger projects add levels: "Some larger projects also have a `proposed` or `pu` (proposed
updates) branch that has integrated branches that may not be ready to go into the `next` or `master` branch"
(p. 83).

The point of the ladder is not ceremony; it is that a commit's *stability* is a property of which branch it
has reached, and a merge is the promotion.

## 5. Topic branches: short-lived by design

The complement, and the shape this course has used since L12:

> But in Git it's common to create, work on, merge, and delete branches several times a day. You saw this in
> the last section with the `iss53` and `hotfix` branches you created. You did a few commits on them and
> deleted them directly after merging them into your main branch. This technique allows you to context-switch
> quickly and completely — because your work is separated into silos where all the changes in that branch have
> to do with that topic, it's easier to see what has happened during code review and such. You can keep the
> changes there for minutes, days, or months, and merge them in when they're ready, regardless of the order in
> which they were created or worked on. — PG p. 84

PG then walks an example that is worth reproducing as a *shape* rather than a transcript: work on `master`,
branch `iss91` for an issue, branch `iss91v2` off it to try another approach, return to `master` for a while,
branch `dumbidea` there to test something uncertain. "Now, let's say you decide you like the second solution
to your issue best (`iss91v2`); and you showed the `dumbidea` branch to your coworkers, and it turns out to be
genius. You can throw away the original `iss91` branch (losing commits C5 and C6) and merge in the other two"
(p. 84).

Everything in that paragraph is a lesson already taught: two attempts at one problem are two branches from the
same commit (L11), merging them in any order is fine (L12–L13), and throwing one away is `git branch -D` on a
branch whose commits you do not want (this lesson §2).

## 6. The conventions layer, and why it is in a Git book

LG's chapter 8 material is the social half of branch management, and it belongs here because it is what
actually decides the shapes:

> It's important to communicate with your collaborators about branching conventions and to have a good
> understanding of what branches are and how working in local and remote repositories with other people
> affects branches. — LG p. 243

Three concrete conventions worth naming, all already encountered:

1. **Naming.** LG's earlier rule is the only hard one — "branch names cannot contain spaces" (LG p. 110) — and
   the rest is team habit (`feature/...`, `issue-53`, `hotfix/2.1.1`).
2. **Upstream wiring.** `git branch -vv` and `git status`'s "Your branch is ahead of 'origin/main' by 1 commit"
   (LG p. 249) are how a convention becomes visible: if every branch tracks its remote, `git push` and
   `git pull` need no arguments.
3. **Deletion hygiene.** Deleting locally does not delete remotely (LG p. 242), so abandoned branches
   accumulate on the server unless someone runs `git push origin --delete`; that is a team chore, not a Git
   automatic.

## 7. Limits and failure modes

- **`-d` protects, `-D` does not** (PG p. 80); the commits survive `-D` but become unfindable without the
  reflog (L38).
- **`--merged`/`--no-merged` are relative** to the current branch unless you pass one (PG p. 80); "merged into
  what?" is always the question.
- **Renaming is local until pushed**, and deleting is local full stop (PG p. 81; LG p. 242).
- **Renaming a branch others track breaks their configuration** — PG's "do not rename branches that are still
  in use by other collaborators" (p. 81), and the `master`→`main` case is a migration with a checklist (p. 82).
- **Long-running branches accumulate divergence**, which means harder merges later; the ladder in §4 is a
  deliberate trade of simplicity for integration cost (L13, L20).
- **Branch sprawl is a real cost.** Topic branches are "short-lived" by definition (PG p. 83–84); the ones that
  are not are either long-running branches that deserve a name in the ladder, or abandoned work.

## 8. Check yourself

1. What does the `*` in `git branch` output mean, and what does `-v` add?
2. How do you list branches whose work has *not* been merged into `main`, without checking out `main`?
3. What exactly does `git branch -d` refuse, and what does `-D` skip?
4. You renamed a branch locally. What two remote-side steps finish the job?
5. Why is renaming `master` or `main` a project migration rather than a Git operation?
6. Describe progressive-stability branching in one sentence, and name the two views PG gives of it.
7. What makes a branch a "topic" branch, and what does PG say about how long one can live?

### Answers

1. The branch `HEAD` points at (PG p. 79); `-v` adds each branch's tip commit subject and upstream state
   (PG p. 79; LG p. 248).
2. `git branch --no-merged main` (PG p. 80).
3. `-d` refuses when the branch contains commits not merged elsewhere (PG p. 80); `-D` forces the deletion.
4. Push the new name with `--set-upstream`, then delete the old name on the remote with
   `git push origin --delete <old>` (PG p. 81).
5. Because integrations, services, helper scripts, test config, host settings, documentation and open PRs all
   reference the name (PG pp. 81–82).
6. Work flows from unstable branches up to more stable ones as it is tested (PG p. 83); PG's two views are
   pointers moving along the commit line, and commits graduating between silos.
7. It exists for one topic, is merged and deleted shortly after, and is the reason context-switching is cheap
   (PG pp. 83–84); PG allows "minutes, days, or months" (p. 84).

## 9. Exercises

1. **Audit your branches.** In any repository with several branches, run `git branch`, `git branch -v`,
   `git branch --merged` and `git branch --no-merged`. Write down which are safe to delete and why.
2. **Feel the refusal.** Create a branch, commit on it, then try `git branch -d`. Copy the message, then delete
   with `-D` and recover the commit with `git switch -c rescued <hash>`.
3. **Rename round-trip.** Rename a branch, push it with `--set-upstream`, list with `--all`, then delete the old
   remote name. Confirm with `git ls-remote --heads origin`.
4. **Model a ladder.** In a throwaway repository, build `main` ← `develop` ← `topic` and promote a commit from
   topic to develop to main with two merges. Then explain which branch is "stable" at each step.
5. **Two attempts, one issue.** Recreate PG's `iss91`/`iss91v2` shape: two branches from the same commit, one
   abandoned. Merge the survivor and delete the other, writing down what `--no-merged` said before you did.

## 10. Connections

- **L11** is the pointer mechanics behind every listing here; `HEAD`'s target is the asterisk.
- **L12–L14** are the merges that decide which branches are "merged" and therefore deletable.
- **L16** is remote-tracking branches, the other half of `git branch -a` and `-vv`.
- **L19** is strategies and `--no-ff`, which change the shape of the merges that build the ladder.
- **L20–L21** are the named workflows (Git Flow, trunk-based) that put `develop`, `release/*` and friends into
  a convention.
- **L38** is the reflog, which is what makes `-D` survivable.

## 11. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Branch management tools matter once branches are used constantly | PG p. 79 | "let's look at some branch-management tools that will come in handy when you begin using branches all the time" |
| git branch with no arguments lists branches | PG p. 79 | "you get a simple listing of your current branches" |
| The asterisk marks the checked-out branch | PG p. 79 | "it indicates the branch that you currently have checked out" |
| The asterisk is the branch HEAD points to | PG p. 79 | "the branch that HEAD points to" |
| -v shows the last commit on each branch | PG p. 79 | "To see the last commit on each branch, you can run git branch -v:" |
| --merged lists branches already incorporated | PG p. 80 | "Because you already merged in iss53 earlier, you see it in your list." |
| Branches listed by --merged are generally safe to delete | PG p. 80 | "Branches on this list without the * in front of them are generally fine to delete with git branch -d" |
| --no-merged lists branches with unmerged work | PG p. 80 | "Because it contains work that isn't merged in yet" |
| -d fails on an unmerged branch | PG p. 80 | "error: The branch 'testing' is not fully merged." |
| -D forces the deletion | PG p. 80 | "you can force it with -D, as the helpful message points out" |
| --merged and --no-merged default to the current branch | PG p. 80 | "will, if not given a commit or branch name as an argument, show you what is, respectively, merged or not merged into your current branch" |
| Any other branch can be queried without checking it out | PG p. 80 | "you can always provide an additional argument to ask about the merge state with respect to some other branch" |
| Do not rename branches other people still use | PG p. 80 | "Do not rename branches that are still in use by other collaborators." |
| branch --move renames a branch | PG p. 81 | "Rename the branch locally with the git branch --move command" |
| The rename is local until pushed | PG p. 81 | "this change is only local for now" |
| Pushing the new name sets its upstream | PG p. 81 | "git push --set-upstream origin corrected-branch-name" |
| The old remote branch must be deleted separately | PG p. 81 | "the branch with the bad name is also still present there" |
| Renaming master or main breaks tooling | PG p. 81 | "will break the integrations, services, helper utilities and build/release scripts" |
| Consult collaborators before renaming a shared branch | PG p. 81 | "make sure you consult with your collaborators" |
| The migration checklist includes docs and test configs | PG p. 82 | "Update references to the old branch in documentation." |
| The old remote branch is deleted last | PG p. 82 | "git push origin --delete master" |
| Stable code sits on master; develop or next absorbs topics | PG p. 83 | "They have another parallel branch named develop or next that they work from or use to test stability" |
| The develop branch pulls in topic branches when ready | PG p. 83 | "It's used to pull in topic branches (short-lived branches, like your earlier iss53 branch) when they're ready" |
| Branches are pointers moving along the commit line | PG p. 83 | "we're talking about pointers moving up the line of commits you're making" |
| The silo view: commits graduate to more stable branches | PG p. 83 | "It's generally easier to think about them as work silos" |
| Larger projects add a proposed-updates level | PG p. 83 | "Some larger projects also have a proposed or pu (proposed updates) branch" |
| Branching several times a day is normal in Git | PG p. 84 | "it's common to create, work on, merge, and delete branches several times a day" |
| Topic branches make context switching cheap | PG p. 84 | "This technique allows you to context-switch quickly and completely" |
| A topic branch can live for minutes to months | PG p. 84 | "You can keep the changes there for minutes, days, or months" |
| Two attempts at one issue are two branches | PG p. 84 | "branching off the second branch to try another way of handling the same thing" |
| Teams should agree branch conventions | LG p. 242 | "you may want to discuss what some of your Git conventions should be" |
| Branch names cannot contain spaces | LG p. 110 | "Note that branch names cannot contain spaces." |
| Branch naming is a team convention | LG p. 242 | "some teams may also have conventions about how they name their branches" |
| Deleting a branch is local to your repository | LG p. 242 | "does not affect your rainbow repository" |
| Collaborators should discuss branching conventions | LG p. 243 | "It's important to communicate with your collaborators about branching conventions" |
| Cloning sets up upstream branches automatically | LG p. 248 | "When you clone a repository, upstream branches are automatically set up for the branches that exist in the cloned repository." |
| -vv means very verbose and shows upstream state | LG p. 248 | "which stands for "very verbose"" |
| Status reports being ahead of the upstream | LG p. 249 | "Your branch is ahead of 'origin/main' by 1 commit." |
| -vv shows the ahead count inline | LG p. 249 | "[origin/main: ahead 1]" |
