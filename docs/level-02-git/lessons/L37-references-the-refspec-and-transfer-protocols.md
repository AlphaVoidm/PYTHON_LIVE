# References, the refspec, and transfer protocols

L36 ended with content in a database and no way to name it. This lesson is the naming system and the wire that moves
the names between machines. Three parts, in PG's order: **refs** (the files under `.git/refs`), **the refspec** (the
`src:dst` syntax that maps names across a connection), and **the protocols** (what actually travels when you clone or
push).

## Part one: references

### 1. Why names exist

> If you were interested in seeing the history of your repository reachable from commit, say, `1a410e`, you could run
> something like `git log 1a410e` to display that history, but you would still have to remember that `1a410e` is the
> commit you want to use as the starting point for that history. Instead, it would be easier if you had a file in which you
> could store that SHA-1 value under a simple name so you could use that simple name rather than the raw SHA-1 value.
> (p. 425)

> In Git, these simple names are called "references" or "refs"; you can find the files that contain those SHA-1 values in
> the `.git/refs` directory. (p. 425)

```bash
$ find .git/refs -type f
.git/refs/heads/master
$ cat .git/refs/heads/master
d0ff86e7b72b17c954fca3d0eba395ae3a2da1c4
```

A ref is a file with a hash in it. PG's own demonstration is to make one with `echo`:

> To create a new reference that will help you remember where your latest commit is, you can technically do something as
> simple as this: `echo 1a410efbd13591db07496601ebc7a059dd55cfe9 > .git/refs/heads/master` (p. 425)

Reproduced the same way, then the safe way:

```bash
$ git rev-parse HEAD~2 > .git/refs/heads/handmade
$ git log --oneline handmade
4ad2426 commit 1
$ git update-ref refs/heads/test HEAD~1
$ git log --oneline test
abe34f3 commit 2
4ad2426 commit 1
$ git show-ref
4ad24264630148b996003b4403da819ba88b28b4 refs/heads/handmade
d0ff86e7b72b17c954fca3d0eba395ae3a2da1c4 refs/heads/master
abe34f3e85642e2b61acdc816cf81ee3296cbbb2 refs/heads/test
```

> That's basically what a branch in Git is: a simple pointer or reference to the head of a line of work. (p. 426)

> When you run commands like `git branch <branch>`, Git basically runs that `update-ref` command to add the SHA-1 of the
> last commit of the branch you're on into whatever new reference you want to create. (p. 426)

`handmade` and `test` are indistinguishable as refs; only one of them was created in a way that updates the reflog (L29),
which is why hand-editing a ref is a debugging trick and `update-ref` is the tool.

### 2. HEAD is a pointer to a pointer

> The question now is, when you run `git branch <branch>`, how does Git know the SHA-1 of the last commit? The answer is
> the HEAD file. Usually the HEAD file is a symbolic reference to the branch you're currently on. By symbolic reference,
> we mean that unlike a normal reference, it contains a pointer to another reference. However in some rare cases the HEAD
> file may contain the SHA-1 value of a Git object. This happens when you checkout a tag, commit, or remote branch, which
> puts your repository in "detached HEAD" state. (p. 426)

```bash
$ cat .git/HEAD
ref: refs/heads/master
$ git checkout test
$ cat .git/HEAD
ref: refs/heads/test
$ git checkout --detach HEAD~1
$ cat .git/HEAD
abe34f3e85642e2b61acdc816cf81ee3296cbbb2
```

Two shapes: `ref: <path>` (attached) or a bare hash (detached). The safe way to write it:

> You can also manually edit this file, but again a safer command exists to do so: `git symbolic-ref`. (p. 427)

```bash
$ git symbolic-ref HEAD
refs/heads/master
$ git symbolic-ref HEAD refs/heads/test
$ cat .git/HEAD
ref: refs/heads/test
$ git symbolic-ref HEAD test
fatal: Refusing to point HEAD outside of refs/
```

That `fatal:` is PG's, verbatim, and it is a good guardrail: `HEAD` must point into `refs/` or nothing afterwards can
resolve it.

