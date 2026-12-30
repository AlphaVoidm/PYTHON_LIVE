# Remote-tracking branches: see what the server knows

L10 taught the commands that talk to a remote. This lesson is the model underneath them, and it resolves a
confusion that catches nearly everyone: **your clone has two sets of branches** — the ones you can commit on,
and the ones that record what the server had last time you looked. Every "why is my `git log` different from
GitHub" question is answered by keeping those two apart.

PG sets the scene by closing L15's: "It's important to remember when you're doing all this that these branches
are completely local. When you're branching and merging, everything is being done only in your Git repository
— there is no communication with the server" (p. 85). Everything in this lesson is about the moment that stops
being true.

## 1. Remote references, and the two ways to list them

> Remote references are references (pointers) in your remote repositories, including branches, tags, and so
> on. You can get a full list of remote references explicitly with `git ls-remote <remote>`, or `git remote show
> <remote>` for remote branches as well as more information. — PG p. 85

```bash
$ git ls-remote origin
a9c45e4d965661975eab9eaac5d611a99ec2def9	HEAD
92629d44f5ba5df8201538e0b594e1543a80621f	refs/heads/feature
a9c45e4d965661975eab9eaac5d611a99ec2def9	refs/heads/main
```

`ls-remote` is the exception to everything else in this lesson: it **asks the server** and prints what is there
right now, without writing anything locally. That makes it the honest way to answer "does the remote actually
have my tag/branch?" — the question L10 §3.4's unpushed-tag trap creates.

The normal way is cheaper, because it reads what your last fetch recorded:

> Nevertheless, a more common way is to take advantage of remote-tracking branches. — PG p. 85

## 2. The definition, in three sentences

> Remote-tracking branches are references to the state of remote branches. They're local references that you
> can't move; Git moves them for you whenever you do any network communication, to make sure they accurately
> represent the state of the remote repository. Think of them as bookmarks, to remind you where the branches in
> your remote repositories were the last time you connected to them. — PG p. 86

Read those three sentences as three rules:

1. **They are a record, not a live view.** `origin/main` means "where `main` was on `origin` when I last
   fetched", not "where it is now".
2. **You do not move them.** A commit on your local `main` moves `main`; only a fetch moves `origin/main`.
3. **The name is a path.** "Remote-tracking branch names take the form `<remote>/<branch>`" (p. 86), which is
   why `origin/main` is not a branch called "origin/main" but `refs/remotes/origin/main` — one namespace over
   from L11's `refs/heads/`.

```bash
$ git show-ref | grep remotes
a9c45e4d965661975eab9eaac5d611a99ec2def9 refs/remotes/origin/HEAD
92629d44f5ba5df8201538e0b594e1543a80621f refs/remotes/origin/feature
a9c45e4d965661975eab9eaac5d611a99ec2def9 refs/remotes/origin/main
```

Four namespaces now: `refs/heads` (local branches, L11), `refs/tags` (L10), `refs/remotes` (here), and `HEAD`.
The whole of Git's naming is those four plus the objects they point at.

## 3. What a clone creates

> If you clone from this, Git's `clone` command automatically names it `origin` for you, pulls down all its
> data, creates a pointer to where its `master` branch is, and names it `origin/master` locally. Git also gives
> you your own local `master` branch starting at the same place — PG p. 86

```bash
$ git branch --all
* main
  remotes/origin/HEAD -> origin/main
  remotes/origin/feature
  remotes/origin/main
$ git branch -r
  origin/HEAD -> origin/main
  origin/feature
  origin/main
```

Two things surprise newcomers, and LG asks both as explicit questions: "What is the `origin/HEAD` pointer? Why
is there no local `feature` branch in the new `friend-rainbow` local repository?" (LG p. 232). The answers:

- **`origin/HEAD`** is the remote's idea of its default branch, recorded so tools can say "the branch you get
  when you clone".
- **Only one local branch exists** because a clone checks out one branch. But every remote branch gets a
  remote-tracking ref: "when you clone a repository the `git clone` command will create remote-tracking
  branches for all the branches curr[ently on the remote]" (LG p. 233).

That asymmetry is the lesson's core: *n remote branches → n remote-tracking refs, but only one local branch.*
You create the others on demand, and Git makes it one word:

```bash
$ git switch feature
Switched to a new branch 'feature'
branch 'feature' set up to track 'origin/feature'.
```

