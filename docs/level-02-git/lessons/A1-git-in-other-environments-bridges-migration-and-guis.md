# Git in other environments: bridges, migration and GUIs

Thirty-eight lessons have stayed inside Git. This one is about the boundary: how to keep using Git while the project
lives in Subversion, Mercurial or Perforce, and how to move a project into Git when you finally can. PG splits the
appendix chapter the same way — **Git as a client** (pp. 367–399) and **migrating to Git** (pp. 399–412) — and the
distinction is worth holding onto, because the two jobs have opposite risks. A bridge can corrupt a shared repository
today; a migration can only be done once.

A disclosure before the transcripts, because the honesty of this lesson depends on it: this container has **no `svn`, no
`hg`, no `p4`, and no `git-svn` or `git-p4`**. The three bridges are therefore read from the book and not executed. What
*can* be executed is the mechanism underneath all three (Git's remote-helper interface), the ref layouts and mapping
tables they leave behind, and every command in the migration half except the import from a live foreign server. Those are
transcripts from `/tmp/vc/imps`. The parts that are book-only are labelled as such.

## 1. The problem bridges exist for

> The world isn't perfect. Usually, you can't immediately switch every project you come in contact with to Git.
> Sometimes you're stuck on a project using another VCS, and wish it was Git. We'll spend the first part of this chapter
> learning about ways to use Git as a client when the project you're working on is hosted in a different system. (p. 367)

> There are a number of these adapters, called "bridges," available. Here we'll cover the ones you're most likely to run
> into in the wild. (p. 367)

The three in the book are `git svn`, `git-remote-hg`, and the Perforce pair (Git Fusion and `git-p4`). They differ in
ambition: `git svn` fakes a client, `git-remote-hg` fakes a *remote*, and Git Fusion fakes the *server*. What they have
in common is that each one is a translator standing between two data models that disagree about what history is.

## 2. What a bridge actually is: a remote helper

The Mercurial bridge is the clearest description, because PG explains the implementation instead of just the workflow:

> Since the way Git talks to server repositories is through remotes, it should come as no surprise that this bridge is
> implemented as a remote helper. The project's name is git-remote-hg (p. 377)

"Remote helper" is a real, documented extension point, and it is worth seeing because it explains all three bridges at
once: a remote helper is a program named `git-remote-<scheme>` on your `PATH`, and Git runs it whenever it sees a URL of
the form `<scheme>::<something>`. This container ships six of them and nothing else:

```bash
$ ls /usr/lib/git-core | grep -E '^git-remote-'
git-remote-ext
git-remote-fd
git-remote-ftp
git-remote-ftps
git-remote-http
git-remote-https
```

No `git-remote-hg`, no `git-remote-p4`. So the book's first Mercurial command fails exactly as the mechanism predicts:

```bash
$ git ls-remote hg::/tmp/hello
git: 'remote-hg' is not a git command. See 'git --help'.
```

That error is the whole architecture in one line: `hg::` is not a protocol Git knows, it is a request to run a program
called `git-remote-hg`. To prove the point without Mercurial, here is a short remote helper (`git-remote-demo`) that claims to
have one branch:

```bash
$ PATH=/tmp/vc/imps/bin:$PATH git ls-remote demo::/anything
d0ff86e7b72b17c954fca3d0eba395ae3a2da1c4	HEAD
d0ff86e7b72b17c954fca3d0eba395ae3a2da1c4	refs/heads/master
```

and its own log of the conversation Git had with it, on stderr:

```bash
helper: invoked with url 'demo::/anything'
helper: received 'capabilities'
helper: received 'option progress false'
helper: received 'option verbosity 1'
helper: received 'list'
helper: received ''
```

Git spawned the helper, asked what it could do, negotiated two options, asked for the ref list, and read it. With
`GIT_TRACE` (L38, section 10.7) the spawn itself is visible:

```bash
$ GIT_TRACE=1 PATH=/tmp/vc/imps/bin:$PATH git ls-remote demo::/anything
14:20:53.795773 run-command.c:655       trace: run_command: git remote-demo demo::/anything /anything
14:20:53.797112 git.c:750               trace: exec: git-remote-demo demo::/anything /anything
```

Two arguments: the full URL and the part after the scheme. That is the whole contract a bridge author signs up for — and
it is why a bridge is a plugin you install, not a feature you enable. It also explains PG's installation instructions for
the Mercurial bridge, which are literally "download a file into `~/bin`" and its one dependency:

> `git-remote-hg` has one other dependency: the mercurial library for Python. (p. 377)

## 3. Subversion: the bidirectional bridge, and its cost

> One of Git's great features is a bidirectional bridge to Subversion called `git svn`. This tool allows you to use Git as
> a valid client to a Subversion server, so you can use all the local features of Git and then push to a Subversion
> server as if you were using Subversion locally. (p. 367)

> It's a good way to sneak Git into the corporate environment and help your fellow developers become more efficient while
> you lobby to get the infrastructure changed to support Git fully. The Subversion bridge is the gateway drug to the DVCS
> world. (p. 367)

"Bidirectional" is the part that hurts, and PG spends most of the section on the rules that keep it from hurting:

> It's important to note that when you're using `git svn`, you're interacting with Subversion, which is a system that
> works very differently from Git. Although you can do local branching and merging, it's generally best to keep your
> history as linear as possible by rebasing your work, and avoiding doing things like simultaneously interacting with a Git
> remote repository. (p. 367)

> Don't rewrite your history and try to push again, and don't push to a parallel Git repository to collaborate with fellow
> Git developers at the same time. Subversion can have only a single linear history, and confusing it is very easy.
> (p. 367)

Three mechanics make those rules necessary, and all three are visible in the book's transcripts rather than in theory.

**Import is one revision at a time.** `git svn clone` is `init` plus `fetch`, and it walks every revision:

> This runs the equivalent of two commands – `git svn init` followed by `git svn fetch` – on the URL you provide. This can
> take a while. If, for example, the test project has only about 75 commits and the codebase isn't that big, Git
> nevertheless must check out each version, one at a time, and commit it individually. For a project with hundreds or
> thousands of commits, this can literally take hours or even days to finish. (p. 369)

The `-T trunk -b branches -t tags` flags are the layout convention, and `-s` is the shorthand for all three:

> Because this is so common, you can replace this entire part with `-s`, which means standard layout and implies all those
> options. (p. 369)

**Tags arrive as remote branches, not tags.** A `git svn` clone puts Subversion's tags under `refs/remotes/...`, which
is not what a Git clone does:

> Note how this tool manages Subversion tags as remote refs. (p. 370)

> Git doesn't do this when it clones from a Git server; here's what a repository with tags looks like after a fresh
> clone: (p. 370)

> Git fetches the tags directly into `refs/tags`, rather than treating them as remote branches. (p. 370)

That is the difference that section 7's cleanup loop exists to undo.

**Every dcommit rewrites your commits.** This is the single most important sentence in the section:

> This takes all the commits you've made on top of the Subversion server code, does a Subversion commit for each, and then
> rewrites your local Git commit to include a unique identifier. This is important because it means that all the SHA-1
> checksums for your commits change. (p. 371)

> If you want to push to both a Git server and a Subversion server, you have to push (dcommit) to the Subversion server
> first, because that action changes your commit data. (p. 371)

A `git-svn-id:` line is appended to the message, so the same content becomes a different commit object (L36's hashing
rules make that inevitable). Anything already published from the pre-dcommit hashes — a fork, a colleague's branch, a CI
cache — now refers to commits that no longer exist upstream. When two people dcommit at once, Subversion rejects the
second, and the book's transcript of that rejection is the reason `git svn rebase` exists:

> To resolve this situation, you can run `git svn rebase`, which pulls down any changes on the server that you don't have
> yet and rebases any work you have on top of what is on the server (p. 371)

The summary at the end of the section is refreshingly blunt, and worth quoting whole because it is the acceptance
criteria for using the bridge at all:

> The `git svn` tools are useful if you're stuck with a Subversion server, or are otherwise in a development environment
> that necessitates running a Subversion server. You should consider it crippled Git, however, or you'll hit issues in
> translation that may confuse you and your collaborators. To stay out of trouble, try to follow these guidelines:
> • Keep a linear Git history that doesn't contain merge commits made by `git merge`. Rebase any work you do outside of
> your mainline branch back onto it; don't merge it in.
> • Don't set up and collaborate on a separate Git server. Possibly have one to speed up clones for new developers, but
> don't push anything to it that doesn't have a `git-svn-id` entry. (p. 377)

> If it's possible to move to a real Git server, doing so can gain your team a lot more. (p. 377)

## 4. Mercurial: a bridge that behaves like a remote

Mercurial is the friendliest of the three because both systems are distributed and both have real merge support:

> The good news, if you prefer Git's client-side behavior but are working with a project whose source code is controlled
> with Mercurial, is that there's a way to use Git as a client for a Mercurial-hosted repository. (p. 377)

> As always with Git, first we clone (p. 378)

— and that is the point: a `hg::` clone is a normal `git clone`, and later pushes and fetches are normal `git push` and
`git fetch`:

> You'll notice that working with a Mercurial repository uses the standard git clone command. That's because git-remote-hg
> is working at a fairly low level, using a similar mechanism to how Git's HTTP/S protocol is implemented (remote
> helpers). Since Git and Mercurial are both designed for every client to have a full copy of the repository history, this
> command makes a full clone, including all the project's history, and does it fairly quickly. (p. 378)