### 3. Tags: the fourth object

> The tag object is very much like a commit object — it contains a tagger, a date, a message, and a pointer. The main
> difference is that a tag object generally points to a commit rather than a tree. It's like a branch reference, but it
> never moves — it always points to the same commit but gives it a friendlier name. (p. 427)

> You can make a lightweight tag by running something like this: `git update-ref refs/tags/v1.0 c…` … That is all a
> lightweight tag is — a reference that never moves. An annotated tag is more complex, however. If you create an annotated
> tag, Git creates a tag object and then writes a reference to point to it rather than directly to the commit. (pp. 427–428)

```bash
$ git update-ref refs/tags/v1.0 HEAD~2
$ git rev-parse v1.0
4ad24264630148b996003b4403da819ba88b28b4
$ git tag -a v1.1 -m 'Test tag' HEAD~2
$ cat .git/refs/tags/v1.1
9fd26bb990f68b5231107de2196c2314bb573856
$ git cat-file -p 9fd26bb990f68b5231107de2196c2314bb573856
object 4ad24264630148b996003b4403da819ba88b28b4
type commit
tag v1.1
tagger Ann <ann@example.com> 1798639962 +0000

Test tag
```

The lightweight tag's ref holds a **commit** hash; the annotated tag's ref holds a **tag object** hash, and that object
holds the commit hash. Hence the `^{}` peeling syntax in L29 — `v1.1^{commit}` is how you get from one to the other.

> Also notice that it doesn't need to point to a commit; you can tag any Git object. (p. 428)

That is why L31's signed tags work: a tag object can carry a signature, and a lightweight tag cannot.

### 4. Remote-tracking refs are bookmarks

> The third type of reference that you'll see is a remote reference. If you add a remote and push to it, Git stores the
> value you last pushed to that remote for each branch in the `refs/remotes` directory. (p. 428)

```bash
$ cat .git/refs/remotes/origin/master
d0ff86e7b72b17c954fca3d0eba395ae3a2da1c4
$ for r in origin/master remotes/origin/master refs/remotes/origin/master; do
>   echo -n "$r -> "; git rev-parse --symbolic-full-name "$r"; done
origin/master -> refs/remotes/origin/master
remotes/origin/master -> refs/remotes/origin/master
refs/remotes/origin/master -> refs/remotes/origin/master
```

> They're all equivalent, because Git expands each of them to `refs/remotes/origin/master`. (p. 433)

> Remote references differ from branches (`refs/heads` references) mainly in that they're considered read-only. You can
> `git checkout` to one, but Git won't symbolically reference HEAD to one, so you'll never update it with a commit
> command. Git manages them as bookmarks to the last known state of where those branches were on those servers. (p. 429)

That is the fact behind L16's confusion: a remote-tracking ref is a **cache of someone else's branch**, updated only by
`fetch` (and by `push` for the refs you pushed).

### 5. Packed refs (a modern addition)

Not in PG's pages, but you meet it after any `git gc`: loose ref files get consolidated into `.git/packed-refs`.

```bash
$ git pack-refs --all
$ ls .git/refs/heads
$ cat .git/packed-refs
# pack-refs with: peeled fully-peeled sorted
4ad24264630148b996003b4403da819ba88b28b4 refs/heads/handmade
d0ff86e7b72b17c954fca3d0eba395ae3a2da1c4 refs/heads/master
abe34f3e85642e2b61acdc816cf81ee3296cbbb2 refs/heads/test
```

The `# pack-refs` header and the `^`-prefixed peeled lines after annotated tags are what `for-each-ref` and `git tag -l`
read. Two consequences worth internalising: a ref is not always a file you can `cat`, and the lookup order is
`packed-refs` first, then loose files (which win, because they are newer). This is why editing `.git/refs/heads/x` by hand
after a `gc` appears to do nothing — check `packed-refs` before concluding anything.

## Part two: the refspec

### 6. `src:dst` is the whole idea