LG's transcript is the same shape — `branch 'feature' set up to track 'origin/feature'.` (p. 234) — and PG
explains the mechanism: "This is a common enough operation that Git provides the `--track` shorthand"
`git checkout --track origin/serverfix` → `Branch serverfix set up to track remote branch serverfix from
origin.` (p. 93), plus the shortcut where the names match: "`$ git checkout serverfix` / `Branch serverfix set
up to track remote branch serverfix from origin.`" (p. 93).

The long form is still worth knowing, because it is what you use when the names differ:

```bash
$ git checkout -b fix-a-typo origin/feature
Switched to a new branch 'fix-a-typo'
branch 'fix-a-typo' set up to track 'origin/feature'.
```

## 4. Tracking branches and `-vv`

> "tracking branch" (and the branch it tracks is called an "upstream branch"). Tracking branches are local
> branches that have a direct relationship to a remote branch. If you're on a tracking branch and type
> `git pull`, Git automatically knows which server to fetch from and which branch to merge in. — PG p. 93

This is why L13 §4's `git branch -u` mattered: an upstream is what makes `git push` and `git pull` argument-free
(LG p. 286 in that lesson). PG's diagnostic is the one to memorise:

> If you want to see what tracking branches you have set up, you can use the `-vv` option to `git branch`. This
> will list out your local branches with more information including what each branch is tracking and if your
> local branch is ahead, behind or both. — PG p. 94

```bash
$ git branch -vv
* feature 92629d4 [origin/feature] yellow
  main    a9c45e4 [origin/main: behind 1] red
```

and his reading of a busier example is the model: `iss53` is "ahead by two, meaning that we have two commits
locally that are not pushed"; `serverfix` is "ahead by three and behind by one, meaning that there is one
commit on the server we haven't merged in yet and three commits locally that we haven't pushed"; and `testing`
"is not tracking any remote branch" (p. 94). The caveat is the important half:

> It's important to note that these numbers are only since the last time you fetched from each server. This
> command does not reach out to the servers — PG p. 94

So a repository that has not fetched in a week can show `up to date` and be wrong. `git fetch` is what makes
the bookmarks true.

## 5. Fetch moves only the bookmarks

```bash
$ git log --oneline -1 main
a9c45e4 red
$ git log --oneline -1 origin/main
a9c45e4 red
$ git fetch
From /tmp/vc/rt/origin
   a9c45e4..6c5a2f3  main       -> origin/main
$ git log --oneline -1 main
a9c45e4 red
$ git log --oneline -1 origin/main
6c5a2f3 orange
```

That pair of pairs is the whole idea. PG describes the same mechanics: as long as you stay out of contact,
"your `origin/master` pointer doesn't move" (p. 87), and then `git fetch origin` "fetches any data from it that
you don't yet have, and updates your local database, moving your `origin/master` pointer to its new, more
up-to-date position" (p. 88). The two-line fetch output names exactly the ref that moved, which is why reading
it is worth the second it takes: `a9c45e4..6c5a2f3  main -> origin/main`.

After that, `main` is *behind* `origin/main`, which is what `-vv` reports and what L11's `git log --all` would
show. Merging `origin/main` into `main` is L13's three-way merge; `git pull` is fetch plus that merge (L10
§2.2, L13 §4).

## 6. Several remotes, and what the names mean

PG's `teamone` example is the cleanest explanation of why the remote name is part of the ref:

> Because that server has a subset of the data your `origin` server has right now, Git fetches no data but sets
> a remote-tracking branch called `teamone/master` to point to the commit that `teamone` has as its `master`
> branch. — PG p. 90

Nothing is fetched — the objects are already there — but a new ref is written, because the *name* is what
distinguishes "my team's `master`" from "the origin `master`". Two remotes, two bookmarks, one object store.
That is also why `git branch -vv` can show `[teamone/server-fix-good: ahead 3, behind 1]` (p. 94): a local
branch can track a branch on any remote.

## 7. Pushing a branch, and the refspec behind it

> When you want to share a branch with the world, you need to push it up to a remote to which you have write
> access. Your local branches aren't automatically synchronized to the remotes you write to — you have to
> explicitly push the branches you want to share. — PG p. 91

```bash
$ git push origin fix-a-typo:awesomebranch
To /tmp/vc/rt/origin.git
 * [new branch]      fix-a-typo -> awesomebranch
```

That is PG's alternative form, and his explanation of both is exact: `git push origin serverfix` "is a bit of a
shortcut. Git automatically expands the `serverfix` branchname out to
`refs/heads/serverfix:refs/heads/serverfix`" (p. 91), and `serverfix:awesomebranch` means "push your local
`serverfix` branch to the `awesomebranch` branch on the remote project" (p. 92). The colon form is the refspec,
and the reason L10's tag deletion worked is visible here: empty left side, delete the right side.

PG's note that follows the push is a security habit, not trivia: over HTTPS the server "will ask you for your
username and password", and `git config --global credential.helper cache` avoids retyping it (p. 92). This
course runs against local bare repositories, so no credential is involved — which is one more reason the demos
are safe to copy.

## 8. Deleting, and why the bookmark outlives the branch

```bash
$ git push origin --delete feature
To /tmp/vc/rt/origin.git
 - [deleted]         feature