What the helper leaves in `.git` is a translation table, and this we *can* reproduce without Mercurial, because it is
built from nothing but refs and notes (L37 and L36 respectively). PG lists the layout on p. 378 and explains it on 379:

> The `refs/hg` directory is where the actual remote refs are stored. […] So the `refs/hg` directory is kind of like a
> fake `refs/remotes/origin`, but it has the added distinction between bookmarks and branches. (p. 379)

> The `notes/hg` file is the starting point for how git-remote-hg maps Git commit hashes to Mercurial changeset IDs.
> (p. 379)

Fabricating that layout with plumbing, then reading it the way the book reads it:

```bash
$ git update-ref refs/hg/origin/branches/default HEAD
$ git update-ref refs/hg/origin/bookmarks/master HEAD
$ git notes --ref=hg add -m '0a04b987be5ae354b710cefeba0e2d9de7ad41a9' HEAD
$ find .git/refs -type f
.git/refs/heads/master
.git/refs/hg/origin/bookmarks/master
.git/refs/hg/origin/branches/default
.git/refs/notes/hg
$ cat .git/refs/hg/origin/branches/default
9fe148a3069eaa3f30b8c9639fa4fcca4a642b7b
$ git log --all --oneline --graph --decorate
* 9fe148a (HEAD -> master) Create a makefile
* 832dfe8 Create a standard 'hello, world' program
* bbb371f Notes added by 'git notes add'
```

The third line of that log is PG's `refs/notes/hg` entry ("Notes for master" in the book, "Notes added by `git notes
add`" for us — same object, different message). Unpacking it is exactly PG's `cat-file` / `ls-tree` sequence:

```bash
$ git cat-file -p bbb371f
tree 743678dd5ba1ed18a2f1d86da1f27b75a25b5ea9
author Ann <ann@example.com> 1798640487 +0000
committer Ann <ann@example.com> 1798640487 +0000