> This is just the default refspec for `git fetch` for that remote. (p. 433)

```bash
$ git config --get remote.origin.fetch
+refs/heads/*:refs/remotes/origin/*
```

Read it as **left side is the remote's namespace, right side is the local namespace**, `*` matches the same substring on
both sides, and a leading `+` means "accept this even if it is not a fast-forward". Everything else in this section is a
variation on that one line.

A one-off refspec names a different destination:

> To pull the `master` branch on the remote down to `origin/mymaster` locally, you can run:
> `git fetch origin master:refs/remotes/origin/mymaster` (p. 433)

```bash
$ git fetch origin master:refs/remotes/origin/mymaster
From /tmp/vc/refs/origin
 * [new branch]      master     -> origin/mymaster
```

Several at once, with a rejection:

> In this case, the `master` branch pull was rejected because it wasn't listed as a fast-forward reference. You can
> override that by specifying the `+` in front of the refspec. (p. 433)

```bash
$ git fetch origin master:refs/remotes/origin/mymaster topic:refs/remotes/origin/topic
From /tmp/vc/refs/origin
 ! [rejected]        master     -> origin/mymaster  (non-fast-forward)
 * [new branch]      topic      -> origin/topic
$ git fetch origin +master:refs/remotes/origin/mymaster topic:refs/remotes/origin/topic
From /tmp/vc/refs/origin
 + a9869dc...d0ff86e master     -> origin/mymaster  (forced update)
```

Notice the asymmetry that trips people up: **fetch's default refspec has a `+`** (remote-tracking refs are expected to be
rewritten), which is why a force-push upstream does not break your next `fetch`. An explicit refspec you type has no `+`
unless you add one, so the same fetch into a *local* branch would be refused.

**Wildcards make namespaces.** PG's QA-team example:

> If you have a complex workflow process that has a QA team pushing branches, developers pushing branches, and integration
> teams pushing and collaborating on remote branches, you can namespace them easily this way. (p. 434)

```ini
[remote "origin"]
	url = https://github.com/schacon/simplegit-progit
	fetch = +refs/heads/master:refs/remotes/origin/master
	fetch = +refs/heads/qa/*:refs/remotes/origin/qa/*
```

Reproduced against a local remote that has `qa/one` and `qa/two`:

```bash
$ git config --add remote.origin.fetch '+refs/heads/qa/*:refs/remotes/origin/qa/*'
$ git fetch origin
$ git for-each-ref --format='%(refname)' refs/remotes/origin | sort
refs/remotes/origin/master
refs/remotes/origin/mymaster
refs/remotes/origin/qa/one
refs/remotes/origin/qa/two
refs/remotes/origin/topic
```

The wildcard on *both* sides is what keeps the branch name in the local namespace — `qa/one` arrives as `qa/one`, not as
`one`.

### 7. Pushing is the same syntax with different defaults

> It's nice that you can fetch namespaced references that way, but how does the QA team get their branches into a `qa/`
> namespace in the first place? You accomplish that by using refspecs to push. (p. 434)

```bash
$ git push origin master:refs/heads/qa/master
To /tmp/vc/refs/origin.git
 * [new branch]      master -> qa/master
```

> If they want Git to do that automatically each time they run `git push origin`, they can add a `push` value to their
> config file (p. 434)

```ini
[remote "origin"]
	url = https://github.com/schacon/simplegit-progit
	fetch = +refs/heads/*:refs/remotes/origin/*
	push = refs/heads/master:refs/heads/qa/master
```

**Deleting is an empty source**:

> Deleting References (p. 434)

```bash
$ git push origin :refs/heads/qa/master
To /tmp/vc/refs/origin.git
 - [deleted]         qa/master
$ git push origin --delete topic
To /tmp/vc/refs/origin.git
 - [deleted]         topic
```

`:` alone as the source means "push nothing to that destination", which is a delete. `--delete` is the readable spelling
of the same operation, and `receive.denyDeletes` (L33) is the server-side answer.

## Part three: transfer protocols

