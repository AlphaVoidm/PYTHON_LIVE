# Maintenance, data recovery and environment variables

L37 ended with a clone arriving over a socket. This lesson is about what you do to the repository afterwards, and about
the dials Git exposes before it does anything at all. PG divides it cleanly: **maintenance** (gc, packed-refs),
**data recovery** (reflog, fsck), **removing objects** (finding a big blob and rewriting history to drop it), and
**environment variables** (the levers Git reads before your command runs). The appendix pages at the end of the reading
also cover **graphical interfaces**, which we treat as one more client on top of the plumbing you already know.

Everything below was run against git 2.39.5 in scratch repositories under `/tmp/vc/maint`. Where the book's output and
ours differ, both are shown.

## 1. auto gc: the command that usually does nothing

> Occasionally, Git automatically runs a command called "auto gc". Most of the time, this command does nothing. However,
> if there are too many loose objects (objects not in a packfile) or too many packfiles, Git launches a full-fledged
> `git gc` command. (p. 440)

The three things a full gc does, in PG's own summary:

> it gathers up all the loose objects and places them in packfiles, it consolidates packfiles into one big packfile, and
> it removes objects that aren't reachable from any commit and are a few months old (p. 440)

And the thresholds:

> You must have around 7,000 loose objects or more than 50 packfiles for Git to fire up a real gc command. You can
> modify these limits with the `gc.auto` and `gc.autopacklimit` config settings, respectively. (p. 440)

A repository with five commits and a handful of loose objects is nowhere near those limits, so:

```bash
$ git gc --auto
$ echo $?
0
```

Nothing. That silence is the normal case, and it is also the hardest thing to demonstrate — you cannot prove "nothing
happened" without a trace. With `GIT_TRACE` (section 18) you can see at least that the sub-command ran:

```bash
$ GIT_TRACE=1 git gc --auto
14:15:31.169358 git.c:460               trace: built-in: git gc --auto
$ git count-objects
3 objects, 1 kilobytes
```

Three loose objects before, three after. The way to make it fire is to lower the threshold. `gc.auto` is documented as a
count of loose objects; setting it to 256 and creating 300 unreachable blobs by hand is enough:

```bash
$ git config gc.auto 256
$ for i in $(seq 1 300); do printf 'loose %s\n' $i | git hash-object -w --stdin >/dev/null; done
$ git count-objects
303 objects, 151 kilobytes
$ git gc --auto
Auto packing the repository in background for optimum performance.
See "git help gc" for manual housekeeping.
$ git count-objects
300 objects, 150 kilobytes
$ ls .git/objects/pack
pack-3af525dad43387665ad61c333efe3ad334565e5e.idx
pack-3af525dad43387665ad61c333efe3ad334565e5e.pack
```

Read the numbers carefully, because they are the whole lesson in miniature. 303 loose objects went in; the three that
were *reachable* — the commit, its tree, its blob — were packed; the 300 blobs that nothing points at are still loose.
That is PG's third bullet: gc drops unreachable objects only when they are "a few months old". Fresh garbage survives on
purpose, because it may be a commit you are about to recover in section 6.

Note also *where* the work happened: "Auto packing the repository in background" means `gc --auto` forked and returned
before finishing, which is why a `count-objects` immediately afterwards can still show the old numbers.

## 2. A real gc packs your refs too

> The other thing `gc` will do is pack up your references into a single file. (p. 440)

PG's example repository has two branches and two tags, and after `git gc` the files under `.git/refs` are gone, replaced
by `.git/packed-refs`. Reproduced with the same shape — two branches, one lightweight tag, one annotated tag:

```bash
$ find .git/refs -type f
.git/refs/heads/experiment
.git/refs/heads/master
.git/refs/tags/v1.0
.git/refs/tags/v1.1
$ git gc
$ find .git/refs -type f
$ cat .git/packed-refs
# pack-refs with: peeled fully-peeled sorted 
2722674a9d00e65f2c62053d433d5c409c1c9438 refs/heads/experiment
465eedd087cdc2946f26770d19f1ec58c1d75da4 refs/heads/master
99959641407d2f137b18013ccd367f571afcfdd5 refs/tags/v1.0
5d44ace43d0dec81ccbfa894e710370045e7b176 refs/tags/v1.1
^465eedd087cdc2946f26770d19f1ec58c1d75da4
```

PG's file has the same shape, one header line and a `^` line at the end, and explains the trailer:

> Notice the last line of the file, which begins with a `^`. This means the tag directly above is an annotated tag and
> that line is the commit that the annotated tag points to. (p. 441)

That is L37's tag object made visible in a text file: `refs/tags/v1.1` is `5d44ace…` (the *tag object*, from L36), and
`^465eedd…` is the commit it wraps. You can ask Git for both halves and check they agree:

```bash
$ git rev-parse v1.1
5d44ace43d0dec81ccbfa894e710370045e7b176
$ git rev-parse 'v1.1^{}'
465eedd087cdc2946f26770d19f1ec58c1d75da4
$ git cat-file -t v1.1
tag
$ git cat-file -p v1.1
object 465eedd087cdc2946f26770d19f1ec58c1d75da4
type commit
tag v1.1
tagger Ann <ann@example.com> 1798640129 +0000

release 1.1
```

The interesting behaviour is what happens *after* the packing, because `packed-refs` is a fallback, not a replacement:

> If you update a reference, Git doesn't edit this file but instead writes a new file to `refs/heads`. To get the
> appropriate SHA-1 for a given reference, Git checks for that reference in the `refs` directory and then checks the
> `packed-refs` file as a fallback. So if you can't find a reference in the `refs` directory, it's probably in your
> `packed-refs` file. (p. 441)

One commit in that same repository shows it:

```bash
$ echo d >> f.txt; git commit -qam 'Third commit'
$ find .git/refs -type f
.git/refs/heads/master
$ grep master .git/packed-refs
465eedd087cdc2946f26770d19f1ec58c1d75da4 refs/heads/master
$ git rev-parse master
e29bd8089705240beacd2e51a122c586a2cc1256
```

The loose file says one thing, `packed-refs` says another, and Git believes the loose file. Nothing rewrote
`packed-refs`; it is stale until the next gc. This is exactly why L37 insisted that `git update-ref` and not `echo` is
how you move a ref — the same rule now has a second reason: loose-vs-packed precedence is invisible unless you know it
exists.

## 3. Losing a commit is easy

> At some point in your Git journey, you may accidentally lose a commit. Generally, this happens because you
> force-delete a branch that had work on it, and it turns out you wanted the branch after all; or you hard-reset a
> branch, thus abandoning commits that you wanted something from. (p. 441)

Reproduced with PG's five-commit shape:

```bash
$ git log --pretty=oneline
324667aee8e958cc94c2aed842e7e34e9399828d Modify repo.rb a bit
7ef600de6f44daba0da45071be8b15d3e2fa6ac1 Create repo.rb
c8f35f81129cc8da142b70d641423fad0f245254 Third commit
162780a68c580ee4b70f205ef1594b7fa7f9d04e Second commit
b8d857d03d2e185897467df023686e1409ef82a2 First commit
$ git reset --hard c8f35f81129cc8da142b70d641423fad0f245254
HEAD is now at c8f35f8 Third commit
$ git log --pretty=oneline
c8f35f81129cc8da142b70d641423fad0f245254 Third commit
162780a68c580ee4b70f205ef1594b7fa7f9d04e Second commit
b8d857d03d2e185897467df023686e1409ef82a2 First commit
```

(The hash differs because our commit messages and timestamps differ; the shape is the same. `HEAD is now at` is what
2.39.5 prints where the book prints the same line.)

Two commits are gone from every branch. They are not gone from disk, and PG's framing of the problem is the one to keep:

> The trick is finding that latest commit SHA-1 — it's not like you've memorized it, right? (p. 442)

## 4. The reflog remembers what your branches forgot

> Often, the quickest way is to use a tool called `git reflog`. As you're working, Git silently records what your HEAD is
> every time you change it. Each time you commit or change branches, the reflog is updated. (p. 442)

```bash
$ git reflog
c8f35f8 HEAD@{0}: reset: moving to c8f35f81129cc8da142b70d641423fad0f245254
324667a HEAD@{1}: commit: Modify repo.rb a bit
7ef600d HEAD@{2}: commit: Create repo.rb
c8f35f8 HEAD@{3}: commit: Third commit
162780a HEAD@{4}: commit: Second commit
b8d857d HEAD@{5}: commit (initial): First commit
```

The lost commit is `HEAD@{1}`. `git log -g` prints the same positions as ordinary commits, which is how you read them
with `git show` and friends:

> To see the same information in a much more useful way, we can run `git log -g`, which will give you a normal log output
> for your reflog. (p. 442)

```bash
$ git log -g --format='commit %H%nReflog: %gd (%an <%ae>)%nReflog message: %gs%nAuthor: %an <%ae>%n' | head -12
commit c8f35f81129cc8da142b70d641423fad0f245254
Reflog: HEAD@{0} (Ann <ann@example.com>)
Reflog message: reset: moving to c8f35f81129cc8da142b70d641423fad0f245254
Author: Ann <ann@example.com>

commit 324667aee8e958cc94c2aed842e7e34e9399828d
Reflog: HEAD@{1} (Ann <ann@example.com>)
Reflog message: commit: Modify repo.rb a bit
Author: Ann <ann@example.com>

commit 7ef600de6f44daba0da45071be8b15d3e2fa6ac1
Reflog: HEAD@{2} (Ann <ann@example.com>)
```

Recovery is one command, and it is the `git branch <name> <sha>` from L05 with a reflog hash in the second slot:

> It looks like the bottom commit is the one you lost, so you can recover it by creating a new branch at that commit. For
> example, you can start a branch named `recover-branch` at that commit (`ab1afef`): (p. 442)

```bash
$ git branch recover-branch 324667a
$ git log --pretty=oneline recover-branch
324667aee8e958cc94c2aed842e7e34e9399828d Modify repo.rb a bit
7ef600de6f44daba0da45071be8b15d3e2fa6ac1 Create repo.rb
c8f35f81129cc8da142b70d641423fad0f245254 Third commit
162780a68c580ee4b70f205ef1594b7fa7f9d04e Second commit
b8d857d03d2e185897467df023686e1409ef82a2 First commit
```

Both commits are reachable again, because a ref can point anywhere.

One detail from L37 pays off here:

> The reflog is also updated by the `git update-ref` command, which is another reason to use it instead of just writing
> the SHA-1 value to your ref files, as we covered in Git References. (p. 442)

A ref you made with `echo > .git/refs/heads/x` produces no reflog entry — meaning the safety net that just saved this
repository would not have existed for it.

## 5. When the reflog is gone: `fsck`

PG then deletes the escape hatch on purpose:

> Because the reflog data is kept in the `.git/logs/` directory, you effectively have no reflog. (p. 443)

```bash
$ git branch -D recover-branch
Deleted branch recover-branch (was 324667a).
$ rm -Rf .git/logs
$ git reflog
$ git fsck --full
dangling commit 324667aee8e958cc94c2aed842e7e34e9399828d
```

The reflog prints nothing at all, and `fsck` finds the orphan:

> If you run it with the `--full` option, it shows you all objects that aren't pointed to by another object (p. 443)

> In this case, you can see your missing commit after the string "dangling commit". You can recover it the same way, by
> adding a branch that points to that SHA-1. (p. 443)

Our output is one line where the book's is four, and the difference is instructive. PG's repository has loose
unreachable blobs and trees in addition to the commit, so it lists `dangling blob`, `dangling tree` and
`dangling commit`. Ours had already been through a gc in an earlier step, so only the commit survived unpacked. The
tool is the same: `fsck` walks the object database and reports what no ref reaches.

```bash
$ git branch recovered 324667aee8e958cc94c2aed842e7e34e9399828d
$ git log --oneline -1 recovered
324667a Modify repo.rb a bit
```

There is also a variant of `fsck` worth knowing about because it automates the last step:

```bash
$ git fsck --lost-found
dangling commit 324667aee8e958cc94c2aed842e7e34e9399828d
$ ls .git/lost-found/commit
324667aee8e958cc94c2aed842e7e34e9399828d
```

`--lost-found` writes the recovered hashes into `.git/lost-found/`, one file per object. That is a "do not lose this"
parking space, not a fix; you still name the commit yourself.

## 6. Why a big object never leaves

> There are a lot of great things about Git, but one feature that can cause issues is the fact that a `git clone`
> downloads the entire history of the project, including every version of every file. (p. 443)

> However, if someone at any point in the history of your project added a single huge file, every clone for all time will
> be forced to download that large file, even if it was removed from the project in the very next commit. Because it's
> reachable from the history, it will always be there. (p. 443)

Reproduced with a 5 MB incompressible file standing in for PG's `git-1.2.0.tar.gz` (we cannot download from kernel.org
here, so it is `head -c 5000000 /dev/urandom`):

```bash
$ head -c 5000000 /dev/urandom > git.tgz; ls -l git.tgz | awk '{print $5" bytes"}'
5000000 bytes
$ git add git.tgz; git commit -qm 'Add git tarball'
$ git rm -q git.tgz; git commit -qm 'Oops - remove large tarball'
$ git gc
$ git count-objects -v
count: 0
size: 0
in-pack: 7
packs: 1
size-pack: 4886
prune-packable: 0
garbage: 0
size-garbage: 0
```

PG's number is `size-pack: 4868`; ours is 4886 for a 5 MB random file. The unit matters:

> The `size-pack` entry is the size of your packfiles in kilobytes, so you're using almost 5MB. Before the last commit,
> you were using closer to 2K — clearly, removing the file from the previous commit didn't remove it from your history.
> Every time anyone clones this repository, they will have to clone all 5MB just to get this tiny project, because you
> accidentally added a big file. (p. 444)

Before the repair, the warning that applies to every step from here on:

> Be warned: this technique is destructive to your commit history. It rewrites every commit object since the earliest
> tree you have to modify to remove a large file reference. If you do this immediately after an import, before anyone has
> started to base work on the commit, you're fine — otherwise, you have to notify all contributors that they must rebase
> their work onto your new commits. (p. 443)

## 7. Finding the object that is eating the repository

You know which file it was here, but the general question is "what is big", and that needs plumbing:

> If you run `git gc`, all the objects are in a packfile; you can identify the big objects by running another plumbing
> command called `git verify-pack` and sorting on the third field in the output, which is file size. (p. 445)

```bash
$ git verify-pack -v .git/objects/pack/*.idx | sort -k 3 -n | tail -3
242d392eca889e006198162766f5b1808ddc1758 commit 206 146 204
9b8f2153a846906e7b2f225fddae1e79ea806c32 commit 218 157 12
bf9fb82e7e72f8f447d4aa7f467b410c59cc5949 blob   5000000 5001540 495
```

The columns are, as the header line of `verify-pack -v` says, `SHA-1 type size size-in-packfile offset-in-packfile` (and
a depth/base column for deltas, which L36 used). Five million bytes of blob, versus 206 bytes of commit.

Translating a blob hash back into a filename is `rev-list --objects`'s job:

> If you pass `--objects` to `rev-list`, it lists all the commit SHA-1s and also the blob SHA-1s with the file paths
> associated with them. You can use this to find your blob's name: (p. 445)

```bash
$ git rev-list --objects --all | grep bf9fb82
bf9fb82e7e72f8f447d4aa7f467b410c59cc5949 git.tgz
```

And the commits that carry it are a log restricted by path:

```bash
$ git log --oneline --branches -- git.tgz
9b8f215 Oops - remove large tarball
242d392 Add git tarball
```

## 8. Rewriting history to drop it

> You must rewrite all the commits downstream from `7b30847` to fully remove this file from your Git history. To do so,
> you use `filter-branch`, which you used in Rewriting History: (p. 445)

```bash
$ git filter-branch --index-filter \
    'git rm --ignore-unmatch --cached git.tgz' -- 242d392^..
Rewrite 242d392eca889e006198162766f5b1808ddc1758 (1/2) (0 seconds passed, remaining 0 predicted)    rm 'git.tgz'
Rewrite 9b8f2153a846906e7b2f225fddae1e79ea806c32 (2/2) (0 seconds passed, remaining 0 predicted)
Ref 'refs/heads/master' was rewritten
```

The two options inside that one-liner are the whole technique, and PG explains both:

> The `--index-filter` option is similar to the `--tree-filter` option used in Rewriting History, except that instead of
> passing a command that modifies files checked out on disk, you're modifying your staging area or index each time. (p. 445)

> Rather than remove a specific file with something like `rm file`, you have to remove it with `git rm --cached` — you must
> remove it from the index, not from disk. The reason to do it this way is speed — because Git doesn't have to check out
> each revision to disk before running your filter, the process can be much, much faster. (p. 445)

> The `--ignore-unmatch` option to `git rm` tells it not to error out if the pattern you're trying to remove isn't (p. 445)

— "there", the sentence continuing on p. 446. The range `242d392^..` is PG's `7b30847^..`: start one commit before the
tarball was added, so the filter does not walk the whole history for nothing.

## 9. Finishing the job: three ways the object survives

Rewriting the commits is not enough, and this is the part people skip. PG lists the holders:

> Your history no longer contains a reference to that file. However, your reflog and a new set of refs that Git added when
> you did the `filter-branch` under `.git/refs/original` still do, so you have to remove them and then repack the
> database. You need to get rid of anything that has a pointer to those old commits before you repack: (p. 446)

```bash
$ ls .git/refs/original
refs
$ rm -Rf .git/refs/original .git/logs
$ git gc
$ git count-objects -v
count: 4
size: 4896
in-pack: 5
packs: 1
size-pack: 1
prune-packable: 0
garbage: 0
size-garbage: 0
```

`refs/original/refs/heads/master` was the pre-rewrite value — a ref that kept the five-megabyte blob reachable through
the old commits. Delete it, delete the reflog, gc, and the pack drops from 4886 KB to 1 KB. But look at the first two
fields:

> You can see from the `size` value that the big object is still in your loose objects, so it's not gone; but it won't be
> transferred on a push or subsequent clone, which is what is important. (p. 446)

`count: 4, size: 4896` — four loose objects, 4896 KB. The blob is now loose garbage rather than packed history, so it no
longer travels, but it still occupies your disk. The last step is explicit expiry:

> If you really wanted to, you could remove the object completely by running `git prune` with the `--expire` option: (p. 446)

```bash
$ git prune --expire now
$ git count-objects -v
count: 0
size: 0
in-pack: 5
packs: 1
size-pack: 1
prune-packable: 0
garbage: 0
size-garbage: 0
$ git rev-list --objects --all | grep git.tgz || echo "(no git.tgz anywhere)"
(no git.tgz anywhere)
```

Nothing left: zero loose objects, and no path named `git.tgz` anywhere in history. Note the ordering that made this
safe — we deleted the refs that could still reach those objects *before* pruning, so `prune` had nothing legitimate to
protect. Reversing those two steps would have been the destructive version of this exercise.

Two practical footnotes that PG's 2014 text cannot give you. First, `git filter-branch` now prints a deprecation
warning recommending `git filter-repo`; it still works, and every transcript above is unmodified except for a silenced
warning. Second, `git filter-repo` does the cleanup in sections 8 and 9 in one step (it removes `refs/original` itself
and runs a `reflog expire`), which is why it is the recommended tool today — it is not installed in this container, so
the transcript stays with `filter-branch`.

## 10. Environment variables: the dials before the command

> Git always runs inside a bash shell, and uses a number of shell environment variables to determine how it behaves.
> Occasionally, it comes in handy to know what these are, and how they can be used to make Git behave the way you want it
> to. (p. 447)

> This isn't an exhaustive list of all the environment variables Git pays attention to, but we'll cover the most useful.
> (p. 447)

The list is long, so this lesson walks it in PG's own groups and runs at least one experiment per group.

### 10.1 Global behaviour

> `GIT_EXEC_PATH` determines where Git looks for its sub-programs (like `git-commit`, `git-diff`, and others). You can
> check the current setting by running `git --exec-path`. (p. 447)

```bash
$ git --exec-path
/usr/lib/git-core
$ GIT_EXEC_PATH=/nowhere git --exec-path
/nowhere
```

That is the directory holding `git-upload-pack`, `git-receive-pack` (L37) and the pager helper we meet in a moment. Moving
it is a supported way to run a Git build against a different set of helpers.

> `HOME` isn't usually considered customizable (too many other things depend on it), but it's where Git looks for the
> global configuration file. (p. 447)

That claim is testable in one line, and it is the cheapest way to get a machine-independent Git:

```bash
$ HOME=/tmp/vc/home git config --global --list
user.name=Demo Author
user.email=author@example.com
init.defaultbranch=main
alias.st=status
alias.unstage=reset HEAD --
...
$ HOME=/tmp/vc/maint/nohome git config --global --list
fatal: unable to read config file '/tmp/vc/maint/nohome/.gitconfig': No such file or directory
```

Section 12 uses that empty `HOME` to show where commit identity really comes from.

`PREFIX` is the same idea for the *system* file, which Git reads from `$PREFIX/etc/gitconfig`, and
`GIT_CONFIG_NOSYSTEM` disables that file wholesale:

> `GIT_CONFIG_NOSYSTEM`, if set, disables the use of the system-wide configuration file. This is useful if your system
> config is interfering with your commands, but you don't have access to change or remove it. (p. 447)

