# Submodules, bundles, replace and archives

Three unrelated-looking tools live on PG's pages 298–329, and they share one property: each lets you **work with
something that is not in this repository**. A submodule is another repository nested inside yours; a bundle is a
repository in a single file you can email; `git replace` is another object pretending to be one of yours. All three
are escape hatches from "everything lives in one history", and all three are sharp.

## Part one: submodules

### 1. The problem

> It often happens that while working on one project, you need to use another project from within it. Perhaps it's a
> library that a third party developed or that you're developing separately and using in multiple parent projects. A
> common issue arises in these scenarios: you want to be able to treat the two projects as separate yet still be able
> to use one from within the other. (p. 298)

PG lists the two obvious answers and why they hurt: installing the library from a package manager makes it hard to
customise and hard to guarantee every deployment has it; copying the code into your tree means your local fixes
diverge from upstream and you cannot easily pull their updates. A submodule is the third answer — keep the
repository separate, but record in your tree *exactly which commit of it* you are using.

### 2. Adding a submodule

```bash
$ git submodule add ../DbConnector
Cloning into '/tmp/vc/sub/MainProject/DbConnector'...
done.
$ git status
On branch master
Changes to be committed:
	new file:   .gitmodules
	new file:   DbConnector
```

Two additions, exactly as PG describes. The first is `.gitmodules`:

```bash
$ cat .gitmodules
[submodule "DbConnector"]
	path = DbConnector
	url = ../DbConnector
```

> This is a configuration file that stores the mapping between the project's URL and the local subdirectory you've
> pulled it into. … It's important to note that this file is version-controlled with your other files, like your
> `.gitignore` file. It's pushed and pulled with the rest of your project. This is how other people who clone this
> project know where to get the submodule projects from. (p. 299)

> Since the URL in the `.gitmodules` file is what other people will first try to clone/fetch from, make sure to use a
> URL that they can access if possible. … You can overwrite this value locally with
> `git config submodule.DbConnector.url PRIVATE_URL` for your own use. (p. 299)

That second half is the practical tip: commit a URL everyone can reach, and point your own clone somewhere else
locally when you need to. A relative URL (as here, `../DbConnector`) is often the right answer for a monorepo of
related projects, since it resolves relative to wherever the superproject was cloned from.

The second addition is the interesting one:

```bash
$ git diff --cached
diff --git a/DbConnector b/DbConnector
new file mode 160000
index 0000000..1814c93
--- /dev/null
+++ b/DbConnector
@@ -0,0 +1 @@
+Subproject commit 1814c93bce37b29ec3240266e028ac829043143d
```

> Although DbConnector is a subdirectory in your working directory, Git sees it as a submodule and doesn't track its
> contents when you're not in that directory. Instead, Git sees it as a particular commit from that repository.
> (p. 300)

```bash
$ git diff --cached --submodule
Submodule DbConnector 0000000...1814c93 (new submodule)
```

Same fact, readable. And in the commit itself:

```bash
$ git commit -m 'Add DbConnector module'
 create mode 100644 .gitmodules
 create mode 160000 DbConnector
```

> Notice the 160000 mode for the DbConnector entry. That is a special mode in Git that basically means you're
> recording a commit as a directory entry rather than a subdirectory or a file. (p. 300)

`160000` is the whole trick. Mode `100644` is a file, `040000` is a tree, `120000` is a symlink, and `160000` is a
**gitlink**: a tree entry whose content is the hash of a commit in *another* repository. Your superproject does not
contain their history; it contains a pointer into it (L36 explains why this is really just a tree entry like any
other).

One modern snag, reproduced because it will bite you on your first attempt:

```bash
$ git submodule add ../DbConnector
fatal: transport 'file' not allowed
fatal: clone of '/tmp/vc/sub/DbConnector' into submodule path '.../DbConnector' failed
```

Since Git 2.38 the `file` transport is blocked in submodule operations by default, so adding a submodule from a local
path needs `git -c protocol.file.allow=always submodule add …` (or `protocol.file.allow=always` in your config). It is
a security fix for a recursive-clone attack, not a bug, and it does not affect `https://` URLs — all three
transcripts in this lesson that use a local path run with that setting.

### 3. Cloning a project with submodules

> When you clone such a project, by default you get the directories that contain submodules, but none of the files
> within them yet (pp. 300–301)

```bash
$ git clone MainProject BobsProject
$ ls
DbConnector  Makefile  src
$ ls -A DbConnector
$
```

> The DbConnector directory is there, but empty. You must run two commands from the main project: `git submodule init`
> to initialize your local configuration file, and `git submodule update` to fetch all the data from that project and
> check out the appropriate commit listed in your superproject (p. 301)

```bash
$ git submodule init
Submodule 'DbConnector' (/tmp/vc/sub/DbConnector) registered for path 'DbConnector'
$ git submodule update
Cloning into '/tmp/vc/sub/BobsProject/DbConnector'...
done.
Submodule path 'DbConnector': checked out '1814c93bce37b29ec3240266e028ac829043143d'
$ ls DbConnector/src
db.c
```

The short form is one flag:

```bash
$ git clone --recurse-submodules MainProject Fast
$ ls Fast/DbConnector/src
db.c
```

> If you already cloned the project and forgot `--recurse-submodules`, you can combine the `git submodule init` and
> `git submodule update` steps by running `git submodule update --init`. To also initialize, fetch and checkout any
> nested submodules, you can use the foolproof `git submodule update --init --recursive`. (p. 302)