### 8. Dumb HTTP: a file server is enough

> If you're setting up a repository to be served read-only over HTTP, the dumb protocol is likely what will be used. This
> protocol is called "dumb" because it requires no Git-specific code on the server side during the transport process; the
> fetch process is a series of HTTP GET requests, where the client can assume the layout of the Git repository on the
> server. (p. 435)

> The dumb protocol is fairly rarely used these days. It's difficult to secure or make private, so most Git hosts (both
> cloud-based and on-premises) will refuse to use it. It's generally advised to use the smart protocol (p. 435)

> The first thing this command does is pull down the `info/refs` file. This file is written by the `update-server-info`
> command, which is why you need to enable that as a `post-receive` hook in order for the HTTP transport to work properly
> (p. 435)

Reproduced with nothing but `python3 -m http.server` — no Git on the server side at all:

```bash
$ git update-server-info          # writes info/refs and info/packs
$ git clone http://127.0.0.1:8082/origin.git dumbclone2
Cloning into 'dumbclone2'...
$ git -C dumbclone2 log --oneline
d0ff86e commit 3
abe34f3 commit 2
```

The server's own log is the protocol, request by request:

```
"GET /origin.git/info/refs?service=git-upload-pack HTTP/1.1" 200
"GET /origin.git/HEAD HTTP/1.1" 200
"GET /origin.git/objects/d0/ff86e7b72b17c954fca3d0eba395ae3a2da1c4 HTTP/1.1" 200
"GET /origin.git/objects/ab/e34f3e85642e2b61acdc816cf81ee3296cbbb2 HTTP/1.1" 200
... fourteen more object requests ...
```

Sixteen requests for a three-commit repository. That is the whole argument against the dumb protocol: one HTTP round trip
per object, and no negotiation, so the client downloads objects it may already have.

> Oops – it looks like that tree object isn't in loose format on the server, so you get a 404 response back. There are a
> couple of reasons for this – the object could be in an alternate repository, or it could be in a packfile in this
> repository. (p. 436)

> Now that you have the packfile index, you can see if your object is in it – because the index lists the SHA-1s of the
> objects contained in the packfile and the offsets to those objects. (p. 437)

A packed repository therefore produces fewer requests but bigger downloads: `objects/info/packs`, then the `.idx`, then
the whole `.pack`. There is no partial fetch.

### 9. Smart HTTP and git://: a program on the other end

> The smart protocol is a more common method of transferring data, but it requires a process on the remote end that is
> intelligent about Git – it can read local data, figure out what the client has and needs, and generate a custom packfile
> for it. (p. 437)

Two process pairs, one per direction:

> To upload data to a remote process, Git uses the `send-pack` and `receive-pack` processes. (p. 437)

> When you download data, the `fetch-pack` and `upload-pack` processes are involved. The client initiates a `fetch-pack`
> process that connects to an `upload-pack` process on the remote side to negotiate what data will be transferred down.
> (p. 439)

**Push, traced.** `git daemon` serving a bare repository, with the client told to speak protocol v0 so the wire looks like
PG's pages:

```bash
$ GIT_TRACE_PACKET=1 git -c protocol.version=0 push origin master experiment
push> git-receive-pack /origin.git\0host=127.0.0.1\0
push< d0ff86e7b72b17c954fca3d0eba395ae3a2da1c4 refs/heads/master\0report-status report-status-v2 delete-refs side-band-64k quiet atomic ofs-delta object-format=sha1 agent=git/2.39.5
push< a9869dc477a26ac44a55a847424f8fbbb25267f7 refs/heads/qa/one
push< 0000
push> 0000000000000000000000000000000000000000 de2d6d0a0456d195fc3fa8a55c06e987ad1e0ff8 refs/heads/experiment\0 report-status-v2 side-band-64k quiet object-format=sha1 agent=git/2.39.5
push> 0000
push< unpack ok
push< ok refs/heads/experiment
push< 0000
```

Compare with PG:

> Git sends a line for each reference you're updating with the line's length, the old SHA-1, the new SHA-1, and the
> reference that is being updated. The first line also has the client's capabilities. The SHA-1 value of all '0's means
> that nothing was there before – because you're adding the `experiment` reference. If you were deleting a reference, you
> would see the opposite: all '0's on the right side. (p. 438)

> Finally, the server responds with a success (or failure) indication: `000eunpack ok` (p. 438)

Both halves are in the trace: the all-zeros old SHA on the `experiment` line, and `unpack ok` coming back. `master` is not
listed because it was already up to date — the client sends only the refs that move.

**Fetch, traced.** From a clone with its own commits:

```bash
$ GIT_TRACE_PACKET=1 git -c protocol.version=0 fetch origin
fetch> want 3153dbe1644a1b9f17cb27d3da8deed37288cc66 multi_ack_detailed side-band-64k thin-pack no-progress include-tag ofs-delta agent=git/2.39.5
fetch> have 5204a4a13b3c6a6da9172c3093e283a77307e514
fetch> have de2d6d0a0456d195fc3fa8a55c06e987ad1e0ff8
fetch> have a9869dc477a26ac44a55a847424f8fbbb25267f7
fetch> have 6193c6012b27544233f9873607ee5d70ead7ebc2
fetch> done
fetch< ACK de2d6d0a0456d195fc3fa8a55c06e987ad1e0ff8 common
fetch< ACK a9869dc477a26ac44a55a847424f8fbbb25267f7 common
```

> At this point, the `fetch-pack` process looks at what objects it has and responds with the objects that it needs by
> sending "want" and then the SHA-1 it wants. It sends all the objects it already has with "have" and then the SHA-1.
> (p. 439)

`ACK … common` is the server agreeing on a shared commit — the negotiation that lets it build a *minimal* pack. This is
the mechanism the dumb protocol lacks entirely, and the reason a fetch of ten new commits on a 100,000-commit repository
downloads a kilobyte instead of a gigabyte.

The capability list also answers a question from L16:

> In addition, it sends back what HEAD points to (`symref=HEAD:refs/heads/master`) so the client knows what to check out
> if this is a clone. (p. 439)

`symref=HEAD:refs/heads/master` is why a clone checks out the right branch even when its name is not `master`.

### 10. Protocol v2, and why PG's traces look different

PG's transcripts show protocol version 0. Modern Git negotiates **version 2**, and the same `ls-remote` produces a
different exchange — the server advertises *capabilities* first, then the client asks for commands:

```bash
$ GIT_TRACE_PACKET=1 git ls-remote git://127.0.0.1/origin.git
ls-remote> git-upload-pack /origin.git\0host=127.0.0.1\0\0version=2\0
ls-remote< version 2
ls-remote< agent=git/2.39.5
ls-remote< ls-refs=unborn
ls-remote< fetch=shallow wait-for-done
ls-remote< object-format=sha1
ls-remote< 0000
ls-remote> command=ls-refs
ls-remote> agent=git/2.39.5
```

Force `-c protocol.version=0` and PG's line reappears intact:

```
ls-remote< d0ff86e7b72b17c954fca3d0eba395ae3a2da1c4 HEAD\0multi_ack thin-pack side-band side-band-64k ofs-delta
shallow deepen-since deepen-not deepen-relative no-progress include-tag multi_ack_detailed
symref=HEAD:refs/heads/master object-format=sha1 agent=git/2.39.5
```