This container has no system file, so there is nothing for the variable to switch off:

```bash
$ git config --system --list
fatal: unable to read config file '/etc/gitconfig': No such file or directory
$ GIT_CONFIG_NOSYSTEM=1 git config --system --list
fatal: unable to read config file '/etc/gitconfig': No such file or directory
```

Identical output, and the reason is the `fatal` line: the file is absent either way. The variable's effect can only be
seen on a machine that has one.

The last two in this group decide what happens to Git's *output*:

> `GIT_PAGER` controls the program used to display multi-page output on the command line. If this is unset, `PAGER` will
> be used as a fallback. (p. 447)

> `GIT_EDITOR` is the editor Git will launch when the user needs to edit some text (a commit message, for example). If
> unset, `EDITOR` will be used. (p. 447)

Neither applies when stdout is a pipe or a file, so both were captured on a real terminal using `script(1)` to allocate
one:

```bash
$ script -q -c 'GIT_TRACE=1 git log -1 --oneline' /dev/null
14:17:20.279960 run-command.c:655       trace: run_command: unset GIT_PAGER_IN_USE; LESS=FRX LV=-c pager
b2561d2 (HEAD -> master, only-here) Another message
$ script -q -c 'GIT_PAGER=cat GIT_TRACE=1 git log -1 --oneline' /dev/null
14:17:21.814433 git.c:460               trace: built-in: git log -1 --oneline
b2561d2 (HEAD -> master, only-here) Another message
```

PG's trace of the same thing (p. 450) shows `run_command: 'less'` because 2.0 invoked the pager directly; 2.39.5 goes
through `git pager` and exports `LESS=FRX`. With `GIT_PAGER=cat` the pager process disappears entirely — that is the
whole difference.

`git var` prints the winner without running any of them, which makes the precedence order observable:

```bash
$ EDITOR=ed git var GIT_EDITOR
ed
$ GIT_EDITOR=nano EDITOR=ed git var GIT_EDITOR
nano
$ git config core.editor vim
$ git var GIT_EDITOR
vim
$ GIT_PAGER='less -R' git var GIT_PAGER
less -R
```

So: `GIT_EDITOR`, then `core.editor`, then `EDITOR`. A script can be the editor, which is how unattended commits are
made in CI:

```bash
$ cat msg-edit.sh
#!/bin/sh
printf 'A message written by GIT_EDITOR\n\n# the template Git handed us was: %s\n' "$(head -1 "$1")" > "$1"
$ GIT_EDITOR=/tmp/vc/maint/msg-edit.sh git commit
[master (root-commit) e9e7b1e] A message written by GIT_EDITOR
 1 file changed, 1 insertion(+)
 create mode 100644 f
```

The script received the path to `COMMIT_EDITMSG` as `$1` and wrote over it; the first line of that file is the comment
template Git filled in.

### 10.2 Repository locations

This group is the answer to "how does Git know where the repository is", and every entry is a way to override the
search:

> `GIT_DIR` is the location of the `.git` folder. If this isn't specified, Git walks up the directory tree until it gets
> to `~` or `/`, looking for a `.git` directory at every step. (p. 447)

```bash
$ cd /tmp && git log --oneline
fatal: not a git repository (or any of the parent directories): .git
$ GIT_DIR=/tmp/vc/maint/env/.git git log --oneline
e3554d1 First commit
```

With `GIT_DIR` set, no search happens and no working tree is involved — which produces the exact behaviour PG warns
about:

> If `--git-dir` or `GIT_DIR` is specified but none of `--work-tree`, `GIT_WORK_TREE` or `core.worktree` is specified, the
> current working directory is regarded as the top level of your working tree. (p. 447)

Run from an empty directory:

```bash
$ cd /tmp/vc/maint/empty
$ GIT_DIR=/tmp/vc/maint/env/.git git status
On branch master
Changes not staged for commit:
  (use "git add/rm <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	deleted:    a.txt
$ GIT_DIR=/tmp/vc/maint/env/.git git rev-parse --show-toplevel
/tmp/vc/maint/empty
$ GIT_DIR=/tmp/vc/maint/env/.git GIT_WORK_TREE=/tmp/vc/maint/env git status --short --branch
## master
```

Git did not complain. It believed `/tmp/vc/maint/empty` was the work tree, so every file in the real work tree looked
deleted. This is the mechanism behind `git --git-dir=... --work-tree=...` deployments, and behind a whole class of
"my repository looks empty" support questions.

The search itself can be bounded:

> `GIT_CEILING_DIRECTORIES` controls the behavior of searching for a `.git` directory. If you access directories that are
> slow to load (such as those on a tape drive, or across a slow network connection), you may want to have Git stop trying
> earlier than it might otherwise, especially if Git is invoked when building your shell prompt. (p. 447)

```bash
$ cd /tmp/vc/maint/env/deep/deeper
$ git rev-parse --show-toplevel
/tmp/vc/maint/env
$ GIT_CEILING_DIRECTORIES=/tmp/vc/maint/env/deep git rev-parse --show-toplevel
fatal: not a git repository (or any of the parent directories): .git
```

The ceiling is the directory Git refuses to look *above*, so the parent `.git` is never inspected.

> `GIT_INDEX_FILE` is the path to the index file (non-bare repositories only). (p. 447)

```bash
$ git status --short
?? b.txt
$ GIT_INDEX_FILE=/tmp/vc/maint/env/.git/alt-index git add b.txt
$ git status --short
?? b.txt
$ GIT_INDEX_FILE=/tmp/vc/maint/env/.git/alt-index git status --short
D  a.txt
A  b.txt
?? a.txt
```

The default index never saw `b.txt`. The alternate index was empty, so from *its* point of view every file in `HEAD` was
staged for deletion — a good reminder that "the index" is just a file, and that a second index is a second, independent
staging area. (This is how `git commit` builds a temporary index for partial commits.)

> `GIT_OBJECT_DIRECTORY` can be used to specify the location of the directory that usually resides at `.git/objects`. (p. 447)

```bash
$ echo 'written through GIT_OBJECT_DIRECTORY' | GIT_OBJECT_DIRECTORY=/tmp/vc/maint/objdir git hash-object -w --stdin
ab3d9ccc3fe706a2ec72fec72218da542c434975
$ git cat-file -t ab3d9cc
fatal: git cat-file: could not get object info
```

The blob was written nowhere near this repository. To read it back you need the companion variable:

> `GIT_ALTERNATE_OBJECT_DIRECTORIES` is a colon-separated list (formatted like `/dir/one:/dir/two:…`) which tells Git
> where to check for objects if they aren't in `GIT_OBJECT_DIRECTORY`. (p. 448)

```bash
$ GIT_ALTERNATE_OBJECT_DIRECTORIES=/tmp/vc/maint/objdir git cat-file -p ab3d9cc
written through GIT_OBJECT_DIRECTORY
```

> If you happen to have a lot of projects with large files that have the exact same contents, this can be used to avoid
> storing too many copies of them. (p. 448)