Notes added by 'git notes add'
$ git ls-tree 743678dd5ba1ed18a2f1d86da1f27b75a25b5ea9
100644 blob 95e87129c8f2745495c843be4a8cdcd2f4ee3506	9fe148a3069eaa3f30b8c9639fa4fcca4a642b7b
$ git cat-file -p 95e8712
0a04b987be5ae354b710cefeba0e2d9de7ad41a9
```

Read it inside out: the notes commit points at a tree, the tree has one entry whose *filename* is the Git commit hash and
whose *content* is the Mercurial changeset id. That is the mapping, stored as ordinary Git objects — no sidecar database,
which is why the bridge survives `git gc` and clones. PG's helper for reading trees is worth restating:

> `git ls-tree` outputs the mode, type, object hash, and filename for items inside a tree. (p. 379)

Two more Mercurial details matter in practice. Ignores first:

> Mercurial and Git use a very similar mechanism for this, but it's likely you don't want to actually commit a `.gitignore`
> file into a Mercurial repository. Fortunately, Git has a way to ignore files that's local to an on-disk repository, and
> the Mercurial format is compatible with Git, so you just have to copy it over: (p. 379)

```bash
$ printf 'build/\n*.o\n' > .hgignore
$ printf 'x\n' > junk.o
$ git status --short
?? .hgignore
?? junk.o
$ cp .hgignore .git/info/exclude
$ git status --short
?? .hgignore
```

> The `.git/info/exclude` file acts just like a `.gitignore`, but isn't included in commits. (p. 380)

And branches, because the two systems mean different things by the word:

> Git has only one kind of branch: a reference that moves when commits are made. In Mercurial, this kind of a reference is
> called a "bookmark," and it behaves in much the same way as a Git branch. Mercurial's concept of a "branch" is more
> heavyweight. The branch that a changeset is made on is recorded with the changeset, which means it will always be in the
> repository history. (p. 381)

> Git can't really replicate this (and doesn't need to; both types of branch can be represented as a Git ref), but
> git-remote-hg needs to understand the difference, because Mercurial cares. (p. 382)

Because Mercurial records merges, the workflow is ordinary Git — the book fetches, merges, and pushes:

> Unlike the other systems we work with in this chapter, Mercurial is capable of handling merges, so we're not going to do
> anything fancy. (p. 380)

and on the Mercurial side the pushed commits appear as changesets made by the bridge. The one thing the book warns about
is the thing L29 warned about, with a new consequence:

> Changesets 8, 9, and 10 have been created and belong to the permanent branch, but the old changesets are still there.
> This can be very confusing for your teammates who are using Mercurial, so try to avoid it. (p. 384)

> If you avoid changing history that's left your machine (as is generally recommended), you may not even be aware that the
> other end is Mercurial. (p. 384)

## 5. Perforce: two bridges with different centres of gravity

> Perforce is a very popular version-control system in corporate environments. It's been around since 1995, which makes
> it the oldest system covered in this chapter. As such, it's designed with the constraints of its day; it assumes you're
> always connected to a single central server, and only one version is kept on the local disk. (p. 385)

> There are two options if you'd like to mix your use of Perforce and Git. The first one we'll cover is the "Git Fusion"
> bridge from the makers of Perforce, which lets you expose subtrees of your Perforce depot as read-write Git repositories.
> The second is `git-p4`, a client-side bridge that lets you use Git as a Perforce client, without requiring any
> reconfiguration of the Perforce server. (p. 385)

The difference is where the translation happens. Git Fusion runs on the server and is configured with files that live in
the depot:

> We won't go into the meanings of these flags here, but note that this is just an INI-formatted text file, much like Git
> uses for configuration. (p. 388)

> This is a mapping between a Perforce branch and a Git branch. The section can be named whatever you like, so long as the
> name is unique. `git-branch-name` lets you convert a depot path that would be cumbersome under Git to a more friendly
> name. The `view` setting controls how Perforce files are mapped into the Git repository, using the standard view mapping
> syntax. (p. 388)

and with a user map, which is the same author-mapping problem as SVN's `users.txt` arriving in INI clothing:

> The last file we'll discuss is `users/p4gf_usermap`, which maps Perforce users to Git users, and which you may not even
> need. […] Each line is of the format `<user> <email> "<full name>"`, and creates a single user mapping. (p. 389)

> The last two lines mask Bob and Joe's actual names and email addresses from the Git commits that are created. This is
> nice if you want to open-source an internal project, but don't want to publish your employee directory to the entire
> world. (p. 389)

Git Fusion's pitch is that Git becomes a first-class client (`git clone` against the depot, normal branches and merges);
its cost is that you build a virtual machine and administer another server:

> The next thing you'll need to do to follow along is to tell Git not to verify SSL certificates. The Git Fusion image
> comes with a certificate, but it's for a domain that won't match your virtual machine's IP address, so Git will reject
> the HTTPS connection. (p. 386)

`git-p4` is the opposite trade: nothing changes on the server, and every limitation lands on your workstation.

> `git-p4` can only sync and submit to existing branches, and it can only do it one linear changeset at a time. If you
> merge two branches in Git and try to submit the new changeset, all that will be recorded is a bunch of file changes; the
> metadata about which branches are involved in the integration will be lost. (p. 399)

> Just be really careful about sharing Git commits; if you have a remote that other people use, don't push any commits
> that haven't already been submitted to the Perforce server. (p. 399)

Neither bridge is installed here (`git p4` prints `git: 'p4' is not a git command`, for the same reason `git svn` does),
so the Perforce material in this lesson is entirely book-derived. The structural point is what matters: whichever side
translates, someone has to own a mapping table for branches, paths and users, and every such table is a place where two
models disagree.

## 6. Migration is a different question from bridging

> If you have an existing codebase in another VCS but you've decided to start using Git, you must migrate your project one
> way or another. (p. 399)

> However, the import isn't perfect; and because it will take so long, you may as well do it right. The first problem is
> the author information. In Subversion, each person committing has a user on the system who is recorded in the commit
> information. […] If you want to map this to better Git author data, you need a mapping from the Subversion users to the
> Git authors. (p. 399)

The format PG uses is `users.txt`, one `user = Name <email>` per line, which `git svn clone --authors-file=` consumes. To
build it, the book pipes `svn log --xml` through grep/sort/perl to list the distinct authors — a command that needs an
SVN checkout, and therefore cannot run here. The second decision in the same paragraph is more consequential:

> You can also tell `git svn` not to include the metadata that Subversion normally imports, by passing `--no-metadata` to
> the clone or `init` command. The metadata includes a `git-svn-id` inside each commit message that Git will generate
> during import. This can bloat your Git log and might make it a bit unclear. (p. 400)

> You need to keep the metadata when you want to mirror commits made in the Git repository back into the original SVN
> repository. If you don't want the synchronization in your commit log, feel free to omit the `--no-metadata` parameter.
> (p. 400)

That is the fork in the road: `--no-metadata` gives you a clean one-way import you can never dcommit from again; keeping
the metadata keeps the bridge alive at the cost of a `git-svn-id:` line in every message. You cannot have both, and the
decision is permanent for those commits because of section 3's hashing rule.

## 7. The post-import cleanup, run verbatim

The part of the SVN recipe that is pure Git is the cleanup, and it is fully reproducible: build the ref layout a `git svn
clone --prefix ""` leaves behind (L37's `update-ref` is enough), then run PG's loops exactly as printed on p. 401.

```bash
$ git show-ref
a19031706234c35cb755a624185ff079dedfa22f refs/heads/master
0aa4b91222458554bc0fc79a9ab06b082da78740 refs/remotes/my-calc-branch
0aa4b91222458554bc0fc79a9ab06b082da78740 refs/remotes/my-calc-branch@75
f540d5b8498156f8c49791ecae3563de8b940720 refs/remotes/tags/2.0.2
0aa4b91222458554bc0fc79a9ab06b082da78740 refs/remotes/tags/release-2.0.1
a19031706234c35cb755a624185ff079dedfa22f refs/remotes/trunk
```

That shape is the problem in one table: tags that are not tags, a branch that is a remote, a duplicate `trunk` for
`master`, and a peg-revision ref with an `@` in its name. PG's three loops, in order:

```bash
$ for t in $(git for-each-ref --format='%(refname:short)' refs/remotes/tags); do git tag ${t/tags\//} $t && git branch -D -r $t; done
Deleted remote-tracking branch tags/2.0.2 (was f540d5b).
Deleted remote-tracking branch tags/release-2.0.1 (was 0aa4b91).
$ for b in $(git for-each-ref --format='%(refname:short)' refs/remotes); do git branch $b refs/remotes/$b && git branch -D -r $b; done
Deleted remote-tracking branch my-calc-branch (was 0aa4b91).
Deleted remote-tracking branch my-calc-branch@75 (was 0aa4b91).
Deleted remote-tracking branch trunk (was a190317).
$ for p in $(git for-each-ref --format='%(refname:short)' | grep @); do git branch -D $p; done
Deleted branch my-calc-branch@75 (was 0aa4b91).
$ git branch -d trunk
Deleted branch trunk (was a190317).
$ git show-ref
a19031706234c35cb755a624185ff079dedfa22f refs/heads/master
0aa4b91222458554bc0fc79a9ab06b082da78740 refs/heads/my-calc-branch
f540d5b8498156f8c49791ecae3563de8b940720 refs/tags/2.0.2
0aa4b91222458554bc0fc79a9ab06b082da78740 refs/tags/release-2.0.1
```

Two branches, two real tags, no remote refs, and the duplicate gone. The loops work because L37's namespaces are all just
directories: creating `refs/tags/2.0.2` *is* creating a tag, and deleting the remote-tracking ref that shared its name is
what stops it being pushed as a branch. PG's comments on the two odd cases are the useful part:

> This takes the references that were remote branches that started with `refs/remotes/tags/` and makes them real
> (lightweight) tags. (p. 401)

> It may happen that you'll see some extra branches which are suffixed by @xxx (where xxx is a number), while in
> Subversion you only see one branch. This is actually a Subversion feature called "peg-revisions", which is something
> that Git simply has no syntactical counterpart for. (p. 401)

> Unfortunately, `git svn` creates an extra branch named `trunk`, which maps to Subversion's default branch, but the
> `trunk` ref points to the same place as `master`. (p. 401)

And then the push that publishes the result:

> Because you want all your branches and tags to go up, you can now run this: (p. 402)

```bash
$ git remote add origin git@my-git-server:myrepository.git
$ git push origin --all
$ git push origin --tags
```

## 8. The Mercurial migration is a stream, not a clone

The Mercurial migration cannot run here (no `hg`), but its shape is instructive because it is the same shape as the
custom importer in section 10:

> Since Mercurial and Git have fairly similar models for representing versions, and since Git is a bit more flexible,
> converting a repository from Mercurial to Git is fairly straightforward, using a tool called "hg-fast-export", which
> you'll need a copy of (p. 402)

The interesting artefact is the author file, because Mercurial's author field is loose where Git's is parsed:

> Mercurial is a bit more forgiving than Git for what it will put in the author field for changesets, so this is a good
> time to clean house. (p. 402)

> In this example, the same person (Bob) has created changesets under four different names, one of which actually looks
> correct, and one of which would be completely invalid for a Git commit. (p. 402)

> Hg-fast-export lets us fix this by turning each line into a rule: `"<input>"="<output>"`, mapping an `<input>` to an
> `<output>`. (p. 402)

> If the author mapping file does not contain a matching `<input>`, that author will be sent on to Git unmodified. (p. 403)

> The same kind of mapping file can be used to rename branches and tags when the Mercurial name is not allowed by Git.
> (p. 403)

And the sentence that reveals what the tool actually does:

> The script parses Mercurial changesets and converts them into a script for Git's "fast-import" feature (which we'll
> discuss in detail a bit later on). (p. 403)

Every migration tool in this chapter is a front-end to `git fast-import`. `git svn`, `hg-fast-export` and `git-p4` all end
up emitting the same line-oriented stream — which is why that stream is the right thing to learn.

## 9. The Perforce import's last step is a message scrub

PG's Perforce migration is an import followed by one `filter-branch`, and unlike the bridges this command runs here,
because it is just text processing over commit messages. Build the offender first — commits carrying `[git-p4: ...]`
trailers:

```bash
$ git log --format='%h %s'
d2d20ae Correction to line 355; change </UL> to </OL>.
ac5b481 Fix spelling error on Jam doc page (cummulative -> cumulative).
$ git log -1 --format=%B | tail -2
[git-p4: depot-paths = "//depot/Jam/MAIN/src/": change = 22738]
```

Then PG's one-liner, unmodified:

```bash
$ git filter-branch --msg-filter 'sed -e "/^\[git-p4:/d"'
Rewrite ac5b48166c6fce77d07ca9c866d60ad035e8af8c (1/2) (0 seconds passed, remaining 0 predicted)
Rewrite d2d20ae273998d9583705b5e47932ea84ae15cd7 (2/2) (0 seconds passed, remaining 0 predicted)
Ref 'refs/heads/master' was rewritten
$ git log --format='%h %s'
3cbe8d8 Correction to line 355; change </UL> to </OL>.
810605c Fix spelling error on Jam doc page (cummulative -> cumulative).
$ git log -1 --format=%B
Correction to line 355; change </UL> to </OL>.
```

The messages lost one line each and **every hash changed** — which is exactly what PG says to expect:

> If you run `git log`, you can see that all the SHA-1 checksums for the commits have changed, but the `git-p4` strings
> are no longer in the commit messages (p. 406)

> Your import is ready to push up to your new Git server. (p. 406)

This is the same `filter-branch` from L29 and L38, used for its smallest possible job: rewriting a message is rewriting a
commit object, which rewrites every descendant (L36's parent hashes), which is fine exactly once — before anyone has
cloned.

## 10. The custom importer: `fast-import`

> If your system isn't one of the above, you should look for an importer online – quality importers are available for many
> other systems, including CVS, Clear Case, Visual Source Safe, even a directory of archives. If none of these tools works
> for you, you have a more obscure tool, or you otherwise need a more custom importing process, you should use
> `git fast-import`. This command reads simple instructions from stdin to write specific Git data. It's much easier to
> create Git objects this way than to run the raw Git commands or try to write the raw objects (see Git Internals for more
> information). (p. 406)

That parenthetical is L36 and L37: you *could* write blobs, trees and commits by hand, and the book's argument is that
you should not. The importer is instead a program that prints instructions, which is a much easier thing to debug:

> This way, you can write an import script that reads the necessary information out of the system you're importing from and
> prints straightforward instructions to stdout. You can then run this program and pipe its output through
> `git fast-import`. (p. 406)

PG's worked example is a backup directory — five snapshots and a `current`:

> Suppose you work in `current`, you back up your project by occasionally copying the directory into a time-stamped
> `back_YYYY_MM_DD` backup directory, and you want to import this into Git. (p. 406)

```bash
$ ls /tmp/vc/imps/import_from
back_2014_01_02
back_2014_01_04
back_2014_01_14
back_2014_02_03
current
```

The mental model for the whole exercise is one sentence long:

> Git is fundamentally a linked list of commit objects that point to a snapshot of content. All you have to do is tell
> fast-import what the content snapshots are, what commit data points to them, and the order they go in. (p. 407)

### 10.1 The four pieces of the stream

The book's Ruby script (pp. 410–411) has four moving parts, and each maps to one fast-import concept.

**Marks.** "Mark" is the term for the identifier you give a commit so that a later commit can point back at it, and it
must be an integer:

> "Mark" is the fast-import term for an identifier you give to a commit; as you create commits, you give each one a mark
> that you can use to link to it from other commits. (p. 407)

**Dates parsed from names.** `convert_dir_to_date` turns `back_2014_01_02` into an epoch, with `current` taking the
current time, and the time zone is hardcoded:

> You hardcode the time zone (-0700) because doing so is easy. If you're importing from another system, you must specify
> the time zone as an offset. (p. 408)

**The `data` framing.** Messages and file contents are both prefixed with their byte length:

> The commit message must be expressed in a special format: `data (size)\n(contents)` […] The format consists of the word
> `data`, the size of the data to be read, a newline, and finally the data. (p. 408)

> Because you need to use the same format to specify the file contents later, you create a helper method, `export_data`
> (p. 409)

**`deleteall` plus every file.** The snapshot is written whole, each time:

> All that's left is to specify the file contents for each snapshot. This is easy, because you have each one in a
> directory – you can print out the `deleteall` command followed by the contents of each file in the directory. (p. 409)

> Because many systems think of their revisions as changes from one commit to another, `fast-import` can also take
> commands with each commit to specify which files have been added, removed, or modified and what the new contents are.
> You could calculate the differences between snapshots and provide only this data, but doing so is more complex – you may
> as well give Git all the data and let it figure it out. (p. 409)

The file line itself is `M <mode> inline <path>` followed by the data block:

> Here, 644 is the mode (if you have executable files, you need to detect and specify 755 instead), and `inline` says
> you'll list the contents immediately after this line. (p. 409)

### 10.2 The script, transliterated

PG writes the importer in Ruby. Ruby is not installed here, so the version below is the same algorithm in Python — same
order, same four pieces, same `deleteall` strategy. The substitution is the only departure; the stream it prints is
byte-for-byte the format the book specifies.

```python
AUTHOR = "John Doe <john@example.com>"
AUTHORS = {"john": "John Doe <john@example.com>", "jdoe": "John Doe <john@example.com>"}
marks = []                                 # the mark table, one entry per directory

def convert_dir_to_mark(directory):        # a mark must be an integer
    if directory not in marks:
        marks.append(directory)
    return str(marks.index(directory) + 1)

def convert_dir_to_date(directory):        # back_2014_01_02 -> epoch; current -> now
    ...
    return str(int(time.mktime((year, month, day, 0, 0, 0, 0, 0, -1))))

def data_block(payload):                   # data <size> LF <contents>
    return b"data " + str(len(payload)).encode() + b"\n" + payload + b"\n"

def print_export(directory, last_mark):
    out  = b"commit refs/heads/master\n"
    out += b"mark :" + convert_dir_to_mark(directory).encode() + b"\n"
    out += ("committer %s %s -0700\n" % (pick_author(directory), convert_dir_to_date(directory))).encode()
    out += data_block(("imported from %s" % directory).encode())
    if last_mark:
        out += ("from :%s\n" % last_mark).encode()
    out += b"deleteall\n"
    for root, _, files in os.walk("."):
        for name in sorted(files):
            out += inline_data(os.path.relpath(os.path.join(root, name), "."))
    return out
```

The `AUTHORS` dict is the only addition, and it is PG's own idea from pp. 399–403 (a mapping file consulted during
import) reduced to its minimum: the importer asks for an identity instead of hardcoding one. `inline_data` is the book's
`inline_data`, unchanged in behaviour:

```python
def inline_data(path, code=b"M", mode=b"644"):
    content = open(path, "rb").read()
    return code + b" " + mode + b" inline " + path.encode() + b"\n" + data_block(content)
```

The stream it produces, first two commits:

```bash
$ python3 import.py /tmp/vc/imps/import_from
commit refs/heads/master
mark :1
committer John Doe <john@example.com> 1388620800 -0700
data 29
imported from back_2014_01_02
deleteall
M 644 inline README.md
data 27
# Hello
This is my readme.

commit refs/heads/master
mark :2
committer John Doe <john@example.com> 1388793600 -0700
data 29
imported from back_2014_01_04
from :1
deleteall
M 644 inline README.md
...
M 644 inline main.rb
```

Every element of the format is visible: the branch, the mark, the committer line with an epoch and an offset, the
length-prefixed message (29 bytes for `imported from back_2014_01_02`), the `from :1` link, `deleteall`, and one
`M 644 inline` block per file.

### 10.3 Importing it

> To run the importer, pipe this output through `git fast-import` while in the Git directory you want to import into. You
> can create a new directory and then run `git init` in it for a starting point, and then run your script (p. 412)

```bash
$ git init -q -b master
$ python3 import.py /tmp/vc/imps/import_from | git fast-import
git-fast-import statistics:
---------------------------------------------------------------------
Alloc'd objects:       5000
Total objects:           15 (         8 duplicates                  )
      blobs  :            5 (         8 duplicates          0 deltas of          2 attempts)
      trees  :            5 (         0 duplicates          0 deltas of          0 attempts)
      commits:            5 (         0 duplicates          0 deltas of          0 attempts)
      tags   :            0 (         0 duplicates          0 deltas of          0 attempts)
Total branches:           1 (         1 loads     )
      marks:           1024 (         5 unique    )
...
```

> As you can see, when it completes successfully, it gives you a bunch of statistics about what it accomplished. In this
> case, you imported 13 objects total for 4 commits into 1 branch. Now, you can run `git log` to see your new history (p. 412)

Our counts differ only because we have five snapshots rather than four: 15 objects, 5 commits, 1 branch, 5 unique marks.
And the history reads exactly like a Git project's:

```bash
$ git log --oneline --graph --decorate
* 3d63823 (HEAD -> master) imported from current
* d595897 imported from back_2014_02_03
* 1033aa2 imported from back_2014_01_14
* 613e2a7 imported from back_2014_01_04
* 66529b4 imported from back_2014_01_02
$ git log -2 --format='commit %H%nAuthor: %an <%ae>%nDate:   %ad%n    %s'
commit 3d638236c986bd1437b26aec8e2b42533d885675
Author: John Doe <john@example.com>
Date:   Wed Dec 30 07:21:18 2026 -0700
    imported from current
commit d595897475e4cc5eb3e348ac977ef901f3b25de7
Author: John Doe <john@example.com>
Date:   Sun Feb 2 17:00:00 2014 -0700
    imported from back_2014_02_03
```

The dates came from the directory names, the author came from the mapping, and `current` got "now" — the three pieces of
metadata the script controls. One detail worth checking, because it is the payoff of the `deleteall` strategy:

```bash
$ git log --stat --format='%h %s' | head -12
3d63823 imported from current

 LICENSE | 1 +
 1 file changed, 1 insertion(+)
d595897 imported from back_2014_02_03

 main.rb | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
1033aa2 imported from back_2014_01_14

 TODO.txt | 1 +
 1 file changed, 1 insertion(+)
```

We wrote every file of every snapshot and Git still recorded a minimal diff per commit. That is exactly the trade PG
recommends: give Git full snapshots and let it compute the changes, instead of your script trying to be clever about
deltas.

## 11. Verifying an import, and the round trip

An import you cannot verify is a rumour. The cheapest check is the one PG assumes: compare the working tree against the
snapshot directories you imported from. The stronger one is `fast-export`, because it turns the repository back into the
same line format — and if the format is faithful, re-importing it must reproduce the identical commit hashes.

```bash
$ git fast-export --all | head -12
blob
mark :1
data 27
# Hello
This is my readme.

reset refs/heads/master
commit refs/heads/master
mark :2
author John Doe <john@example.com> 1388620800 -0700
committer John Doe <john@example.com> 1388620800 -0700
data 29
imported from back_2014_01_02M 100644 :1 README.md
$ git init /tmp/vc/imps/roundtrip
$ git fast-export --all | git -C /tmp/vc/imps/roundtrip fast-import --quiet
$ git -C /tmp/vc/imps/roundtrip log --oneline
3d63823 imported from current
d595897 imported from back_2014_02_03
1033aa2 imported from back_2014_01_14
613e2a7 imported from back_2014_01_04
66529b4 imported from back_2014_01_02
$ diff <(git rev-parse HEAD^{tree}) <(git -C /tmp/vc/imps/roundtrip rev-parse HEAD^{tree}) && echo "trees identical"
trees identical
$ diff <(git rev-list --all) <(git -C /tmp/vc/imps/roundtrip rev-list --all) && echo "commits identical"
commits identical
```

Same hashes on the other side, which is the strongest statement available: author, committer, dates, messages and trees
all survived the round trip byte for byte. (Note the export format is not identical to the import format — `fast-export`
names blobs with marks and references them as `M 100644 :1` rather than inlining them — but it is the same vocabulary.)

Two more checks that cost nothing:

```bash
$ git fsck --full
$ git log --all --format='%an <%ae>' | sort -u
John Doe <john@example.com>
$ git branch -a
* master
```

`fsck` says the object graph is closed and every ref resolves (L38, section 5), and the author list says the mapping
file did its job — one identity, not four spellings of the same person.

## 12. What breaks, and why

The failures in this chapter are all the same failure: two systems disagreeing about what a commit is. Three of them
recur across every bridge.

**Linear versus branching history.** Subversion and Perforce keep one linear history; Git keeps a graph. A bridge can
only send one changeset at a time, so `git merge` commits are either flattened or refused — hence "keep a linear Git
history" (p. 377) and "one linear changeset at a time" (p. 399), and hence the rule that you dcommit before you push
anywhere else (p. 371).

**Metadata that has no counterpart.** SVN's peg revisions have no Git syntax at all (p. 401); Mercurial's heavyweight
branch names live inside the changeset (p. 381) and have to be re-expressed as refs; Perforce integration metadata is
lost on submit (p. 399). Every one of those is a place where a round trip is lossy, and lossy round trips are why the book
tells you to pick a side.

**Rewrite is one-way.** `git svn dcommit` rewrites (p. 371), `filter-branch` rewrites (p. 406), and a Mercurial user's
`--force` rewrites in a place your teammates can see (p. 384). The safe rule is L29's, generalised: rewrite only what has
never left your machine, and if you must rewrite something that has, expect to tell everyone.

## 13. The third word in this lesson's title

The appendix chapter carries a title — "Git in Other Environments" — whose last section is **graphical interfaces**, and
the inventory's slug for this lesson mentions GUIs for that reason. Those pages (pp. 453–458) are covered in full in
**L38, sections 12–12.3**: gitk as a view over `git log --graph --all`, git-gui as a view over the index, the Sync
button as `git pull --rebase` plus `git push`, and the argument that a GUI cannot do anything the command line cannot.
The one thing worth repeating here is that the argument applies to *bridges* as well: a GUI or a bridge is a client of the
same repository, and everything in L36–L38 still explains what it does to the objects.

## 14. Check yourself

1. You run `git ls-remote hg::/repo` and Git says `'remote-hg' is not a git command`. What is Git looking for, and where
   does it look?
2. Your team uses Subversion and you use `git svn`. Why does `git svn dcommit` change your commit hashes, and what two
   things must you never do after it?
3. A `git svn clone` produced `refs/remotes/tags/v2.0` instead of `refs/tags/v2.0`. Which command turns it into a real
   tag, and what must you do to the remote-tracking ref?
4. What does `--no-metadata` give up, and when is that a mistake?
5. `git-remote-hg` keeps a mapping from Git commit hashes to Mercurial changeset ids. Where does it live, and what does
   the blob at the bottom of that structure contain?
6. Why copy `.hgignore` to `.git/info/exclude` instead of committing a `.gitignore`?
7. In a `fast-import` stream, what does `mark :3` buy you, and what does `from :2` mean on the next commit?
8. Why does PG's importer print `deleteall` before every snapshot's files, and what does that cost?
9. After `python3 import.py dir | git fast-import`, how do you convince a sceptic that the import is faithful?
10. You must strip `[git-p4: ...]` trailers from 5,000 imported commits. Which command, and what changes as a result?

### Answers

1. A program named `git-remote-hg` on `PATH` (it may also live in `git --exec-path`). The first argument is the whole
   URL, the second the part after `hg::`. Git then speaks the remote-helper protocol with it: `capabilities`, options,
   `list`, and later `fetch`/`push`.
2. Because a `git-svn-id:` line is appended to each message, and a commit's hash covers its message and tree, so every
   rewritten commit gets a new hash — and so does every descendant. Never publish or collaborate via a parallel Git
   remote from those commits, and never rewrite them after dcommitting; dcommit first if you need both servers.
3. A `git tag` at the same commit (`git tag v2.0 tags/v2.0` in the loop, or `git tag v2.0 refs/remotes/tags/v2.0`), then
   delete the remote-tracking ref with `git branch -D -r`. Leaving the remote ref in place is what pushes it as a branch.
4. The `git-svn-id:` metadata that lets you keep dcommitting changes back to the SVN server. Giving it up is a mistake if
   you intend to keep the SVN repository in the loop — you have built a one-way door.
5. In `refs/notes/hg`, a notes ref whose tree is keyed by Git commit hash. The blob named after the commit contains the
   Mercurial changeset id for that commit (in PG's example, `0a04b987be5ae354b710cefeba0e2d9de7ad41a9`).
6. Because the Mercurial repository should not receive a Git-specific file; `.git/info/exclude` is local to your clone,
   is never committed, and uses a format compatible with `.hgignore`'s globs.
7. `mark :3` gives this commit an integer name later commands can point at. `from :2` makes it the child of the commit
   marked 2, which is how the linked list of commits gets built without knowing any hashes in advance.
8. Because the importer supplies whole snapshots rather than per-file deltas: `deleteall` clears the tree so the files
   listed afterwards are the complete snapshot. The cost is a bigger stream and more work for `fast-import`, which then
   computes the deltas itself.
9. `git fsck --full` for a closed object graph, `git log --stat` for plausible per-commit changes, `git log --all
   --format='%an <%ae>' | sort -u` for the author mapping, and best of all `git fast-export --all | git fast-import` into a
   fresh repository and compare `git rev-list --all` — identical hashes mean nothing was lost.
10. `git filter-branch --msg-filter 'sed -e "/^\[git-p4:/d"'`. Every rewritten commit gets a new hash, including all
    descendants, so the result must be treated as a new history: force-push, or re-clone.

## 15. Exercises

1. Write a remote helper `git-remote-count` that answers `capabilities` with `fetch` and `list` with three invented refs,
   then use `git ls-remote count::x` and explain each line Git sends it.
2. Rebuild the `git svn`-shaped ref layout from section 7 (including a peg-revision ref and a `trunk` duplicate), run
   PG's three cleanup loops, and check the result with `git show-ref`, `git tag`, `git branch`.
3. Repeat exercise 2 but skip the peg-revision loop and explain what a `git push --all` would have done with
   `my-calc-branch@75`.
4. Take any repository you have, run `git fast-export --all > dump.fi`, import it into a fresh repository, and prove the
   commit hashes are identical. Then break the stream deliberately (change one `data <size>` number) and record what
   `fast-import` says.
5. Extend the backup importer to (a) read its author mapping from a file, (b) skip a directory listed in an ignore file,
   and (c) emit `M 755 inline` for files with the executable bit set.
6. Import a directory tree with the importer, then strip the commit messages with `--msg-filter` and confirm which
   refs/original refs you now have to delete before the old commits become unreachable (L38, section 9).
7. Take the repository from exercise 4 and add a `refs/notes/hg`-style note mapping each commit to an invented foreign
   id, then show how `git log --all` grows a notes ref.
8. Write down, for each of the three bridges, the one operation you would never run on a shared repository, and the
   reason in terms of this curriculum.

## 16. Connections

- **L29 (rewriting history)** — `filter-branch --msg-filter` and the "never rewrite what has left your machine" rule are
  the migration half's whole risk model.
- **L36 (objects and packs)** — hashes cover messages and trees, which is why dcommit and message scrubbing change every
  subsequent commit, and why the notes mapping is storable as ordinary objects.
- **L37 (refs and protocols)** — `refs/remotes/tags/...`, `refs/hg/...` and `refs/notes/hg` are the namespacing from that
  lesson; remote helpers are the transport extension point next to the smart protocol.
- **L38 (maintenance and env vars)** — `filter-branch` cleanup, `refs/original`, `GIT_TRACE` and `GIT_SSL_NO_VERIFY` all
  reappear here as tools of the trade.
- **L38, section 12** — the GUI pages this appendix's title promises, covered there because they sit at pp. 453–458.
- That completes the curriculum: 39 lessons, one repository, from `git init` to the object database and back out to
  foreign systems.

## 17. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Not every project can move to Git immediately | PG p. 367 | "Usually, you can't immediately switch every project you come in contact with to Git" |
| The adapters are called bridges | PG p. 367 | "There are a number of these adapters, called "bridges," available" |
| git svn is a bidirectional bridge | PG p. 367 | "One of Git's great features is a bidirectional bridge to Subversion called git svn" |
| It lets Git act as a Subversion client | PG p. 367 | "This tool allows you to use Git as a valid client to a Subversion server" |
| The bridge is a way to introduce Git gradually | PG p. 367 | "The Subversion bridge is the gateway drug to the DVCS world" |
| git svn talks to a system with a different model | PG p. 367 | "you're interacting with Subversion, which is a system that works very differently from Git" |
| Keep the history linear and rebase | PG p. 367 | "it's generally best to keep your history as linear as possible by rebasing your work" |
| Never rewrite then re-push, and no parallel Git remote | PG p. 367 | "Don't rewrite your history and try to push again" |
| Subversion has a single linear history | PG p. 367 | "Subversion can have only a single linear history, and confusing it is very easy" |
| Copying a repository takes about an hour | PG p. 368 | "the process will take nearly an hour" |
| svnsync is inefficient but the only easy way | PG p. 368 | "it's ridiculously inefficient, but it's the only easy way to do this" |
| clone imports a whole Subversion repository | PG p. 368 | "You'll start with the git svn clone command" |
| clone is init plus fetch | PG p. 369 | "This runs the equivalent of two commands – git svn init followed by git svn fetch – on the URL you provide" |
| Import walks each revision individually | PG p. 369 | "Git nevertheless must check out each version, one at a time, and commit it individually" |
| Large imports can take days | PG p. 369 | "For a project with hundreds or thousands of commits, this can literally take hours or even days to finish" |
| -s means the standard layout | PG p. 369 | "you can replace this entire part with -s, which means standard layout and implies all those options" |
| Tags arrive as remote refs | PG p. 370 | "Note how this tool manages Subversion tags as remote refs" |
| A Git clone fetches tags into refs/tags | PG p. 370 | "Git fetches the tags directly into refs/tags, rather than treating them as remote branches" |
| Offline commits are pushed together | PG p. 370 | "you can do several commits offline and then push them all at once to the Subversion server" |
| dcommit is the push command | PG p. 370 | "To push to a Subversion server, you run the git svn dcommit command" |
| dcommit rewrites your commits with an identifier | PG p. 371 | "rewrites your local Git commit to include a unique identifier" |
| dcommit changes every hash | PG p. 371 | "it means that all the SHA-1 checksums for your commits change" |
| Concurrent Git remotes are a bad idea for this reason | PG p. 371 | "working with Git-based remote versions of your projects concurrently with a Subversion server isn't a good idea" |
| dcommit before pushing to Git | PG p. 371 | "you have to push (dcommit) to the Subversion server first, because that action changes your commit data" |
| A stale file is rejected by SVN | PG p. 371 | "Transaction is out of date: File '/trunk/README.txt' is out of date" |
| git svn rebase pulls and rebases | PG p. 371 | "you can run git svn rebase, which pulls down any changes on the server that you don't have yet and rebases any work you have on top of what is on the server" |
| The bridge is crippled Git | PG p. 377 | "You should consider it crippled Git, however, or you'll hit issues in translation" |
| Keep history linear without merge commits | PG p. 377 | "Keep a linear Git history that doesn't contain merge commits made by git merge" |
| Do not collaborate through a separate Git server | PG p. 377 | "Don't set up and collaborate on a separate Git server" |
| A real Git server is better | PG p. 377 | "If it's possible to move to a real Git server, doing so can gain your team a lot more" |
| The Mercurial bridge is a remote helper | PG p. 377 | "this bridge is implemented as a remote helper" |
| The helper is named git-remote-hg | PG p. 377 | "The project's name is git-remote-hg" |
| It needs the Mercurial Python library | PG p. 377 | "Git-remote-hg has one other dependency: the mercurial library for Python" |
| Any Mercurial repository can accept pushes | PG p. 378 | "All you need is a Mercurial repository you can push to" |
| An hg clone is a normal git clone | PG p. 378 | "working with a Mercurial repository uses the standard git clone command" |
| The helper works at the transport level | PG p. 378 | "using a similar mechanism to how Git's HTTP/S protocol is implemented (remote helpers)" |
| Both systems keep full history per client | PG p. 378 | "Since Git and Mercurial are both designed for every client to have a full copy of the repository history" |
| refs/hg holds the real remote refs | PG p. 379 | "The refs/hg directory is where the actual remote refs are stored" |
| refs/hg is a fake origin with extra structure | PG p. 379 | "the refs/hg directory is kind of like a fake refs/remotes/origin, but it has the added distinction between bookmarks and branches" |
| notes/hg maps commit hashes to changeset ids | PG p. 379 | "The notes/hg file is the starting point for how git-remote-hg maps Git commit hashes to Mercurial changeset IDs" |
| ls-tree prints mode, type, hash and name | PG p. 379 | "git ls-tree outputs the mode, type, object hash, and filename for items inside a tree" |
| A .gitignore should not be committed into Mercurial | PG p. 379 | "it's likely you don't want to actually commit a .gitignore file into a Mercurial repository" |
| .git/info/exclude is a local ignore file | PG p. 380 | "The .git/info/exclude file acts just like a .gitignore, but isn't included in commits" |
| Mercurial can merge, so the workflow is normal | PG p. 380 | "Mercurial is capable of handling merges, so we're not going to do anything fancy" |
| Git has one kind of branch; Mercurial has two | PG p. 381 | "Git has only one kind of branch: a reference that moves when commits are made" |
| A Mercurial bookmark is the Git-like branch | PG p. 381 | "In Mercurial, this kind of a reference is called a "bookmark," and it behaves in much the same way as a Git branch" |
| Mercurial branches are recorded in the changeset | PG p. 381 | "The branch that a changeset is made on is recorded with the changeset, which means it will always be in the repository history" |
| Git refs can stand in for both kinds | PG p. 382 | "Git can't really replicate this (and doesn't need to; both types of branch can be represented as a Git ref)" |
| Mercurial cares about the distinction | PG p. 382 | "git-remote-hg needs to understand the difference, because Mercurial cares" |
| Rewritten changesets stay in Mercurial's history | PG p. 384 | "Changesets 8, 9, and 10 have been created and belong to the permanent branch" |
| Rewriting confuses Mercurial teammates | PG p. 384 | "This can be very confusing for your teammates who are using Mercurial, so try to avoid it" |
| Crossing to Mercurial is usually painless | PG p. 384 | "Git and Mercurial are similar enough that working across the boundary is fairly painless" |
| Not rewriting history keeps the boundary invisible | PG p. 384 | "you may not even be aware that the other end is Mercurial" |
| Perforce is a corporate system | PG p. 384 | "Perforce is a very popular version-control system in corporate environments" |
| Perforce assumes one server and one local version | PG p. 385 | "it assumes you're always connected to a single central server, and only one version is kept on the local disk" |
| Git Fusion exposes depot subtrees as Git repositories | PG p. 385 | "which lets you expose subtrees of your Perforce depot as read-write Git repositories" |
| git-p4 is a client-side bridge | PG p. 385 | "The second is git-p4, a client-side bridge that lets you use Git as a Perforce client" |
| Git Fusion needs certificate checks relaxed | PG p. 386 | "is to tell Git not to verify SSL certificates" |
| Git Fusion's certificate does not match the IP | PG p. 386 | "it's for a domain that won't match your virtual machine's IP address, so Git will reject the HTTPS connection" |
| Fusion config is INI, like Git's | PG p. 388 | "this is just an INI-formatted text file, much like Git uses for configuration" |
| Fusion maps Perforce branches to Git branches | PG p. 388 | "This is a mapping between a Perforce branch and a Git branch" |
| The view setting maps depot paths | PG p. 388 | "The view setting controls how Perforce files are mapped into the Git repository" |
| Fusion's user map is optional | PG p. 389 | "which maps Perforce users to Git users, and which you may not even need" |
| The user map line format | PG p. 389 | "creates a single user mapping" |
| The map can hide real identities | PG p. 389 | "don't want to publish your employee directory to the entire world" |
| Fusion is two-way | PG p. 389 | "Perforce Git Fusion is a two-way bridge between Perforce and Git version control" |
| git-p4 handles one linear changeset at a time | PG p. 399 | "it can only do it one linear changeset at a time" |
| Merge metadata is lost on submit | PG p. 399 | "the metadata about which branches are involved in the integration will be lost" |
| Do not push unsubmitted commits | PG p. 399 | "don't push any commits that haven't already been submitted to the Perforce server" |
| Migration is unavoidable once you switch | PG p. 399 | "you must migrate your project one way or another" |
| Do the import properly because it is slow | PG p. 399 | "because it will take so long, you may as well do it right" |
| Author mapping is the first problem | PG p. 399 | "The first problem is the author information" |
| SVN users must be mapped to Git authors | PG p. 399 | "you need a mapping from the Subversion users to the Git authors" |
| svn log --xml produces the author list | PG p. 400 | "To get a list of the author names that SVN uses, you can run this" |
| --no-metadata drops the git-svn-id line | PG p. 400 | "passing --no-metadata to the clone or init command" |
| The metadata is a git-svn-id in each message | PG p. 400 | "The metadata includes a git-svn-id inside each commit message" |
| Metadata is needed to mirror back to SVN | PG p. 400 | "You need to keep the metadata when you want to mirror commits made in the Git repository back into the original SVN repository" |
| The clean import has no git-svn-id | PG p. 401 | "the git-svn-id is no longer there, either" |
| Post-import cleanup is required | PG p. 401 | "You should also do a bit of post-import cleanup" |
| The tag loop creates lightweight tags | PG p. 401 | "makes them real (lightweight) tags" |
| Peg revisions show up as @xxx refs | PG p. 401 | "some extra branches which are suffixed by @xxx" |
| Peg revisions have no Git equivalent | PG p. 401 | "which is something that Git simply has no syntactical counterpart for" |
| trunk duplicates master | PG p. 401 | "the trunk ref points to the same place as master" |
| Push all branches and tags to the new server | PG p. 402 | "Because you want all your branches and tags to go up, you can now run this" |
| Mercurial conversion uses hg-fast-export | PG p. 402 | "using a tool called "hg-fast-export"" |
| Start from a full hg clone | PG p. 402 | "The first step in the conversion is to get a full clone of the Mercurial repository you want to convert" |
| Mercurial author fields are loose | PG p. 402 | "Mercurial is a bit more forgiving than Git for what it will put in the author field for changesets, so this is a good time to clean house" |
| One person can appear under four names | PG p. 402 | "the same person (Bob) has created changesets under four different names" |
| Rules map input to output | PG p. 402 | "Hg-fast-export lets us fix this by turning each line into a rule" |
| Unmapped authors pass through unchanged | PG p. 403 | "that author will be sent on to Git unmodified" |
| The same file renames branches and tags | PG p. 403 | "The same kind of mapping file can be used to rename branches and tags" |
| hg-fast-export emits fast-import commands | PG p. 403 | "converts them into a script for Git's "fast-import" feature" |
| Look for an existing importer first | PG p. 406 | "If your system isn't one of the above, you should look for an importer online" |
| fast-import reads instructions on stdin | PG p. 406 | "This command reads simple instructions from stdin to write specific Git data" |
| fast-import beats writing raw objects | PG p. 406 | "It's much easier to create Git objects this way than to run the raw Git commands or try to write the raw objects" |
| An importer prints instructions to stdout | PG p. 406 | "prints straightforward instructions to stdout" |
| The example imports timestamped backup dirs | PG p. 406 | "you back up your project by occasionally copying the directory into a time-stamped back_YYYY_MM_DD backup directory" |
| Git history is a linked list of snapshots | PG p. 407 | "Git is fundamentally a linked list of commit objects that point to a snapshot of content" |
| fast-import needs snapshots, metadata and order | PG p. 407 | "All you have to do is tell fast-import what the content snapshots are, what commit data points to them, and the order they go in" |
| A mark is an identifier for a commit | PG p. 407 | ""Mark" is the fast-import term for an identifier you give to a commit" |
| Windows needs LF-only output | PG p. 407 | "git fast-import is very particular about just wanting line feeds (LF)" |
| The commit message uses data framing | PG p. 408 | "The commit message must be expressed in a special format" |
| The data format is size then contents | PG p. 408 | "The format consists of the word data, the size of the data to be read, a newline, and finally the data" |
| The time zone is hardcoded | PG p. 408 | "You hardcode the time zone (-0700) because doing so is easy" |
| A helper prints the data blocks | PG p. 409 | "Because you need to use the same format to specify the file contents later, you create a helper method, export_data" |
| deleteall plus every file writes a snapshot | PG p. 409 | "you can print out the deleteall command followed by the contents of each file in the directory" |
| Deltas could be supplied but are not worth it | PG p. 409 | "you may as well give Git all the data and let it figure it out" |
| 644 is the default mode and inline inlines contents | PG p. 409 | "and inline says you'll list the contents immediately after this line" |
| CRLF must be avoided on Windows | PG p. 410 | "Windows uses CRLF for new line characters while git fast-import expects only LF" |
| binmode avoids the CRLF problem | PG p. 410 | "$stdout.binmode" |
| Pipe the script into fast-import in the target repo | PG p. 412 | "To run the importer, pipe this output through git fast-import while in the Git directory you want to import into" |
| git init is enough to start | PG p. 412 | "You can create a new directory and then run git init in it for a starting point" |
| A successful import prints statistics | PG p. 412 | "when it completes successfully, it gives you a bunch of statistics about what it accomplished" |
| The book's run imported 13 objects for 4 commits | PG p. 412 | "you imported 13 objects total for 4 commits into 1 branch" |
| The imported history is a normal git log | PG p. 412 | "Now, you can run git log to see your new history" |