```

In the other clone, nothing has changed yet:

```bash
$ git branch -r
  origin/HEAD -> origin/main
  origin/feature
  origin/main
$ git fetch --prune
From /tmp/vc/rt/origin
 - [deleted]         (none)     -> origin/feature
$ git branch -r
  origin/HEAD -> origin/main
  origin/main
```

This is the single most common "Git is showing me something that does not exist" complaint, and both books
point at it: LG's note says deleting a remote branch on the hosting website "will not delete the remote-tracking
branch" (p. 238), and her Follow Along shows the good case — `git push origin -d feature` "deleted the remote
`feature` branch and the `origin/feature` remote-tracking branch" *in the repository that ran it* (p. 240).
Every other clone keeps the stale ref until it prunes.

Two ways to prune: `git fetch --prune` (shown above), or `git remote prune origin`. The distinction PG makes on
p. 54, `stale (use 'git remote prune' to remove)`, is exactly this. And note the asymmetry: the local `feature`
branch in the other clone is untouched — deleting remote branches never deletes local ones.

## 9. Limits and failure modes

- **`origin/main` is a memory, not a monitor** (PG p. 86). Only fetch updates it; a stale clone lies politely.
- **`-vv` counts are since the last fetch** (PG p. 94) and the command does not touch the network.
- **A clone creates one local branch and many remote-tracking refs** (PG p. 86; LG p. 233); the rest are one
  `git switch <name>` away when the names match.
- **Deleting a remote branch leaves stale tracking refs everywhere else** (LG p. 238) until `--prune`.
- **`git push` does not push all branches** (PG p. 91); with no upstream and no refspec it may push nothing or
  the wrong thing, which is why `-u` exists.
- **`ls-remote` is the only command here that asks the server** — use it when the answer must be true now.
- **Pushing a local branch with the same name as a deleted remote branch recreates it**; there is no tombstone.

## 10. Check yourself

1. What is `origin/main`, and who is allowed to move it?
2. You commit on `main` and `git log origin/main` does not show your commit. Why not?
3. After a clone, how many local branches and how many remote-tracking branches exist, and why the difference?
4. What does `origin/HEAD` point at?
5. What does `[origin/main: ahead 3, behind 1]` tell you, and what is it relative to?
6. A colleague deleted a branch on the server. Why does `git branch -r` still list it, and what fixes it?
7. What is the difference between `git ls-remote origin` and `git branch -r`?

### Answers

1. A local record of where `origin`'s `main` was at the last fetch; Git moves it during network operations
   (PG p. 86).
2. Because `origin/main` only moves on fetch, and you have not fetched (PG p. 87–88).
3. One local branch and one remote-tracking ref per remote branch, plus `origin/HEAD` (PG p. 86; LG p. 233).
4. The remote's default branch (LG p. 230).
5. You have three unpushed commits and one unfetched/unmerged commit, counted since your last fetch (PG p. 94).
6. Your remote-tracking ref is stale; `git fetch --prune` or `git remote prune origin` removes it (LG p. 238;
   PG p. 54).
7. `ls-remote` asks the server and writes nothing; `branch -r` prints your local bookmarks (PG p. 85–86).

## 11. Exercises

1. **Watch a bookmark move.** Clone twice, commit in one and push, then in the other compare
   `git log --oneline -1 main` and `-1 origin/main` before and after `git fetch`.
2. **Count the branches.** After a clone, list `git branch`, `git branch -r`, and `git show-ref | grep remotes`.
   Explain why the counts differ, then create the missing local branches with `git switch`.
3. **Break the shortcut.** Clone a repository with two branches whose names collide on different remotes; try
   `git switch <name>` and read the ambiguity, then use the long `-b <local> <remote>/<branch>` form.
4. **Stale by design.** Delete a branch on the server from one clone, then in another run `git branch -r`,
   `git remote show origin`, and `git fetch --prune`. Note which of the three reported the truth first.
5. **Push under another name.** Push a local branch to a differently named remote branch with the colon form,
   confirm with `git ls-remote --heads origin`, then delete it both ends.

## 12. Connections

- **L10** is the command surface (`remote`, `fetch`, `pull`, `push`, `remote show`); this is the model.
- **L11**'s `refs/heads` and `HEAD` are the local counterparts of `refs/remotes` and `origin/HEAD`.
- **L13** is merging `origin/main` into `main`; **L17** is rebasing onto it instead.
- **L15**'s `git branch -vv` and rename/delete hygiene are the same refs seen from the branch-management side.
- **L23 and L28** are protocols, refspecs and fetch internals — the machinery at `git show-ref` level.
- **L38** is the reflog for local refs; remote-tracking refs have their own history via `git reflog show
  origin/main`.

## 13. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Branching and merging locally involves no server communication | PG p. 85 | "there is no communication with the server" |
| Remote references include branches and tags | PG p. 85 | "Remote references are references (pointers) in your remote repositories, including branches, tags, and so on." |
| ls-remote lists a remote's references | PG p. 85 | "You can get a full list of remote references explicitly with git ls-remote <remote>" |
| remote show gives branches plus more information | PG p. 85 | "or git remote show <remote> for remote branches as well as more information" |
| Remote-tracking branches record the state of remote branches | PG p. 86 | "Remote-tracking branches are references to the state of remote branches." |
| They are local refs you cannot move yourself | PG p. 86 | "They're local references that you can't move" |
| Git moves them on network communication | PG p. 86 | "Git moves them for you whenever you do any network communication" |
| Think of them as bookmarks | PG p. 86 | "Think of them as bookmarks" |
| Their names take the form remote/branch | PG p. 86 | "Remote-tracking branch names take the form <remote>/<branch>." |
| A clone names the remote origin and records origin/master | PG p. 86 | "creates a pointer to where its master branch is, and names it origin/master locally" |
| The remote-tracking pointer does not move while you are disconnected | PG p. 87 | "your origin/master pointer doesn't move" |
| fetch updates the remote-tracking pointer | PG p. 88 | "moving your origin/master pointer to its new, more up-to-date position" |
| A second remote produces its own remote-tracking branch | PG p. 90 | "sets a remote-tracking branch called teamone/master" |
| Pushing a branch must be explicit | PG p. 91 | "Your local branches aren't automatically synchronized to the remotes you write to" |
| Pushing a branch creates it on the remote | PG p. 91 | "* [new branch] serverfix -> serverfix" |
| A bare branch name expands to a refspec pair | PG p. 91 | "Git automatically expands the serverfix branchname out to refs/heads/serverfix:refs/heads/serverfix" |
| A colon lets you push under a different name | PG p. 92 | "git push origin serverfix:awesomebranch" |
| HTTPS pushes may prompt for credentials | PG p. 92 | "the Git server will ask you for your username and password for authentication" |
| A credential helper caches the password | PG p. 92 | "git config --global credential.helper cache" |
| A tracking branch has an upstream branch | PG p. 93 | "the branch it tracks is called an "upstream branch"" |
| Tracking lets pull work without arguments | PG p. 93 | "Git automatically knows which server to fetch from and which branch to merge in" |
| --track creates a tracking branch from a remote ref | PG p. 93 | "Branch serverfix set up to track remote branch serverfix from origin." |
| A matching branch name is created automatically on checkout | PG p. 93 | "Git will create a tracking branch for you" |
| -vv shows what each branch tracks and by how much | PG p. 94 | "including what each branch is tracking and if your local branch is ahead, behind or both" |
| Ahead means commits not yet pushed | PG p. 94 | "we have two commits locally that are not pushed to the server" |
| A branch with no bracket tracks nothing | PG p. 94 | "our testing branch is not tracking any remote branch" |
| The counts are only since the last fetch | PG p. 94 | "these numbers are only since the last time you fetched from each server" |
| Removing a remote branch can leave a stale ref | PG p. 54 | "stale (use "git remote prune" to remove)" |
| A clone raises two questions: origin/HEAD and the missing local branch | LG p. 232 | "Why is there no local feature branch in the new friend-rainbow local repository?" |
| An upstream makes push argument-free too | LG p. 286 | "you can also use other commands, such as git pull, without arguments" |
| A clone creates remote-tracking refs for every remote branch | LG p. 233 | "the git clone command will create remote-tracking branches for all the branches curr" |
| Switching to a remote name creates a tracking local branch | LG p. 234 | "branch 'feature' set up to track 'origin/feature'." |
| origin/HEAD marks the remote's default branch | LG p. 230 | "a pointer called origin/HEAD that points to the origin/main remote-tracking bran" |
| Deleting a remote branch on the website leaves the tracking ref | LG p. 238 | "this will not delete the remote-tracking branch" |
| Pushing a delete removes the remote branch and the tracking ref | LG p. 240 | "you deleted the remote feature branch and the origin/feature remote-tracking branch" |