Same shape as PG's `00dfca82a6d… HEAD□multi_ack thin-pack side-band side-band-64k ofs-delta shallow no-progress
include-tag multi_ack_detailed symref=HEAD:refs/heads/master agent=git/2:2.1.1+…` on page 439, with newer capabilities
(`deepen-*`, `object-format`) appended. Version 2 does not change what a fetch accomplishes; it changes who speaks first
and allows several commands per connection — which matters for a server, and almost never for you.

### 11. Limits and failure modes

- **A ref is a name for a commit, nothing more** (p. 426). Deleting a branch deletes a name; the commits survive until
  `gc` (L38).
- **Editing refs by hand skips the reflog** (p. 427's `update-ref` alternative) and, after `git gc`, may not even be
  visible because of `packed-refs`.
- **`HEAD` must point inside `refs/`** (p. 427) — `git symbolic-ref HEAD test` is refused, and so are the downstream
  commands.
- **A lightweight tag cannot be signed or carry a message** (pp. 427–428); only the tag object can.
- **Remote-tracking refs are read-only caches** (p. 429); committing on `origin/master` moves your HEAD, not the remote.
- **A refspec without `+` refuses non-fast-forwards** (p. 433); the *default* fetch refspec has one, which is why remote
  force-pushes propagate.
- **`src:dst` with an empty `src` deletes** the destination on the remote (p. 434), and `receive.denyDeletes` can veto it
  (L33).
- **The dumb protocol is one request per object** (pp. 435–437), has no negotiation, and is read-only.
- **Dumb HTTP needs `update-server-info`** (p. 435) — usually as a `post-receive` hook (L34), or the clone 404s.
- **Smart protocols need a Git program on the far end** (p. 437): `upload-pack` to read, `receive-pack` to write. `git
  daemon` gives you `git://` with no authentication at all, which is why it is usually firewalled.
- **The wire format is versioned**; v0 transcripts are still valid, v2 is the default, and `GIT_TRACE_PACKET=1` shows
  whichever you are actually using.

## 12. Check yourself

1. Where do refs live, and what is in a ref file?
2. What are the two shapes `.git/HEAD` can take, and what state does each mean?
3. Which command sets HEAD safely, and what does it refuse to do?
4. What is the structural difference between a lightweight and an annotated tag?
5. What are `refs/remotes/origin/master` and `origin/master` to each other?
6. Expand `+refs/heads/*:refs/remotes/origin/*` into words.
7. What does a leading `+` in a refspec permit, and why does the default fetch refspec have one?
8. What does `git push origin :refs/heads/topic` do?
9. What must a dumb HTTP server have on disk, and who writes it?
10. Which four programs implement the smart protocol, and which pair goes with push?
11. What does an all-zeros SHA on the left of a push line mean? On the right?
12. What does `symref=HEAD:refs/heads/master` tell a cloning client?
13. How do you see the packet exchange, and what changes between protocol v0 and v2?

### Answers

1. `.git/refs/…` (or `.git/packed-refs`); the file contains a 40-character hash — or `ref: <path>` for a symbolic ref
   (p. 425).
2. `ref: refs/heads/<branch>` (attached) or a bare hash (detached) (pp. 426–427).
3. `git symbolic-ref`; it refuses to point HEAD outside `refs/` (p. 427).
4. The lightweight tag's ref points at a commit; the annotated tag's ref points at a tag object that points at the commit
   (pp. 427–428).
5. The same ref, spelled short; Git expands the former to the latter (p. 433).
6. Take every branch on the remote (`refs/heads/*`), force-update (`+`) the matching remote-tracking ref
   (`refs/remotes/origin/*`) (p. 433).
7. It permits a non-fast-forward update; the default fetch refspec has one because remote-tracking refs must follow the
   server even after a rewrite (p. 433).
8. Deletes `refs/heads/topic` on the remote — an empty source means delete (p. 434).
9. `info/refs` and `info/packs`, written by `git update-server-info`, normally from a `post-receive` hook (p. 435).
10. `send-pack`/`receive-pack` (push) and `fetch-pack`/`upload-pack` (fetch) (pp. 437–439).
11. Left all zeros: the ref did not exist before (a new branch). Right all zeros: the ref is being deleted (p. 438).
12. Which branch to check out after the clone, whatever it is called (p. 439).
13. `GIT_TRACE_PACKET=1`; v2 has the server advertise capabilities and the client send commands, while v0 sends the ref
    advertisement with capabilities on the first line (pp. 438–440 and the traces).

## 13. Exercises

