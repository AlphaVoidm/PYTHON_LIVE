# What a file is: `ls` in long format, `file`, `less`, links

Lesson 3 gave you the tree and a way to stand in it. This lesson looks at the nodes. What is a file, in the sense the kernel means — and what is that nine-column line `ls -l` prints?

The answer is an ordinary one and it explains everything downstream: a file is an **inode** plus a **name** that points at it, and those are two separate things. Hold that apart and hard links, symlinks, `du` and half the surprises in this level become obvious.

## A file is a name for an inode

Shotts states the rule that makes Linux unlike the systems most people arrive from: "filenames in Linux are not required to reflect a file's contents" (TLC p. 16). The name is a label in a directory; the contents and the metadata live in an inode, which the name refers to. Nothing in the tree *is* the file.

This is also where the famous slogan lives: "one of the common ideas in Unix-like operating systems such as Linux is that "everything is a file."" (TLC p. 16). It is not mysticism — devices, kernel statistics and sockets are all reachable through file-shaped interfaces (lessons 2 and 18), which is why the same `cat`, `less` and `stat` work on them.

And the reason `less` deserves a lesson of its own: "In Linux there are many important files that are plain human-readable text." (TLC p. 22) — configuration, scripts, logs. Being able to read text is most of system administration.

## `ls`: one command, three kinds of argument

"The ls command is probably the most used command, and for good reason." (TLC p. 13). Ward's summary is the practical one: "The ls command lists the contents of a directory. The default is the current directory." (HLW PDF p. 26).

Before the options, the grammar, because every command in this level obeys it: "Commands are often followed by one or more options that modify their behavior and, further, by one or more arguments, the items upon which the command acts." (TLC p. 14). So `ls -lt /etc` is command, options, argument — and "Command options, like filenames in Linux, are case sensitive." (TLC p. 15): `-l` and `-L` are unrelated.

Two options matter immediately. `-F` marks types: "This option will append an indicator character to the end of each listed name." (TLC p. 15), and Ward's version agrees: "Use ls -l for a detailed (long) listing and ls -F to display file type information." (HLW PDF p. 26). The marks are `/` for a directory, `*` for executable, `@` for a symlink on GNU `ls`.

## The long listing, field by field

```
-rw-r--r-- 1 user user 23 Dec 30 14:49 notes.txt
```

Shotts labels each field (TLC p. 16), and Ward gives the columns: "it includes the owner of the file (column 3), the group (column 4), the file size (column 5), and the modification date/time" (HLW PDF p. 26). Read left to right:

| Field | Meaning | Where it comes from |
| --- | --- | --- |
| `-rw-r--r--` | type + three permission triplets (owner, group, others) | inode mode bits |
| `1` | hard-link count for this inode | inode |
| `user` | owner | inode uid, resolved through `/etc/passwd` |
| `user` | group | inode gid, resolved through `/etc/group` |
| `23` | size in bytes | inode |
| `Dec 30 14:49` | last modification time | inode |
| `notes.txt` | the name | the directory entry |

"The first character indicates the type of file. Among the different types, a leading dash means a regular file, while a d indicates a directory." (TLC p. 16). The rest — permissions — is lesson 14's subject; here they are just three groups of three bits.

Here is a directory built to show every field moving:

```console
$ ls -l
total 2
-rw-r--r-- 1 user user  0 Dec 30 14:49 empty.txt
-rw-r--r-- 2 user user 23 Dec 30 14:49 hard.txt
lrwxrwxrwx 1 user user  9 Dec 30 14:49 link.txt -> notes.txt
-rw-r--r-- 2 user user 23 Dec 30 14:49 notes.txt
-rwxr-xr-x 1 user user 18 Dec 30 14:49 run.sh
drwxr-xr-x 2 user user 60 Dec 30 14:49 sub
```

Four of the seven type characters are present in one listing: `-` (regular), `d` (directory), `l` (symlink). Two files share the link count `2`. And `-F` adds the markers:

```console
$ ls -lF
...
-rwxr-xr-x 1 user user 18 Dec 30 14:49 run.sh*
drwxr-xr-x 2 user user 60 Dec 30 14:49 sub/
```

`total 2` is not a count of files: it is the disk blocks the listed entries occupy, in 1 KiB units on this system — two blocks for six entries, which tells you something about how little a directory entry costs.

## Hard links: another name for the same inode

