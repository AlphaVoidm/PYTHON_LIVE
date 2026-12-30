# Plumbing and porcelain: the object database by hand

> Git is fundamentally a content-addressable filesystem with a VCS user interface written on top of it. (p. 414)

That sentence is the whole lesson. Everything in the previous thirty-five lessons is *porcelain* — friendly commands
over a store that only does one thing: given content, return a key; given a key, return content. This lesson uses the
*plumbing* commands that talk to that store directly, and builds a commit without `git add`, `git commit` or a working
tree.

PG explains why the chapter comes last:

> We found that understanding this information was fundamentally important to appreciating how useful and powerful Git
> is, but others have argued to us that it can be confusing and unnecessarily complex for beginners. Thus, we've made this
> discussion the last chapter in the book so you could read it early or later in your learning process. (p. 414)

## 1. What is actually in `.git`

A fresh `git init` gives you (p. 415):

```
branches/
hooks/
info/
objects/
refs/
HEAD
config
description
index   (created on the first add)
```

> This leaves four important entries: the `HEAD` and (yet to be created) `index` files, and the `objects` and `refs`
> directories. These are the core parts of Git. The `objects` directory stores all the content for your database, the `refs`
> directory stores pointers into commit objects in that data (branches, tags, remotes and more), the `HEAD` file points to
> the branch you currently have checked out, and the `index` file is where Git stores your staging area information.
> (p. 415)

Note the division of labour: **objects** hold content, **refs** hold names for commits, **HEAD** says which ref is
current, **index** is the staging area. L11 and L20 covered refs and HEAD conceptually; here we write objects.

## 2. Blobs: content with no name

> What this means is that you can insert any kind of content into a Git repository, for which Git will hand you back a
> unique key you can use later to retrieve that content. (p. 415)

The key-maker is `git hash-object`:

> In its simplest form, `git hash-object` would take the content you handed to it and merely return the unique key that
> would be used to store it in your Git database. The `-w` option then tells the command to not simply return the key, but
> to write that object to the database. Finally, the `--stdin` option tells `git hash-object` to get the content to be
> processed from stdin (p. 416)

```bash
$ echo 'test content' | git hash-object --stdin
d670460b4b4aece5915caf5c68d12f560a9fe3e4
$ echo 'test content' | git hash-object -w --stdin
d670460b4b4aece5915caf5c68d12f560a9fe3e4
$ find .git/objects -type f
.git/objects/d6/70460b4b4aece5915caf5c68d12f560a9fe3e4
```

That hash is **PG's own**, seventeen years after the book was printed. Nothing about it depends on a machine, a
timestamp or a version of Git: the same bytes produce the same key, which is the property the rest of this lesson
exploits.

> The subdirectory is named with the first 2 characters of the SHA-1, and the filename is the remaining 38 characters.
> (p. 416)

Reading it back with the Swiss army knife:

> Once you have content in your object database, you can examine that content with the `git cat-file` command. (p. 416)

```bash
$ git cat-file -p d670460b4b4aece5915caf5c68d12f560a9fe3e4
test content
$ git cat-file -t d670460b4b4aece5915caf5c68d12f560a9fe3e4
blob
$ git cat-file -s d670460b4b4aece5915caf5c68d12f560a9fe3e4
13
```

`-p` pretty-prints, `-t` prints the type, `-s` the size. Two versions of a file, stored as blobs only:

```bash
$ printf 'version 1\n' | git hash-object -w --stdin
83baae61804e65cc73a7201a7252750c76066a30
$ printf 'version 2\n' | git hash-object -w --stdin
1f7a7a472abf3dd9643fd615f6da379c4acb3e3a
$ git status --short
?? test.txt
```

Again, PG's exact hashes — and the crucial consequence:

> But remembering the SHA-1 key for each version of your file isn't practical; plus, you aren't storing the filename in
> your system — just the content. This object type is called a blob. (p. 417)

The blobs exist and nothing knows they are called `test.txt`. That is what trees are for.

## 3. Trees: names and modes

> All the content is stored as tree and blob objects, with trees corresponding to UNIX directory entries and blobs
> corresponding more or less to inodes or file contents. A single tree object contains one or more entries, each of which
> is the SHA-1 hash of a blob or subtree with its associated mode, type, and filename. (p. 417)

