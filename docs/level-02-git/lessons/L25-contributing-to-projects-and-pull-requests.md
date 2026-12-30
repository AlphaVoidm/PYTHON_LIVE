# Contributing to projects and pull requests

L24 described the topologies. This lesson is the inside of one: what a contributor actually does between
"there is a project" and "my change is in it" — and what a *pull request* really is, since it is the mechanism
most people meet first and understand last.

## 1. Before you submit anything: the commit

> Having a good guideline for creating commits and sticking to it makes working with Git and collaborating with
> others a lot easier. (PG p. 130)

PG's checklist, in the order he gives it.

**Whitespace.** "your submissions should not contain any whitespace errors. Git provides an easy way to check
for this — before you commit, run `git diff --check`, which identifies possible whitespace errors and lists them
for you" (p. 130):

```bash
$ git diff --check
othercolors.txt:4: trailing whitespace.
+Pink is not a color in the rainbow.
(exit 2)
```

Note the exit code: 2, not 0, which is why it drops straight into a pre-commit hook (L34).

**One change per commit.** "try to make each commit a logically separate changeset ... don't code for a whole
weekend on five different issues and then submit them all as one massive commit on Monday" (p. 130). The
remedy is the tool you already have: "use the staging area on Monday to split your work into at least one commit
per issue, with a useful message per commit", and, when the changes are in the same file, "try to use
`git add --patch` to partially stage files" (p. 130, L09). PG's justification is the one that makes review
possible: "The project snapshot at the tip of the branch is identical whether you do one commit or five, as long
as all the changes are added at some point, so try to make things easier on your fellow developers when they
have to review your changes" (p. 130).

**The message.** "Getting in the habit of creating quality commit messages makes using and collaborating with
Git a lot easier" (p. 130), and the format is precise:

> messages should start with a single line that's no more than about 50 characters and that describes the
> changeset concisely, followed by a blank line, followed by a more detailed explanation. (p. 131)

> Write your commit message in the imperative: "Fix bug" and not "Fixed bug" or "Fixes bug." (p. 131)

PG's template, which he credits to Tim Pope (p. 131):

```text
Capitalized, short (50 chars or less) summary

More detailed explanatory text, if necessary. Wrap it to about 72
characters or so. In some contexts, the first line is treated as the
subject of an email and the rest of the text as the body. The blank
line separating the summary from the body is critical (unless you omit
the body entirely); tools like rebase will confuse you if you run the
two together.
```

That warning is not decoration: `git rebase -i` (L18) builds its instruction sheet from the first line, and a
missing blank line hands it the whole paragraph.

If you want to see the target, PG suggests `git log --no-merges` on the Git project itself, "to see what a
nicely-formatted project-commit history looks like" (p. 131) — filtering out merges is the right move because
merge subjects are generated, not written.

## 2. Four situations, one skill

PG frames contribution as a branch of a small decision tree, and the variables are the ones from L24 §6: how
many contributors, which workflow, and whether you have commit access (p. 129).

| Situation | Your access | How your work travels |
| --- | --- | --- |
| Private small team | push to the shared repo | push, or fetch-merge-push |
| Private managed team | push to *branches*, not `main` | push a topic branch, integrators merge |
| Forked public project | no push access | fork, push to your fork, pull request |
| Public project over email | no push access | `format-patch`, email, maintainer `am`s it |

The constant across all four: **work happens on a topic branch, and integration happens somewhere else.**

## 3. Private small team: the fetch-merge-push loop

> The simplest setup you're likely to encounter is a private project with one or two other developers. (p. 131)

> the main difference is that merges happen client-side rather than on the server at commit time. (p. 132)

Two developers, two files, one rejection:

```bash
# John
$ git commit -am 'Remove invalid default value'
# Jessica
$ git commit -am 'Add reset task'
$ git push origin master
To jessica@githost:simplegit.git
   1edee6b..fbff5bc  master -> master
# John
$ git push origin master
To john@githost:simplegit.git
 ! [rejected]        master -> master (non-fast forward)
error: failed to push some refs to 'john@githost:simplegit.git'
```

PG reads the successful push line for you: "The basic format is `<oldref>..<newref> fromref → toref`, where
`oldref` means the old reference, `newref` means the new reference, `fromref` is the name of the local reference
being pushed, and `toref` is the name of the remote reference being updated" (p. 132). That is worth
internalizing, because it is the same shape as the ranges in §4 and in L08.

