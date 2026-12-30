# Maintaining projects and managing contributions

L25 was the contributor's view. This lesson turns the repository around: work arrives at *you*, as patches,
branches or pull requests, and you decide what enters the mainline and in what shape.

> In addition to knowing how to contribute effectively to a project, you'll likely need to know how to maintain
> one. This can consist of accepting and applying patches generated via `format-patch` and emailed to you, or
> integrating changes in remote branches for repositories you've added as remotes to your project. (PG p. 150)

PG calls the role you are now playing "benevolent dictator or integration manager" (p. 150). This lesson is the
craft behind that title: intake, review, integration, release.

## 1. Topic branches are the maintainer's workbench

> When you're thinking of integrating new work, it's generally a good idea to try it out in a topic branch — a
> temporary branch specifically made to try out that new work. This way, it's easy to tweak a patch individually
> and leave it if it's not working until you have time to come back to it. (PG p. 151)

```bash
$ git branch sc/ruby_client master
$ git checkout -b sc/ruby_client master       # or create and switch in one go
```

The naming convention is worth copying: "The maintainer of the Git project tends to namespace these branches as
well — such as `sc/ruby_client`, where `sc` is short for the person who contributed the work" (p. 151). A
namespaced branch answers "whose work is this and what is it about?" in one string, and it is the one piece of
your repository you can delete without consequence when the answer becomes no.

## 2. Intake by patch

> There are two ways to apply an emailed patch: with `git apply` or with `git am`. (PG p. 151)

**`git apply`** is the dumb, safe one: it patches the working tree and never commits.

> It's almost identical to running a `patch -p1` command to apply the patch, although it's more paranoid and
> accepts fewer fuzzy matches than `patch`. (p. 151)

Its most useful form is the dry run, and PG shows the failure:

```bash
$ git apply --check 0001-see-if-this-helps-the-gem.patch
error: patch failed: ticgit.gemspec:1
error: ticgit.gemspec: patch does not apply
```

> If there is no output, then the patch should apply cleanly. This command also exits with a non-zero status if
> the check fails, so you can use it in scripts if you want. (p. 152)

Reproduced against a patch built on a different base — silent success is the signal, and the exit code is 1:

```bash
$ git apply --check /tmp/vc/maint/0001-See-if-this-helps-the-gem.patch
(exit 1)
```

**`git am`** is the smart one, because the patch carries identity:

> If the contributor is a Git user and was good enough to use the `format-patch` command to generate their patch,
> then your job is easier because the patch contains author information and a commit message for you. If you can,
> encourage your contributors to use `format-patch` instead of `diff` to generate patches for you. (p. 152)

> the command is named `am` as it is used to "apply a series of patches from a mailbox" (p. 152)

Applied cleanly, the result distinguishes two people:

```bash
$ git am 0001-Document-how-to-run-the-tests.patch
Applying: Document how to run the tests
$ git log --pretty=fuller -1
commit f95d1f97...
Author:     Jessica Smith <jessica@example.com>
AuthorDate: Wed Dec 30 13:37:40 2026 +0000
Commit:     Scott Chacon <scott@example.com>
CommitDate: Wed Dec 30 13:37:40 2026 +0000

    Document how to run the tests
```

> The Commit information indicates the person who applied the patch and the time it was applied. The Author
> information is the individual who originally created the patch and when it was originally created. (p. 153)

This is the mechanism behind attributions you have seen in real projects: the patch author keeps the credit, the
maintainer keeps the responsibility. `format-patch` plus `am` is the only common workflow that preserves both.

### When it does not apply

```bash
$ git am 0001-See-if-this-helps-the-gem.patch
error: patch failed: ticgit.gemspec:1
error: ticgit.gemspec: patch does not apply
Applying: See if this helps the gem
Patch failed at 0001 See if this helps the gem
When you have resolved this problem, run "git am --continue".
If you prefer to skip this patch, run "git am --skip" instead.
To restore the original branch and stop patching, run "git am --abort".
```