```
100644 blob 83baae61804e65cc73a7201a7252750c76066a30	test.txt
```

Four fields: **mode**, **type**, **hash**, **name**. Modes matter more than they look:

> In this case, you're specifying a mode of `100644`, which means it's a normal file. Other options are `100755`, which
> means it's an executable file; and `120000`, which specifies a symbolic link. The mode is taken from normal UNIX modes
> but is much less flexible — these three modes are the only ones that are valid for files (blobs) in Git (although
> other modes are used for directories and submodules). (p. 419)

`040000` for a tree and `160000` for a submodule (L32) complete the set. To build a tree you need an index, and the index
can be populated from the object database instead of from files:

> To create an index with a single entry — the first version of your `test.txt` file — you can use the plumbing command
> `git update-index`. You use this command to artificially add the earlier version of the `test.txt` file to a new staging
> area. You must pass it the `--add` option because the file doesn't yet exist in your staging area … and `--cacheinfo`
> because the file you're adding isn't in your directory but is in your database. (pp. 418–419)

```bash
$ git update-index --add --cacheinfo 100644 \
  83baae61804e65cc73a7201a7252750c76066a30 test.txt
$ git write-tree
d8329fc1cc938780ffdd9f94e0d364e0ea74f579
$ git cat-file -p d8329fc1cc938780ffdd9f94e0d364e0ea74f579
100644 blob 83baae61804e65cc73a7201a7252750c76066a30	test.txt
$ git cat-file -t d8329fc1cc938780ffdd9f94e0d364e0ea74f579
tree
```

> Now, you can use `git write-tree` to write the staging area out to a tree object. No `-w` option is needed — calling this
> command automatically creates a tree object from the state of the index if that tree doesn't yet exist. (p. 419)

`d8329fc…` is PG's hash too. Add a second blob and a new file, and a third command nests one tree inside another:

```bash
$ git update-index --cacheinfo 100644 1f7a7a472abf3dd9643fd615f6da379c4acb3e3a test.txt
$ git update-index --add new.txt
$ git write-tree
0155eb4229851634a0f03eb265b69f5a2d56f341
$ git read-tree --prefix=bak d8329fc1cc938780ffdd9f94e0d364e0ea74f579
$ git write-tree
3c4e9cd789d88d8d89c1073707c3585e41b0e614
$ git cat-file -p 3c4e9cd789d88d8d89c1073707c3585e41b0e614
040000 tree d8329fc1cc938780ffdd9f94e0d364e0ea74f579	bak
100644 blob fa49b077972391ad58037050f2a75f74e3671e92	new.txt
100644 blob 1f7a7a472abf3dd9643fd615f6da379c4acb3e3a	test.txt
```

> If you created a working directory from the new tree you just wrote, you would get the two files in the top level of the
> working directory and a subdirectory named `bak` that contained the first version of the `test.txt` file. (p. 420)

A tree can contain a tree — that is the entire directory structure of a project, and it is why `git checkout` is just
"write these objects into files". Note that `read-tree --prefix` is how the old `git subtree` machinery worked (L21).

One practical warning from PG that is still true:

> Depending on what shell you use, you may encounter errors when using the `master^{tree}` syntax. In CMD on Windows, the
> `^` character is used for escaping, so you have to double it to avoid this: `git cat-file -p master^^{tree}`. When using
> PowerShell, parameters using `{}` characters have to be quoted … If you're using ZSH, the `^` character is used for
> globbing, so you have to enclose the whole expression in quotes (p. 418)

## 4. Commits: trees plus a story

> If you've done all of the above, you now have three trees that represent the different snapshots of your project that you
> want to track, but the earlier problem remains: you must remember all three SHA-1 values in order to recall the
> snapshots. You also don't have any information about who saved the snapshots, when they were saved, or why they were
> saved. (p. 420)

```bash
$ echo 'First commit' | git commit-tree d8329f
61c3707d4d627e52f4228147e05e3aae6f522255
$ git cat-file -p 61c3707d4d627e52f4228147e05e3aae6f522255
tree d8329fc1cc938780ffdd9f94e0d364e0ea74f579
author Ann <ann@example.com> 1798639737 +0000
committer Ann <ann@example.com> 1798639737 +0000

First commit
```