Why the rejection, if they touched different files?

> This is especially important to understand if you're used to Subversion, because you'll notice that the two
> developers didn't edit the same file. Although Subversion automatically does such a merge on the server if
> different files are edited, with Git, you must first merge the commits locally. (p. 133)

So the loop is fetch → inspect → merge → test → push:

```bash
$ git fetch origin
From john@githost:simplegit
 + 049d078...fbff5bc  master -> origin/master
$ git merge origin/master
Merge made by the 'recursive' strategy.
 TODO | 1 +
 1 files changed, 1 insertions(+), 0 deletions(-)
$ git push origin master
   fbff5bc..72bbc59  master -> master
```

PG adds a step that people skip: "John might want to test this new code to make sure none of Jessica's work
affects any of his — and, as long as everything seems fine, he can finally push" (p. 134). The merge is where
two people's assumptions meet; that is exactly where the tests earn their keep.

The `'recursive'` strategy name is period-accurate: modern Git prints `'ort'` (L14/L21). The mechanics are
unchanged.

### Reading the range before merging

Jessica, meanwhile, has three commits on `issue54` and wants to know what she is about to absorb:

```bash
$ git log --no-merges issue54..origin/main
commit 738ee87...
    Remove invalid default value
```

> The `issue54..origin/master` syntax is a log filter that asks Git to display only those commits that are on
> the latter branch (in this case `origin/master`) and that are not on the first branch (in this case
> `issue54`). (pp. 135–136)

This is the working contributor's most-used command: it answers "what has landed since I branched?" without
dumping the whole log. In our local reproduction:

```bash
$ git log --no-merges --oneline main..origin/main
7fd7ab1 Increase log output to 30 from 25
d46564b Add limit to log function
```

PG then makes a point about order that surprises people: "Jessica can merge either `origin/master` or `issue54`
first — they're both upstream, so the order doesn't matter. The end snapshot should be identical no matter which
order she chooses; only the history will be different" (p. 136). Snapshot vs history, one more time.

His summary of the whole workflow is the one to memorize:

> You work for a while (generally in a topic branch), and merge that work into your `master` branch when it's
> ready to be integrated. When you want to share that work, you fetch and merge your `master` from
> `origin/master` if it has changed, and finally push to the `master` branch on the server. (p. 137)

## 4. Private managed team: push to branches, not to `main`

> In this scenario, the company is using a type of integration-manager workflow where the work of the individual
> groups is integrated only by certain engineers, and the master branch of the main repo can be updated only by
> those engineers. (p. 139)

The consequence for the contributor: "Jessica doesn't have push access to the `master` branch — only the
integrators do — so she has to push to another branch in order to collaborate with John" (p. 139).

```bash
$ git push -u origin featureA
 * [new branch]      featureA -> featureA
```

Two things in one command: the branch is published, and the local branch learns its upstream. Publishing is
PG's way of saying "look at this", not "merge this" — "Jessica emails John to tell him that she's pushed some
work into a branch named `featureA`" (p. 139).

When a second person has already started the same feature upstream, the push needs a **refspec** — a local name
on the left, a remote name on the right:

```bash
$ git push -u origin featureB:featureBee
To jessica@githost:simplegit.git
 * [new branch]      featureB -> featureBee
branch 'featureB' set up to track 'origin/featureBee'.
```

> This is called a refspec. ... Also notice the `-u` flag; this is short for `--set-upstream`, which configures
> the branches for easier pushing and pulling later. (p. 141)

The `-u` output is even more explicit in current Git than in PG's transcript: `branch 'featureB' set up to track
'origin/featureBee'`. The general refspec form is L37's subject; here it is enough to read `local:remote`.

Why would anyone organize this way? PG's answer is the reason Git won in large organizations:

> The ability of smaller subgroups of a team to collaborate via remote branches without necessarily having to
> involve or impede the entire team is a huge benefit of Git. (p. 143)

## 5. Forked public project: the pull request without a website

> Because you don't have the permissions to directly update branches on the project, you have to get the work to
> the maintainers some other way. (p. 143)

Mechanically:

```bash
$ git clone <url>
$ git switch -c featureA
   ... work ...