"Foolproof" is the right word: `--init --recursive` is the incantation to remember, because a submodule can contain
submodules of its own.

### 4. Consuming upstream changes

> If you want to check for new work in a submodule, you can go into the directory and run `git fetch` and `git merge`
> the upstream branch to update the local code. (p. 302)

That works, and then your superproject is dirty in a specific way. Watch `git status` with the summary setting on:

```bash
$ git config status.submodulesummary 1
$ git status
	modified:   DbConnector (new commits)

Submodules changed but not updated:

* DbConnector 1814c93...014f60f (1):
  > master-only change
```

> If you set the configuration setting `status.submodulesummary`, Git will also show you a short summary of changes to
> your submodules (p. 304)

The `>` arrows mean commits the submodule checkout *has* that the superproject has not recorded yet. The `git diff`
form is what you commit:

```bash
$ git diff --submodule=log
Submodule DbConnector 1814c93..7908ca2:
  > catch non-null terminated lines
  > more robust error handling
```

PG shows that log inline from plain `git diff` (p. 304) because that was the old default; modern Git prints the raw
`Subproject commit …` pair unless you pass `--submodule=log` or set `diff.submodule log`. Worth knowing, because the
inline log is genuinely the best review aid here:

> This is pretty cool as we can actually see the log of commits that we're about to commit to in our submodule.
> (p. 305)

Doing the fetch by hand is optional:

> If you run `git submodule update --remote`, Git will go into your submodules and fetch and update for you. (p. 303)

```bash
$ git submodule update --remote DbConnector
   1814c93..014f60f  master     -> origin/master
 * [new branch]      stable     -> origin/stable
Submodule path 'DbConnector': checked out '014f60f0e314b2443773d777b33818eaf8c9aa59'
```

By default that follows the remote's `HEAD`:

> This command will by default assume that you want to update the checkout to the default branch of the remote
> submodule repository (the one pointed to by HEAD on the remote). You can, however, set this to something different
> if you want. (p. 303)

> you can set it in either your `.gitmodules` file (so everyone else also tracks it), or just in your local
> `.git/config` file (p. 303)

```bash
$ git config -f .gitmodules submodule.DbConnector.branch stable
$ git submodule update --remote
Submodule path 'DbConnector': checked out '7908ca23ce5f52fc11808ee0bfa51e3970c8dd12'
```

`-f .gitmodules` writes to the **committed** file, so the choice travels with the repository; leaving `-f` off writes
to your local config and is a personal preference. Note that `branch = stable` then appears in `git diff` as part of
what you are committing — a config change is a real change to review.

> Git will by default try to update all of your submodules when you run `git submodule update --remote`. If you have a
> lot of them, you may want to pass the name of just the submodule you want to try to update. (p. 305)

### 5. The other side: pulling a superproject that moved its pointer

> Simply executing `git pull` to get your newly committed changes is not enough (p. 305)

```bash
$ git pull
   1814c93..014f60f  master     -> origin/master
 * [new branch]      stable     -> origin/stable
Updating 13adfde..8648255
Fast-forward
 .gitmodules | 1 +
 DbConnector | 2 +-
$ git status
	modified:   DbConnector (new commits)

* DbConnector 7908ca2...1814c93 (2):
  < catch non-null terminated lines
```

> By default, the `git pull` command recursively fetches submodules changes, as we can see in the output of the first
> command above. However, it does not update the submodules. This is shown by the output of the `git status` command,
> which shows the submodule is "modified", and has "new commits". What's more, the brackets showing the new commits
> point left (<), indicating that these commits are recorded in MainProject but are not present in the local
> DbConnector checkout. To finalize the update, you need to run `git submodule update` (p. 306)

```bash
$ git submodule update --init --recursive
Submodule path 'DbConnector': checked out '7908ca23ce5f52fc11808ee0bfa51e3970c8dd12'
$ git status --short
$
```

> Note that to be on the safe side, you should run `git submodule update` with the `--init` flag in case the
> MainProject commits you just pulled added new submodules, and with the `--recursive` flag if any submodules have
> nested submodules. (p. 306)

> If you want to automate this process, you can add the `--recurse-submodules` flag to the `git pull` command (since
> Git 2.14). (p. 306)

This `<`/`>` asymmetry is the single most useful diagnostic in the whole feature: **left means "recorded upstream but
not checked out here"; right means "checked out here but not recorded upstream"**. If your submodule is dirty with
`<` arrows, you have not finished pulling; with `>` arrows, you have work to commit.

### 6. Working inside a submodule: the detached HEAD trap

> Git would get the changes and update the files in the subdirectory but will leave the sub-repository in what's called
> a "detached HEAD" state. This means that there is no local working branch (like master, for example) tracking
> changes. With no working branch tracking changes, that means even if you commit changes to the submodule, those
> changes will quite possibly be lost the next time you run `git submodule update`. (p. 307)

Not "possibly" — demonstrably. Commit inside a submodule that `update` checked out:

```bash
$ cd DbConnector
$ git status
HEAD detached at 7908ca2
$ printf 'local fix\n' >> src/db.c
$ git commit -am "local fix"
$ git log --oneline -1
58d1d94 local fix
$ cd ..
$ git submodule update --remote
Submodule path 'DbConnector': checked out '7908ca23ce5f52fc11808ee0bfa51e3970c8dd12'
$ cd DbConnector && git log --oneline -1
7908ca2 catch non-null terminated lines
```