> This command puts conflict markers in any files it has issues with, much like a conflicted merge or rebase
> operation. You solve this issue much the same way — edit the file to resolve the conflict, stage the new file,
> and then run `git am --resolved` to continue to the next patch. (p. 153)

Note the drift: PG's transcript says `git am --resolved`; current Git says `--continue` (the old name still
works). The recovery shape is identical, and L19 walked through the abort/retry discipline.

Then `-3`, which PG explains precisely:

> you can pass a `-3` option to it, which makes Git attempt a three-way merge. This option isn't on by default
> because it doesn't work if the commit the patch says it was based on isn't in your repository. (p. 153)

```bash
$ git am -3 /tmp/vc/maint/0001-See-if-this-helps-the-gem.patch
Applying: See if this helps the gem
Using index info to reconstruct a base tree...
M       ticgit.gemspec
Falling back to patching base and 3-way merge...
Auto-merging ticgit.gemspec
CONFLICT (content): Merge conflict in ticgit.gemspec
```

Two lessons in one transcript. The mechanism is real — "Using index info to reconstruct a base tree" is Git
rebuilding the patch's parent from the blob ids in the diff — and the *result* depends on the data: here both
sides had edited the same line, so the three-way merge conflicted. PG's example succeeded instead, "Since the
`-3` option was used the patch applied cleanly" (p. 154), because his patch touched lines only one side had
changed.

For a series, `-i` stops at each patch:

```bash
$ git am -3 -i mbox
Apply? [y]es/[n]o/[e]dit/[v]iew patch/[a]ccept all
```

> This is nice if you have a number of patches saved, because you can view the patch first if you don't remember
> what it is, or not apply the patch if you've already done so. (p. 154)

## 3. Intake by remote branch

The other channel needs no patch at all:

> If your contribution came from a Git user who set up their own repository, pushed a number of changes into it,
> and then sent you the URL to the repository and the name of the remote branch the changes are in, you can add
> them as a remote and do merges locally. (p. 154)

```bash
$ git remote add jessica https://github.com/jessica/myproject.git
$ git fetch jessica
$ git checkout -b rubyclient jessica/ruby-client
```

That `checkout -b <local> <remote>/<branch>` form is how a maintainer puts someone else's branch on the bench —
and it is exactly what L24 §3's integration-manager steps 5 and 6 were doing by hand.

> The other advantage of this approach is that you get the history of the commits as well. Although you may have
> legitimate merge issues, you know where in your history their work is based; a proper three-way merge is the
> default rather than having to supply a `-3` and hope the patch was generated off a public commit to which you
> have access. (p. 155)

For a one-off contribution from a stranger, skip the remote:

```bash
$ git pull https://github.com/onetimeguy/project
 * branch            HEAD       -> FETCH_HEAD
```

> This does a one-time pull and doesn't save the URL as a remote reference. (p. 155)

## 4. Reviewing what you are about to introduce

Before merging, answer one question precisely: *what will this branch add?* The commit list first:

```bash
$ git log contrib --not main
8c4502a See if this helps the gem
071d721 Update gemspec to hopefully work better
```

> You can exclude commits in the master branch by adding the `--not` option before the branch name. This does the
> same thing as the `master..contrib` format that we used earlier. (p. 155)

Then the diff — and here PG warns about the trap that bites every new maintainer:

> This command gives you a diff, but it may be misleading. If your `master` branch has moved forward since you
> created the topic branch from it, then you'll get seemingly strange results. This happens because Git directly
> compares the snapshots of the last commit of the topic branch you're on and the snapshot of the last commit on
> the `master` branch. (p. 156)

Watched happening, with `main` advanced by one commit the contributor never saw:

```bash
$ git diff --stat main..contrib
 README.md      | 2 ++
 ticgit.gemspec | 1 -
 2 files changed, 2 insertions(+), 1 deletion(-)
$ git diff --stat main...contrib
 README.md | 2 ++
 1 file changed, 2 insertions(+)
```

The two-dot form claims the merge will *delete* the `mainline` line from `ticgit.gemspec` — the maintainer's own
change, presented as the contributor's subtraction. It is the snapshot comparison of L22's `git diff`, not a
statement about the contribution:

> a direct comparison of the snapshots will look like the topic branch is going to remove that line. (p. 156)

> What you really want to see are the changes added to the topic branch — the work you'll introduce if you merge
> this branch with master. You do that by having Git compare the last commit on your topic branch with the first
> common ancestor it has with the master branch. (p. 156)

Which is what three dots mean in `git diff`:

```bash
$ git merge-base contrib main
0fac9aa19e0da0b68c45191e9b4bcba7b4da5a0e
$ git diff $(git merge-base contrib main)     # the long way
$ git diff main...contrib                      # the shorthand
```

> This command shows you only the work your current topic branch has introduced since its common ancestor with
> `master`. That is a very useful syntax to remember. (p. 156)

L21 introduced `...` for merge review; this is the same operator on the intake side, and it is the single most
useful command in this lesson.

## 5. Integration: which shape does the mainline take?

Four strategies, in increasing order of ceremony.

**Merge each topic branch.**

> you merge it into your master branch, delete that just-merged topic branch, and repeat. (p. 157)

**Two-phase: `master` and `develop`.**

> you have two long-running branches, `master` and `develop`, in which you determine that `master` is updated
> only when a very stable release is cut and all new code is integrated into the `develop` branch. (p. 157)

Topic branches merge into `develop`; at release time you "fast-forward master to wherever the now-stable develop
branch is" (p. 157). The payoff is for the people cloning you:

> they can either check out `master` to build the latest stable version and keep up to date on that easily, or
> they can check out `develop`, which is the more cutting-edge content. (p. 158)

**Git's own large-merging topology.** The project itself runs four long-lived branches:

> The Git project has four long-running branches: `master`, `next`, and `seen` (formerly 'pu' — proposed updates)
> for new work, and `maint` for maintenance backports. (p. 159)

> If they're safe, they're merged into `next`, and that branch is pushed up so everyone can try the topics
> integrated together. ... If the topics still need work, they're merged into `seen` instead. (p. 159)

The ordering is the insight: `master` is downstream of testing, so "master almost always moves forward, `next` is
rebased occasionally, and `seen` is rebased even more often" (p. 159). Integration branches that nobody depends on
can be rewritten freely; the branch people build from cannot.

**Rebase or cherry-pick.**

> Other maintainers prefer to rebase or cherry-pick contributed work on top of their `master` branch, rather than
> merging it in, to keep a mostly linear history. (p. 160)

> A cherry-pick in Git is like a rebase for a single commit. (p. 160)

```bash
$ git cherry-pick 071d721
[main 66de3bb] Update gemspec to hopefully work better
 Date: Wed Dec 30 13:37:26 2026 +0000
 1 file changed, 1 insertion(+)
```

PG's transcript prints `Finished one cherry-pick.` and `[master]: created a0a41a9:`; modern Git prints a
`[branch sha]` line and keeps the author date while changing the commit id — which is exactly PG's explanation:
"you get a new commit SHA-1 value, because the date applied is different" (p. 161). Note the consequence he then
uses: "Now you can remove your topic branch and drop the commits you didn't want to pull in" (p. 161).

The choice between these four is a policy decision, not a technical one. Linear history reads better and loses
the record of integration; merge commits preserve the record and clutter the graph. What matters is that the
project picks one and says so.

**Rerere, if you do a lot of this.**

> Rerere stands for "reuse recorded resolution" — it's a way of shortcutting manual conflict resolution. When
> rerere is enabled, Git will keep a set of pre- and post-images from successful merges, and if it notices that
> there's a conflict that looks exactly like one you've already fixed, it'll just use the fix from last time. (p. 162)

```bash
$ git config --global rerere.enabled true
```

It matters most to maintainers precisely because of §6's long-running branches: rebasing `next` and `seen`
repeatedly hits the same conflicts, and "reuse recorded resolution" turns the tenth resolution into zero work.
L21 mentioned `rerere` in passing; this is where it earns its keep.

## 6. Cutting a release