$ git remote add myfork <url>          # after clicking "Fork" on the host
$ git push -u myfork featureA
```

> It's easiest to push the topic branch you're working on to your forked repository, rather than merging that
> work into your `master` branch and pushing that. The reason is that if your work isn't accepted or is
> cherry-picked, you don't have to rewind your `master` branch. (p. 144)

That is the whole argument for topic branches in one sentence: an unmerged branch costs nothing to delete, a
rewound `master` costs a force-push and everyone's trust.

Then the request itself:

> Once your work has been pushed to your fork of the repository, you need to notify the maintainers of the
> original project that you have work you'd like them to merge. This is often called a pull request, and you
> typically generate such a request either via the website ... or you can run the `git request-pull` command and
> email the subsequent output. (p. 144)

```bash
$ git request-pull origin/main myfork featureA
The following changes since commit 0c8334870055c525d92f96e0ab8f6dc1f1f5e4c8:

  rainbow (2026-12-30 13:35:04 +0000)

are available in the Git repository at:

  ../myfork.git featureA

for you to fetch changes up to 35ed9b8b89d4fbb6d37ab890ad8779b8c2914f55:

  Increase log output to 30 from 25 (2026-12-30 13:35:10 +0000)

----------------------------------------------------------------
Jessica Smith (2):
      Add limit to log function
      Increase log output to 30 from 25

 lib.rb | 1 +
 1 file changed, 1 insertion(+)
```

> it tells them where the work was branched from, summarizes the commits, and identifies from where the new work
> is to be pulled. (p. 145)

One detail from running it: with Git 2.39, the three-argument form PG prints (`git request-pull origin/master
myfork`, no branch named) emitted `warn: No match for commit ... found at myfork` unless the branch was named
explicitly. The warning is cosmetic — the summary was correct either way — but naming the branch produces PG's
exact `are available in the Git repository at: <url> <branch>` line.

### When the maintainer asks for changes

Two repairs, both already in your toolkit:

```bash
$ git checkout featureA
$ git rebase origin/master
$ git push -f myfork featureA
```

> Because you rebased the branch, you have to specify the `-f` to your push command in order to be able to
> replace the `featureA` branch on the server with a commit that isn't a descendant of it. An alternative would
> be to push this new work to a different branch on the server (perhaps called `featureAv2`). (p. 146)

The rebase is safe here precisely because the branch is *yours* — the L17 rule ("never rebase published history
that others build on") does not bite, and `-f` is acceptable on your own fork. PG also shows the squashed
variant, which is worth seeing because it is how a reviewer's "can you make this one commit?" is actually done:

```bash
$ git checkout -b featureBv2 origin/master
$ git merge --squash featureB
Updating 0c83348..35ed9b8
Fast-forward
Squash commit -- not updating HEAD
   ... change implementation ...
$ git commit
```

> The `--squash` option takes all the work on the merged branch and squashes it into one changeset producing the
> repository state as if a real merge happened, without actually making a merge commit. This means your future
> commit will have one parent only. (p. 147)

`Squash commit -- not updating HEAD` is the line that proves it: the index now matches `featureB`, but nothing
was committed, so you can edit further before recording one clean commit.

## 6. Public project over email: patches as messages

Some projects take contributions as patches on a mailing list, and the toolchain is different:

> Many projects have established procedures for accepting patches — you'll need to check the specific rules for
> each project, because they will differ. (p. 147)

```bash
$ git format-patch -M origin/main
0001-Add-limit-to-log-function.patch
0002-Increase-log-output-to-30-from-25.patch
```

> `git format-patch` ... it turns each commit into an email message with the first line of the commit message as
> the subject and the rest of the message plus the patch that the commit introduces as the body. The nice thing
> about this is that applying a patch from an email generated with `format-patch` preserves all the commit
> information properly. (pp. 147–148)

“Preserves all the commit information” is the point: author, date and message survive, unlike a plain `git diff`
attached to an email. The file looks like this:

```text
From 3dfa844474264df6bdc3f70f4a5262ef69110a6f Mon Sep 17 00:00:00 2001
From: Jessica Smith <jessica@example.com>
Date: Wed, 30 Dec 2026 13:35:10 +0000
Subject: [PATCH 1/2] Add limit to log function

---
 lib.rb | 1 +
 1 file changed, 1 insertion(+)
 create mode 100644 lib.rb