`58d1d94` is gone from every branch and from `git log --all`. It survives only in the submodule's reflog:

```bash
$ git reflog -2
7908ca2 HEAD@{0}: checkout: moving from 58d1d944efcb49c0cc61d7bdbf5b1070eaf1f67d to 7908ca23ce5f52fc11808ee0bfa51e3970c8dd12
58d1d94 HEAD@{1}: commit: local fix
```

That is L29 and L38 paying off: "lost" in Git means "unreachable", and the reflog keeps it reachable for a while. The
fix is the one PG gives: check out a branch inside the submodule before you commit.

> If you forget the `--rebase` or `--merge`, Git will just update the submodule to whatever is on the server and reset
> your project to a detached HEAD state. (p. 308)

With a branch checked out, the update can integrate instead of overwrite:

```bash
$ git submodule update --remote --rebase
Submodule path 'DbConnector': rebased into '5d60ef9bbebf5a0c1c1050f242ceeb54ad58da94'
```

And when the same lines changed on both sides:

```bash
$ git submodule update --remote --merge
Auto-merging src/db.c
CONFLICT (content): Merge conflict in src/db.c
Automatic merge failed; fix conflicts and then commit the result.
fatal: Unable to merge '1dc849af5c994e3563b6b4515b8a01e1e1138935' in submodule path 'DbConnector'
```

> If you made changes that conflict with something changed upstream, Git will let you know when you run the update.
> (p. 309)

And if you have *uncommitted* changes in the submodule, the update refuses even earlier:

```bash
error: Your local changes to the following files would be overwritten by merge:
	src/db.c
Aborting
fatal: Unable to merge '1dc849a…' in submodule path 'DbConnector'
```

Either way the fix is inside the submodule: resolve, `git add src/db.c`, commit there, then record the new pointer in
the superproject.

### 7. Publishing: the superproject must not outrun its submodule

> If we commit in the main project and push it up without pushing the submodule changes up as well, other people who
> try to check out our changes are going to be in trouble since they will have no way to get the submodule changes
> that are depended on. Those changes will only exist on our local copy. (p. 309)

```bash
$ git push --recurse-submodules=check
The following submodule paths contain changes that can
not be found on any remote:
  DbConnector

Please try

	git push --recurse-submodules=on-demand
```

Exit status 128, nothing pushed. `check` is the guard: it refuses to publish a pointer that nobody else can resolve,
which is the failure mode that makes a cloned repository unbuildable.

> If you want the "check" behavior to happen for all pushes, you can make this behavior the default by doing
> `git config push.recurseSubmodules check`. (p. 310)

> The other option is to use the "on-demand" value, which will try to do this for you. (p. 310)

```bash
$ git push --recurse-submodules=on-demand
Pushing submodule 'DbConnector'
Everything up-to-date
The following submodule paths contain changes that can
not be found on any remote:
  DbConnector
```

That failure is not PG's, it is mine, and it is instructive: `on-demand` runs `git push` **inside** the submodule, so
it pushes whatever that submodule's checked-out branch tracks. Our branch was a local `localwork` with no upstream, so
the inner push had nothing to do. After `git push -u origin localwork:stable` in the submodule, the same command
finished:

```bash
$ git push --recurse-submodules=on-demand
To /tmp/vc/sub/main.git
   22304ca..3b819b9  master -> master
```

> As you can see there, Git went into the DbConnector module and pushed it before pushing the main project. (p. 310)

The ordering is the point: submodule first, superproject second, so no window exists in which the published pointer
is unresolvable.

### 8. When two branches record divergent submodule commits

This is the part of submodules people fear, and it is worth seeing that it is survivable. Two clones each recorded a
different commit of the same submodule; merging them gives:

```bash
$ git merge origin/master
Failed to merge submodule DbConnector (commits don't follow merge-base)
CONFLICT (submodule): Merge conflict in DbConnector
Recursive merging with submodules currently only supports trivial cases.
Please manually handle the merging of each conflicted submodule.
```

PG's older wording for the same situation is the message everyone quotes:

> warning: Failed to merge submodule DbConnector (merge following commits not found) (p. 311)

> So basically what has happened here is that Git has figured out that the two branches record points in the
> submodule's history that are divergent and need to be merged. (p. 311)

> If one of the commits is a direct ancestor of the other (a fast-forward merge), then Git will simply choose the
> latter for the merge, so that works fine. Git will not attempt even a trivial merge for you, however. If the
> submodule commits diverge and need to be merged, you will get something like this (p. 311)

> Strangely, Git doesn't really give you much information to help out here, not even the SHA-1s of the commits of both
> sides of the history. Fortunately, it's simple to figure out. If you run `git diff` you can get the SHA-1s of the
> commits recorded in both branches you were trying to merge. (p. 311)

The resolution is mechanical, and it is the whole reason the gitlink is a *commit*:

```bash
$ git diff --name-only --diff-filter=U
DbConnector
$ cd DbConnector
$ git merge 6def8c3          # bring the other side's work into the submodule
$ cd ..
$ git add DbConnector        # record the merged submodule commit
$ git commit -m "Merge B: submodule conflict resolved"
$ git log --oneline --graph -3
*   34af89f Merge B: submodule conflict resolved
|\
| * 17ee3a3 B: submodule with pointer to the pooling work
* | c16688d A: submodule at stable work
|/
```