That is the same idea as `git clone --shared` and `.git/objects/info/alternates` (L36's packfile neighbourhood); the
environment variable is the per-command version.

### 10.3 Pathspecs

> A "pathspec" refers to how you specify paths to things in Git, including the use of wildcards. These are used in the
> `.gitignore` file, but also on the command-line (`git add *.c`). (p. 448)

Four variables change how a `*` is interpreted. To see them you need a file whose *name* is a wildcard, which is legal
on every Unix filesystem:

```bash
$ touch main.c other.c '*.c' notes.txt && git add . && git commit -qm 'Four files'
$ git ls-files '*.c'
*.c
main.c
other.c
```

> If `GIT_GLOB_PATHSPECS` is set to `1`, wildcard characters act as wildcards (which is the default); if
> `GIT_NOGLOB_PATHSPECS` is set to `1`, wildcard characters only match themselves (p. 448)

```bash
$ GIT_NOGLOB_PATHSPECS=1 git ls-files '*.c'
*.c
$ GIT_NOGLOB_PATHSPECS=1 git ls-files ':(glob)*.c'
*.c
main.c
other.c
$ GIT_LITERAL_PATHSPECS=1 git ls-files ':(glob)*.c'
```

Three results, three rules. `NOGLOB` made `*.c` a literal filename; the explicit `:(glob)` prefix is PG's escape hatch and
still globbed; `LITERAL`:

> disables both of the above behaviors (p. 448)

— no wildcards and no `:(glob)` prefix either, so the pathspec `:(glob)*.c` matched nothing. The two settings are
mutually exclusive in practice:

```bash
$ GIT_GLOB_PATHSPECS=1 GIT_NOGLOB_PATHSPECS=1 git ls-files '*.c'
fatal: global 'glob' and 'noglob' pathspec settings are incompatible
```

The fourth is the one Windows users want and the one that bites case-insensitive filesystems:

> `GIT_ICASE_PATHSPECS` sets all pathspecs to work in a case-insensitive manner. (p. 448)

```bash
$ git ls-files 'MAIN.C'
$ GIT_ICASE_PATHSPECS=1 git ls-files 'MAIN.C'
main.c
```

### 10.4 Committing

The commit object is assembled from the environment first, configuration second:

> The final creation of a Git commit object is usually done by `git-commit-tree`, which uses these environment variables
> as its primary source of information, falling back to configuration values only if these aren't present. (p. 448)

That ordering is easy to prove: with `HOME` pointing at an empty directory there is no `user.name` or `user.email`
anywhere, and Git refuses:

```bash
$ export HOME=/tmp/vc/maint/nohome
$ git commit -m 'No identity'
Author identity unknown

*** Please tell me who you are.

Run

  git config --global user.email "you@example.com"
  git config --global user.name "Your Name"
```

Supply them as variables instead and the same commit succeeds, with both roles and both timestamps under our control:

```bash
$ GIT_AUTHOR_NAME='Grace Hopper' GIT_AUTHOR_EMAIL='grace@example.com' \
  GIT_AUTHOR_DATE='2005-04-07T22:13:13 +0200' \
  GIT_COMMITTER_NAME='Ada Lovelace' GIT_COMMITTER_EMAIL='ada@example.com' \
  GIT_COMMITTER_DATE='2005-04-07T22:14:00 +0200' git commit -qm 'Identity from the environment'
$ git log -1 --format='author:    %an <%ae> %ad%ncommitter: %cn <%ce> %cd'
author:    Grace Hopper <grace@example.com> Thu Apr 7 22:13:13 2005 +0200
committer: Ada Lovelace <ada@example.com> Thu Apr 7 22:14:00 2005 +0200
```

The raw object shows the split that L36 introduced — two names, two addresses, two epochs:

```bash
$ git cat-file -p HEAD
tree a1dffc7a64c0b2d395484bf452e9aeb1da3a18f2
author Grace Hopper <grace@example.com> 1112904793 +0200
committer Ada Lovelace <ada@example.com> 1112904840 +0200

Identity from the environment
```

`GIT_AUTHOR_DATE` and `GIT_COMMITTER_DATE` are the levers that make reproducible history and test fixtures possible;
they are also why a rebase (L29) rewrites committer dates but keeps author dates.

> `EMAIL` is the fallback email address in case the `user.email` configuration value isn't set. If this isn't set, Git
> falls back to the system user and host names. (p. 448)

```bash
$ EMAIL='fallback@example.com' GIT_AUTHOR_NAME='Ada Lovelace' GIT_COMMITTER_NAME='Ada Lovelace' \
  GIT_COMMITTER_EMAIL='ada@example.com' git commit -qm 'Email from the environment'
$ git log -1 --format='%an <%ae> / %cn <%ce>'
Ada Lovelace <fallback@example.com> / Ada Lovelace <ada@example.com>
```

### 10.5 Networking

> Git uses the curl library to do network operations over HTTP, so `GIT_CURL_VERBOSE` tells Git to emit all the messages
> generated by that library. This is similar to doing `curl -v` on the command line. (p. 448)

Served by `python3 -m http.server` (the dumb protocol from L37), a clone with `GIT_CURL_VERBOSE=1` shows every header:

```bash
$ GIT_CURL_VERBOSE=1 git clone http://127.0.0.1:8083/origin.git c3
14:16:50.458756 http.c:672              => Send header, 0000000206 bytes (0x000000ce)
14:16:50.458767 http.c:684              => Send header: GET /origin.git/info/refs?service=git-upload-pack HTTP/1.1
14:16:50.458772 http.c:684              => Send header: Host: 127.0.0.1:8083
14:16:50.458776 http.c:684              => Send header: User-Agent: git/2.39.5
14:16:50.458789 http.c:684              => Send header: Pragma: no-cache
14:16:50.458794 http.c:684              => Send header: Git-Protocol: version=2
14:16:50.459551 http.c:684              <= Recv header: HTTP/1.0 200 OK
```

The `Git-Protocol: version=2` header is L37's protocol v2 arriving over HTTP; `GIT_CURL_VERBOSE` is how you see which
protocol you actually negotiated. That same header block exposes the user agent:

> `GIT_HTTP_USER_AGENT` sets the user-agent string used by Git when communicating over HTTP. The default is a value like
> `git/2.0.0`. (p. 449)

```bash
$ GIT_HTTP_USER_AGENT='my-agent/9.9' GIT_CURL_VERBOSE=1 git clone http://127.0.0.1:8083/origin.git c4
14:16:51.567462 http.c:684              => Send header: User-Agent: my-agent/9.9
```

Those are the two credentials-free networking variables; the other three in this group need infrastructure this
container does not have:

> `GIT_SSL_NO_VERIFY` tells Git not to verify SSL certificates. This can sometimes be necessary if you're using a
> self-signed certificate to serve Git repositories over HTTPS, or you're in the middle of setting up a Git server but
> haven't installed a full certificate yet. (p. 448)

> If the data rate of an HTTP operation is lower than `GIT_HTTP_LOW_SPEED_LIMIT` bytes per second for longer than
> `GIT_HTTP_LOW_SPEED_TIME` seconds, Git will abort that operation. These values override the `http.lowSpeedLimit` and
> `http.lowSpeedTime` configuration values. (p. 449)

There is no TLS endpoint and no throttle here, so both are left as book statements; the transcript above at least shows
where the settings would be visible (the same `=> Send header` stream, and the connection being cut).

### 10.6 Diffing and merging

> `GIT_DIFF_OPTS` is a bit of a misnomer. The only valid values are `-u<n>` or `--unified=<n>`, which controls the number
> of context lines shown in a `git diff` command. (p. 449)

The adjective "only" is not decoration; it is why the capitalised `-U0` is silently ignored:

```bash
$ git diff | sed -n '/^@@/p'
@@ -7,7 +7,7 @@
@@ -7,7 +7,7 @@
$ GIT_DIFF_OPTS=-u0 git diff | sed -n '/^@@/p'
@@ -10 +10 @@
@@ -10 +10 @@
$ GIT_DIFF_OPTS=-u1 git diff | sed -n '/^@@/p'
@@ -9,3 +9,3 @@
@@ -9,3 +9,3 @@
$ GIT_DIFF_OPTS=-u5 git diff | sed -n '/^@@/p'
@@ -5,11 +5,11 @@
@@ -5,11 +5,11 @@
$ GIT_DIFF_OPTS=-U0 git diff | sed -n '/^@@/p'
@@ -7,7 +7,7 @@
```

Three context lines by default, zero with `-u0`, five with `-u5`, and the uppercase spelling changing nothing.

> `GIT_EXTERNAL_DIFF` is used as an override for the `diff.external` configuration value. If it's set, Git will invoke
> this program when `git diff` is invoked. (p. 449)

> `GIT_DIFF_PATH_COUNTER` and `GIT_DIFF_PATH_TOTAL` are useful from inside the program specified by `GIT_EXTERNAL_DIFF` or
> `diff.external`. The former represents which file in a series is being diffed (starting with 1), and the latter is the
> total number of files in the batch. (p. 449)

```bash
$ cat ediff.sh
#!/bin/sh
echo "--- call $GIT_DIFF_PATH_COUNTER of $GIT_DIFF_PATH_TOTAL: $1"
$ GIT_EXTERNAL_DIFF=/tmp/vc/maint/ediff.sh git diff
--- call 1 of 2: a.txt
--- call 2 of 2: b.txt
$ git -c diff.external=/tmp/vc/maint/ediff.sh diff
--- call 1 of 2: a.txt
--- call 2 of 2: b.txt
```

Git called the script once per changed file and reported the counter in both forms — one variable, two ways to set it.
A real external diff (`difftool`, `delta`, `difftastic`) also receives seven arguments per file; the counter is enough to
show the call pattern.

`GIT_MERGE_VERBOSITY` is the one variable in this lesson that quietly stopped working, and the reason is a change in
Git's default merge backend:

> `GIT_MERGE_VERBOSITY` controls the output for the recursive merge strategy. (p. 449)

> • 0 outputs nothing, except possibly a single error message.
> • 1 shows only conflicts.
> • 2 also shows file changes.
> • 3 shows when files are skipped because they haven't changed.
> • 4 shows all paths as they are processed.
> • 5 and above show detailed debugging information.
> The default value is `2`. (p. 449)

"the recursive merge strategy" is the operative phrase. Since 2.34 the default `git merge` uses `merge-ort`, which does
not read this variable, so the levels are flat:

```bash
$ for v in 0 1 2 4; do echo "== GIT_MERGE_VERBOSITY=$v git merge side"; GIT_MERGE_VERBOSITY=$v git merge side 2>&1 | head -6; git merge --abort; done
== GIT_MERGE_VERBOSITY=0 git merge side
Auto-merging f.txt
CONFLICT (content): Merge conflict in f.txt
Automatic merge failed; fix conflicts and then commit the result.
== GIT_MERGE_VERBOSITY=1 git merge side
Auto-merging f.txt
CONFLICT (content): Merge conflict in f.txt
Automatic merge failed; fix conflicts and then commit the result.
== GIT_MERGE_VERBOSITY=2 git merge side
Auto-merging f.txt
CONFLICT (content): Merge conflict in f.txt
Automatic merge failed; fix conflicts and then commit the result.
== GIT_MERGE_VERBOSITY=4 git merge side
Auto-merging f.txt
CONFLICT (content): Merge conflict in f.txt
Automatic merge failed; fix conflicts and then commit the result.
```

Force the old strategy and the book's table comes back exactly:

```bash
$ GIT_MERGE_VERBOSITY=0 git merge -s recursive side
Automatic merge failed; fix conflicts and then commit the result.
$ GIT_MERGE_VERBOSITY=1 git merge -s recursive side
CONFLICT (content): Merge conflict in f.txt
Automatic merge failed; fix conflicts and then commit the result.
$ GIT_MERGE_VERBOSITY=2 git merge -s recursive side
Auto-merging f.txt
CONFLICT (content): Merge conflict in f.txt
Automatic merge failed; fix conflicts and then commit the result.
$ GIT_MERGE_VERBOSITY=4 git merge -s recursive side
Merging:
1444c91 master
virtual side
Auto-merging f.txt
CONFLICT (content): Merge conflict in f.txt
Automatic merge failed; fix conflicts and then commit the result.
```

Level 0 lost even the conflict line, level 1 restored it, level 2 added `Auto-merging`, level 4 added the virtual
ancestor's name. That progression is PG's list, and it is also a small piece of Git history: a documented variable
attached to a strategy you now have to ask for by name.

### 10.7 Debugging

> Want to really know what Git is up to? Git has a fairly complete set of traces embedded, and all you need to do is turn
> them on. The possible values of these variables are as follows:
> • "true", "1", or "2" – the trace category is written to stderr.
> • An absolute path starting with `/` – the trace output will be written to that file. (p. 449)

> `GIT_TRACE` controls general traces, which don't fit into any specific category. This includes the expansion of
> aliases, and delegation to other sub-programs. (p. 449)

PG's example aliases `lga` to a long `log` invocation and traces it. Same alias, different Git:

```bash
$ git config alias.lga 'log --graph --pretty=oneline --abbrev-commit --decorate --all'
$ GIT_TRACE=true git lga
14:16:10.737348 git.c:750               trace: exec: git-lga
14:16:10.737389 run-command.c:655       trace: run_command: git-lga
14:16:10.737467 git.c:397               trace: alias expansion: lga => log --graph --pretty=oneline --abbrev-commit --decorate --all
14:16:10.737487 git.c:811               trace: exec: git log --graph --pretty=oneline --abbrev-commit --decorate --all
14:16:10.737515 run-command.c:655       trace: run_command: git log --graph --pretty=oneline --abbrev-commit --decorate --all
14:16:10.739600 git.c:460               trace: built-in: git log --graph --pretty=oneline --abbrev-commit --decorate --all
* 2722674 (experiment) Experiment
| * e29bd80 (HEAD -> master) Third commit
|/
* 465eedd (tag: v1.1) Second commit
* 9995964 (tag: v1.0) First commit
```

Line by line: Git tried `git-lga` as an external program, failed, expanded the alias, re-executed, and finally ran the
built-in. PG's trace says the same thing in the same order. The tracing channel can also be a file:

```bash
$ GIT_TRACE=/tmp/vc/maint/trace.log git log --oneline -1 >/dev/null
$ cat /tmp/vc/maint/trace.log
14:16:12.449223 git.c:460               trace: built-in: git log --oneline -1
```

> `GIT_TRACE_PACK_ACCESS` controls tracing of packfile access. The first field is the packfile being accessed, the second
> is the offset within that file (p. 450)

```bash
$ GIT_TRACE_PACK_ACCESS=1 git log --oneline
14:16:16.347647 packfile.c:1640         .git/objects/pack/pack-7200dc516376db94ffd2d2aff40da617d76903c1.pack 12
e29bd80 Third commit
14:16:16.347743 packfile.c:1640         .git/objects/pack/pack-7200dc516376db94ffd2d2aff40da617d76903c1.pack 349
465eedd Second commit
...
```

Every line is one object read, with its byte offset in the pack — the direct consequence of L36's packfile layout, and
the fastest way to see whether a command is binary-searching a pack or reading a loose object.

> `GIT_TRACE_PACKET` enables packet-level tracing for network operations. (p. 450)

Over `file://` the pkt-line layer is still real, so this works without any server:

```bash
$ GIT_TRACE_PACKET=1 git ls-remote file:///tmp/vc/maint/packtest
14:16:17.582937 pkt-line.c:80           packet:  upload-pack> version 2
14:16:17.583004 pkt-line.c:80           packet:    ls-remote< version 2
14:16:17.583037 pkt-line.c:80           packet:  upload-pack> agent=git/2.39.5
14:16:17.583075 pkt-line.c:80           packet:    ls-remote< agent=git/2.39.5
14:16:17.583113 pkt-line.c:80           packet:  upload-pack> ls-refs=unborn
14:16:17.583164 pkt-line.c:80           packet:  upload-pack> fetch=shallow wait-for-done
...
```

Both directions, labelled with the process that wrote each packet. PG's trace has the same structure with `git<` as
the label because its 2.0 client did not fork a named helper.

> `GIT_TRACE_PERFORMANCE` controls logging of performance data. The output shows how long each particular git invocation
> takes. (p. 450)

```bash
$ GIT_TRACE_PERFORMANCE=true git gc
14:16:15.069750 trace.c:411             performance: 0.000560819 s: git command: /usr/lib/git-core/git pack-refs --all --prune
14:16:15.072700 trace.c:411             performance: 0.001217480 s: git command: /usr/lib/git-core/git reflog expire --all
14:16:15.080537 trace.c:411             performance: 0.004234921 s: git command: /usr/lib/git-core/git pack-objects --local --delta-base-offset .git/objects/pack/.tmp-150046-pack --keep-true-parents --honor-pack-keep --non-empty --all --reflog --indexed-objects --unpack-unreachable=2.weeks.ago
14:16:15.082125 trace.c:411             performance: 0.007804140 s: git command: /usr/lib/git-core/git repack -d -l -A --unpack-unreachable=2.weeks.ago
14:16:15.085359 trace.c:411             performance: 0.001035799 s: git command: /usr/lib/git-core/git prune --expire 2.weeks.ago
```

This trace doubles as documentation of section 2: `git gc` is a sequence of sub-commands — `pack-refs`, `reflog expire`,
`pack-objects`, `repack`, `prune` — and now you know what each one did to the repository.

> `GIT_TRACE_SETUP` shows information about what Git is discovering about the repository and environment it's interacting
> with. (p. 451)

```bash
$ GIT_TRACE_SETUP=1 git status
14:16:12.454438 trace.c:311             setup: git_dir: .git
14:16:12.454515 trace.c:312             setup: git_common_dir: .git
14:16:12.454521 trace.c:313             setup: worktree: /tmp/vc/maint/packtest
14:16:12.454523 trace.c:314             setup: cwd: /tmp/vc/maint/packtest
14:16:12.454525 trace.c:315             setup: prefix: (null)
```

`prefix` is the subdirectory Git was invoked from; `(null)` means the top of the work tree. This is the trace to reach
for when section 10.2's `GIT_DIR`/`GIT_WORK_TREE` confusion strikes, because it prints the answer to the question the
variables were fighting over.

### 10.8 Miscellaneous

> `GIT_SSH`, if specified, is a program that is invoked instead of `ssh` when Git tries to connect to an SSH host. It is
> invoked like `$GIT_SSH [username@]host [-p <port>] <command>`. Note that this isn't the easiest way to customize how
> ssh is invoked; it won't support extra command-line parameters. (p. 451)

> `GIT_SSH_COMMAND` sets the SSH command used when Git tries to connect to an SSH host. The command is interpreted by the
> shell, and extra command-line arguments can be used with ssh (p. 451)

A fake "ssh" that prints its arguments is the cleanest way to see the contract:

```bash
$ cat fakessh.sh
#!/bin/sh
echo "GIT_SSH_COMMAND would have run:" >&2
for a in "$@"; do echo "  arg: $a" >&2; done
exit 1
$ GIT_SSH_COMMAND=/tmp/vc/maint/fakessh.sh git ls-remote ssh://git@example.com/repo.git
GIT_SSH_COMMAND would have run:
  arg: git@example.com
  arg: git-upload-pack '/repo.git'
fatal: Could not read from remote repository.
$ GIT_SSH_COMMAND=/tmp/vc/maint/fakessh.sh git ls-remote git@example.com:repo.git
GIT_SSH_COMMAND would have run:
  arg: git@example.com
  arg: git-upload-pack 'repo.git'
```

Exactly the shape PG documents: host first, then the remote command — and here the remote command is L37's
`git-upload-pack`. The path differs between the two URL spellings, which is the practical reason to prefer the
`ssh://` form: it has an unambiguous path component. The port is accepted only when Git recognises the ssh variant:

```bash
$ GIT_SSH_COMMAND=/tmp/vc/maint/fakessh.sh git ls-remote ssh://git@example.com:2222/repo.git
fatal: ssh variant 'simple' does not support setting port
$ GIT_SSH_VARIANT=ssh GIT_SSH_COMMAND=/tmp/vc/maint/fakessh.sh git ls-remote ssh://git@example.com:2222/repo.git
GIT_SSH_COMMAND would have run:
  arg: -o
  arg: SendEnv=GIT_PROTOCOL
  arg: -p
  arg: 2222
  arg: git@example.com
  arg: git-upload-pack '/repo.git'
```

(PG does not mention `GIT_SSH_VARIANT`; it is the modern companion that tells Git how to pass a port to an
ssh-compatible command.) The `SendEnv=GIT_PROTOCOL` line is L37's protocol v2 negotiation being offered to the server.

> `GIT_ASKPASS` is an override for the `core.askpass` configuration value. This is the program invoked whenever Git needs
> to ask the user for credentials, which can expect a text prompt as a command-line argument, and should return the answer
> on stdout (p. 452)

That contract is testable without any server, because `git credential fill` goes through the same prompt path that a
clone over HTTPS would:

```bash
$ cat askpass.sh
#!/bin/sh
echo "asked for: $1" >&2
case "$1" in
  Username*) echo "ann" ;;
  *) echo "s3cret" ;;
esac
$ printf 'protocol=https\nhost=example.com\n\n' | GIT_ASKPASS=/tmp/vc/maint/askpass.sh git credential fill
asked for: Username for 'https://example.com':
asked for: Password for 'https://ann@example.com':
protocol=https
host=example.com
username=ann
password=s3cret
```

The prompt string arrives as `$1`, the answer is whatever the script prints. This is the mechanism behind every CI job
that feeds a token to Git without a terminal — L35's credential helpers decide *where* the answer is stored; this
variable decides *who answers* when nothing is stored.

> `GIT_NAMESPACE` controls access to namespaced refs, and is equivalent to the `--namespace` flag. This is mostly useful
> on the server side, where you may want to store multiple forks of a single repository in one repository, only keeping
> the refs separate. (p. 452)

"Mostly useful on the server side" turned out to be exactly right, and the experiment shows why. Client-side commands
in 2.39.5 ignore it entirely:

```bash
$ GIT_NAMESPACE=fork1 git show-ref
(same refs as without it)
$ GIT_NAMESPACE=fork1 git update-ref refs/heads/only-here HEAD
$ find .git -name only-here
.git/refs/heads/only-here
```

The ref landed in the ordinary place, not under `refs/namespaces/fork1/`. Point a *server* process at the same
repository and the namespace is real:

```bash
$ git upload-pack --advertise-refs . | tr -d '\000' | head -4
010db2561d29e3d43252943be8d016d46042bdfd2706 HEADmulti_ack thin-pack side-band ...
00432722674a9d00e65f2c62053d433d5c409c1c9438 refs/heads/experiment
003fb2561d29e3d43252943be8d016d46042bdfd2706 refs/heads/master
0055b2561d29e3d43252943be8d016d46042bdfd2706 refs/namespaces/fork1/refs/heads/inside
$ GIT_NAMESPACE=fork1 git upload-pack --advertise-refs . | tr -d '\000'
00fcb2561d29e3d43252943be8d016d46042bdfd2706 refs/heads/insidemulti_ack thin-pack side-band ...
0000
$ GIT_NAMESPACE=fork1 git ls-remote file:///tmp/vc/maint/packtest
b2561d29e3d43252943be8d016d46042bdfd2706	refs/heads/inside
```

Three things fall out of that transcript. A namespaced ref advertises *without* the `refs/namespaces/fork1/` prefix, so
the client sees an ordinary `refs/heads/inside`. The un-namespaced advertisement shows the raw path instead — the
namespace is a server-side view, not a storage layout you should address directly. And `HEAD` disappears inside the
namespace, because `refs/namespaces/fork1/HEAD` does not exist; the capability line has no `symref=` at all.

> `GIT_FLUSH` can be used to force Git to use non-buffered I/O when writing incrementally to stdout. A value of `1` causes
> Git to flush more often, a value of `0` causes all output to be buffered. (p. 452)

Nothing here depends on it: the variable matters to programs that read Git's output incrementally, and its effect is
timing rather than content, which this lesson cannot show in a transcript.

> `GIT_REFLOG_ACTION` lets you specify the descriptive text written to the reflog. (p. 452)

```bash
$ GIT_REFLOG_ACTION="my action" git commit --allow-empty -qm 'My message'
$ git reflog -1
eeb8ab5 HEAD@{0}: my action: My message
$ git commit --allow-empty -qm 'Another message'
$ git reflog -1
b2561d2 HEAD@{0}: commit: Another message
```

PG's output is identical in shape. This is the variable that makes third-party tools legible in `git reflog`: instead of
every entry reading `commit:`, a script can label its own entries and the recovery story from section 4 becomes readable.

## 11. What the internals chapter was for

> At this point, you should have a pretty good understanding of what Git does in the background and, to some degree, how
> it's implemented. This chapter has covered a number of plumbing commands — commands that are lower level and simpler
> than the porcelain commands you've learned about in the rest of the book. Understanding how Git works at a lower level
> should make it easier to understand why it's doing what it's doing and also to write your own tools and helper scripts
> to make your specific workflow work for you. (p. 452)

That is the honest summary of L36–L38: objects, refs, packs and traces are not trivia, they are the reason `git gc`,
`git reflog` and `GIT_TRACE_SETUP` are predictable rather than magic.

## 12. Graphical interfaces: the appendix's argument

> Git's native environment is in the terminal. New features show up there first, and only at the command line is the full
> power of Git completely at your disposal. But plain text isn't the best choice for all tasks; sometimes a visual
> representation is what you need, and some users are much more comfortable with a point-and-click interface. (p. 453)

The appendix's thesis is that a GUI is a *view*, not a different Git:

> Also note that there's nothing these graphical clients can do that the command-line client can't; the command-line is
> still where you'll have the most power and control when working with your repositories. (p. 453)

> It's important to note that different interfaces are tailored for different workflows. Some clients expose only a
> carefully curated subset of Git functionality, in order to support a specific way of working that the author considers
> effective. (p. 453)

### 12.1 gitk and git-gui

> When you install Git, you also get its visual tools, `gitk` and `git-gui`. (p. 453)

> `gitk` is a graphical history viewer. Think of it like a powerful GUI shell over `git log` and `git grep`. (p. 453)

This container's Git is built without Tk, so neither can be launched here, and the first two transcripts are the
evidence rather than a screenshot:

```bash
$ gitk --all
bash: gitk: command not found
$ git gui
git: 'gui' is not a git command. See 'git --help'.
$ git help -a | tr ' ' '\n' | grep -xE 'gui|gitk'
gitk
gui
```

Git still *lists* both commands in `git help -a`, which is the giveaway: they ship with a full install and this one is a
minimal build. What they render, however, is a `git log` invocation, and that we can run:

> Probably one of the most useful is the `--all` flag, which tells gitk to show commits reachable from any ref, not just
> HEAD. (p. 453)

```bash
$ git log --oneline
b2561d2 Another message
eeb8ab5 My message
e29bd80 Third commit
465eedd Second commit
9995964 First commit
$ git log --all --graph --decorate --oneline
* b2561d2 (HEAD -> master, only-here) Another message
* eeb8ab5 My message
* e29bd80 Third commit
| * 2722674 (experiment) Experiment
|/
* 465eedd (tag: v1.1) Second commit
* 9995964 (tag: v1.0) First commit
```

That ASCII graph is exactly what gitk draws, and the annotations in parentheses are the coloured boxes PG describes:

> On the top is something that looks a bit like the output of `git log --graph`; each dot represents a commit, the lines
> represent parent relationships, and refs are shown as colored boxes. The yellow dot represents HEAD, and the red dot
> represents changes that are yet to become a commit. (p. 454)

The `experiment` branch appears only in the second command because `--all` is the difference between "reachable from
HEAD" and "reachable from any ref" — which is also the difference between missing a colleague's work and finding it.

`git-gui` is the other half:

> `git-gui`, on the other hand, is primarily a tool for crafting commits. It, too, is easiest to invoke from the command
> line: (p. 454)

> On the left is the index; unstaged changes are on top, staged changes on the bottom. You can move entire files between
> the two states by clicking on their icons, or you can select a file for viewing by clicking on its name. (p. 455)

> At top right is the diff view, which shows the changes for the currently-selected file. You can stage individual hunks
> (or individual lines) by right-clicking in this area. (p. 455)

The two-state model is `git status --short` and the two `git diff` forms, and hunk staging is `git add -p`:

```bash
$ git status --short
 M f.txt
$ printf 'y\nn\n' | git add -p
diff --git a/f.txt b/f.txt
index e8823e1..ad3817e 100644
--- a/f.txt
+++ b/f.txt
@@ -1,6 +1,6 @@
 1
 2
-3
+THREE
 4
 5
 6
(1/2) Stage this hunk [y,n,q,a,d,j,J,g,/,e,?]? @@ -22,7 +22,7 @@
 22
 23
 24
-25
+TWENTYFIVE
 26
 27
 28
(2/2) Stage this hunk [y,n,q,a,d,K,g,/,e,?]?
$ git diff --cached | grep -E '^[-+]'
--- a/f.txt
+++ b/f.txt
-3
+THREE
$ git diff | grep -E '^[-+]'
--- a/f.txt
+++ b/f.txt
-25
+TWENTYFIVE
```

Answering `y` then `n` staged the first hunk and left the second in the work tree: the same split git-gui shows as two
lists, and the same reason `git commit` (without `-a`) commits only what the index holds. `git add -p` is also the
closest thing to the "right-click to stage a hunk" gesture that a terminal can offer.

> You can also choose to amend the last commit by choosing the "Amend" radio button, which will update the "Staged
> Changes" area with the contents of the last commit. (p. 455)

That is `git commit --amend` (L29) with a checkbox, and it carries the same warning: amending rewrites the commit, so
anything already pushed needs a force-push.

> `gitk` and `git-gui` are examples of task-oriented tools. Each of them is tailored for a specific purpose (viewing
> history and creating commits, respectively), and omit the features not necessary for that task. (p. 455)

### 12.2 GitHub Desktop and the "Sync" button

> GitHub has created two workflow-oriented Git clients: one for Windows, and one for macOS. These clients are a good
> example of workflow-oriented tools – rather than expose all of Git's functionality, they instead focus on a curated set
> of commonly-used features that work well together. (p. 455)

Both are GUI applications for Windows and macOS; neither can run here, so this section is book material plus a
reproduction of the one thing that is pure Git — the Sync button. PG names the sequence:

> Git internally has separate operations for pushing, fetching, merging, and rebasing, but the GitHub clients collapse all
> of these into one multi-step feature. Here's what happens when you click the Sync button:
> 1. `git pull --rebase`. If this fails because of a merge conflict, fall back to `git pull --no-rebase`.
> 2. `git push`. (p. 458)

Two collaborators on a bare "hub" repository reproduce both branches of that flow. First the happy path, where the
rebase succeeds and history stays linear:

```bash
$ git -C bob-work pull --rebase
From /tmp/vc/maint/sync/hub
   c57c1aa..f8116af  master     -> origin/master
Rebasing (1/1)
Successfully rebased and updated refs/heads/master.
$ git -C bob-work push
To /tmp/vc/maint/sync/hub.git
   f8116af..dc7a5b1  master -> master
$ git -C bob-work log --oneline --graph
* dc7a5b1 Bob changes line 18
* f8116af Alice changes line 2
* 32dc2e8 x
* c57c1aa First commit
```

No merge commit: Bob's one commit was replayed on top of Alice's, which is what step 1 is for. Now the same two steps
when both people touch the same line — the case PG's "fall back" sentence exists for:

```bash
$ git -C carol-work pull --rebase
From /tmp/vc/maint/sync2/hub
   6a85d38..b8cc773  master     -> origin/master
Rebasing (1/1)
Auto-merging f.txt
CONFLICT (content): Merge conflict in f.txt
error: could not apply 80f3c7f... Carol edits line 2
hint: Resolve all conflicts manually, mark them as resolved with
hint: "git add/rm <conflicted_files>", then run "git rebase --continue".
$ git -C carol-work status --short --branch
## HEAD (no branch)
UU f.txt
```

The rebase stopped mid-flight with a detached HEAD — the state L29 warned about, and precisely why a GUI needs the
fallback rule rather than leaving a novice in a detached rebase. Aborting and re-running without `--rebase` gives a
merge instead:

```bash
$ git -C carol-work rebase --abort
$ git -C carol-work pull --no-rebase
Auto-merging f.txt
CONFLICT (content): Merge conflict in f.txt
Automatic merge failed; fix conflicts and then commit the result.
$ sed -n '1,4p' carol-work/f.txt
line1
<<<<<<< HEAD
line2-carol
=======
$ git -C carol-work add f.txt && git -C carol-work commit -qm 'Merge hub into master, resolving line 2'
$ git -C carol-work push
   b8cc773..e1e1877  master -> master
$ git -C carol-work log --oneline --graph
*   e1e1877 Merge hub into master, resolving line 2
|\
| * b8cc773 Alice edits line 2
* | 80f3c7f Carol edits line 2
|/
* 6a85d38 First commit
```

Same conflict, two different shapes of history: rebase rewrites yours and keeps the line straight; merge records both
parents. The client's rule — prefer rebase, fall back to merge — is a policy choice, and after L29 you can now see
exactly what it costs and what it protects.

Two notes from the same pages that matter if you recommend these tools. Neither client needs GitHub:

> You don't need a GitHub account to use these tools. While they're designed to highlight GitHub's service and
> recommended workflow, they will happily work with any repository, and do network operations with any Git host. (p. 457)

And both update themselves, which means the bundled Git does too:

> Both are "evergreen" – updates are downloaded and installed in the background while the applications are open. This
> helpfully includes a bundled version of Git, which means you probably won't have to worry about manually updating it
> again. (p. 457)

That is a real trade-off with everything in this lesson: a bundled Git is a Git whose version you did not choose, which
is why `git --version` and `GIT_TRACE` output are worth checking before blaming a repository.

### 12.3 Other clients

> There are a number of other graphical Git clients, and they run the gamut from specialized, single-purpose tools all
> the way to apps that try to expose everything Git can do. The official Git website has a curated list of the most
> popular clients at <https://git-scm.com/downloads/guis>. (p. 458)

The appendix continues past our assigned range with Visual Studio's built-in tooling (p. 458), which is the same story
in a different costume: an IDE that wraps the plumbing. Nothing in this lesson changes for it — the repository on disk
is still `.git`, and every command in sections 1–10 still works on it.

## 13. Check yourself

1. `git gc --auto` printed nothing. How would you prove it ran, and what would it have done on a repository with 8,000
   loose objects?
2. After `git gc`, `.git/refs/heads/master` exists again but `.git/packed-refs` still lists `master` with an older hash.
   Which one does `git rev-parse master` use, and why?
3. You hard-reset a branch and lost three commits, and `.git/logs/` was deleted by a cleanup script. What are your two
   remaining recovery routes, and what does each one look for?
4. A 400 MB blob was committed and then deleted in the next commit. Explain, in terms of reachability, why a fresh
   clone still downloads it, and why `git gc` alone does not fix it.
5. `git filter-branch` finished but `git count-objects -v` still shows `count: 4, size: 4896`. Is the blob still in your
   history? Will it be pushed? How do you get the disk space back?
6. `GIT_DIR` is set but `GIT_WORK_TREE` is not, and `git status` reports every file as deleted. What is Git using as the
   work tree, and what is the one-line fix?
7. `GIT_DIFF_OPTS=-U0` did nothing. Why, and what are the two spellings that work?
8. `GIT_MERGE_VERBOSITY=0` had no effect on `git merge`. What changed in Git, and how do you get the documented levels?
9. `GIT_NAMESPACE=fork1 git show-ref` shows the same refs as without it, but `GIT_NAMESPACE=fork1 git upload-pack
   --advertise-refs .` shows only one. Explain the difference.
10. A graphical client offers a "Sync" button. Which two commands does it run, and what does it do when the first fails?

### Answers

1. Run it under `GIT_TRACE` (or `GIT_TRACE_PERFORMANCE`): the trace shows `trace: built-in: git gc --auto`. With 8,000
   loose objects it would exceed `gc.auto`'s default threshold and repack, consolidating packs and pruning unreachable
   objects older than the expiry — and, because it runs in the background, the command returns before the work finishes.
2. The loose file. Git reads the ref from `.git/refs` first and falls back to `packed-refs` only when the loose file is
   absent, and nothing updates `packed-refs` until the next `gc`/`pack-refs`.
3. `git fsck --full` (or `--lost-found`) to find `dangling commit` entries, then `git branch <name> <sha>`; and a
   reflog you do have elsewhere — each clone keeps its own `.git/logs`, and a reflog entry in any ref's log can still
   name the commit. Both routes end with the same `git branch` command.
4. The blob is reachable from the older commit's tree, and reachability is what a clone transfers; deleting the file in a
   later commit adds a new tree without it but leaves the old commit in history. `git gc` cannot drop it because it is
   still reachable — the commits themselves have to be rewritten.
5. It is no longer reachable from any ref, so it is not in your history and will not be pushed or cloned: it is loose
   garbage that has not yet expired. `git prune --expire now` deletes it and `count`/`size` drop to zero.
6. Git treats the current working directory as the top of the work tree, which is why files that exist in the real work
   tree look deleted. Fix: set `GIT_WORK_TREE` (or use `git --work-tree=<path>`).
7. PG says the only valid values are `-u<n>` and `--unified=<n>`; `-U` is not accepted, so the variable is ignored.
   Use `-u0` or `--unified=0`.
8. The default merge backend changed to `merge-ort`, which does not consult `GIT_MERGE_VERBOSITY`; the variable is
   documented for the recursive strategy. Pass `-s recursive` to get levels 0–5.
9. The namespace is applied by server-side processes (`upload-pack`, `receive-pack`): the advertisement walks
   `refs/namespaces/<name>/`. Client-side ref iteration in 2.39.5 does not apply it, so `show-ref` reads the ordinary
   refs.
10. `git pull --rebase`, then `git push`; if the rebase hits a conflict, it aborts and runs `git pull --no-rebase`
    instead, producing a merge commit.

## 14. Exercises

1. Build a repository with three loose refs and one annotated tag, run `git gc`, and verify with `git show-ref` and
   `cat .git/packed-refs` that the annotated tag's `^` line is the peeled commit. Then commit again and show that the
   loose ref wins over the stale packed one.
2. Make five commits, hard-reset two of them away, recover with `git reflog`, then delete `.git/logs` and recover the
   same commit with `git fsck --full` and `git fsck --lost-found`.
3. Add a 20 MB random file to a repository, delete it in the next commit, and take the repository from "size-pack in the
   thousands" to `count: 0` using `verify-pack`, `rev-list --objects`, `filter-branch`, and `prune --expire now`.
   Record `git count-objects -v` after each step.
4. Write the environment-variable experiment for any five variables in section 10 that you have not used before, each
   with a transcript that would have shown a *different* result if the variable were unset.
5. Reproduce PG's alias trace with your own alias, then run the same command with `GIT_TRACE` pointed at a file.
6. Create a namespace by hand (`refs/namespaces/qa/refs/heads/...`), advertise it with `git upload-pack
   --advertise-refs`, and explain why the client sees a ref without the namespace prefix.
7. Reproduce the Sync button by hand twice: once where the rebase succeeds, once where it conflicts and you fall back to
   a merge. Compare the two histories with `git log --graph`.
8. Stage one hunk of a two-hunk change with `git add -p` and show the split with `git diff` and `git diff --cached`.
   Then write down what a GUI would draw for the same state.

## 15. Connections

- **L05 (branches)** — `git branch <name> <sha>` is the recovery command in section 4; recovery is only possible because
  a branch is a movable pointer.
- **L29 (rewriting history)** — `filter-branch`, `--amend` and the rebase/merge distinction in the Sync button are that
  lesson's tools, here applied to a repository-wide cleanup.
- **L35 (credentials)** — `GIT_ASKPASS` answers the prompt that L35's helpers were storing answers for.
- **L36 (objects and packs)** — `verify-pack` columns, loose versus packed objects, and the blob/tree/commit split are
  all L36 material; sections 7–9 are L36 applied to a five-megabyte mistake.
- **L37 (refs and protocols)** — `packed-refs` is the on-disk form of the refs L37 created by hand; `GIT_TRACE_PACKET`
  and `GIT_SSH_COMMAND` show that lesson's wire protocol being negotiated.
- **A1 (next, optional)** — bridges to Subversion, Mercurial and Perforce, plus the rest of the appendix, take the same
  plumbing and point it at foreign repositories.

## 16. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Git runs auto gc by itself, usually doing nothing | PG p. 440 | "Occasionally, Git automatically runs a command called "auto gc". Most of the time, this command does nothing" |
| Loose objects and packfile count are the triggers | PG p. 440 | "if there are too many loose objects (objects not in a packfile) or too many packfiles" |
| A full gc packs loose objects | PG p. 440 | "it gathers up all the loose objects and places them in packfiles" |
| The default thresholds are about 7,000 objects or 50 packs | PG p. 440 | "You must have around 7,000 loose objects or more than 50 packfiles for Git to fire up a real gc command" |
| The thresholds are configurable | PG p. 440 | "You can modify these limits with the gc.auto and gc.autopacklimit config settings" |
| gc also packs refs into one file | PG p. 440 | "The other thing gc will do is pack up your references into a single file" |
| Updating a ref writes a loose file, not packed-refs | PG p. 441 | "If you update a reference, Git doesn't edit this file but instead writes a new file to refs/heads" |
| packed-refs is the fallback lookup | PG p. 441 | "it's probably in your packed-refs file" |
| A ^ line marks an annotated tag's peeled commit | PG p. 441 | "which begins with a ^" |
| The ^ line is the commit the tag points to | PG p. 441 | "that line is the commit that the annotated tag points to" |
| Commits are usually lost to a forced delete or hard reset | PG p. 441 | "Generally, this happens because you force-delete a branch that had work on it" |
| A hard reset abandons commits you may still want | PG p. 441 | "or you hard-reset a branch, thus abandoning commits that you wanted something from" |
| The reflog records HEAD every time it moves | PG p. 442 | "Git silently records what your HEAD is every time you change it" |
| update-ref also writes the reflog | PG p. 442 | "The reflog is also updated by the git update-ref command" |
| reflog shows where you have been | PG p. 442 | "You can see where you've been at any time by running git reflog" |
| log -g prints the reflog as commits | PG p. 442 | "which will give you a normal log output for your reflog" |
| Recovery is a branch at the lost commit | PG p. 442 | "you can recover it by creating a new branch at that commit" |
| Finding the hash is the hard part | PG p. 442 | "The trick is finding that latest commit SHA-1" |
| Deleting .git/logs removes the reflog | PG p. 443 | "Because the reflog data is kept in the .git/logs/ directory, you effectively have no reflog" |
| fsck checks database integrity | PG p. 443 | "One way is to use the git fsck utility, which checks your database for integrity" |
| fsck --full lists unpointed-to objects | PG p. 443 | "If you run it with the --full option, it shows you all objects that aren't pointed to by another object" |
| The lost commit appears as a dangling commit | PG p. 443 | "you can see your missing commit after the string "dangling commit"" |
| A clone downloads every version of every file | PG p. 443 | "a git clone downloads the entire history of the project, including every version of every file" |
| One big file is downloaded by every clone | PG p. 443 | "every clone for all time will be forced to download that large file" |
| Reachable history keeps the object forever | PG p. 443 | "Because it's reachable from the history, it will always be there" |
| Removing objects rewrites history | PG p. 443 | "this technique is destructive to your commit history" |
| Every downstream commit object is rewritten | PG p. 443 | "It rewrites every commit object since the earliest tree you have to modify" |
| count-objects reports space usage | PG p. 444 | "you can run the count-objects command to quickly see how much space you're using" |
| size-pack is measured in kilobytes | PG p. 444 | "The size-pack entry is the size of your packfiles in kilobytes" |
| Deleting the file did not remove it from history | PG p. 444 | "removing the file from the previous commit didn't remove it from your history" |
| Every clone pays for the mistake | PG p. 444 | "Every time anyone clones this repository, they will have to clone all 5MB" |
| verify-pack's third column is file size | PG p. 445 | "sorting on the third field in the output, which is file size" |
| verify-pack identifies the big objects | PG p. 445 | "you can identify the big objects by running another plumbing command called git verify-pack" |
| rev-list --objects maps blobs to paths | PG p. 445 | "If you pass --objects to rev-list, it lists all the commit SHA-1s and also the blob SHA-1s with the file paths associated with them" |
| Every downstream commit must be rewritten | PG p. 445 | "You must rewrite all the commits downstream from 7b30847 to fully remove this file from your Git history" |
| index-filter is the tree-filter analogue | PG p. 445 | "The --index-filter option is similar to the --tree-filter option" |
| The removal must happen in the index | PG p. 445 | "you must remove it from the index, not from disk" |
| Index filtering is faster than tree filtering | PG p. 445 | "the process can be much, much faster" |
| --ignore-unmatch tolerates a missing path | PG p. 445 | "The --ignore-unmatch option to git rm tells it not to error out" |
| filter-branch leaves refs/original behind | PG p. 446 | "a new set of refs that Git added when you did the filter-branch under .git/refs/original" |
| Those refs must go before repacking | PG p. 446 | "You need to get rid of anything that has a pointer to those old commits before you repack" |
| The big object survives as a loose object | PG p. 446 | "the big object is still in your loose objects, so it's not gone" |
| It no longer travels on push or clone | PG p. 446 | "it won't be transferred on a push or subsequent clone, which is what is important" |
| prune --expire deletes it completely | PG p. 446 | "you could remove the object completely by running git prune with the --expire option" |
| Git reads environment variables for its behaviour | PG p. 447 | "uses a number of shell environment variables to determine how it behaves" |
| PG's list is not exhaustive | PG p. 447 | "This isn't an exhaustive list of all the environment variables Git pays attention to" |
| GIT_EXEC_PATH locates sub-programs | PG p. 447 | "GIT_EXEC_PATH determines where Git looks for its sub-programs" |
| git --exec-path prints it | PG p. 447 | "You can check the current setting by running git --exec-path" |
| HOME locates the global config | PG p. 447 | "it's where Git looks for the global configuration file" |
| GIT_CONFIG_NOSYSTEM disables the system config | PG p. 447 | "GIT_CONFIG_NOSYSTEM, if set, disables the use of the system-wide configuration file" |
| GIT_PAGER controls paging | PG p. 447 | "GIT_PAGER controls the program used to display multi-page output" |
| GIT_EDITOR controls the editor | PG p. 447 | "GIT_EDITOR is the editor Git will launch when the user needs to edit some text" |
| GIT_DIR locates .git and the search walks upward | PG p. 447 | "Git walks up the directory tree until it gets to ~ or /, looking for a .git directory at every step" |
| The cwd becomes the work tree when only GIT_DIR is set | PG p. 447 | "the current working directory is regarded as the top level of your working tree" |
| GIT_CEILING_DIRECTORIES bounds the search | PG p. 447 | "GIT_CEILING_DIRECTORIES controls the behavior of searching for a .git directory" |
| GIT_INDEX_FILE names the index | PG p. 447 | "GIT_INDEX_FILE is the path to the index file" |
| GIT_OBJECT_DIRECTORY relocates .git/objects | PG p. 447 | "can be used to specify the location of the directory" |
| Alternates are a colon-separated search path | PG p. 448 | "GIT_ALTERNATE_OBJECT_DIRECTORIES is a colon-separated list" |
| Alternates are checked after the object directory | PG p. 448 | "tells Git where to check for objects if they aren't in GIT_OBJECT_DIRECTORY" |
| A pathspec describes paths including wildcards | PG p. 448 | "A "pathspec" refers to how you specify paths to things in Git, including the use of wildcards" |
| GIT_GLOB_PATHSPECS is the default | PG p. 448 | "If GIT_GLOB_PATHSPECS is set to 1, wildcard characters act as wildcards (which is the default)" |
| GIT_NOGLOB_PATHSPECS makes wildcards literal | PG p. 448 | "if GIT_NOGLOB_PATHSPECS is set to 1, wildcard characters only match themselves" |
| GIT_LITERAL_PATHSPECS disables the prefixes too | PG p. 448 | "GIT_LITERAL_PATHSPECS disables both of the above behaviors" |
| GIT_ICASE_PATHSPECS is case-insensitive matching | PG p. 448 | "GIT_ICASE_PATHSPECS sets all pathspecs to work in a case-insensitive manner" |
| Commit metadata comes from the environment first | PG p. 448 | "which uses these environment variables as its primary source of information, falling back to configuration values only if these aren't present" |
| GIT_AUTHOR_DATE sets the author timestamp | PG p. 448 | "GIT_AUTHOR_DATE is the timestamp used for the "author" field" |
| EMAIL is the last-resort address | PG p. 448 | "EMAIL is the fallback email address in case the user.email configuration value isn't set" |
| HTTP goes through curl | PG p. 448 | "Git uses the curl library to do network operations over HTTP" |
| GIT_CURL_VERBOSE exposes curl's messages | PG p. 448 | "GIT_CURL_VERBOSE tells Git to emit all the messages generated by that library" |
| GIT_SSL_NO_VERIFY skips certificate checks | PG p. 448 | "GIT_SSL_NO_VERIFY tells Git not to verify SSL certificates" |
| Low speed thresholds abort a transfer | PG p. 449 | "Git will abort that operation" |
| GIT_HTTP_USER_AGENT sets the agent string | PG p. 449 | "GIT_HTTP_USER_AGENT sets the user-agent string used by Git when communicating over HTTP" |
| The default agent looks like git/2.0.0 | PG p. 449 | "The default is a value like git/2.0.0" |
| GIT_DIFF_OPTS only accepts -u forms | PG p. 449 | "The only valid values are -u<n> or --unified=<n>" |
| GIT_EXTERNAL_DIFF overrides diff.external | PG p. 449 | "GIT_EXTERNAL_DIFF is used as an override for the diff.external configuration value" |
| The diff counters number files in a batch | PG p. 449 | "The former represents which file in a series is being diffed (starting with 1), and the latter is the total number of files in the batch" |
| GIT_MERGE_VERBOSITY drives the recursive strategy | PG p. 449 | "GIT_MERGE_VERBOSITY controls the output for the recursive merge strategy" |
| Level 1 shows only conflicts | PG p. 449 | "1 shows only conflicts" |
| Level 2 adds file changes | PG p. 449 | "2 also shows file changes" |
| Level 4 shows every path processed | PG p. 449 | "4 shows all paths as they are processed" |
| The default level is 2 | PG p. 449 | "The default value is 2" |
| true, 1 and 2 send traces to stderr | PG p. 449 | "the trace category is written to stderr" |
| An absolute path sends traces to a file | PG p. 449 | "the trace output will be written to that file" |
| GIT_TRACE covers general and alias traces | PG p. 449 | "This includes the expansion of aliases" |
| Pack access lines carry a file and an offset | PG p. 450 | "The first field is the packfile being accessed, the second is the offset within that file" |
| GIT_TRACE_PACKET traces packets | PG p. 450 | "GIT_TRACE_PACKET enables packet-level tracing for network operations" |
| GIT_TRACE_PERFORMANCE times invocations | PG p. 450 | "GIT_TRACE_PERFORMANCE controls logging of performance data" |
| Performance lines say how long a command took | PG p. 450 | "The output shows how long each particular git invocation takes" |
| GIT_TRACE_SETUP reports repository discovery | PG p. 451 | "GIT_TRACE_SETUP shows information about what Git is discovering about the repository and environment" |
| GIT_SSH replaces ssh | PG p. 451 | "a program that is invoked instead of ssh when Git tries to connect to an SSH host" |
| GIT_SSH cannot pass extra arguments | PG p. 451 | "it won't support extra command-line parameters" |
| GIT_SSH_COMMAND is the richer alternative | PG p. 451 | "To support extra command-line parameters, you can use GIT_SSH_COMMAND" |
| GIT_SSH_COMMAND is shell-interpreted | PG p. 451 | "The command is interpreted by the shell" |
| GIT_ASKPASS overrides core.askpass | PG p. 452 | "GIT_ASKPASS is an override for the core.askpass configuration value" |
| The askpass program answers on stdout | PG p. 452 | "should return the answer on stdout" |
| GIT_NAMESPACE equals --namespace | PG p. 452 | "GIT_NAMESPACE controls access to namespaced refs, and is equivalent to the --namespace flag" |
| Namespaces are mostly a server-side feature | PG p. 452 | "This is mostly useful on the server side" |
| GIT_FLUSH forces non-buffered stdout | PG p. 452 | "GIT_FLUSH can be used to force Git to use non-buffered I/O when writing incrementally to stdout" |
| GIT_REFLOG_ACTION writes the reflog text | PG p. 452 | "GIT_REFLOG_ACTION lets you specify the descriptive text written to the reflog" |
| The chapter is about plumbing commands | PG p. 452 | "commands that are lower level and simpler than the porcelain commands" |
| The terminal is Git's native environment | PG p. 453 | "Git's native environment is in the terminal" |
| GUI clients cannot do more than the CLI | PG p. 453 | "there's nothing these graphical clients can do that the command-line client can't" |
| Interfaces are tailored to workflows | PG p. 453 | "different interfaces are tailored for different workflows" |
| gitk and git-gui ship with Git | PG p. 453 | "When you install Git, you also get its visual tools, gitk and git-gui" |
| gitk is a history viewer | PG p. 453 | "gitk is a graphical history viewer" |
| gitk shells out to log and grep | PG p. 453 | "Think of it like a powerful GUI shell over git log and git grep" |
| --all shows commits from any ref | PG p. 453 | "Probably one of the most useful is the --all flag, which tells gitk to show commits reachable from any ref, not just HEAD" |
| Dots and lines are commits and parents | PG p. 454 | "each dot represents a commit, the lines represent parent relationships" |
| Yellow is HEAD, red is uncommitted change | PG p. 454 | "The yellow dot represents HEAD, and the red dot represents changes that are yet to become a commit" |
| git-gui is for crafting commits | PG p. 454 | "git-gui, on the other hand, is primarily a tool for crafting commits" |
| git-gui is also launched from the command line | PG p. 454 | "It, too, is easiest to invoke from the command line" |
| git-gui's index view splits staged from unstaged | PG p. 455 | "On the left is the index; unstaged changes are on top, staged changes on the bottom" |
| Whole files move by clicking icons | PG p. 455 | "You can move entire files between the two states by clicking on their icons" |
| Hunks and lines are staged inside the diff view | PG p. 455 | "You can stage individual hunks (or individual lines) by right-clicking in this area" |
| Amend updates the staged area from the last commit | PG p. 455 | "which will update the "Staged Changes" area with the contents of the last commit" |
| gitk and git-gui are task-oriented | PG p. 455 | "gitk and git-gui are examples of task-oriented tools" |
| Each tool omits features it does not need | PG p. 455 | "Each of them is tailored for a specific purpose" |
| GitHub's clients are workflow-oriented | PG p. 455 | "GitHub has created two workflow-oriented Git clients" |
| They expose a curated subset | PG p. 455 | "they instead focus on a curated set of commonly-used features that work well together" |
| The two clients behave alike | PG p. 456 | "They are designed to look and work very much alike" |
| The repository list sits on the left | PG p. 456 | "On the left is the list of repositories the client is tracking" |
| A commit-input area sits in the centre | PG p. 456 | "In the center is a commit-input area" |
| A GitHub account is not required | PG p. 457 | "You don't need a GitHub account to use these tools" |
| They work with any Git host | PG p. 457 | "they will happily work with any repository, and do network operations with any Git host" |
| Both clients update themselves | PG p. 457 | "Both are "evergreen"" |
| Updates include a bundled Git | PG p. 457 | "updates are downloaded and installed in the background while the applications are open" |
| The intended flow is GitHub Flow | PG p. 457 | "The intended workflow for this tool is sometimes called the "GitHub Flow."" |
| Git keeps push, fetch, merge and rebase apart | PG p. 458 | "Git internally has separate operations for pushing, fetching, merging, and rebasing" |
| The client collapses them into one feature | PG p. 458 | "the GitHub clients collapse all of these into one multi-step feature" |
| Sync runs pull --rebase first | PG p. 458 | "git pull --rebase. If this fails because of a merge conflict, fall back to git pull --no-rebase" |
| The fallback is pull --no-rebase | PG p. 458 | "fall back to git pull --no-rebase" |
| The official site curates other clients | PG p. 458 | "The official Git website has a curated list of the most popular clients" |
| Visual Studio ships Git tooling | PG p. 458 | "Git in Visual Studio" |
| Those tools are suited to their workflow | PG p. 458 | "These tools are very well-suited for the workflow they're designed for" |