1. **Ref by hand.** Create a branch with `echo` and one with `update-ref`, then explain why only one has a reflog entry.
2. **HEAD surgery.** Detach HEAD, look at the file, re-attach with `symbolic-ref`, and try to point it at a bare name.
3. **Tag anatomy.** Create a lightweight and an annotated tag on the same commit and compare `git rev-parse`, `-t` and
   `cat-file -p` for both.
4. **Refspec drills.** Fetch one branch to a differently named remote-tracking ref, then fetch two refspecs where one is
   rejected, then repeat with `+` and explain the difference in the output.
5. **Namespace.** Push local branches into a `qa/` namespace with a push refspec, add the matching wildcard fetch
   refspec, and list what lands locally.
6. **Delete twice.** Delete a remote branch with `:dst` and with `--delete`, then enable `receive.denyDeletes` and try
   again.
7. **Dumb server.** Serve a bare repository with any static file server, forget `update-server-info`, and record the exact
   failure; then run it and count the requests in the access log.
8. **Trace a fetch.** Use `GIT_TRACE_PACKET=1` on a fetch that transfers commits and identify `want`, `have`, `ACK` and
   the packfile transfer.
9. **Trace a push.** Push a new branch and a deleted branch with tracing on, and find the all-zeros on the left and the
   right respectively.

## 14. Connections

- **L10** is tags and remotes as commands; this lesson is what they are on disk.
- **L11** is branches and HEAD conceptually, which §1–§2 make literal.
- **L16** is remote-tracking branches, explained here by the refspec that creates them.
- **L23** is the earlier protocols chapter, where the server side is set up.
- **L29** is revision syntax, including the `^{}` peeling this lesson explains.
- **L33** is `receive.denyDeletes` and `receive.denyNonFastForwards`, the server's answers to push refspecs.
- **L34** is `post-receive`, which is where `update-server-info` belongs for dumb HTTP.
- **L36** is the object database that these names point into.
- **L38** is `gc` and recovery, where lost refs and packed refs matter.