The conflict was in the *pointer*, so you resolve it by producing a submodule commit that contains both sides and
then pointing at it. Nothing about the superproject's files was ever in conflict.

PG notes the case where Git helps:

> If a merge commit exists in the submodule directory that contains both commits in its history, Git will suggest it to
> you as a possible solution. (p. 313)

> It's confusing because who would expect it to try to do this? (p. 313)

> The suggested command Git is providing will update the index as though you had run `git add` … You probably
> shouldn't do this though. You can just as easily go into the submodule directory, see what the difference is,
> fast-forward to this commit, test it properly, and then commit it. (p. 313)

Good advice for the same reason as always: the suggestion accepts a pointer without running anything.

### 9. Tips and branch switching

> For example, let's say we want to start a new feature or do a bugfix and we have work going on in several submodules.
> We can easily stash all the work in all our submodules. (p. 314)

```bash
$ git submodule foreach 'git stash'
Entering 'DbConnector'
No local changes to save
```

`foreach` runs any command in every submodule, which is how you avoid seven `cd`s. PG's aliases follow from the same
frustration:

> You may want to set up some aliases for some of these commands as they can be quite long and you can't set
> configuration options for most of them to make them defaults. (p. 315)

```bash
$ git config alias.sdiff '!'"git diff && git submodule foreach 'git diff'"
$ git config alias.spush 'push --recurse-submodules=on-demand'
$ git config alias.supdate 'submodule update --remote --merge'
```

Branch switching with submodules used to be the classic bug (pp. 315–317): switch away from a branch that added a
submodule and the directory stays behind as untracked; switch back and it is empty.

> Newer Git versions (Git >= 2.13) simplify all this by adding the `--recurse-submodules` flag to the `git checkout`
> command, which takes care of placing the submodules in the right state for the branch we are switching to. (p. 316)

> This can be really confusing, so it's a good idea to always `git checkout --recurse-submodules` when your project
> has submodules. (p. 317)

> Luckily, you can tell Git (>=2.14) to always use the `--recurse-submodules` flag by setting the configuration option
> `submodule.recurse`: `git config submodule.recurse true`. As noted above, this will also make Git recurse into
> submodules for every command that has a `--recurse-submodules` option (except `git clone`). (p. 317)

`submodule.recurse true` is the setting that makes the whole thing feel like one repository; remember the `git clone`
exception, which is why `clone --recurse-submodules` is still the separate flag.

> If you are switching between branches that record the submodule at different commits, upon executing `git status` the
> submodule will appear as "modified", and indicate "new commits". That is because the submodule state is by default
> not carried over when switching branches. (p. 317)

## Part two: bundles

### 10. A repository in one file

> The `bundle` command will package up everything that would normally be pushed over the wire with a `git push` command
> into a binary file that you can email to someone or put on a flash drive, then unbundle into another repository.
> (p. 319)

```bash
$ git bundle create repo.bundle HEAD master
$ ls -l repo.bundle
527 bytes
```

Two commits, one 527-byte file that *is* a git remote:

```bash
$ git clone ./repo.bundle FromBundle
Cloning into 'FromBundle'...
$ cd FromBundle && git log --oneline
5c7cd62 Second commit
51d516b First commit
```

> If you don't include HEAD in the references, you have to also specify `-b master` or whatever branch is included
> because otherwise it won't know what branch to check out. (p. 320)

Sending work back the other way needs a **range**, because a bundle has to be self-contained from a base the receiver
already has:

> Unlike the network protocols which figure out the minimum set of data to transfer over the network for us, we'll
> have to figure this out manually. (p. 320)

```bash
$ git bundle create commits.bundle master ^51d516b
$ git bundle verify commits.bundle
/tmp/vc/bund/commits.bundle is okay
The bundle contains this ref:
3c06924a8ee7c57db06fbf25f869c8687a4c5534 refs/heads/master
The bundle requires this ref:
51d516bd7f48c3d01e608ae5292d5268fc56b5b3
The bundle uses this hash algorithm: sha1
$ git bundle list-heads commits.bundle
3c06924a8ee7c57db06fbf25f869c8687a4c5534 refs/heads/master
```

PG's transcript says `The bundle contains 1 ref` and `The bundle requires these 1 ref`; Git now prints counts in words
and adds the hash algorithm line, which is the SHA-256 future showing through (L36). The meaning is unchanged.

> The first command is the `bundle verify` command that will make sure the file is actually a valid Git bundle and
> that you have all the necessary ancestors to reconstitute it properly. (p. 321)

And when it does not:

```bash
$ git bundle verify too-new.bundle        # in a repository with no history
error: Repository lacks these prerequisite commits:
error: 37e4a7a38f9b41a2c3a63baec1d231de071f4eb5
$ git fetch too-new.bundle master:x
error: Repository lacks these prerequisite commits:
error: 37e4a7a38f9b41a2c3a63baec1d231de071f4eb5
```

> If the bundler had created a bundle of just the last two commits they had done, rather than all three, the original
> repository would not be able to import it, since it is missing requisite history. (p. 321)

`git bundle list-heads` still works without the history, which makes it the right first command on an unknown
bundle — you can see what is inside before you decide you have the prerequisites for it.

> So, `git bundle` can be really useful for sharing or doing network-type operations when you don't have the proper
> network or shared repository to do so. (p. 322)