> The format for a commit object is simple: it specifies the top-level tree for the snapshot of the project at that point;
> the parent commits if any (the commit object described above does not have any parents); the author/committer information
> (which uses your `user.name` and `user.email` configuration settings and a timestamp); a blank line, and then the commit
> message. (p. 421)

And the second, with a parent:

```bash
$ echo 'Second commit' | git commit-tree 0155eb4 -p 61c3707
d86a17bd52c54130d1f779c3340d8cf9ea05b161
$ git cat-file -p d86a17bd52c54130d1f779c3340d8cf9ea05b161
tree 0155eb4229851634a0f03eb265b69f5a2d56f341
parent 61c3707d4d627e52f4228147e05e3aae6f522255
author Ann <ann@example.com> 1798639737 +0000
committer Ann <ann@example.com> 1798639737 +0000

Second commit
```

Point a branch at the second commit and the porcelain works on a history we built by hand:

```bash
$ git update-ref refs/heads/master d86a17b
$ git log --stat --oneline
d86a17b Second commit
 new.txt  | 1 +
 test.txt | 2 +-
 2 files changed, 2 insertions(+), 1 deletion(-)
61c3707 First commit
 test.txt | 1 +
 1 file changed, 1 insertion(+)
```

> Amazing. You've just done the low-level operations to build up a Git history without using any of the front end
> commands. This is essentially what Git does when you run the `git add` and `git commit` commands — it stores blobs for
> the files that have changed, updates the index, writes out trees, and writes commit objects that reference the top-level
> trees and the commits that came immediately before them. (p. 422)

PG is honest about the hashes not matching the book's:

> You will get a different hash value because of different creation time and author data. (p. 421)

Which is exactly right, and instructive: the trees and blobs above *do* match PG's because they contain nothing
time-dependent, while the commit objects cannot, because they contain a timestamp and an author. A commit's hash commits
you to a moment.

## 5. The header: how a blob becomes a key

> We mentioned earlier that there is a header stored with every object you commit to your Git object database. (p. 423)

The rule is one line: `<type> <size>\0<content>`, then SHA-1, then zlib. PG demonstrates it in Ruby's `irb` (pp. 423–424);
Ruby is not installed here, so here is the same construction in Python, and then the same bytes written straight into
`.git/objects` behind Git's back:

```bash
$ python3 - <<'EOF'
import hashlib, zlib, os
content = b"what is up, doc?"
store = b"blob " + str(len(content)).encode() + b"\0" + content
sha = hashlib.sha1(store).hexdigest()
print("sha1:", sha)
path = f".git/objects/{sha[:2]}/{sha[2:]}"
os.makedirs(os.path.dirname(path), exist_ok=True)
open(path, "wb").write(zlib.compress(store))
print("wrote", path)
EOF
sha1: bd9dbf5aae1a3862dd1526723246b20206e5fc37
wrote .git/objects/bd/9dbf5aae1a3862dd1526723246b20206e5fc37

$ echo -n "what is up, doc?" | git hash-object --stdin
bd9dbf5aae1a3862dd1526723246b20206e5fc37
$ git cat-file -p bd9dbf5aae1a3862dd1526723246b20206e5fc37
what is up, doc?
$ git cat-file -t bd9dbf5aae1a3862dd1526723246b20206e5fc37
blob
```

Git agrees on the key **and** reads an object it never wrote. `bd9dbf5…` is PG's hash from page 424, reproduced by hand.
That is the entire storage format: a header, a hash, deflate, and a two-character directory. Every guarantee in L02 —
integrity, immutability, deduplication — falls out of this one rule. Change one byte of content and the header's size
nearly always changes too; if it does not, the hash still does.

## 6. Packfiles: why your disk is not full of tiny files

> If you followed all of the instructions in the example from the previous section, you should now have a test Git
> repository with 11 objects — four blobs, three trees, three commits, and one tag (p. 429)

Eleven is exactly what my by-hand repository held:

```bash
$ git count-objects -v
count: 11
size: 9
$ git gc
$ find .git/objects -type f
.git/objects/08/cf6101416f0ce0dda3c80e627f333854c4085c
.git/objects/bd/9dbf5aae1a3862dd1526723246b20206e5fc37
.git/objects/d6/70460b4b4aece5915caf5c68d12f560a9fe3e4
.git/objects/info/packs
.git/objects/pack/pack-f7c322ffaadbb6f5ed7426eb9ff348a9f8e92302.idx
.git/objects/pack/pack-f7c322ffaadbb6f5ed7426eb9ff348a9f8e92302.pack
$ git count-objects -v
count: 3
in-pack: 8
packs: 1
```

> The objects that remain are the blobs that aren't pointed to by any commit — in this case, the "what is up, doc?"
> example and the "test content" example blobs you created earlier. Because you never added them to any commits, they're
> considered dangling and aren't packed up in your new packfile. (p. 431)

```bash
$ git fsck --unreachable
unreachable blob 08cf6101416f0ce0dda3c80e627f333854c4085c
unreachable blob d670460b4b4aece5915caf5c68d12f560a9fe3e4
unreachable blob bd9dbf5aae1a3862dd1526723246b20206e5fc37
```

> The other files are your new packfile and an index. The packfile is a single file containing the contents of all the
> objects that were removed from your filesystem. The index is a file that contains offsets into that packfile so you can
> quickly seek to a specific object. (p. 431)

`git gc` packed the eight reachable objects and left the three hand-made blobs loose, because nothing references them —
which is also the reason L38's recovery advice works: nothing has deleted them yet.

**The real reason for packfiles** is PG's delta demonstration. A 400-line file, then one appended line:

```bash
$ git cat-file -s $BLOB1          # before
24292
$ git cat-file -s $BLOB2          # after one appended line
24302
$ git gc
$ git verify-pack -v .git/objects/pack/*.idx | grep repo.rb
c15fbc75c60c9b51dd3b1dcc80b87fba0a6264f9 blob  24302 1089 289
aa1697a4eb9b11f688fc6c568c24041c7e17dbd2 blob      9   20 1605 1 c15fbc75c60c9b51dd3b1dcc80b87fba0a6264f9
```

Read the last column: the *older* blob is stored as a **9-byte delta against the newer one**, at depth 1. 48 KB of
nearly identical content became about 1.1 KB. That is what PG means by:

> You have two nearly identical 22K objects on your disk (each compressed to approximately 7K). Wouldn't it be nice if Git
> could store one of them in full but then the second object only as the delta between it and the first? It turns out that
> it can. (p. 430)

Two thousand lines of Git's design become one line of `verify-pack` output: content addressing gives you deduplication,
and delta compression gives you cheap history.

## 7. Limits and failure modes

- **Plumbing has no safety net.** `git update-index --cacheinfo` can add a blob under any mode and name; `git write-tree`
  will happily build a tree that no file on disk corresponds to. You are editing the database, not the working tree.
- **Blobs carry no filename** (p. 417) and no permissions beyond the three modes (p. 419); both live in trees.
- **A blob's key depends on its bytes**, including the trailing newline — `echo` and `printf` differ (that is why PG uses
  `echo -n` on page 424).
- **Commit hashes are not reproducible across machines** unless author, committer and timestamp match (p. 421); tree and
  blob hashes are.
- **Loose objects are not deleted by packing** (p. 431): dangling ones stay until `git gc --prune` reaches them (L38).
- **A packfile is an optimisation, not a different model.** `git cat-file` reads packed and loose objects identically; the
  index is only there to make seeking fast.
- **SHA-256 repositories change the header and the hash length** (L37/L38); the format rule survives, the numbers do not.

## 8. Check yourself

1. What four entries does PG call the core of `.git`, and what does each do?
2. What does `git hash-object -w --stdin` do that `git hash-object --stdin` does not?
3. Where does an object live on disk, and how is the path derived?
4. What three things does a tree entry contain besides the name?
5. Which modes are valid for a blob?
6. What is the difference between `git write-tree` and `git read-tree --prefix`?
7. What is the exact byte layout that gets hashed for a blob?
8. Why do my commit hashes differ from PG's while my tree hashes match?
9. What is in a packfile, and what is in its `.idx`?
10. Why were three objects left loose after `git gc`?
11. What does the `1` in the last column of `git verify-pack -v` output mean?

### Answers