`ls -i` prints the inode number, and the numbers settle the question:

```console
$ ls -li
29685 -rw-r--r-- 1 user user  0 Dec 30 14:49 empty.txt
29683 -rw-r--r-- 2 user user 23 Dec 30 14:49 hard.txt
29687 lrwxrwxrwx 1 user user  9 Dec 30 14:49 link.txt -> notes.txt
29683 -rw-r--r-- 2 user user 23 Dec 30 14:49 notes.txt
29684 -rwxr-xr-x 1 user user 18 Dec 30 14:49 run.sh
29686 drwxr-xr-x 2 user user 60 Dec 30 14:49 sub
```

`notes.txt` and `hard.txt` are **29683** — one inode, two names, and the link count of 2 is the inode counting its own names. Shotts describes the concept without the demo: "Hard links also allow files to have multiple names, but they do it in a different way." (TLC p. 22) — the "different way" being exactly this: same inode, so no distinction at all between the names.

```console
$ stat -c 'inode=%i links=%h size=%s name=%n' notes.txt hard.txt link.txt
inode=29683 links=2 size=23 name=notes.txt
inode=29683 links=2 size=23 name=hard.txt
inode=29687 links=1 size=9 name=link.txt
$ rm notes.txt
$ cat hard.txt
first line
second line
```

Deleting one name removed one directory entry and decremented the count; the data was still there under the other name. A file is deleted when its link count reaches zero *and* nothing has it open — which is why a process can hold a deleted file's bytes (lesson 17's `lsof` makes that visible).

## Symlinks: a file whose contents are a path

The `l` entry is different in kind. "Notice how the first letter of the listing is l and the entry seems to have two filenames? This is a special kind of a file called a symbolic link (also known as a soft link or symlink)." (TLC p. 21).

The `ls -li` output says the rest precisely: `link.txt` has its **own** inode (29687), its size is 9 — the length of the string `notes.txt` — and its mode is `lrwxrwxrwx`, permissions that are conventionally ignored because what matters is the target's permissions. A symlink is a small file containing a path; the kernel follows it.

That is why the failure modes differ:

```console
$ ln -s missing.target broken.lnk
$ cat broken.lnk
cat: broken.lnk: No such file or directory
$ ln -s loop loop
$ cat loop
cat: loop: Too many levels of symbolic links
```

A dangling symlink is a legal object — the tree still contains it, `ls` still lists it, and only an operation that *follows* it fails. A loop is the same hazard with a different error; the kernel counts hops and gives up (typically at 40).

Shotts' justification for symlinks is the one you will meet on every distribution: shared libraries with version numbers in their names. "when a program opens the file "foo," it is actually opening the file "foo-2.6."" (TLC p. 22), and upgrading means repointing the link rather than relinking every program. Lesson 3's `/bin -> usr/bin` is the same trick applied to whole directories.

## Telling files apart: `file`, and what to do when it is missing

Shotts introduces the tool that answers "what is this?": "the file command will print a brief description of the file's contents" (TLC p. 16) — `file picture.jpg` → `JPEG image data`. That is not a guess from the extension; it reads the first bytes and matches them against a table of magic numbers.

On the machine used for this course, `file` is **not installed**:

```console
$ file notes.txt
bash: file: command not found
$ echo $?
127
```

So the demonstration is the mechanism instead — the first bytes of three files, read directly:

```console
$ head -c 4 /usr/bin/ls | od -An -tx1
 7f 45 4c 46
$ printf '\x89PNG\r\n\x1a\n' > tiny.png; head -c 8 tiny.png | od -An -tx1
 89 50 4e 47 0d 0a 1a 0a
$ head -c 2 run.sh
#!
```

`7f 45 4c 46` is `\x7fELF` — a compiled executable. `89 50 4e 47` is PNG. `#!` is a script's shebang (lesson 24). Those are the same bytes `file` consults; the section is book-derived in method and real in output, and this paragraph exists because the tool is not available here to run.

For the *type* of a filesystem object, `stat` answers without any extra package:

```console
$ stat -c '%F %n' notes.txt sub link.txt /dev/null /dev/zero
regular file notes.txt
directory sub
symbolic link link.txt
character special file /dev/null
character special file /dev/zero
```

## Reading contents: `less`

"The less command is a program to view text files." (TLC p. 17). It is a *pager*: it shows a screenful at a time and waits for keys, which assumes a terminal (lesson 1). Give it a pipe instead and it stops being interactive and behaves like `cat`:

```console
$ echo hello | less
hello
$ less --version | head -1
less 590 (GNU regular expressions)
```

That is not a special mode — it is the pager noticing that its output is not a terminal and printing straight through. Inside a terminal, `less` is the right tool for `/etc` files for the reason Shotts gives: "many of the files that contain system settings (called configuration files) are stored in this format, and being able to read them gives us insight about how the system works." (TLC p. 17).

His comparison to a word processor is the part people skip, and it matters for everything later: plain text is "a simple one-to-one mapping of characters to numbers" (TLC p. 17), so a 50-character line is 50 bytes. Word-processor documents are not this, which is why `grep` over a `.docx` finds nothing useful. The text tools of lessons 10–12 assume plain text, and the whole Unix toolbox is built on that assumption.

## Why it works

The kernel's filesystem layer keeps two kinds of object and one relation:

- **inodes** hold metadata and (for regular files) the data blocks;
- **directory entries** map a name to an inode number;
- **a link** is either another directory entry pointing at the same inode (hard) or a stored path that the kernel resolves during a walk (soft).

Everything you observed follows: the link count is the number of directory entries; a symlink has an inode of its own because it *is* a file; `stat` (not `ls`) shows the inode because that is the real identity; and `ls -l`'s size column for a directory is the size of the entry table, not of anything inside it.

```console
$ stat -c '%s bytes, %b blocks, %n' notes.txt
11 bytes, 1 blocks, notes.txt
$ stat -c '%s %n' sub
60 sub
```

Eleven bytes but one 512-byte block: storage is allocated in blocks, not bytes (lesson 19 takes up inodes and blocks properly).

## When to use which, and when not to

- Use `ls -l` to see metadata at a glance; use `stat` when you need the inode, blocks, or exact timestamps.
- Use a **symlink** when the *name* should be stable while the target changes (libraries, `/bin -> usr/bin`, "current" release directories). Use a **hard link** when you want a second name for the same bytes with no indirection — cheap backups within a filesystem, deduplicating identical files, `rsync --link-dest` snapshots.
- Do not use a symlink where a bind mount is meant, and do not expect a symlink to survive being copied by a tool that follows links — `cp -a` preserves them, plain `cp` does not (lesson 5).
- Do not trust extensions for type. `script.txt` may be a binary; `file` (or `od`) tells you.

## Limits and failure modes

- **Hard links cannot cross filesystems and cannot point at directories.** A hard link is a reference to an inode number, and inode numbers are unique only within one filesystem.
- **Symlinks can dangle.** A deployment that swaps a directory out from under a symlink leaves a link to nothing; the error appears only when something follows it.
- **Symlinks can loop.** `ln -s loop loop` is legal and unusable; the kernel stops at a hop limit.
- **`ls` on a huge directory is slow and can mislead** — it sorts by default, and its `total` is blocks, not the sum of file sizes you probably wanted.
- **`file` may be absent on minimal images.** This lesson's own machine is the example; on containers and stripped-down distributions, check before you rely on it (a build script that does can fail with exit 127).

## Connections

- **Lesson 5** is the verbs: `cp`, `mv`, `rm`, `ln`, and what each does to inodes and links.
- **Lesson 14** turns the first four characters of the long listing into the whole permission model.
- **Lesson 16** shows the link count in action, when a deleted file survives because a process still holds it.
- **Lesson 19** is the inode itself: allocation, exhaustion, and why `df` and `df -i` can disagree.
- **Lesson 24** explains the `#!` bytes at the top of `run.sh`.

## Check yourself

1. Two names show the same inode and link count 2. What exactly happens to the data when you delete one name?
2. Why does a symlink have its own inode, and what does its size mean?
3. `ls -l` shows `lrwxrwxrwx` on a symlink. Do those permissions matter?
4. Why is `total 2` not a count of files?
5. `file` exits with 127 on this machine. What kind of failure is that, and what did the lesson do instead?

### Answers