The 2020s equivalent use case is worth adding: bundles are how you seed a clone through a proxy, archive a
repository with its refs, or move work between two machines with no shared network at all. A bundle of
`--all` plus `HEAD` is a complete backup that any Git can clone.

### 10b. Archives: the other way to export

The lesson title promises archives, and the book puts them in a later chapter (L33), so
this is an observation rather than a cited claim — but the distinction matters next to bundles:

```bash
$ git archive --format=tar --prefix=project-1.0/ master | tar -tf -
project-1.0/
project-1.0/f.txt
$ git archive --format=zip --output=project-1.0.zip master
$ ls -l project-1.0.zip
170 bytes
```

An archive is **a snapshot of one tree**, with no history and no refs: 170 bytes for this repository, against 527 for
a bundle of the same two commits. `--prefix` adds the top-level directory every tarball needs. Two consequences worth
carrying: an archive cannot be cloned or fetched from (it is the thing you deploy, not the thing you develop from),
and anything not committed — ignored files, submodule contents, local changes — is simply absent. Bundles move
*history*; archives move *content*.

## Part three: replace

### 11. Pretending one object is another

> As we've emphasized before, the objects in Git's object database are unchangeable, but Git does provide an
> interesting way to pretend to replace objects in its database with other objects. The `replace` command lets you
> specify an object in Git and say "every time you refer to this object, pretend it's a different object". (p. 322)

The worked example is a real one: you want a short history for new developers and a long one for archaeology, without
rewriting every commit (because parentage feeds the hashes).

```bash
$ git log --oneline --decorate
4ef119d (HEAD -> master) Fifth commit
1a39962 (project-history/master, history) Fourth commit
a79a777 Third commit
c931518 Second commit
f05fab5 First commit
$ git push project-history history:master
 * [new branch]      history -> master
```

> So, what we're going to do is create an initial commit object as our base point with instructions, then rebase the
> remaining commits (four and five) on top of it. (p. 325)

> We can create our base commit using the `commit-tree` command, which just takes a tree and will give us a brand new,
> parentless commit object SHA-1 back. (p. 325)

```bash
$ base=$(echo 'Get history from blah blah blah' | git commit-tree a79a777^{tree})
$ git log --oneline -1 --format='%h %s'
b379969 Get history from blah blah blah
$ git rebase --onto "$base" a79a777
Rebasing (1/2)
Rebasing (2/2)
Successfully rebased and updated refs/heads/master.
$ git log --oneline --decorate
6dcdd60 (HEAD -> master) Fifth commit
40421a0 Fourth commit
b379969 Get history from blah blah blah
```

> now we've re-written our recent history on top of a throw away base commit that now has instructions in it on how to
> reconstitute the entire history if we wanted to (p. 327)

Modern rebase prints its progress counter where PG's 2014 transcript printed `First, rewinding head to replay your
work on top of it…` and `Applying: fourth commit` (p. 326); the result is identical.

Now the collaborator with the truncated clone joins the two histories:

```bash
$ git log --oneline master
6dcdd60 Fifth commit
40421a0 Fourth commit
b379969 Get history from blah blah blah
$ git remote add project-history ../project-history.git
$ git fetch project-history
 * [new branch]      master     -> project-history/master