1. `HEAD` (current branch), `index` (staging area), `objects` (content), `refs` (names for commits) — p. 415.
2. `-w` writes the object into the database instead of only printing the key (p. 416).
3. `.git/objects/<first two hex>/<remaining 38 hex>` (p. 416).
4. Mode, type and the SHA-1 of the blob or subtree (p. 417).
5. `100644`, `100755`, `120000` (p. 419).
6. `write-tree` records the index as a tree; `read-tree --prefix` reads an existing tree into the index under a
   subdirectory (pp. 419–420).
7. `<type> <size>\0<content>`, then SHA-1 of exactly those bytes (pp. 423–424).
8. Commits contain an author, a committer and a timestamp; trees and blobs contain only content (p. 421).
9. The packfile holds the objects themselves, delta-compressed; the `.idx` holds offsets so a single object can be found
   quickly (p. 431).
10. Because nothing references them — they are dangling, and `gc` packs only reachable objects (p. 431).
11. That the object is stored as a delta at depth 1, relative to the base object whose hash follows (the `verify-pack`
   transcript).

## 9. Exercises

1. **Key by hand.** Pick a sentence, compute its blob hash in any language, then confirm with
   `echo -n '…' | git hash-object --stdin`.
2. **Write an object behind Git's back.** Build the header, hash it, zlib it, place it under `.git/objects`, and read it
   with `git cat-file -p`. Verify with `git fsck`.
3. **Two trees.** Using only `update-index --cacheinfo`, build two trees that differ by one blob and compare
   `git cat-file -p` output.
4. **Commit by hand.** Create a commit with `commit-tree`, give it a parent, point a branch at it with `update-ref`, and
   confirm `git log` shows the history.
5. **No working tree.** Build a tree whose blob has no corresponding file, then `git checkout` the branch and watch what
   Git writes to disk.
6. **Find the delta.** Commit a 500-line file, append one line, `git gc`, and use `git verify-pack -v` to show which blob
   became a delta and against what.
7. **Dangling audit.** Create three blobs that no commit references, run `git gc`, then `git fsck --unreachable` and
   explain why they survived.
8. **Explain a hash.** Take any object in any repository and predict, before running the command, what
   `git cat-file -t` will say and how `git cat-file -s` relates to its content.

## 10. Connections

- **L02** is the model this lesson implements: snapshots, integrity, append-only history.
- **L05/L09** are the index, which `update-index` and `write-tree` manipulate directly.
- **L11** is refs and HEAD, which `update-ref` writes without porcelain.
- **L20** is reset, the porcelain over these same three trees.
- **L29** is revision syntax, including the `master^{tree}` form.
- **L32** is gitlinks: mode `160000`, the entry these trees were always able to hold.
- **L37** is refs and the wire protocol, which move exactly these objects.
- **L38** is `gc`, `prune` and recovery for the objects left behind.