```

Two details worth knowing: "The `-M` switch tells Git to look for renames" (p. 148), and the `---` line is a
channel for the reviewer only — "If you add text between the `---` line and the beginning of the patch (the
`diff --git` line), the developers can read it, but that content is ignored by the patching process" (p. 148).
Modern Git also capitalizes the filenames (`0001-Add-limit-...` rather than PG's `0001-add-limit-...`), because
it keeps the subject's case.

On the receiving side the patch becomes a commit with its identity intact:

```bash
$ git am ../contrib/000*.patch
Applying: Add limit to log function
Applying: Increase log output to 30 from 25
```

(L19 covered `am` and what happens when it fails.) Sending is the last mile, and PG gives both routes: IMAP
(`[imap]` config plus `git imap-send`, which "place[s] the patch series in the Drafts folder of the specified
IMAP server", p. 149) and SMTP (`[sendemail]` plus `git send-email`, p. 149). Pasting patches into a mail client
by hand is the option he warns against, because "smarter" clients reflow the whitespace the patch depends on
(p. 148).

## 7. What a pull request actually is

LG's definition is the corrective most people need:

> A pull request (also referred to as a merge request) is a feature offered by a hosting service that allows you
> to share work you have done on a branch with your collaborators, potentially gather feedback on that work, and
> finally integrate that work into the project remotely on the hosting service. (LG p. 478)

> Although pull requests are not a feature of Git but of the hosting services that host projects using Git, they
> are so useful in day-to-day work with Git that I wanted to introduce them. (LG p. 478)

Two clarifications follow immediately. The name is misleading:

> Even though "pull" is in the name, pull requests are not actually related to the `git pull` command. (LG p. 480)

And the terminology is not stable: "while GitHub and Bitbucket use the term 'pull request,' GitLab refers to the
same feature as a 'merge request'" (LG p. 480).

### The nine steps

> The pull request process can be split into nine steps (LG p. 478):

1. Create a branch in the local repository.
2. Add work by making commits on the branch.
3. Push the branch to the remote repository.
4. Create (or open) a pull request in the hosting service.
5. Get the pull request reviewed and potentially incorporate any feedback from other people into the pull
   request.
6. Get the pull request approved.
7. Merge the pull request.
8. If it is a topic branch (feature branch), delete the remote branch.
9. Pull the changes to sync your local repository with the remote repository, and clean up by deleting the local
   branch and the remote-tracking branch.

Steps 1–3 are Git. Steps 4–7 are the hosting service. Steps 8–9 are housekeeping that everyone forgets, which
is why LG makes them steps.

### Step 3 and the upstream trick

Pushing a brand-new branch without an upstream produces a message that is also an instruction:

```bash
$ git push
fatal: The current branch topic has no upstream branch.
To push the current branch and set the remote as upstream, use

    git push --set-upstream origin topic
```

> If you use the `git push` command without any arguments on a branch that does not have an upstream branch
> defined, then Git will issue a warning in the output of the command. The warning will provide you with the
> command to use to set one (`git push --set-upstream <shortname> <branch_name>`), and it will suggest a shortname
> and branch name that you might want to use. (LG p. 498)

Copy it, and both jobs are done at once:

```bash
$ git push --set-upstream origin topic
 * [new branch]      topic -> topic
branch 'topic' set up to track 'origin/topic'.
```

> you can accomplish two tasks in one go: you push the local branch to the remote repository and define an
> upstream branch for it. (LG p. 499)

LG's transcript shows one more line that ours cannot: a hosted remote answers with `remote: Create a pull request
for 'topic' on GitHub by visiting: …/pull/new/topic` (LG p. 500) — the server pointing at its own UI, which is the
step-4 handoff in miniature. Note also that the trick assumes "that you want the upstream branch of your local
branch to be a remote branch of the same name", otherwise you edit the suggested command (LG p. 505) — the same
`local:remote` refspec from §4.

### Step 7 and why the merge commit appears anyway

This is the detail that makes PR graphs look different from the graphs you built in L11:

> The default setting for most hosting services is that a remote merge with a pull request happens with a merge
> option called non-fast-forward. With this option, even if the development histories of the source branch and
> the target branch have not diverged, a merge commit will still be made. (LG p. 486)

> Merges made with the non-fast-forward option are sometimes referred to as explicit merges. This is because they
> always explicitly show where a merge happened with a merge commit. (LG p. 486)

That is `git merge --no-ff`, and it explains the graph shape:

```bash
$ git switch main
$ git merge --no-ff --no-edit topic
Merge made by the 'ort' strategy.
 othercolors.txt | 1 +
 1 file changed, 1 insertion(+)