$ git log --oneline project-history/master
1a39962 Fourth commit
a79a777 Third commit
c931518 Second commit
f05fab5 First commit
```

> To combine them, you can simply call `git replace` with the commit you want to replace and then the commit you want
> to replace it with. So we want to replace the "fourth" commit in the master branch with the "fourth" commit in the
> project-history/master branch (p. 328)

```bash
$ git replace 40421a0 1a39962
$ git log --oneline master
6dcdd60 Fifth commit
40421a0 Fourth commit
a79a777 Third commit
c931518 Second commit
f05fab5 First commit
```

> Without having to change all the SHA-1s upstream, we were able to replace one commit in our history with an entirely
> different commit and all the normal tools (bisect, blame, etc) will work how we would expect them to. (p. 328)

The trick to understand, and the one that makes `replace` both magical and dangerous:

> Interestingly, it still shows 81a708d as the SHA-1, even though it's actually using the c6e1e95 commit data that we
> replaced it with. Even if you run a command like `cat-file`, it will show you the replaced data (p. 329)

```bash
$ git cat-file -p 40421a0
tree d976b84990e6c79edb50292a2368ca78bce65301
parent a79a777fe747c0d2c8cb60522790534aa1d6ffad
...
Fourth commit
```

The object *named* `40421a0` (whose real parent was the placeholder `b379969`) now presents the real parentage. Every
command that walks history sees the substituted graph; the name never changes.

> Another interesting thing is that this data is kept in our references (p. 329)

```bash
$ git for-each-ref | tail -2
1a39962fff65b7807f1ee2bba8f701da073e881a commit	refs/remotes/project-history/master
1a39962fff65b7807f1ee2bba8f701da073e881a commit	refs/replace/40421a0a6f877974aa5233da34bfde23540262de
```

A replacement is a ref under `refs/replace/`, mapping *old name* → new object. That is the whole mechanism: no
rewriting, just one more ref that Git consults before it reads an object. Which means it is local unless you push
those refs explicitly, and it is invisible to anyone who has not done the same:

```bash
$ git replace -l
40421a0a6f877974aa5233da34bfde23540262de
$ git --no-replace-objects log --oneline master
6dcdd60 Fifth commit
40421a0 Fourth commit
b379969 Get history from blah blah blah
$ git replace -d 40421a0
Deleted replace ref '40421a0a6f877974aa5233da34bfde23540262de'
```

`--no-replace-objects` (or `GIT_NO_REPLACE_OBJECTS=1`) is the escape hatch when you need the raw truth — and it is why
`git replace` is a debugging and history-surgery tool rather than something to build a workflow on.

## 12. Limits and failure modes

- **Submodules record commits, not contents** (p. 300). Nothing in your worktree is in your history.
- **A clone does not populate submodules** (pp. 300–301): `--recurse-submodules`, or `update --init --recursive`.
- **`git pull` fetches submodule data but does not check it out** (p. 306); `<` arrows mean you are not done.
- **A submodule checkout is a detached HEAD** (p. 307); commits made there are unreachable after the next `update`.
  Recover via the submodule's reflog (L29), and work on a branch (p. 307).
- **`--remote` without `--rebase`/`--merge` overwrites** (p. 308).
- **Pushing the superproject first strands your collaborators** (pp. 309–310); use `--recurse-submodules=check`.
- **`on-demand` pushes whatever the submodule's branch tracks** — a branch with no upstream is silently a no-op.
- **Divergent pointers conflict in the superproject** (p. 311); resolve inside the submodule, then `git add`.
- **Local-path submodules are blocked by default** since Git 2.38; enable `protocol.file.allow` deliberately.
- **`git clean` will not delete a submodule directory without `-ff`** (L30).
- **A bundle is not a backup of your remote-tracking refs unless you include them**: `git bundle create x.bundle --all`.
- **A bundle must include a base the receiver has** (p. 321), or `verify` and `fetch` both refuse.
- **`replace` is local and silent** (p. 329): refs under `refs/replace/` are not pushed by a normal push, and
  `git log` looks normal to someone who has not done it. Never use it to "fix" history you intend to share; rewrite
  properly (L38).

## 13. Check yourself

1. What does the superproject actually store for a submodule?
2. What is mode `160000`, and what are the modes for a file and a directory?
3. What does `.gitmodules` hold, and why must it be committed?
4. What two commands populate submodules in an existing clone, and what is the single-flag shortcut?
5. What do the `<` and `>` arrows in `status.submodulesummary` mean?
6. Why is a commit made in a detached submodule "lost" after `submodule update`, and how do you recover it?
7. What does `git push --recurse-submodules=check` protect against, and what does `on-demand` do instead?
8. How do you resolve a `CONFLICT (submodule)`?
9. What does `git bundle create x.bundle master ^abc123` contain, and what must the receiver have?
10. What does `git replace A B` change, and what does it not change?
11. Where do replacements live, and how do you see history without them?

### Answers

1. A gitlink: the hash of one commit in the other repository (p. 300).
2. A gitlink; `100644` for a file and `040000` for a tree (p. 300).
3. The mapping from submodule name to path and URL; it is committed "with your other files" so clones know where to
   fetch from (p. 299).
4. `git submodule init` then `git submodule update`; `--recurse-submodules` on clone, or `update --init --recursive`
   after the fact (pp. 301–302).
5. `<`: commits recorded in the superproject that the submodule checkout lacks; `>`: commits checked out that the
   superproject has not recorded (pp. 304–306).
6. Because there is no branch pointing at it; recover from the submodule's reflog (p. 307, L29).
7. It refuses to publish a superproject pointer whose submodule commits are not on any remote; `on-demand` pushes the
   submodules first, then the superproject (p. 310).
8. Produce a submodule commit containing both sides (merge inside the submodule), then `git add` the submodule path and
   commit (pp. 311–312).
9. The commits reachable from `master` but not from `abc123`; the receiver must already have `abc123` (pp. 320–321).
10. It changes what Git *reads* when it looks up object A — every command sees B's data under A's name; it changes no
    object and no hash (pp. 328–329).
11. In `refs/replace/<old>`; use `git --no-replace-objects` to bypass them (p. 329).

## 14. Exercises

1. **Pointer practice.** Add a submodule, commit, then `git cat-file -p HEAD^{tree}` and find the `160000` entry.
2. **Clone three ways.** Clone the same project plainly, with `--recurse-submodules`, and plainly + `update --init
   --recursive`; compare the three sequences and note which needs network access when.
3. **Arrow drill.** Move the submodule forward, commit the pointer, pull in a second clone, and read the `<` arrows
   before and after `git submodule update`.
4. **Lose a commit on purpose.** Commit in a detached submodule, run `submodule update --remote`, then recover the
   commit from the reflog. Write down the two commands.
5. **Gate your pushes.** Set `push.recurseSubmodules check`, make a submodule commit, and try to push the
   superproject; fix it with `on-demand` and explain in one sentence why the first attempt failed.
6. **Bundle a repository.** Create a bundle with `--all`, clone from it on the same machine, then create a
   range bundle that a fresh repository cannot verify, and read both errors.
7. **Graft a history.** Reproduce §11 end to end: truncate five commits to two plus an instruction commit, then
   rejoin them with `git replace` and confirm `cat-file` shows the substituted data.
8. **Audit.** In a scratch repository, list every `refs/replace/*` ref, then run the same `git log` with
   `--no-replace-objects` and explain the difference to someone.

## 15. Connections

- **L01/L08** are the object and ref model that `refs/replace/` and gitlinks hang off.
- **L17** is rebase, used here with `--onto` to re-root history on a synthetic base.
- **L18** is interactive rebase, the friendlier way to do what §11 does by hand.
- **L22** is `git log` traversal, which is what `replace` silently rewrites.
- **L29** is the reflog that rescues a commit made in a detached submodule.
- **L30** is `git clean -ff`, the only way to delete a submodule directory.
- **L31** is signing: a signed superproject commit says nothing about the submodule's commits.
- **L36** is the object database, where a gitlink is a tree entry with mode `160000`.
- **L38** is proper history rewriting, which `replace` deliberately is not.

## 16. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Projects often need another project inside them | PG p. 298 | "you need to use another project from within it" |
| The goal is separate projects used together | PG p. 298 | "treat the two projects as separate yet still be able to use one from within the other" |
| Copying code in makes updates hard | PG p. 298 | "The issue with copying the code into your own project is that any custom changes you" |
| The default directory is named after the repository | PG p. 299 | "By default, submodules will add the subproject into a directory named the same as the repository" |
| .gitmodules maps URL to path | PG p. 299 | "stores the mapping between the project's URL and the local subdirectory you've pulled it into" |
| .gitmodules is version-controlled | PG p. 299 | "this file is version-controlled with your other files, like your .gitignore file" |
| It tells clones where to fetch | PG p. 299 | "This is how other people who clone this project know where to get the submodule projects from" |
| Commit an accessible URL | PG p. 299 | "make sure to use a URL that they can access if possible" |
| The URL can be overridden locally | PG p. 299 | "You can overwrite this value locally with git config submodule.DbConnector.url PRIVATE_URL" |
| Relative URLs help | PG p. 299 | "a relative URL can be helpful" |
| The entry is a commit, not a directory | PG p. 300 | "Git sees it as a particular commit from that repository" |
| Submodule contents are not tracked by the parent | PG p. 300 | "doesn't track its contents when you're not in that directory" |
| --submodule gives nicer diffs | PG p. 300 | "you can pass the --submodule option to git diff" |
| A new submodule shows as such | PG p. 300 | "Submodule DbConnector 0000000...c3f01dc (new submodule)" |
| Mode 160000 marks a gitlink | PG p. 300 | "create mode 160000 DbConnector" |
| That mode records a commit as a directory entry | PG p. 300 | "recording a commit as a directory entry rather than a subdirectory or a file" |
| A clone leaves submodule directories empty | PG p. 300 | "you get the directories that contain submodules, but none of the files within them yet" |
| init then update populates them | PG p. 301 | "git submodule init to initialize your local configuration file, and git submodule update to fetch all the data" |
| Update checks out the recorded commit | PG p. 301 | "check out the appropriate commit listed in your superproject" |
| --recurse-submodules does both steps | PG p. 301 | "it will automatically initialize and update each submodule in the repository" |
| Nested submodules are included | PG p. 301 | "including nested submodules" |
| update --init combines the two commands | PG p. 302 | "you can combine the git submodule init and git submodule update steps by running git submodule update --init" |
| --recursive is the foolproof form | PG p. 302 | "the foolproof git submodule update --init --recursive" |
| Manual fetch and merge works inside | PG p. 302 | "go into the directory and run git fetch and git merge the upstream branch" |
| update --remote does it for you | PG p. 303 | "Git will go into your submodules and fetch and update for you" |
| It follows the remote default branch | PG p. 303 | "update the checkout to the default branch of the remote submodule repository" |
| The branch can be configured per submodule | PG p. 303 | "git config -f .gitmodules submodule.DbConnector.branch stable" |
| .gitmodules makes the choice shared | PG p. 303 | "so everyone else also tracks it" |
| status.submodulesummary adds a summary | PG p. 304 | "If you set the configuration setting status.submodulesummary" |
| The summary lists commit counts | PG p. 304 | "* DbConnector c3f01dc...c87d55d (4):" |
| A moved pointer shows as new commits | PG p. 304 | "DbConnector (new commits)" |
| The inline log shows incoming commits | PG p. 305 | "we can actually see the log of commits that we're about to commit to in our submodule" |
| --remote updates all submodules by default | PG p. 305 | "Git will by default try to update all of your submodules" |
| A plain pull is not enough | PG p. 305 | "Simply executing git pull to get your newly committed changes is not enough" |
| Pull fetches submodule data | PG p. 306 | "the git pull command recursively fetches submodules changes" |
| Pull does not update the checkout | PG p. 306 | "However, it does not update the submodules" |
| Left arrows mean recorded but not checked out | PG p. 306 | "indicating that these commits are recorded in MainProject but are not present in the local DbConnector checkout" |
| update --init --recursive finishes the job | PG p. 306 | "To finalize the update, you need to run git submodule update" |
| Use --init in case new submodules appeared | PG p. 306 | "in case the MainProject commits you just pulled added new submodules" |
| pull can recurse itself | PG p. 306 | "you can add the --recurse-submodules flag to the git pull command" |
| Submodule checkouts are detached | PG p. 307 | "will leave the sub-repository in what's called a "detached HEAD" state" |
| Detached commits can be lost | PG p. 307 | "those changes will quite possibly be lost the next time you run git submodule update" |
| Work on a branch inside the submodule | PG p. 307 | "You need to go into each submodule and check out a branch to work on" |
| Without --rebase/--merge the update overwrites | PG p. 308 | "Git will just update the submodule to whatever is on the server and reset your project to a detached HEAD state" |
| Rebase integrates local work | PG p. 308 | "Submodule path 'DbConnector': rebased into" |
| Conflicts surface on update | PG p. 309 | "If you made changes that conflict with something changed upstream, Git will let you know" |
| A failed merge names the submodule path | PG p. 309 | "Unable to merge 'c75e92a2b3855c9e5b66f915308390d9db204aca' in submodule path" |
| Unpushed submodule commits break clones | PG p. 309 | "other people who try to check out our changes are going to be in trouble" |
| The commits exist only locally | PG p. 309 | "Those changes will only exist on our local copy." |
| check refuses the push and names paths | PG p. 310 | "The following submodule paths contain changes that can" |
| check can be made the default | PG p. 310 | "git config push.recurseSubmodules check" |
| on-demand pushes for you | PG p. 310 | "The other option is to use the "on-demand" value, which will try to do this for you" |
| on-demand pushes submodules first | PG p. 310 | "Git went into the DbConnector module and pushed it before pushing the main project" |
| Ancestor pointers merge trivially | PG p. 311 | "If one of the commits is a direct ancestor of the other (a fast-forward merge)" |
| Divergent pointers are not auto-merged | PG p. 311 | "Git will not attempt even a trivial merge for you, however" |
| The failure message is about merge commits | PG p. 311 | "merge following commits not found" |
| The conflict is on the submodule entry | PG p. 311 | "CONFLICT (submodule): Merge conflict in DbConnector" |
| Git withholds the two hashes | PG p. 311 | "not even the SHA-1s of the commits of both sides of the history" |
| git diff reveals both sides | PG p. 311 | "If you run git diff you can get the SHA-1s of the commits recorded in both branches" |
| Resolution happens inside the submodule | PG p. 312 | "if we resolve that and commit it, then we can simply update the main project with the result" |
| Then add and commit the pointer | PG p. 312 | "Resolve the conflicted submodule entry." |
| Git may suggest an existing merge commit | PG p. 313 | "Found a possible merge resolution for the submodule" |
| That suggestion should be verified | PG p. 313 | "You probably shouldn't do this though" |
| foreach runs a command in each submodule | PG p. 314 | "git submodule foreach 'git stash'" |
| Aliases help because flags cannot all be defaults | PG p. 315 | "you can't set configuration options for most of them to make them defaults" |
| Old Git left directories behind on checkout | PG p. 316 | "warning: unable to rmdir CryptoLibrary: Directory not empty" |
| checkout --recurse-submodules fixes branching | PG p. 316 | "which takes care of placing the submodules in the right state for the branch we are switching to" |
| Always use it with submodules | PG p. 317 | "it's a good idea to always git checkout --recurse-submodules" |
| submodule.recurse makes it the default | PG p. 317 | "git config submodule.recurse true" |
| Clone is the exception | PG p. 317 | "for every command that has a --recurse-submodules option (except git clone)" |
| Branch switching leaves pointers looking modified | PG p. 317 | "the submodule state is by default not carried over when switching branches" |
| A bundle is what a push would send, in a file | PG p. 319 | "package up everything that would normally be pushed over the wire with a git push command into a binary file" |
| HEAD must be included or -b given | PG p. 320 | "If you don't include HEAD in the references, you have to also specify -b master" |
| Ranges must be computed by hand | PG p. 320 | "we'll have to figure this out manually" |
| verify checks prerequisites | PG p. 321 | "make sure the file is actually a valid Git bundle and that you have all the necessary ancestors" |
| A missing base is an error | PG p. 321 | "error: Repository lacks these prerequisite commits:" |
| list-heads shows importable refs | PG p. 321 | "If you want to see what branches are in the bundle that can be imported" |
| Bundles replace network operations | PG p. 322 | "git bundle can be really useful for sharing or doing network-type operations when you don't have the proper network" |
| Objects are unchangeable but can be substituted | PG p. 322 | "pretend to replace objects in its database with other objects" |
| Replace substitutes on every reference | PG p. 322 | "every time you refer to this object, pretend it's a different object" |
| Parentage is what makes rewriting expensive | PG p. 322 | "because the parentage affects the SHA-1s" |
| A base commit can carry instructions | PG p. 325 | "create an initial commit object as our base point with instructions" |
| commit-tree makes a parentless commit | PG p. 325 | "will give us a brand new, parentless commit object SHA-1 back" |
| rebase --onto re-roots the history | PG p. 326 | "The --onto argument will be the SHA-1 we just got back from commit-tree" |
| The result is a short history with a pointer to the rest | PG p. 327 | "a throw away base commit that now has instructions in it on how to reconstitute the entire history" |
| replace joins the two histories | PG p. 328 | "you can simply call git replace with the commit you want to replace and then the commit you want to replace it with" |
| Normal tools work on the substituted graph | PG p. 328 | "all the normal tools (bisect, blame, etc) will work how we would expect them to" |
| The displayed hash does not change | PG p. 329 | "it still shows 81a708d as the SHA-1" |
| cat-file shows the substituted data | PG p. 329 | "Even if you run a command like cat-file, it will show you the replaced data" |
| The real parent was the placeholder | PG p. 329 | "Remember that the actual parent of 81a708d was our placeholder commit" |
| Replacements are stored in refs | PG p. 329 | "this data is kept in our references" |