**Tag it, ideally signed.**

> When you've decided to cut a release, you'll probably want to assign a tag so you can re-create that release at
> any point going forward. (p. 162)

```bash
$ git tag -s v1.5 -m 'my signed 1.5 tag'
```

PG then solves a chicken-and-egg problem: a signed tag is only verifiable if people can obtain the key, so he
stores the *key itself* in the repository as a blob and tags it (p. 163):

```bash
$ gpg -a --export F721C45A | git hash-object -w --stdin
659ef797d181633c87ec71ac3f9ba29fe5775b92
$ git tag -a maintainer-pgp-pub 659ef797d181633c87ec71ac3f9ba29fe5775b92
$ git push --tags
```

and the consumer side:

```bash
$ git show maintainer-pgp-pub | gpg --import
```

That is `hash-object` (L36's plumbing) used for trust distribution rather than code — a neat demonstration that
the object database does not care what a blob contains.

**Name the build.** Git has no monotonic build numbers, so it computes a name from the graph:

> you can run `git describe` on that commit. In response, Git generates a string consisting of the name of the
> most recent tag earlier than that commit, followed by the number of commits since that tag, followed finally by
> a partial SHA-1 value of the commit being described (prefixed with the letter "g" meaning Git). (p. 163)

```bash
$ git describe main
v1.0.1-2-g66de3bb
$ git tag -a v1.1.0 -m "release 1.1.0"
$ git describe main
v1.1.0
$ git commit -qam "Another fix"
$ git describe main
v1.1.0-1-gce8caba
```

Read the middle field aloud: `v1.0.1-2-g…` is "two commits after v1.0.1". That is the version string of a
development build, and it is why `git --version` on a build from source looks like this (p. 163).

**Package it.**

> One of the things you'll want to do is create an archive of the latest snapshot of your code for those poor
> souls who don't use Git. The command to do this is `git archive`. (p. 164)

```bash
$ git archive main --prefix='project/' | gzip > "$(git describe main).tar.gz"
$ tar tzf v1.1.0-1-gce8caba.tar.gz
project/
project/README.md
project/ticgit.gemspec
```

> You can also create a zip archive in much the same way, but by passing the `--format=zip` option (p. 164). Note
> what `--prefix` buys you: the tarball unpacks into a directory instead of spraying files into the current one.

**Announce it.**

> A nice way of quickly getting a sort of changelog of what has been added to your project since your last release
> or email is to use the `git shortlog` command. It summarizes all the commits in the range you give it. (p. 164)

```bash
$ git shortlog --no-merges main --not v1.0.1
Scott Chacon (3):
      Mainline change on main
      Update gemspec to hopefully work better
      Another fix
```

> You get a clean summary of all the commits since `v1.0.1`, grouped by author, that you can email to your list.
> (p. 164)

`shortlog` is the same range machinery as `--not` and `..`, formatted by author — which is why it belongs at the
end of a release rather than in a separate tool.

## 7. The maintainer's mechanics on a hosting service

LG's last steps of the pull-request process are yours as the person who merges. The merge commit is written by
the service:

```bash
$ git log -1 --pretty=full
commit f9f760eb...
Merge: f95d1f9 4db6556
Author: Scott Chacon <scott@example.com>

    Merge pull request #1 from gitlearningjourney/topic

    Adding the color pink
```

> The merge commit (M3) has a commit message and a description that were automatically generated by the hosting
> service. In the example in this book the commit message is `Merge pull request #1 from
> gitlearningjourney/topic` and the commit description is `Adding the color pink`, which was the title of the pull
> request you created. (LG p. 518)

> Each hosting service may have a slightly different template on which they base this default commit message.
> (LG p. 519)

This is worth knowing because the graph you inherit is full of these generated subjects, and they are the reason
`git log --no-merges` (L25) exists.

Then the cleanup. Delete the remote branch once it is merged:

> If the branch you have merged in a pull request is a topic branch, it is common to delete it after the pull
> request is merged because you can assume that the work on that branch has been completed. ... This keeps the
> remote repository organized and uncluttered by old branches. (LG p. 512)

```bash
$ git push origin --delete topic2
$ git branch -d topic
Deleted branch topic (was 4db6556).
```

And on every other clone, the deletion does not arrive by itself:

> the local `main` branches in both of the local repositories are now out of sync with the `main` branch in the
> remote repository. (LG p. 516)

> you used the `git fetch` command with the `-p` (which stands for "prune") option to delete any remote-tracking
> branches that correspond to remote branches that have been deleted in the remote repository. This time around
> you will use the `-p` option with the `git pull` command, and it will have the same effect. (LG p. 516)

```bash
$ git branch -r          # origin/topic2 is still listed
$ git pull -p
From /tmp/vc/maint/hub
 - [deleted]         (none)     -> origin/topic2
```

> `rainbow $ git pull -p` — `- [deleted] (none) -> origin/topic` (LG p. 517)

The `(none)` is the shape of a deletion: there is no new object to point at. Note also LG's observation that the
merge commit's two parents are "7c09136 (the rainbow commit) and 4c35a5c (the pink commit)" (p. 519) — after all
this plumbing, the merge is still just two parents, as in L11.

Finally the others sync:

```bash
$ git pull          # in the friend's clone
Updating 7c09136..2f833d6
Fast-forward
```

> Your friend updated their local `main` branch. (LG p. 524)

## 8. Limits and failure modes

- **`git apply` succeeds silently**; always run `--check` first when you care, and remember it never commits, so
  a failed experiment leaves a dirty tree rather than a bad commit.
- **`am` without `-3` is brittle** for anything built on a moved base; `-3` needs the base commit to exist locally
  (p. 153), so a patch against a release you never fetched still fails.
- **PG's transcripts are older than your Git**: `--resolved` → `--continue`, `Finished one cherry-pick.` →
  `[branch sha] ...`, `'recursive'` → `'ort'`.
- **Two-dot diffs lie about contributions** whenever the base moved (p. 156). Use `...` for review, `..` for
  "what landed".
- **Cherry-picking duplicates commits** with new ids (p. 161); the same change now exists twice in history, which
  is fine for a backport and confusing if you later merge the original branch.
- **Rewriting `next`/`seen` is safe because nobody builds from them**; rewriting `master` is not. Keep the
  distinction explicit or your automation will eventually get it wrong.
- **`describe` needs tags.** No reachable tag means no usable name, and two branches described at the same commit
  give the same string even though they mean different things.
- **`shortlog` groups by the author *string***, so the same person with two email addresses appears twice; a
  `.mailmap` is the fix.
- **Deleting a branch is not a rollback.** The commits remain reachable from `main` if they were merged; if they
  were not, the branch was the only reference (L38 is recovery).

## 9. Check yourself

1. Why namespace a topic branch `sc/ruby_client`?
2. Which of `git apply` and `git am` records the original author, and how do you see both author and committer?
3. What does `git apply --check` print on success, and what is its exit status on failure?
4. What does `-3` add to `am`, and when can it not help?
5. What does `git log contrib --not main` show, and what is its equivalent range syntax?
6. Explain the difference between `git diff main..contrib` and `git diff main...contrib`, and which one answers
   "what will this merge introduce?"
7. Name the two-phase branching model and where releases are cut from.
8. Which of Git's own four long-lived branches is rebased most often, and why is that safe?
9. What is `git describe` computing, part by part?
10. After a pull request is merged and the remote branch deleted, what command removes the stale
    remote-tracking ref, and what does its output look like?

### Answers

1. It records whose work it is and what it is about, so it can be recognised and discarded later (PG p. 151).
2. `git am` keeps the author from the patch; `git log --pretty=fuller` shows Author and Commit separately
   (p. 153).
3. Nothing on success; exit status 1 on failure (p. 152).
4. A three-way merge using the patch's base; it fails if that base commit is not in your repository (p. 153).
5. The commits on `contrib` that are not on `main`; equivalent to `main..contrib` (p. 155).
6. Two dots compare the two tips; three dots compare the topic tip against the merge base, so `...` shows only
   what the branch adds (p. 156).
7. `master` and `develop`; releases are made by fast-forwarding `master` to the stable `develop` (p. 157).
8. `seen`, then `next`; they are integration branches nobody builds from, so rewriting them is safe (p. 159).
9. The most recent tag before the commit, the number of commits since it, and `g` plus a partial SHA-1 (p. 163).
10. `git pull -p` (or `fetch -p`), which prints `- [deleted] (none) -> origin/topic` (LG p. 517).

## 10. Exercises

1. **Two intakes.** Take the same change twice — once as a `format-patch` file, once as a pushed branch — and
   integrate both. Compare what you learn about authorship in each case.
2. **Dry runs.** Write a patch against an old base, watch `git apply --check` fail, then watch `am -3` either
   succeed or conflict, and explain the difference from the blob ids in the patch.
3. **Review discipline.** Move `main` forward, then diff the topic branch with two dots and three dots. Write the
   two sentences a good review comment would use.
4. **Two-phase.** Build `master`/`develop`, merge three topic branches into `develop`, tag a release, fast-forward
   `master`, and run `git describe` on both branches.
5. **Release notes.** Produce a tarball with `git archive --prefix`, then a changelog with `git shortlog --no-merges`
   for the same range, and check that the commit sets match.
6. **Prune.** Delete a merged remote branch, then observe the stale remote-tracking branch in a second clone, and
   remove it with `pull -p`. Confirm with `git branch -r`.
7. **Cherry-pick a backport.** Cherry-pick one commit onto a maintenance branch, then `git describe` both
   branches and explain why the ids differ.

## 11. Connections

- **L08** is range syntax, which §4's `--not` and §6's `shortlog` range both use.
- **L11–L14** are merge mechanics; §5 is the policy layer on top of them.
- **L19** is `format-patch`/`am`/`apply` from the contributor's side; §2 is the receiving end.
- **L21** introduced `...` for merge review; §4 uses it to review contributions.
- **L22** is `git diff` as snapshot comparison, which is precisely why two dots mislead here.
- **L24** described the integration-manager workflow this lesson implements.
- **L25** is the contributor whose patch, branch or pull request arrives here.
- **L31** goes deeper on signed tags and verification.
- **L34** is hooks that enforce the policies §5 describes.
- **L36** is `hash-object`, which §6 uses to publish a signing key.

## 12. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Maintainers accept patches and integrate remotes | PG p. 150 | "This can consist of accepting and applying patches generated via format-patch and emailed to you, or integrating changes in remote branches" |
| The role is dictator or integration manager | PG p. 150 | "You'll learn how to be a benevolent dictator or integration manager" |
| Topic branches are temporary | PG p. 151 | "a temporary branch specifically made to try out that new work" |
| Unfinished patches can be parked | PG p. 151 | "it's easy to tweak a patch individually and leave it if it's not working" |
| Branches are namespaced by contributor | PG p. 151 | "such as sc/ruby_client, where sc is short for the person who contributed the work" |
| A topic branch starts from master | PG p. 151 | "git branch sc/ruby_client master" |
| checkout -b creates and switches | PG p. 151 | "you can use the checkout -b option" |
| Two ways to apply a patch | PG p. 151 | "There are two ways to apply an emailed patch: with git apply or with git am" |
| apply is stricter than patch | PG p. 151 | "although it's more paranoid and accepts fewer fuzzy matches than patch" |
| A failed check names the file | PG p. 152 | "error: ticgit.gemspec: patch does not apply" |
| The check exits non-zero | PG p. 152 | "This command also exits with a non-zero status if the check fails" |
| format-patch carries author and message | PG p. 152 | "then your job is easier because the patch contains author information and a commit message for you" |
| Prefer format-patch to diff | PG p. 152 | "encourage your contributors to use format-patch instead of diff" |
| am means apply from a mailbox | PG p. 152 | "the command is named am as it is used to "apply a series of patches from a mailbox"" |
| am reads mbox files | PG p. 152 | "git am is built to read an mbox file" |
| Commit records who applied it | PG p. 153 | "The Commit information indicates the person who applied the patch and the time it was applied" |
| Author records who wrote it | PG p. 153 | "The Author information is the individual who originally created the patch" |
| Failures are reported per patch | PG p. 153 | "Patch failed at 0001." |
| Conflict markers appear in files | PG p. 153 | "This command puts conflict markers in any files it has issues with" |
| am --resolved continues | PG p. 153 | "run git am --resolved to continue to the next patch" |
| -3 attempts a three-way merge | PG p. 153 | "which makes Git attempt a three-way merge" |
| -3 needs the base commit | PG p. 153 | "it doesn't work if the commit the patch says it was based on isn't in your repository" |
| -3 rebuilds the base tree | PG p. 154 | "Using index info to reconstruct a base tree" |
| Interactive am asks per patch | PG p. 154 | "Apply? [y]es/[n]o/[e]dit/[v]iew patch/[a]ccept all" |
| Interactive mode can view before applying | PG p. 154 | "you can view the patch first if you don't remember what it is" |
| Remotes are another intake channel | PG p. 154 | "you can add them as a remote and do merges locally" |
| Remote branches carry history | PG p. 155 | "The other advantage of this approach is that you get the history of the commits as well" |
| Three-way merging is the default here | PG p. 155 | "a proper three-way merge is the default" |
| A URL can be pulled once | PG p. 155 | "This does a one-time pull and doesn't save the URL as a remote reference" |
| --not excludes commits | PG p. 155 | "you can exclude commits in the master branch by adding the --not option" |
| --not equals the two-dot range | PG p. 155 | "This does the same thing as the master..contrib format" |
| A plain diff can mislead | PG p. 156 | "it may be misleading" |
| Two dots compare snapshots | PG p. 156 | "Git directly compares the snapshots of the last commit of the topic branch you're on" |
| The snapshot diff looks like a deletion | PG p. 156 | "a direct comparison of the snapshots will look like the topic branch is going to remove that line" |
| Diverged histories exaggerate it | PG p. 156 | "the diff will look like you're adding all the new stuff in your topic branch and removing everything unique to the master branch" |
| Three dots use the common ancestor | PG p. 156 | "Git provides another shorthand for doing the same thing: the triple-dot syntax" |
| The shorthand is diff master...contrib | PG p. 156 | "git diff master...contrib" |
| The shorthand shows only new work | PG p. 156 | "This command shows you only the work your current topic branch has introduced since its common ancestor with master" |
| Merging a topic then deleting it is the base case | PG p. 157 | "you merge it into your master branch, delete that just-merged topic branch, and repeat" |
| A two-phase cycle adds stability | PG p. 157 | "you might want to use a two-phase merge cycle" |
| master moves only at release | PG p. 157 | "master is updated only when a very stable release is cut" |
| Topic work lands in develop | PG p. 157 | "you merge it into develop" |
| Releases fast-forward master | PG p. 157 | "when you tag a release, you fast-forward master" |
| Cloners pick stable or cutting edge | PG p. 158 | "they can either check out master to build the latest stable version" |
| develop is the unstable side | PG p. 158 | "or they can check out develop, which is the more cutting-edge content" |
| An integrate branch can be added | PG p. 158 | "You can also extend this concept by having an integrate branch" |
| Git has four long-lived branches | PG p. 159 | "The Git project has four long-running branches: master, next, and seen" |
| maint carries backports | PG p. 159 | "maint for maintenance backports" |
| Safe topics go to next | PG p. 159 | "If they're safe, they're merged into next" |
| Unfinished topics go to seen | PG p. 159 | "If the topics still need work, they're merged into seen instead" |
| Integration branches get rewritten | PG p. 159 | "master almost always moves forward, next is rebased occasionally" |
| Merged topics are removed | PG p. 160 | "When a topic branch has finally been merged into master, it's removed from the repository" |
| The workflow vets contributions | PG p. 160 | "the maintainer has a structured workflow to help them vet new contributions" |
| Some maintainers rebase instead | PG p. 160 | "rather than merging it in, to keep a mostly linear history" |
| A cherry-pick is a one-commit rebase | PG p. 160 | "A cherry-pick in Git is like a rebase for a single commit" |
| Cherry-pick takes a commit id | PG p. 161 | "git cherry-pick e43a6" |
| The new commit has a new id | PG p. 161 | "you get a new commit SHA-1 value, because the date applied is different" |
| Unwanted commits can be dropped | PG p. 161 | "Now you can remove your topic branch and drop the commits you didn't want to pull in" |
| Rerere reuses conflict resolutions | PG p. 162 | "it'll just use the fix from last time" |
| Rerere is enabled by config | PG p. 162 | "The configuration setting is rerere.enabled" |
| Releases are tagged | PG p. 162 | "you'll probably want to assign a tag so you can re-create that release at any point" |
| Tags can be signed | PG p. 162 | "git tag -s v1.5 -m 'my signed 1.5 tag'" |
| A key can be written as a blob | PG p. 163 | "git hash-object -w --stdin" |
| A tag can point at the key blob | PG p. 163 | "you can create a tag that points directly to it" |
| Consumers import the key from the tag | PG p. 163 | "git show maintainer-pgp-pub | gpg --import" |
| describe is run on a commit | PG p. 163 | "you can run git describe on that commit" |
| describe composes tag, distance, sha | PG p. 163 | "the name of the most recent tag earlier than that commit, followed by the number of commits since that tag" |
| The output form is tag-distance-gsha | PG p. 163 | "v1.6.2-rc1-20-g8c5b85c" |
| archive builds a snapshot tarball | PG p. 164 | "The command to do this is git archive" |
| archive takes a prefix | PG p. 164 | "git archive master --prefix='project/' | gzip" |
| zip output is an option | PG p. 164 | "by passing the --format=zip option" |
| shortlog summarises a range | PG p. 164 | "It summarizes all the commits in the range you give it" |
| shortlog is run with a range | PG p. 164 | "git shortlog --no-merges master --not v1.0.1" |
| shortlog output is grouped by author | PG p. 164 | "grouped by author, that you can email to your list" |
| Hosted merges use non-fast-forward | LG p. 512 | "this merge is performed with the default non-fast-forward option" |
| The merged branch still exists at first | LG p. 512 | "the remote topic branch is still in the rainbow-remote repository" |
| Topic branches are deleted after merge | LG p. 512 | "it is common to delete it after the pull request is merged" |
| Deleting keeps the remote tidy | LG p. 512 | "This keeps the remote repository organized and uncluttered by old branches" |
| Clones fall out of sync | LG p. 516 | "the local main branches in both of the local repositories are now out of sync" |
| Prune removes stale tracking refs | LG p. 516 | "the -p (which stands for "prune") option" |
| pull accepts -p as well | LG p. 516 | "This time around you will use the -p option with the git pull command" |
| The deletion is reported | LG p. 517 | "- [deleted] (none) -> origin/topic" |
| Deleting a local merged branch is safe | LG p. 517 | "Deleted branch topic (was 4c35a5c)." |
| Hosted merges get generated messages | LG p. 518 | "were automatically generated by the hosting service" |
| The subject names the PR and source | LG p. 518 | "Merge pull request #1 from gitlearningjourney/topic" |
| The body is the PR title | LG p. 518 | "which was the title of the pull request you created" |
| Templates vary per service | LG p. 519 | "service may have a slightly different template on which they base this default commit message" |
| The merge commit has two parents | LG p. 519 | "The parents of the M3 merge commit are 7c09136 (the rainbow commit) and 4c35a5c (the pink commit)" |
| main ends on the merge commit | LG p. 522 | "the main branch points to the latest M3 merge commit" |
| Collaborators sync by pulling | LG p. 522 | "your friend will sync their local main branch" |
| The sync is a fast-forward | LG p. 523 | "Updating 7c09136..2f833d6" |
| The second clone is updated | LG p. 524 | "Your friend updated their local main branch." |