$ git log --oneline --graph -4
*   893ed58 Merge branch 'topic'
|\
| * eae9a8e pink
|/
* 0c83348 rainbow
```

A fast-forward was possible and did not happen — deliberately, because the merge commit records that a review
happened. LG confirms the same outcome on the hosted side: "even though the development histories of the remote
topic branch and the remote main branch had not diverged, the merge still created a merge commit" (LG p. 512).

### Steps 5, 6 and 8: the parts with no Git commands

Review happens in the hosting UI: "usually provides a way to view the lines that have been changed in each file
that has been modified and how they have been changed" (LG p. 507), with comments attached to lines. The loop is:

> When collaborators review your work, they can choose to leave comments on the pull request. If your pull
> request has comments, you can review them, potentially make changes, and push one or more additional commits to
> the branch that you are merging. This will automatically update the pull request with the new commits. (LG p. 507)

> A collaborator can also decide to pull the branch to their local repository and make additional changes on the
> branch by adding commits and pushing them to the remote repository. Again, the pull request will automatically
> update with their additional commits. (LG p. 508)

“Automatically update” is the property that makes PRs work: the pull request *is* the branch comparison, so any
new commit on either side changes what the PR shows. There is no separate object to keep in sync.

Then approval and merge, which fail loudly if the branches conflict: "If there are merge conflicts between the
branches in the pull request, you will not be able to merge it. You must first resolve the merge conflicts"
(LG p. 479) — and LG notes it "is most common to resolve merge conflicts in your local repository" (LG p. 479), i.e.
the L13 workflow, not a website button.

Finally, cleanup: "If the branch you have merged in a pull request is a topic branch, it is common to delete it
after the pull request is merged ... This keeps the remote repository organized and uncluttered by old branches"
(LG p. 512), then pull to sync the local `main` (step 9, and L26 covers `git branch -d`/`push --delete` in detail).

## 8. Limits and failure modes

- **Whitespace and formatting hide real changes.** `git diff --check` catches trailing whitespace; a re-indent
  catches nothing and makes the diff unreadable. Keep formatting commits separate from behaviour commits.
- **A pull request is not a review.** LG's steps 5–6 are social; the tool only records that they happened.
- **`-f` on someone else's branch is destructive** (L17). On your own fork topic branch it is normal.
- **The non-fast-forward default means PR merges add commits to shared history** — one per PR, visible forever.
- **Email patches lose nothing only if the mail path is faithful**; HTML-ified mail breaks patches, which is
  why `git am` reports corrupt patches and `git send-email` exists.
- **PG's transcripts are period-accurate, not current**: `'recursive'` is now `'ort'`, `(non-fast forward)` is
  now `(fetch first)` (L24), and `format-patch` filenames keep the subject's capitalisation.
- **`request-pull` in Git 2.39 warns** unless you name the branch explicitly; the warning is cosmetic.
- **Step 8 is where clutter accumulates.** Merged branches left on the server make `git branch -r` useless.

## 9. Check yourself

1. Which command checks a working tree for whitespace errors, and what exit code does it use?
2. What are PG's three rules for the shape of a commit message, and why does the blank line matter to `rebase`?
3. In `1edee6b..fbff5bc  master -> master`, what are the four fields?
4. Why does a push get rejected when the two developers edited *different* files?
5. What does `git log --no-merges issue54..origin/master` show, in words?
6. Give the command that pushes `featureB` to a remote branch named `featureBee` and sets up tracking.
7. What are the two reasons PG gives for pushing the *topic branch* to your fork rather than `master`?
8. What does `git merge --squash` leave in the index, and what does it not do?
9. What are the nine steps of a pull request, and which ones involve no Git command?
10. Why does a PR merge create a merge commit even when a fast-forward is possible?

### Answers

1. `git diff --check`; it exits 2 when it finds problems (PG p. 130 and the transcript).
2. A ~50-character subject, a blank line, then a wrapped body; without the blank line `rebase` reads the whole
   paragraph as the subject (p. 131).
3. Old reference, new reference, the local ref being pushed, the remote ref updated (p. 132).
4. Git never merges on the server: "with Git, you must first merge the commits locally" (p. 133).
5. Commits reachable from `origin/master` but not from `issue54` — the work you have not absorbed yet
   (pp. 135–136).
6. `git push -u origin featureB:featureBee` (p. 141).
7. Unaccepted work does not force you to rewind `master`; and if it is merged, rebased or cherry-picked, you get
   it back anyway (p. 144).
8. The merged content, staged and uncommitted; it does not create a merge commit, so your next commit has one
   parent (p. 147 and the `Squash commit -- not updating HEAD` line).
9. Branch, commits, push, open PR, review, approve, merge, delete remote branch, sync and clean up locally
   (LG p. 478); steps 4–7 are UI actions.
10. Hosting services default to a non-fast-forward ("explicit") merge, so the merge is recorded (LG p. 486).

## 10. Exercises

1. **Whitespace gate.** Introduce a trailing space, find it with `git diff --check`, fix it, and then script the
   check so it runs before every commit.
2. **Message makeover.** Take three of your own commits with one-line messages and rewrite them with a subject,
   blank line and body (L18's `reword`), then read them with `git log --no-merges`.
3. **Small-team loop.** Reproduce §3 with two clones: get a rejected push, read the range with
   `git log --no-merges <branch>..origin/main`, merge, push.
4. **Managed team.** Push a topic branch to a differently named remote branch with `-u`, then delete the local
   branch and confirm the remote-tracking branch survives until you prune.
5. **Fork and request.** With three local bare repositories, fork, push a topic branch, and send yourself a
   `git request-pull` — both with and without naming the branch.
6. **Email a patch.** Format two commits with `-M`, add a comment between `---` and the diff, apply them with
   `git am` elsewhere, and check that the comment did not reach the commit message.
7. **Squash a review.** Respond to an imaginary "please squash and rebase onto main" request with
   `merge --squash` and record the `Squash commit -- not updating HEAD` line.

## 11. Connections

- **L09** is interactive staging, which is how "one commit per issue" is executed.
- **L12** is the fetch-merge-push loop that §3 depends on.
- **L17–L18** are rebase and rewrite: the repair tools for §5, and the reason the blank-line rule exists.
- **L19** is `format-patch`/`am` from the plumbing side; §6 is the social workflow around them.
- **L21** is the three-dot diff a reviewer uses.
- **L24** is the workflow taxonomy these four situations come from.
- **L26** continues as the maintainer: merging, deleting branches, syncing, and releases.
- **L34** is where `git diff --check` becomes a hook rather than a habit.

## 12. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| A commit guideline makes collaboration easier | PG p. 130 | "Having a good guideline for creating commits and sticking to it makes working with Git and collaborating with others a lot easier" |
| Submissions should have no whitespace errors | PG p. 130 | "your submissions should not contain any whitespace errors" |
| git diff --check lists whitespace errors | PG p. 130 | "run git diff --check, which identifies possible whitespace errors and lists them for you" |
| Each commit should be a logical changeset | PG p. 130 | "try to make each commit a logically separate changeset" |
| Weekend-sized commits are the anti-pattern | PG p. 130 | "don't code for a whole weekend on five different issues" |
| One commit per issue | PG p. 130 | "split your work into at least one commit per issue" |
| Patch staging splits one file | PG p. 130 | "try to use git add --patch to partially stage files" |
| The tip snapshot is identical either way | PG p. 130 | "The project snapshot at the tip of the branch is identical whether you do one commit or five" |
| Good messages help collaboration | PG p. 130 | "Getting in the habit of creating quality commit messages makes using and collaborating with Git a lot easier" |
| Subject line about 50 characters | PG p. 131 | "no more than about 50 characters" |
| Blank line then explanation | PG p. 131 | "followed by a blank line, followed by a more detailed explanation" |
| Imperative mood | PG p. 131 | "Write your commit message in the imperative" |
| The wrong moods are named | PG p. 131 | "and not "Fixed bug" or "Fixes bug."" |
| Body wraps near 72 columns | PG p. 131 | "Wrap it to about 72" |
| The blank line is required | PG p. 131 | "The blank line separating the summary from the body is critical" |
| Rebases break without the blank line | PG p. 131 | "tools like rebase will confuse you if you run the two together" |
| Merges can be filtered from the log | PG p. 131 | "try running git log --no-merges there" |
| The simplest setup is a small private team | PG p. 131 | "The simplest setup you're likely to encounter is a private project with one or two other developers" |
| Merges happen client-side | PG p. 132 | "the main difference is that merges happen client-side rather than on the server at commit time" |
| Push output has four fields | PG p. 132 | "The basic format is <oldref>..<newref> fromref → toref" |
| Old and new refs are named | PG p. 132 | "where oldref means the old reference, newref means the new reference" |
| The from and to refs are named | PG p. 132 | "fromref is the name of the local reference being pushed, and toref is the name of the remote reference" |
| A late push is rejected | PG p. 133 | "! [rejected] master -> master (non-fast forward)" |
| The rejection is the other developer's push | PG p. 133 | "John's push fails because of Jessica's earlier push of her changes" |
| Different files do not help | PG p. 133 | "the two developers didn't edit the same file" |
| Git requires a local merge first | PG p. 133 | "you must first merge the commits locally" |
| Fetch does not merge | PG p. 133 | "this only fetches Jessica's upstream work, it does not yet merge it into John's work" |
| Testing after the merge | PG p. 134 | "John might want to test this new code" |
| The push succeeds after merging | PG p. 134 | "fbff5bc..72bbc59 master -> master" |
| The range filter selects one side | PG p. 135 | "asks Git to display only those commits that are on the latter branch" |
| Everything on the latter branch not on the former | PG p. 135 | "and that are not on the first branch" |
| Merge order does not change the snapshot | PG p. 136 | "The end snapshot should be identical no matter which order she chooses; only the history will be different" |
| Topic branches merged when ready | PG p. 137 | "You work for a while (generally in a topic branch), and merge that work into your master branch when it's ready to be integrated" |
| Integrators alone update the mainline | PG p. 139 | "the master branch of the main repo can be updated only by those engineers" |
| Contributors lack push access to main | PG p. 139 | "only the integrators do" |
| A first push creates a remote branch | PG p. 139 | "* [new branch] featureA -> featureA" |
| Contributors announce the branch | PG p. 139 | "tell him that she's pushed some work into a branch named featureA" |
| Pushing to a differently named branch | PG p. 141 | "fba9af8..cd685d1 featureB -> featureBee" |
| That form is a refspec | PG p. 141 | "This is called a refspec" |
| -u means --set-upstream | PG p. 141 | "this is short for --set-upstream, which configures the branches for easier pushing and pulling later" |
| Subgroups collaborate without the whole team | PG p. 143 | "without necessarily having to involve or impede the entire team is a huge benefit of Git" |
| Forking exists for lack of push access | PG p. 143 | "you don't have the permissions to directly update branches on the project" |
| The fork is added as a remote | PG p. 144 | "add this repository URL as a new remote of your local repository" |
| Push the topic branch, not master | PG p. 144 | "It's easiest to push the topic branch you're working on to your forked repository" |
| Rewinding master is the cost avoided | PG p. 144 | "if your work isn't accepted or is cherry-picked, you don't have to rewind your master branch" |
| The request is called a pull request | PG p. 144 | "This is often called a pull request" |
| request-pull produces the text to email | PG p. 144 | "you can run the git request-pull command and email the subsequent output" |
| request-pull output names the repository | PG p. 145 | "are available in the git repository at:" |
| It says where the work diverged | PG p. 145 | "it tells them where the work was branched from, summarizes the commits" |
| Master should track origin/master | PG p. 145 | "it's generally easier to have a branch like master always track origin/master" |
| Rebasing on the moved base | PG p. 146 | "you can try to rebase that branch on top of origin/master" |
| A rebased branch needs a forced push | PG p. 146 | "you have to specify the -f to your push command" |
| A second branch avoids the force | PG p. 146 | "An alternative would be to push this new work to a different branch on the server" |
| --squash produces one changeset | PG p. 147 | "takes all the work on the merged branch and squashes it into one changeset" |
| It makes no merge commit | PG p. 147 | "without actually making a merge commit" |
| The next commit has one parent | PG p. 147 | "This means your future commit will have one parent only" |
| Projects define their own patch rules | PG p. 147 | "Many projects have established procedures for accepting patches" |
| Email submission turns patches into messages | PG p. 147 | "you generate email versions of each commit series and email them to the developer mailing list" |
| format-patch writes mbox files | PG p. 147 | "You use git format-patch to generate the mbox-formatted files" |
| The subject is the message subject | PG p. 148 | "email message with the first line of the commit message as the subject" |
| Commit information survives | PG p. 148 | "applying a patch from an email generated with format-patch preserves all the commit information properly" |
| -M enables rename detection | PG p. 148 | "The -M switch tells Git to look for renames" |
| Text after the --- line is ignored | PG p. 148 | "If you add text between the --- line and the beginning of the patch" |
| Plain-text patches are fragile | PG p. 148 | "Pasting the text often causes formatting issues" |
| IMAP config lives in [imap] | PG p. 149 | "you need to set up the imap section in your ~/.gitconfig file" |
| imap-send puts patches in Drafts | PG p. 149 | "you can use git imap-send to place the patch series in the Drafts folder" |
| send-email sends via SMTP | PG p. 149 | "you can use git send-email to send your patches" |
| A pull request is a hosting feature | LG p. 478 | "A pull request (also referred to as a merge request) is a feature offered by a hosting service" |
| It is not part of Git | LG p. 478 | "Although pull requests are not a feature of Git but of the hosting services" |
| Nine steps | LG p. 478 | "The pull request process can be split into nine steps" |
| Step one is a local branch | LG p. 478 | "1. Create a branch in the local repository." |
| PRs can be merged or rebased | LG p. 478 | "Pull requests can be integrated by merging or rebasing" |
| Conflicts block the merge | LG p. 479 | "you will not be able to merge it. You must first resolve the merge conflicts" |
| Conflicts are usually resolved locally | LG p. 479 | "it is most common to resolve merge conflicts in your local repository" |
| Hosting steps differ per service | LG p. 479 | "The specific steps for creating and managing pull requests with GitHub, GitLab, and Bitbucket are different" |
| GitLab says merge request | LG p. 480 | "GitLab refers to the same feature as a "merge request"" |
| Pull is in the name only | LG p. 480 | "pull requests are not actually related to the git pull command" |
| PRs provide a review mechanism | LG p. 481 | "providing an easy mechanism to review work" |
| Non-Git people can comment | LG p. 481 | "allow non-Git users to provide feedback on Git projects" |
| Remote merges default to non-fast-forward | LG p. 486 | "a remote merge with a pull request happens with a merge option called non-fast-forward" |
| A merge commit appears anyway | LG p. 486 | "even if the development histories of the source branch and the target branch have not diverged, a merge commit will still be made" |
| These are explicit merges | LG p. 486 | "Merges made with the non-fast-forward option are sometimes referred to as explicit merges" |
| The merge commit has two parents | LG p. 492 | "The parent commits of the merge commit M are commit V" |
| New branches have no upstream | LG p. 498 | "It does not have an upstream branch defined for it" |
| A bare push prints the remedy | LG p. 498 | "Git will issue a warning in the output of the command" |
| The warning names the command | LG p. 498 | "git push --set-upstream <shortname> <branch_name>" |
| One command does both jobs | LG p. 499 | "you can accomplish two tasks in one go" |
| The refusal names the branch | LG p. 500 | "fatal: The current branch topic has no upstream branch." |
| Tracking is confirmed in the output | LG p. 500 | "branch 'topic' set up to track 'origin/topic'." |
| The trick assumes matching names | LG p. 505 | "This trick assumes that you want the upstream branch of your local branch to be a remote branch of the same name" |
| Source and target branches define the PR | LG p. 505 | "you have to define the source branch and the target branch" |
| A title is the only required field | LG p. 505 | "The only required field for most hosting services is a title" |
| Teams may have title conventions | LG p. 506 | "conventions established for pull request titles" |
| Branches can be auto-deleted | LG p. 506 | "you may also select an option that will automatically delete the branch that you're merging" |
| Reviewers see changed lines | LG p. 507 | "usually provides a way to view the lines that have been changed in each file" |
| Comments plus pushes update the PR | LG p. 507 | "This will automatically update the pull request with the new commits" |
| Reviewers may push commits too | LG p. 508 | "A collaborator can also decide to pull the branch to their local repository" |
| Their commits update it as well | LG p. 508 | "the pull request will automatically update with their additional commits" |
| Hosted merges also make a commit | LG p. 512 | "the merge still created a merge commit" |
| Topic branches are deleted after merge | LG p. 512 | "it is common to delete it after the pull request is merged" |
| Deletion keeps the remote tidy | LG p. 512 | "This keeps the remote repository organized and uncluttered by old branches" |
| Step eight deletes the remote branch | LG p. 513 | "delete the remote topic branch" |
| The appendix rebuilds the practice repo | LG p. 533 | "you can use the instructions in the relevant section of this appendix to re-create an approximation of what the Rainbow project should look like" |
