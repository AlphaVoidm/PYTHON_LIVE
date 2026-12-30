# Remotes, tags and aliases: the rest of the day-to-day

Three topics that finish the working vocabulary: **remotes** (where shared copies live and how data
moves), **tags** (how releases are named), and **aliases** (how the command line becomes yours). PG groups
them at the end of the basics chapter, and the grouping is apt: none is conceptually new after L02, and
all three are things you will use weekly.

One page of this range finishes L09's topic, so it starts there.

## 1. The modern spelling of the dangerous discard (completing L09)

PG p. 50 belongs to this range by page but to L09 by topic: it is the `git restore` version of
"unmodifying a file". The status hint changes with the version —

```text
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
    modified: CONTRIBUTING.md
```

— and the command becomes `git restore CONTRIBUTING.md`, which PG immediately flags with the same warning
he gave the older form: "It's important to understand that `git restore <file>` is a dangerous command.
Any local changes you made to that file are gone — Git just replaced that file with the last staged or
committed version" (p. 50). Same operation, new name, same destruction. The naming is arguably worse,
because "restore" sounds protective; L09 §7's three tiers of recoverability are the thing to remember.

## 2. Remotes: what they are

> Remote repositories are versions of your project that are hosted on the Internet or network somewhere.
> You can have several of them, each of which generally is either read-only or read/write for you. — PG p. 50

Three clarifications that save confusion later:

1. **A remote is a name for a URL**, not a special kind of repository. `origin` is a shortname; the URL is
   stored in `.git/config` (L04 §1's `config` file, at the local level).
2. **"Remote" does not mean "elsewhere on the network".** PG's note: "It is entirely possible that you can
   be working with a 'remote' repository that is, in fact, on the same host you are" — the word means only
   that it is somewhere else, and "working with such a remote repository would still involve all the
   standard pushing, pulling and fetching operations" (p. 51).
3. **Several remotes are normal**, which is L01's distributed argument in practice.

Learning Git frames remotes the way most people first meet them: "Local repositories are found on a
computer, while remote repositories are hosted on a hosting service in the cloud" (LG p. 171), where a
hosting service is one of the "companies that provide hosting for projects using Git" (p. 171) — GitHub,
GitLab and Bitbucket being the three she names (p. 172). Both framings are true, and holding them together is
the point of PG's note above: the *cloud* is the usual case, the *same host* is the case that proves the
word "remote" describes a relationship rather than a location. LG's chapter 6 is otherwise about choosing a
host and set up HTTPS or SSH authentication, which is environment setup rather than Git semantics; this
course cites the definitions and leaves account setup to you.

Every demonstration below uses exactly that local case: bare repositories in a temporary directory stand
in for servers, because the commands are identical and the network is irrelevant to what they teach.

### 2.1 Listing, adding, inspecting

> To see which remote servers you have configured, you can run the git remote command. It lists the
> shortnames of each remote handle you've specified. If you've cloned your repository, you should at least
> see origin — that is the default name Git gives to the server you cloned from — PG p. 51

```bash
$ git remote
origin
$ git remote -v
origin	/tmp/vc/rem/origin.git (fetch)
origin	/tmp/vc/rem/origin.git (push)
```

`-v` is the useful form: "shows you the URLs that Git has stored for the shortname to be used when reading
and writing to that remote" (p. 51). Two lines per remote — one for `fetch`, one for `push` — because a
remote may have different URLs for reading and writing, and PG notes that a repository with several
collaborators simply lists them all (p. 51).

> To add a new remote Git repository as a shortname you can reference easily, run `git remote add
> <shortname> <url>` — PG p. 52

```bash
$ git remote add pb ../paul.git
$ git remote -v
origin	/tmp/vc/rem/origin.git (fetch)
origin	/tmp/vc/rem/origin.git (push)
pb	../paul.git (fetch)
pb	../paul.git (push)
```

and `git remote show <remote>` answers the questions `-v` cannot: what does Git think the remote's default
branch is, which local branches are wired to it, and how far behind are you?

```bash
$ git remote show origin
* remote origin
  Fetch URL: /tmp/vc/rem/origin.git
  Push  URL: /tmp/vc/rem/origin.git
  HEAD branch: main
  Remote branch:
    main tracked
  Local branch configured for 'git pull':
    main merges with remote main
  Local ref configured for 'git push':
    main pushes to main (local out of date)
```

PG's description of that output is the checklist to read it against: "It lists the URL for the remote
repository as well as the tracking branch information ... It also lists all the remote references it has
pulled down" (p. 54). On a busier repository the same command also reports remote branches you have not
fetched ("new (next fetch will store in remotes/origin)") and ones that were deleted on the server
("stale (use `git remote prune` to remove)") — both visible in his larger example on p. 54.

### 2.2 fetch, pull, push: three different amounts of trust

This is the part where the diagrams in L01 stop being abstract.

> The command goes out to that remote project and pulls down all the data from that remote project that you
> don't have yet. After you do this, you should have references to all the branches from that remote — PG p. 52

and the sentence that follows is the one people miss:

> It's important to note that the git fetch command only downloads the data to your local repository — it
> doesn't automatically merge it with any of your work or modify what you're currently working on. You have
> to merge it manually into your work when you're ready. — PG p. 53

`fetch` is safe: it writes objects and remote-tracking branches, and touches neither your working tree nor
your current branch. `pull` is fetch plus merge:

> If your current branch is set up to track a remote branch ... you can use the git pull command to
> automatically fetch and then merge that remote branch into your current branch. — PG p. 53

PG also records the configuration question that has bitten every team since 2.27: `git pull` warns until
you decide what a divergent pull should do, with `pull.rebase` set to `"false"` for "fast-forward if
possible, else create a merge commit", or `"true"` to rebase (p. 53 note). That choice is L17's subject;
what matters here is that the default is no longer silent.

`push` is the only one of the three that changes the remote, and PG states its precondition precisely:

> This command works only if you cloned from a server to which you have write access and if nobody has
> pushed in the meantime. If you and someone else clone at the same time and they push upstream and then
> you push upstream, your push will rightly be rejected. — PG p. 53

The rejection is worth seeing, because it is the normal state of collaboration rather than an error:

```bash
$ git push origin main
To /tmp/vc/rem/origin.git
 ! [rejected]        main -> main (fetch first)
error: failed to push some refs to '/tmp/vc/rem/origin.git'
hint: Updates were rejected because the remote contains work that you do
hint: not have locally. This is usually caused by another repository pushing
hint: to the same ref. You may want to first integrate the remote changes
```

"You'll have to fetch their work first and incorporate it into yours before you'll be allowed to push"
(PG p. 53). Everything the hint suggests is L12 and L16: fetch, inspect, integrate, push again. The
refusal itself is the safety mechanism that makes a shared branch meaningful.

### 2.3 Renaming and removing

```bash
$ git remote rename pb paul
$ git remote
origin
paul
```

and the consequence PG flags: "this changes all your remote-tracking branch names, too. What used to be
referenced at `pb/master` is now at `paul/master`" (p. 55). Removing is `git remote remove` (or `rm`), and
again the effects go wider than the name: "Once you delete the reference to a remote this way, all
remote-tracking branches and configuration settings associated with that remote are also deleted" (p. 55).
Neither command touches the remote itself — you are editing your own configuration.

## 3. Tags: naming a point in history

> Like most VCSs, Git has the ability to tag specific points in a repository's history as being important.
> Typically, people use this functionality to mark release points (v1.0, v2.0 and so on). — PG p. 55

### 3.1 Two kinds, and why the distinction matters

> Git supports two types of tags: lightweight and annotated.
> A lightweight tag is very much like a branch that doesn't change — it's just a pointer to a specific
> commit.
> Annotated tags, however, are stored as full objects in the Git database. They're checksummed; contain the
> tagger name, email, and date; have a tagging message; and can be signed and verified with GNU Privacy
> Guard (GPG). — PG p. 56

PG's recommendation follows from the difference: "It's generally recommended that you create annotated
tags so you can have all this information; but if you want a temporary tag ... lightweight tags are
available too" (p. 56). The choice is visible in `git show`:

```bash
$ git tag -a v1.0 -m "my version 1.0"
$ git tag v1.0-lw
$ git show v1.0
tag v1.0
Tagger: Ann Author <ann@example.com>
Date:   Wed Dec 30 12:36:01 2026 +0000

my version 1.0

commit b47002eb3ceca5a52279aacb87ba0e1fc5ba7f75
Author: Ann Author <ann@example.com>
...
$ git show v1.0-lw
commit b47002eb3ceca5a52279aacb87ba0e1fc5ba7f75
Author: Ann Author <ann@example.com>
Date:   Wed Dec 30 12:35:58 2026 +0000

    Third commit
```

The annotated tag has its own header — tagger, date, message — before the commit; the lightweight tag is
just the commit. That is the object-versus-pointer distinction from L02 §2, one level up: a lightweight
tag *is* a ref pointing at a commit, an annotated tag is a new object (with its own hash, signable) that
points at one.

Two mechanical points from PG: `-m` supplies the message and without it Git "launches your editor" (p. 56),
and creating a lightweight tag means supplying "any of the `-a`, `-s`, or `-m` options" — none of them
(p. 57).

### 3.2 Listing, and listing by pattern

`git tag` lists tags alphabetically, and "the order in which they are displayed has no real importance"
(p. 55). With a pattern, the `-l` flag becomes mandatory:

> If you want just the entire list of tags, running the command git tag implicitly assumes you want a
> listing ... If, however, you're supplying a wildcard pattern to match tag names, the use of -l or --list
> is mandatory. — PG p. 56

```bash
$ git tag -l "v1*"
v1.0
v1.0-lw
```

### 3.3 Tagging after the fact

The most useful tag fact for anyone who forgets releases: you can tag a commit you have already moved past,
by naming it.

> suppose you forgot to tag the project at v1.2, which was at the "Update rakefile" commit. You can add it
> after the fact. To tag that commit, you specify the commit checksum (or part of it) at the end of the
> command — PG p. 58

```bash
$ git tag -a v0.9 HEAD~1 -m "version 0.9"
$ git tag
v0.9
v1.0
v1.0-lw
```

`HEAD~1` is one of L29's revision spellings; the point here is that a tag can name any commit, not only
the current one, and short hashes are enough (L02 §4's addressing doing the work).

### 3.4 Sharing tags, and the surprise

> By default, the git push command doesn't transfer tags to remote servers. You will have to explicitly
> push tags to a shared server after you have created them. — PG p. 58

So a tag created locally is invisible to everyone until it is pushed:

```bash
$ git push origin v1.0
To /tmp/vc/rem/origin.git
 * [new tag]         v1.0 -> v1.0
$ git push origin --tags
To /tmp/vc/rem/origin.git
 * [new tag]         v0.9 -> v0.9
 * [new tag]         v1.0-lw -> v1.0-lw
```

`--tags` sends everything missing at once, and PG explains when that is not what you want: "`git push
<remote> --tags` will push both lightweight and annotated tags. There is currently no option to push only
lightweight tags, but if you use `git push <remote> --follow-tags` only annotated tags will be pushed"
(p. 59). For a release workflow, `--follow-tags` is usually the right default: annotated tags are the ones
you meant to publish.

### 3.5 Deleting, locally and remotely

`git tag -d <name>` deletes locally, and PG is explicit that this "does not remove the tag from any remote
servers" (p. 59). Two ways to delete remotely — the readable one, and the one you should understand anyway
because it generalises:

```bash
$ git tag -d v1.0-lw
Deleted tag 'v1.0-lw' (was b47002e)
$ git push origin --delete v1.0-lw
To /tmp/vc/rem/origin.git
 - [deleted]         v1.0-lw
```

PG's explanation of the odd form (`git push origin :refs/tags/<name>`) is the useful one: "read it as the
null value before the colon is being pushed to the remote tag name, effectively deleting it" (p. 59). A
push with an empty source deletes the destination — the same idea as `git push origin :branch` in L16.

### 3.6 Checking out a tag, and detached HEAD

Tags are for naming, not for working on — and this is where L11 begins to matter:

> If you want to view the versions of files a tag is pointing to, you can do a git checkout of that tag,
> although this puts your repository in "detached HEAD" state, which has some ill side effects — PG p. 60

```bash
$ git checkout v1.0
Note: switching to 'v1.0'.

You are in 'detached HEAD' state. You can look around, make experimental
changes and commit them, and you can discard any commits you make in this
state without impacting any branches by switching back to a branch.

If you want to create a new branch to retain commits you create, you may
do so (now or later) by using -c with the switch command. Example:

  git switch -c <new-branch-name>
```

PG spells out the danger: in this state, "if you make changes and then create a commit, the tag will stay
the same, but your new commit won't belong to any branch and will be unreachable, except by the exact
commit hash" (p. 60). His remedy is the one the message suggests — make a branch *at* the tag:

```bash
$ git switch -c version2 v1.0
Switched to a new branch 'version2'
```

with the honest caveat: "your version2 branch will be slightly different than your v2.0.0 tag since it will
move forward with your new changes" (p. 60). A branch moves; a tag does not.

## 4. Aliases

> Git doesn't automatically infer your command if you type it in partially. If you don't want to type the
> entire text of each of the Git commands, you can easily set up an alias for each command using git
> config. — PG p. 61

```bash
$ git config --global alias.st status
$ git config --global alias.unstage 'reset HEAD --'
$ git config --global alias.last 'log -1 HEAD'
$ git st --short
$ git last
commit b47002eb3ceca5a52279aacb87ba5...
```

Three things worth noticing:

1. **They are configuration, not a plugin system.** An alias is a `[alias]` section in your `.gitconfig`
   (L04 §1), which means it is per-user and easy to share with `git config`.
2. **An alias can add arguments.** PG's `unstage` example makes `git unstage fileA` equivalent to
   `git reset HEAD -- fileA` (p. 61) — including the `--` from L08 §5.4, which is what makes it safe.
   "This seems a bit clearer" is his justification (p. 61).
3. **`git last` shows why people bother**: one word instead of `log -1 HEAD` (p. 61).

PG also says the book will not use aliases "for clarity's sake" (p. 61), and this course follows — an alias
that hides a command is a bad way to learn one. Write them after you know what they abbreviate.

## 5. Limits and failure modes

- **`fetch` is safe, `pull` is not.** `pull` merges into your current branch, which can conflict; if you
  are unsure, fetch and look (L08) before integrating (L12).
- **A rejected push is normal.** It means the remote moved; fetch, integrate, push (PG p. 53).
- **`remote remove` deletes your remote-tracking branches and that remote's settings** (p. 55), not the
  server's data.
- **Tags are not pushed by default** (p. 58) — the single most common "where did my tag go?" question.
- **A deleted tag can be re-pushed by someone who still has it**, because deletion is local unless pushed
  (p. 59).
- **Detached HEAD is a state, not a corruption** (p. 60): look, experiment, but branch before committing
  anything you want to keep. L11 and L38 explain and rescue it.
- **Aliases do not exist for other people** unless they configure them; do not put them in documentation
  as if they were commands.

## 6. Check yourself

1. What does `origin` mean, and what does `git remote -v` add over `git remote`?
2. Distinguish `fetch`, `pull` and `push` in terms of what they change.
3. Why is a rejected push not an error to work around?
4. What is the difference between an annotated and a lightweight tag, and which does `git show` display
   differently?
5. You created `v2.0` and pushed your branch, but nobody sees the tag. Why?
6. What does `--follow-tags` push, and how does it differ from `--tags`?
7. You checked out a tag and committed before making a branch. What is the state called, and can the commit
   be lost?

### Answers

1. `origin` is the default shortname for the repository you cloned from (PG p. 51). `-v` shows the URLs used
   for fetch and push (p. 51).
2. `fetch` downloads objects and remote-tracking refs, changing nothing in your work (p. 53); `pull` is
   fetch plus merge into the current branch (p. 53); `push` updates the remote (p. 53).
3. It means the remote has commits you lack; the safe response is fetch and integrate, then push again
   (PG p. 53).
4. Lightweight is "just a pointer to a specific commit"; annotated is "stored as full objects" with tagger,
   date, message, and optional signature (PG p. 56). `git show` prints the tag header only for annotated
   tags (pp. 56–57).
5. Tags are not transferred by `git push` by default; they must be pushed explicitly (PG p. 58).
6. `--follow-tags` pushes only annotated tags (p. 59); `--tags` pushes both kinds (p. 59).
7. Detached HEAD (p. 60). The commit is reachable only by its hash, so it can be lost; L38's reflog is the
   rescue route.

## 7. Exercises

1. **Two clones, one bare remote.** Create a bare repository, clone it twice, commit in one, push, then
   fetch in the other and run `git remote show origin` before and after the fetch. Explain what changed.
2. **Break a push on purpose.** Commit in both clones, push from one, then try to push from the other.
   Copy the rejection message, then fetch and confirm the remote work is now local.
3. **Two tags, one release.** Tag the same commit with `-a` and without it, run `git show` on both, and
   write down which extra fields the annotated tag carries.
4. **Publish and unpublish.** Push one tag, then `--tags`, then delete the tag locally and remotely, and
   verify with `git ls-remote --tags origin` that the remote no longer has it.
5. **Detached HEAD, both ways.** Check out a tag, make a commit, note the warning; then `git switch -c`
   a branch at that tag and confirm the commit is now on a branch.

## 8. Connections

- **L01 §3.3** is the theory these commands implement: a remote is a peer, not a parent.
- **L11** explains `HEAD`, branches, and why detaching it matters.
- **L12 and L16** are what to do after a rejected push: integrate, then push, and understand what the remote
  knew.
- **L23 and L28** go under the hood: protocols, `refs/remotes`, and fetch/pull/push in depth.
- **L31** is signed tags, which is what the annotated-object design was built for.
- **L34** is where aliases become scripts and hooks, if you want more than a shortcut.

## 9. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| git restore discarding is dangerous and irreversible | PG p. 50 | "It's important to understand that git restore <file> is a dangerous command" |
| Discarding replaces the file with the staged or committed version | PG p. 50 | "Git just replaced that file with the last staged or committed version" |
| Remotes are versions of the project hosted somewhere | PG p. 50 | "Remote repositories are versions of your project that are hosted on the Internet or network somewhere" |
| A remote may live on the same machine | PG p. 50 | "It is entirely possible that you can be working with a "remote" repository that is, in fact, on the same host you are" |
| Remote operations are the same regardless of location | PG p. 51 | "would still involve all the standard pushing, pulling and fetching operations as with any other remote" |
| git remote lists shortnames; origin is the clone default | PG p. 51 | "that is the default name Git gives to the server you cloned from" |
| -v shows the URLs used for fetch and push | PG p. 51 | "shows you the URLs that Git has stored for the shortname to be used when reading and writing to that remote" |
| git remote add takes a shortname and a URL | PG p. 52 | "To add a new remote Git repository as a shortname you can reference easily, run git remote add <shortname> <url>" |
| fetch downloads data the local repository lacks | PG p. 52 | "pulls down all the data from that remote project that you don't have yet" |
| fetch does not merge or modify your work | PG p. 53 | "it doesn't automatically merge it with any of your work or modify what you're currently working on" |
| pull is fetch plus merge into the current branch | PG p. 53 | "you can use the git pull command to automatically fetch and then merge that remote branch into your current branch" |
| pull warns until pull.rebase is set | PG p. 53 | "git pull will give a warning if the pull.rebase variable is not set" |
| push requires write access and an unmoved remote | PG p. 53 | "This command works only if you cloned from a server to which you have write access and if nobody has pushed in the meantime" |
| A push after someone else's push is rejected | PG p. 53 | "your push will rightly be rejected" |
| The remote's work must be fetched and incorporated first | PG p. 53 | "You'll have to fetch their work first and incorporate it into yours before you'll be allowed to push" |
| git remote show reports URL, tracking and remote refs | PG p. 54 | "It lists the URL for the remote repository as well as the tracking branch information" |
| Busy repositories show new and stale remote branches | PG p. 54 | "stale (use 'git remote prune' to remove)" |
| Renaming a remote renames its remote-tracking branches | PG p. 55 | "this changes all your remote-tracking branch names, too" |
| Removing a remote deletes its tracking branches and settings | PG p. 55 | "all remote-tracking branches and configuration settings associated with that remote are also deleted" |
| Tags mark important points such as releases | PG p. 55 | "Typically, people use this functionality to mark release points" |
| git tag lists tags alphabetically | PG p. 55 | "This command lists the tags in alphabetical order" |
| A wildcard pattern requires -l | PG p. 56 | "the use of -l or --list is mandatory" |
| Lightweight tags are pointers; annotated tags are objects | PG p. 56 | "A lightweight tag is very much like a branch that doesn't change — it's just a pointer to a specific commit" |
| Annotated tags carry tagger, date, message, signature | PG p. 56 | "They're checksummed; contain the tagger name, email, and date; have a tagging message; and can be signed and verified" |
| Annotated tags are the recommended default | PG p. 56 | "It's generally recommended that you create annotated tags" |
| Without -m, tag creation opens the editor | PG p. 56 | "If you don't specify a message for an annotated tag, Git launches your editor" |
| Lightweight tags are created without -a, -s or -m | PG p. 57 | "To create a lightweight tag, don't supply any of the -a, -s, or -m options" |
| show on a lightweight tag prints only the commit | PG p. 57 | "if you run git show on the tag, you don't see the extra tag information" |
| You can tag an older commit by naming it | PG p. 58 | "To tag that commit, you specify the commit checksum (or part of it) at the end of the command" |
| Tags are not pushed by default | PG p. 58 | "the git push command doesn't transfer tags to remote servers" |
| One tag or all tags can be pushed | PG p. 59 | "you can also use the --tags option to the git push command" |
| --tags pushes both kinds; --follow-tags pushes only annotated | PG p. 59 | "if you use git push <remote> --follow-tags only annotated tags will be pushed to the remote" |
| Deleting a tag locally leaves the remote copy | PG p. 59 | "this does not remove the tag from any remote servers" |
| An empty source in a push deletes the destination | PG p. 59 | "the null value before the colon is being pushed to the remote tag name, effectively deleting it" |
| Checking out a tag detaches HEAD | PG p. 60 | "this puts your repository in "detached HEAD" state" |
| Commits made while detached are unreachable except by hash | PG p. 60 | "your new commit won't belong to any branch and will be unreachable, except by the exact commit hash" |
| A branch at the tag is the way to work from a tag | PG p. 60 | "you will generally want to create a branch" |
| Local repositories live on a computer; remote ones on a hosting service | LG p. 171 | "Local repositories are found on a computer, while remote repositories are hosted on a hosting service in the cloud" |
| Hosting services are companies that host Git projects | LG p. 171 | "hosting services are companies that provide hosting for projects using Git" |
| The three main hosting services named are GitHub, GitLab and Bitbucket | LG p. 172 | "The three main hosting services are GitHub, GitLab, and Bitbucket." |
| Git does not infer partial command names | PG p. 61 | "Git doesn't automatically infer your command if you type it in partially" |
| Aliases are created with git config | PG p. 61 | "you can easily set up an alias for each command using git config" |
| An alias can carry arguments | PG p. 61 | "This makes the following two commands equivalent" |