1. One directory entry is removed and the count drops to 1; the inode and its blocks remain, reachable by the other name. The data is freed only when the count reaches zero and no process holds it open.
2. A symlink is a file whose contents are the target path; its size is the length of that path (`notes.txt` → 9). It is not the target, so it needs its own inode.
3. They are ignored for access checks — the target's permissions decide. `lrwxrwxrwx` is conventional (and on Linux, symlink permissions cannot be changed meaningfully).
4. `total` is the disk space used by the listed entries in 1 KiB blocks on this system, not an entry count; six entries shared two blocks.
5. A *shell* failure — the program was not found (lesson 1's 127), not a `file` error. The lesson read the magic bytes directly with `head` and `od`, and said so.

## Exercises

1. Build the lesson's test directory yourself: a regular file, a hard link, a symlink, a directory, an empty file. Predict every column of `ls -l` before you run it; then check with `stat`.
2. Delete the symlink's target and run `ls -l`, `cat`, and `stat -L` on the dangling link. Which three commands disagree, and why?
3. Create a 4000-byte file and inspect `stat -c '%s %b %B'`. Compute the allocated blocks in bytes and compare with the size. What does the difference mean?
4. Find every symlink in `/usr/bin` that points to nothing (`find /usr/bin -maxdepth 1 -xtype l`). Were they broken, or are they intentional? (This is a real audit question.)
5. Read `/etc/passwd` with `less` in a terminal, then `less /etc/passwd | head -3`. Explain why the second invocation exits immediately.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| `ls` is the most-used command | TLC p. 13 | "The ls command is probably the most used command, and for good reason." |
| `ls` defaults to the current directory | HLW PDF p. 26 | "The ls command lists the contents of a directory. The default is the current directory." |
| Commands take options and arguments | TLC p. 14 | "Commands are often followed by one or more options that modify their behavior and, further, by one or more arguments, the items upon which the command acts." |
| Options are case-sensitive | TLC p. 15 | "Command options, like filenames in Linux, are case sensitive." |
| `-F` appends a type indicator | TLC p. 15 | "This option will append an indicator character to the end of each listed name." |
| `-l` and `-F` reveal type information | HLW PDF p. 26 | "Use ls -l for a detailed (long) listing and ls -F to display file type information." |
| The long listing carries owner, group, size and time | HLW PDF p. 26 | "it includes the owner of the file (column 3), the group (column 4), the file size (column 5), and the modification date/time" |
| The first character is the file type | TLC p. 16 | "The first character indicates the type of file. Among the different types, a leading dash means a regular file, while a d indicates a directory." |
| Column 2 is the hard-link count | TLC p. 16 | "File's number of hard links." |
| Column 5 is the size in bytes | TLC p. 16 | "Size of the file in bytes." |
| The permission field is split into three triplets | TLC p. 16 | "The next three characters are the access rights for the file's owner, the next three are for members of the file's group, and the final three are for everyone else." |
| Whether a name ends in `.c` says nothing about its type | TLC p. 16 | "filenames in Linux are not required to reflect a file's contents" |
| `file` prints a short description of contents | TLC p. 16 | "the file command will print a brief description of the file's contents" |
| Device and directory types are taught later | HLW PDF p. 27 | "You'll learn more about the d in column 1 of this output in 2.17 File Modes and Permissions." |
| Unix exposes everything through file interfaces | TLC p. 16 | "one of the common ideas in Unix-like operating systems such as Linux is that "everything is a file."" |
| `less` views text files | TLC p. 17 | "The less command is a program to view text files." |
| Configuration lives in plain text | TLC p. 17 | "many of the files that contain system settings (called configuration files) are stored in this format" |
| Reading config gives insight into the system | TLC p. 17 | "being able to read them gives us insight about how the system works" |
| Text is a one-to-one character-to-number mapping | TLC p. 17 | "a simple one-to-one mapping of characters to numbers" |
| An `l` entry with two names is a symlink | TLC p. 21 | "This is a special kind of a file called a symbolic link (also known as a soft link or symlink)." |
| The listing shows the link and its target | TLC p. 21 | "Notice how the first letter of the listing is l and the entry seems to have two filenames?" |
| Opening the stable name opens the versioned file | TLC p. 22 | "when a program opens the file "foo," it is actually opening the file "foo-2.6."" |
| Upgrades become a link swap | TLC p. 22 | "we just delete the symbolic link pointing to the new version and create a new symbolic link pointing to the old version" |
| Hard links are the other kind of multiple naming | TLC p. 22 | "Hard links also allow files to have multiple names, but they do it in a different way." |
| Much of the system is human-readable text | TLC p. 22 | "In Linux there are many important files that are plain human-readable text." |