## 11. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Git is a content-addressable filesystem with a VCS UI | PG p. 414 | "Git is fundamentally a content-addressable filesystem with a VCS user interface written on top of it" |
| The internals chapter is deliberately last | PG p. 414 | "we've made this discussion the last chapter in the book" |
| The content-addressable layer comes first | PG p. 414 | "The content-addressable filesystem layer is amazingly cool" |
| objects stores the content | PG p. 415 | "The objects directory stores all the content for your database" |
| refs are pointers into commits | PG p. 415 | "the refs directory stores pointers into commit objects in that data" |
| HEAD names the current branch | PG p. 415 | "the HEAD file points to the branch you currently have checked out" |
| index is the staging area | PG p. 415 | "the index file is where Git stores your staging area information" |
| Four entries are the core of Git | PG p. 415 | "This leaves four important entries" |
| Git is a key-value store | PG p. 415 | "at the core of Git is a simple key-value data store" |
| hash-object returns the key | PG p. 416 | "merely return the unique key that would be used to store it" |
| -w writes the object | PG p. 416 | "The -w option then tells the command to not simply return the key, but to write that object" |
| --stdin reads content from the pipe | PG p. 416 | "the --stdin option tells git hash-object to get the content to be processed from stdin" |
| The key is a 40-character checksum | PG p. 416 | "The output from the above command is a 40-character checksum hash" |
| The path is split two and thirty-eight | PG p. 416 | "The subdirectory is named with the first 2 characters of the SHA-1, and the filename is the remaining 38 characters." |
| cat-file inspects objects | PG p. 416 | "you can examine that content with the git cat-file command" |
| cat-file -p prints the content | PG p. 416 | "Passing -p to cat-file instructs the command to first figure out the type of content" |
| A blob has no filename | PG p. 417 | "you aren't storing the filename in your system — just the content" |
| The type is called a blob | PG p. 417 | "This object type is called a blob" |
| cat-file -t prints the type | PG p. 417 | "You can have Git tell you the object type of any object in Git, given its SHA-1 key, with git cat-file -t" |
| Trees solve the filename problem | PG p. 417 | "the tree, which solves the problem of storing the filename" |
| Trees are directory entries | PG p. 417 | "with trees corresponding to UNIX directory entries" |
| A tree entry has mode, type and filename | PG p. 417 | "each of which is the SHA-1 hash of a blob or subtree with its associated mode, type, and filename" |
| Three blob modes are valid | PG p. 419 | "these three modes are the only ones that are valid for files (blobs) in Git" |
| Executable files use 100755 | PG p. 419 | "100755, which means it's an executable file" |
| Symlinks use 120000 | PG p. 419 | "120000, which specifies a symbolic link" |
| update-index writes an index entry from the database | PG p. 418 | "you can use the plumbing command git update-index" |
| --cacheinfo points at an object, not a file | PG p. 419 | "because the file you're adding isn't in your directory but is in your database" |
| write-tree needs no -w | PG p. 419 | "No -w option is needed" |
| write-tree creates the tree from the index | PG p. 419 | "calling this command automatically creates a tree object from the state of the index" |
| read-tree can nest a tree | PG p. 420 | "read an existing tree into your staging area as a subtree by using the --prefix option" |
| A tree can contain a tree | PG p. 420 | "040000 tree d8329fc1cc938780ffdd9f94e0d364e0ea74f579 bak" |
| Shell quoting affects the tree syntax | PG p. 418 | "Depending on what shell you use, you may encounter errors when using the master^{tree} syntax" |
| Remembering hashes is impractical | PG p. 420 | "you must remember all three SHA-1 values in order to recall the snapshots" |
| commit-tree takes a tree and parents | PG p. 421 | "you call commit-tree and specify a single tree SHA-1 and which commit objects, if any, directly preceded it" |
| A commit records tree, parents, author, committer, message | PG p. 421 | "the parent commits if any (the commit object described above does not have any parents)" |
| Commit hashes are not reproducible | PG p. 421 | "You will get a different hash value because of different creation time and author data" |
| History can be built without porcelain | PG p. 422 | "You've just done the low-level operations to build up a Git history without using any of the front end commands" |
| Porcelain does exactly these steps | PG p. 422 | "it stores blobs for the files that have changed, updates the index, writes out trees, and writes commit objects" |
| Objects are stored with a header | PG p. 423 | "there is a header stored with every object you commit to your Git object database" |
| The header is type, size and a null byte | PG p. 423 | "Git adds a space followed by the size in bytes of the content, and adding a final null byte" |
| The hash covers header plus content | PG p. 423 | "Git concatenates the header and the original content and then calculates the SHA-1 checksum" |
| The hash matches hash-object | PG p. 424 | "bd9dbf5aae1a3862dd1526723246b20206e5fc37" |
| echo -n avoids a newline | PG p. 424 | "Here we use echo -n to prevent adding a newline to the input" |
| Objects are zlib-deflated | PG p. 424 | "Git compresses the new content with zlib" |
| The path uses the hash's halves | PG p. 424 | "the first two characters of the SHA-1 value being the subdirectory name, and the last 38 characters being the filename" |
| Eleven objects is the example's total | PG p. 429 | "a test Git repository with 11 objects" |
| Dangling blobs are not packed | PG p. 431 | "they're considered dangling and aren't packed up in your new packfile" |
| The packfile holds the removed objects | PG p. 431 | "a single file containing the contents of all the objects that were removed from your filesystem" |
| The index holds offsets | PG p. 431 | "The index is a file that contains offsets into that packfile so you can quickly seek to a specific object" |
| Near-identical objects waste space | PG p. 430 | "You have two nearly identical 22K objects on your disk" |
| Deltas store the difference only | PG p. 430 | "store one of them in full but then the second object only as the delta between it and the first" |