## 15. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Names exist so you need not remember hashes | PG p. 425 | "you would still have to remember that 1a410e is the commit you want to use" |
| Refs are files under .git/refs | PG p. 425 | "you can find the files that contain those SHA-1 values in the .git/refs directory" |
| A ref can be created with echo | PG p. 425 | "you can technically do something as simple as this" |
| A branch is a pointer to a line of work | PG p. 426 | "That's basically what a branch in Git is: a simple pointer or reference" |
| update-ref creates a branch ref | PG p. 426 | "To create a branch back at the second commit, you can do this" |
| git branch is update-ref underneath | PG p. 426 | "Git basically runs that update-ref command" |
| HEAD explains which commit to build on | PG p. 426 | "how does Git know the SHA-1 of the last commit? The answer is the HEAD file" |
| HEAD is usually symbolic | PG p. 426 | "Usually the HEAD file is a symbolic reference to the branch you're currently on" |
| A symbolic ref points at another ref | PG p. 426 | "it contains a pointer to another reference" |
| Detached HEAD stores a hash | PG p. 426 | "the HEAD file may contain the SHA-1 value of a Git object" |
| Detached state comes from checking out a commit | PG p. 426 | "which puts your repository in "detached HEAD" state" |
| HEAD looks like ref: refs/heads/x | PG p. 427 | "ref: refs/heads/master" |
| Checkout updates HEAD | PG p. 427 | "If you run git checkout test, Git updates the file" |
| Commit parents come from HEAD | PG p. 427 | "specifying the parent of that commit object to be whatever SHA-1 value the reference in HEAD points to" |
| symbolic-ref reads HEAD | PG p. 427 | "You can read the value of your HEAD via this command" |
| symbolic-ref writes HEAD | PG p. 427 | "You can also set the value of HEAD using the same command" |
| HEAD cannot leave refs/ | PG p. 427 | "fatal: Refusing to point HEAD outside of refs/" |
| A tag object holds tagger, date, message, pointer | PG p. 427 | "it contains a tagger, a date, a message, and a pointer" |
| A tag points at a commit but never moves | PG p. 427 | "it never moves — it always points to the same commit" |
| A lightweight tag is only a ref | PG p. 428 | "That is all a lightweight tag is — a reference that never moves" |
| An annotated tag adds an object | PG p. 428 | "Git creates a tag object and then writes a reference to point to it" |
| The tag object names the commit | PG p. 428 | "the object entry points to the commit SHA-1 value that you tagged" |
| Any object can be tagged | PG p. 428 | "it doesn't need to point to a commit; you can tag any Git object" |
| Remote refs record the last push | PG p. 428 | "Git stores the value you last pushed to that remote for each branch" |
| Remote refs live under refs/remotes | PG p. 429 | "by checking the refs/remotes/origin/master file" |
| Remote refs are bookmarks | PG p. 429 | "Git manages them as bookmarks to the last known state" |
| Short names expand to full refs | PG p. 433 | "They're all equivalent, because Git expands each of them" |
| The fetch line is the default refspec | PG p. 433 | "This is just the default refspec for git fetch for that remote" |
| A refspec can rename the destination | PG p. 433 | "To pull the master branch on the remote down to origin/mymaster locally" |
| Multiple refspecs can be given | PG p. 433 | "You can also specify multiple refspecs" |
| A non-fast-forward is rejected | PG p. 433 | "the master branch pull was rejected because it wasn't listed as a fast-forward reference" |
| A plus overrides that | PG p. 433 | "You can override that by specifying the + in front of the refspec" |
| Wildcards namespace branches | PG p. 434 | "you can namespace them easily this way" |
| Push refspecs place branches in a namespace | PG p. 434 | "You accomplish that by using refspecs to push" |
| A push refspec can be configured | PG p. 434 | "they can add a push value to their config file" |
| Deleting uses the delete command | PG p. 435 | "git push origin --delete topic" |
| Dumb HTTP needs no Git on the server | PG p. 435 | "it requires no Git-specific code on the server side during the transport process" |
| Dumb fetch is a series of GETs | PG p. 435 | "the fetch process is a series of HTTP GET requests" |
| Dumb protocol is rarely used | PG p. 435 | "The dumb protocol is fairly rarely used these days" |
| info/refs is fetched first | PG p. 435 | "The first thing this command does is pull down the info/refs file" |
| update-server-info writes it | PG p. 435 | "This file is written by the update-server-info command" |
| A missing loose object is a 404 | PG p. 436 | "404 - Not Found" |
| Objects may live in a packfile | PG p. 436 | "it could be in a packfile in this repository" |
| The pack index maps hashes to offsets | PG p. 437 | "the index lists the SHA-1s of the objects contained in the packfile and the offsets" |
| Smart needs an intelligent remote process | PG p. 437 | "it requires a process on the remote end that is intelligent about Git" |
| Push uses send-pack and receive-pack | PG p. 437 | "To upload data to a remote process, Git uses the send-pack and receive-pack processes" |
| Fetch uses fetch-pack and upload-pack | PG p. 439 | "the fetch-pack and upload-pack processes are involved" |
| Each push line carries old and new hashes | PG p. 438 | "the line's length, the old SHA-1, the new SHA-1, and the reference that is being updated" |
| The first line carries capabilities | PG p. 438 | "The first line also has the client's capabilities" |
| All zeros on the left means a new ref | PG p. 438 | "The SHA-1 value of all '0's means that nothing was there before" |
| A deletion has zeros on the right | PG p. 438 | "If you were deleting a reference, you would see the opposite" |
| The server replies unpack ok | PG p. 438 | "000eunpack ok" |
| The client sends want and have | PG p. 439 | "responds with the objects that it needs by sending "want"" |
| symref tells a clone what to check out | PG p. 439 | "so the client knows what to check out if this is a clone" |
| The HTTP form is two requests | PG p. 440 | "the second exchange is performed as a separate request" |
| Capabilities are out of scope for the book | PG p. 440 | "covering them is outside the scope of this book" |
