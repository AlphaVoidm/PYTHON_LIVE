# Manipulating files: wildcards, mkdir, cp, mv, rm, ln

Five commands do almost all the destructive work on a Linux system, and one feature — wildcards — decides what they act on. This is the first lesson in this level where a mistake is not recoverable, so it is also the first that is mostly about *what the shell hands to the command*.

Shotts frames the chapter honestly: "some of the tasks performed by these commands are more easily done with a graphical file manager" (TLC p. 23). Drag-and-drop beats `mv` for one file. Then he gives the reason to learn them anyway: "The answer is power and flexibility." (TLC p. 24) — and his example is exactly the kind of thing a file manager cannot do: copy the HTML files that are missing or newer at the destination, `cp -u *.html destination`, which is "pretty hard with a file manager but pretty easy with the command line" (TLC p. 24).

## Wildcards: the part that is not the command

"These special characters are called wildcards." (TLC p. 24), and the mechanism is the shell's, not `cp`'s: "Using wildcards (which is also known as globbing) allows you to select filenames based on patterns of characters." (TLC p. 24). Lesson 3 showed the substitution; here are the patterns themselves, each one run.

```console
$ ls
9lives  BACKUP.001  BACKUP.abc  Data1  Data22  Data333  Zed.txt  abc.txt  b1.txt  b2.txt  g1  g2
$ echo g*
g1 g2
$ echo b*.txt
b1.txt b2.txt
$ echo Data???
Data333
$ echo [abc]*
abc.txt b1.txt b2.txt
$ echo BACKUP.[0-9][0-9][0-9]
BACKUP.001
$ echo [[:upper:]]*
BACKUP.001 BACKUP.abc Data1 Data22 Data333 Zed.txt
$ echo [![:digit:]]*
BACKUP.001 BACKUP.abc Data1 Data22 Data333 Zed.txt abc.txt b1.txt b2.txt g1 g2
```

Line by line, this is Shotts' Table 4-3 done for real. `?` is exactly one character, which is why `Data???` catches `Data333` and leaves `Data1` and `Data22` alone. `[abc]*` matches any name starting with one of those three letters — including `b1.txt`, because `b` is *in* the set. `[[:upper:]]*` uses a POSIX character class rather than a range, and `[![:digit:]]*` negates it: every name that does not start with a digit.

That last pair is a deliberate choice, and Shotts explains why: `[A-Z]` and `[a-z]` are "traditional Unix notations" that "will not produce the expected results unless properly configured" (TLC p. 26) — with a locale-aware `ls`, a range can match accented letters you did not intend, or miss letters you did. Character classes are defined by the locale's rules; ranges are defined by byte order. Use the classes.

## `mkdir`: the harmless one

"The mkdir command is used to create directories." (TLC p. 26), and the ellipsis in its synopsis is a real feature: "when three periods follow an argument in the description of a command (as in the preceding example), it means that the argument can be repeated" (TLC p. 26). `mkdir dir1 dir2 dir3` makes three directories; Ward's version is the single-argument form, `mkdir dir` (HLW PDF p. 29).

The one option you will use constantly is `-p`, which creates missing parents and does not complain if the target exists — the reason every provisioning script writes `mkdir -p /srv/app/releases` rather than checking first.

## `cp`: copying data, not names

"The cp command copies files or directories." (TLC p. 26), in two shapes: `cp item1 item2` and `cp item... directory` — Ward's "In its simplest form, cp copies files." (HLW PDF p. 27). The behaviour that bites beginners is the default for an existing destination: "If this option is not specified, cp will silently (meaning there will be no warning) overwrite files." (TLC p. 27).

```console
$ mkdir playground && cd playground && mkdir dir1 dir2
$ cp /etc/passwd .
$ ls -l
total 4
drwxr-xr-x 2 user user   60 Dec 30 14:53 dir1
drwxr-xr-x 2 user user   60 Dec 30 14:53 dir2
-rw-r--r-- 1 user user 1207 Dec 30 14:53 passwd
$ cp -v /etc/passwd .
'/etc/passwd' -> './passwd'
$ printf 'n\n' | cp -i /etc/passwd .
cp: overwrite './passwd'?
```

The second copy overwrote the first with no comment — Shotts sees exactly this and names it: "Notice that cp overwrote the first copy without any warning." (TLC p. 32). The `-i` variant prompts, and answering `n` leaves the file alone. On many distributions `cp`, `mv` and `rm` are aliased to `-i` for interactive users (lesson 6 covers aliases); scripts get the raw binary, which is why scripts are where silent overwrites happen.

Three options carry the weight:

- **`-r`** — "Recursively copy directories and their contents. This option (or the -a option) is required when copying directories." (TLC p. 27). `cp dir` without it fails.
- **`-a`** — archive mode: recursion plus preserved permissions, timestamps, ownership where possible. This is the one to use for backups, because plain `cp` gives the copy *your* defaults: "Normally, copies take on the default attributes of the user performing the copy." (TLC p. 27).
- **`-u`** — "only copy files that either don't exist or are newer than the existing corresponding files in the destination directory." (TLC p. 27). Run twice, it is silent the second time:

```console
$ cp -uv src/a dst/
'src/a' -> 'dst/a'
$ cp -uv src/a dst/
$ 
```

And one trap that costs real time: `cp` follows symlinks. Copying a symlink with plain `cp` copies the *target's contents*; `-P` (or `-a`) preserves the link as a link.

```console
$ ls -l real
lrwxrwxrwx 1 user user 4 Dec 30 14:54 real -> fun2
$ cp real copied; ls -l copied
-rw-r--r-- 1 user user 8 Dec 30 14:54 copied
$ cp -P real copied-link; ls -l copied-link
lrwxrwxrwx 1 user user 4 Dec 30 14:54 copied-link -> fun2
```

## `mv`: one command, two meanings

"The mv command performs both file moving and file renaming, depending on how it is used. In either case, the original filename no longer exists after the operation." (TLC p. 27). Ward's one-liner: "The mv (move) command is like cp. In its simplest form, it renames a file." (HLW PDF p. 27).

The asymmetry to understand is what happens when the destination is a directory that exists. Shotts works the case in the playground and states both outcomes: "If directory dir2 does not exist, create directory dir2 and move the contents of directory dir1 into dir2 and delete directory dir1." (TLC p. 28) — and when it does exist, "mv dir1 dir2" *puts dir1 inside* dir2 instead, so that "If dir2 had not existed, mv would have renamed dir1 to dir2." (TLC p. 33). One command, and the meaning depends on the state of the filesystem at the moment you press Enter.

Within one filesystem, `mv` is a rename: the inode never moves, only the directory entry changes. Across filesystems it cannot be a rename, and the difference is visible:

```console
$ stat -c '%d %n' /tmp /dev/shm
65024 /tmp
21 /dev/shm
$ echo data > /tmp/pg/xfile; stat -c '%i %n' /tmp/pg/xfile
29718 /tmp/pg/xfile
$ mv /tmp/pg/xfile /dev/shm/; stat -c '%i %n' /dev/shm/xfile
618 /dev/shm/xfile
```

Device 65024 to device 21 — different filesystems — and the inode number changes from 29718 to 618. `mv` copied the file and unlinked the original. That also means it is not atomic: an interrupted cross-device `mv` can leave both copies, or neither name pointing at a complete file. (Copy, verify, then delete is the habit.)

## `rm`: the one with no undo

"The rm command is used to remove (delete) files and directories" (TLC p. 28), and Ward's warning matches Shotts': "After you remove a file, it's gone from your system and generally cannot be undeleted." (HLW PDF p. 27). Shotts puts it as bluntly: "Unix-like operating systems such as Linux do not have an undelete command. Once you delete something with rm, it's gone." (TLC p. 29).

The options are three, and one is a loaded gun. `-i` prompts; "To delete a directory, this option must be specified" — `-r` (TLC p. 29); `-f` forces, which "overrides the --interactive option" (TLC p. 29).

His classic disaster is worth reading as an expansion, not as an anecdote. The intent was `rm *.html`; the typo was a space:

```console
$ echo * .html
9lives BACKUP.001 BACKUP.abc Data1 Data22 Data333 Zed.txt abc.txt b1.txt b2.txt g1 g2 .html
```

That is precisely the argument list `rm` would have received — every file in the directory, plus the literal string `.html`. "the rm command will delete all the files in the directory and then complain that there is no file called .html." (TLC p. 29). The demonstration uses `echo` rather than `rm`, which is also his advice inverted into a habit: "whenever you use wildcards with rm (besides carefully checking your typing!), test the wildcard first with ls" (TLC p. 29). Same expansion, no damage — then recall and edit the command.

One `rm` behaviour surprises people who have used other systems: deleting a *symlink* deletes the link, never the target — even with `-r`:

```console
$ ln -s keep keep-link
$ rm -r keep-link
$ ls -d keep keep-link
ls: cannot access 'keep-link': No such file or directory
keep
```

The directory survives; only the link is gone. The opposite habit — `rm -rf dir/` with a trailing slash — does follow into the directory, which is why the two forms are not interchangeable and why lesson 3's rule (never combine `-rf` with a glob) exists.

## `ln`: one command, two very different things

"The ln command is used to create either hard or symbolic links." (TLC p. 30) — and the two are not variations on a theme. The hard link shares an inode; the symbolic link contains a path.

The hard-link rules are absolute and both are limitations: "A hard link cannot reference a file outside its own file system." and "A hard link may not reference a directory." (TLC p. 30). Mechanically, "When we create a hard link, we create an additional directory entry for a file." (TLC p. 30), and "By default, every file has a single hard link that gives the file its name." (TLC p. 30).

```console
$ mv passwd fun
$ ln fun fun-hard; ln fun dir1/fun-hard
$ ls -li
29693 drwxr-xr-x 2 user user   60 Dec 30 14:53 dir1
29694 drwxr-xr-x 2 user user   60 Dec 30 14:53 dir2
29695 -rw-r--r-- 3 user user 1207 Dec 30 14:53 fun
29695 -rw-r--r-- 3 user user 1207 Dec 30 14:53 fun-hard
```

Three names, one inode (29695), and the link count says so — "both the second fields in the listings for fun and fun-hard contain a 4, which is the number of hard links that now exist for the file" (TLC p. 33) in his playground, `3` in mine because I created two links rather than three. The inode test is the proof Shotts uses: "both fun and fun-hard share the same inode number, which confirms they are the same file" (TLC p. 34), which is why "A hard link is indistinguishable from the file itself." (TLC p. 30).

Deleting a name decrements the count and the data survives — "the contents of the file itself continue to exist (that is, its space is not deallocated) until all links to the file are deleted" (TLC p. 30):

```console
$ rm fun-hard
$ ls -l fun
-rw-r--r-- 2 user user 1207 Dec 30 14:53 fun
```

Symbolic links exist precisely to lift the two restrictions: "Symbolic links were created to overcome the limitations of hard links. They work by creating a special type of file that contains a text pointer to the referenced file or directory." (TLC p. 31). Because the pointer is text, its size is the *path's* length: "the length of the symbolic link file is 6, the number of characters in the string ../fun rather than the length of the file to which it is pointing." (TLC p. 35).

```console
$ ln -s ../fun dir1/fun-sym
$ ls -l dir1
-rw-r--r-- 3 user user 1207 Dec 30 14:53 fun-hard
lrwxrwxrwx 1 user user    6 Dec 30 14:53 fun-sym -> ../fun
```

Relative pointers are the ones to prefer, for the reason Shotts gives: "using relative pathnames is more desirable because it allows a directory tree containing symbolic links and their referenced files to be renamed and/or moved without breaking the links" (TLC p. 35). An absolute symlink breaks the moment you move or copy the tree; a relative one moves with it. And unlike hard links, "In addition to regular files, symbolic links can also reference directories." (TLC p. 35).

The asymmetry in deletion is the last thing to memorise, and Shotts states it twice because it matters: "most file operations are carried out on the link's target, not the link itself. rm is an exception. When you delete a link, it is the link that is deleted, not the target." (TLC p. 36). Breaking the target instead leaves a broken link: "If the file is deleted before the symbolic link, the link will continue to exist but will point to nothing. In this case, the link is said to be broken." (TLC p. 31).

```console
$ rm fun
$ ls -l fun-sym
lrwxrwxrwx 1 user user 3 Dec 30 14:53 fun-sym -> fun
$ cat fun-sym
cat: fun-sym: No such file or directory
```

## `touch`: the cheapest command in the chapter

Ward gives it two sentences: "The touch command creates a file. If the file already exists, touch does not change it, but it does update the file's modification time stamp" (HLW PDF p. 27). That second clause is the useful one — it is how build systems and Makefiles are driven, and how you fake a "newer" file when testing `-u`:

```console
$ touch -d '2020-01-01 00:00' touched; stat -c '%y %n' touched
2020-01-01 00:00:00.000000000 +0000 touched
$ touch touched; stat -c '%y %n' touched
2026-12-30 14:54:12.352394345 +0000 touched
```

And Ward's `echo` completes the set: "The echo command prints its arguments to the standard output." (HLW PDF p. 28) — the command this lesson used to look at argument lists without running anything.

## Why it works

One rule explains all five commands: **a directory maps names to inodes, and these commands change names or data — never both at once by accident.**

- `mkdir` adds a new inode of directory type, plus a name in the parent.
- `cp` reads one inode's data and writes a *new* inode, then creates a name — which is why permissions and timestamps reset unless `-a`.
- `mv` within a filesystem rewrites a directory entry: same inode, new name or new parent. Across filesystems it degrades to `cp` + `unlink`, visible above as an inode change.
- `ln` adds a directory entry pointing at an existing inode. `ln -s` creates a *new* inode whose data is a path.
- `rm` removes a directory entry and decrements the link count; the inode's blocks are freed when the count hits zero and no process holds it open.

"The system assigns a chain of disk blocks to what is called an inode, which is then associated with the name part." and "Each hard link therefore refers to a specific inode containing the file's contents." (TLC p. 34). Everything in the transcripts above is that sentence.

## When to use these, and when not to

Use them when the operation is a *rule* rather than a *decision*: copy everything newer, rename fifty files, delete every `.tmp`. That is where the command line wins, and it is why the chapter exists.

Do not use them when the operation is one of a kind and unrecoverable. A file manager's trash can is a real safety net that `rm` does not have; `mv` to a scratch directory is a cheap substitute. And do not build deployment scripts out of `rm -rf` until you have read lesson 30; the script that cleans up on failure is often the thing that deletes the wrong tree.

## Limits and failure modes

- **No undelete.** Shotts: "Once you delete something with rm, it's gone." (TLC p. 29). Backups, not regret.
- **Silent overwrites.** Both `cp` and `mv` overwrite without asking unless `-i` is set. Aliases save you interactively and not in scripts.
- **`mv` is not atomic across filesystems**, as the inode change showed. Within one filesystem the rename is atomic, which is what makes `mv` the correct way to publish a file.
- **`cp` loses metadata by default.** "copies take on the default attributes of the user performing the copy" (TLC p. 27) — so `cp -a` for anything that must come back identical.
- **Wildcard expansion is the shell's, done before the command runs.** A pattern that matches nothing is passed literally, so `rm *.log` in an empty directory fails on a file named `*.log` rather than doing nothing. Watch the exit status (lesson 27).
- **Spaces and newlines in filenames break argv-based reasoning.** Quoting (lesson 9) and `-0`/`find -print0` (lesson 13) are the defenses.

## Connections

- **Lesson 3** established globbing and the tree; this lesson used both destructively for the first time.
- **Lesson 4** introduced inodes and links; `ln` and `rm` are the two commands that change link counts.
- **Lesson 9** is quoting, which decides whether a wildcard expands.
- **Lesson 13** replaces globs with `find` when the selection needs more than a pattern.
- **Lesson 24** makes these commands run from a file, where there is no alias to save you.

## Check yourself

1. `mv dir1 dir2` does two different things depending on whether `dir2` exists. Which two?
2. Why does the link count of `fun` drop to 2 after `rm fun-hard` when `fun`, `fun-hard` and `dir1/fun-hard` all existed?
3. `ls -l` shows size 6 for `dir1/fun-sym -> ../fun`. What is that 6 counting?
4. `cp real copied` produced a regular file while `cp -P real copied-link` produced a symlink. Why the difference?
5. In the space-typo example, what exactly would `rm * .html` receive as arguments, and what would it do with them?

### Answers

1. If `dir2` does not exist, `dir1` is renamed to `dir2`. If it exists, `dir1` is moved *inside* `dir2`.
2. The inode had three names; removing one leaves two. The count is names, not copies of data, and the single inode still holds the bytes.
3. The length of the target path string `../fun` — six characters — not the size of the file it points at.
4. `cp` follows symlinks by default and copies the target's data into a new regular file; `-P` copies the link itself, preserving it as a link.
5. Every name the `*` matched, plus the literal `.html`; it would delete all of them and then fail on `.html` with *No such file or directory*.

## Exercises

1. Rebuild Shotts' playground yourself (mkdir, cp from `/etc`, mv, ln, rm) and check every step with `ls -li`. Your inode numbers will differ; the counts should not.
2. Write the pattern that matches: every file whose name starts with an uppercase letter and ends in `.txt`; every file starting with `Data` followed by exactly two characters; every file *not* starting with a digit.
3. Use `cp -u` to synchronise two directories in both directions. What does it do when the destination is newer? What would you need instead for a two-way sync?
4. Create a symlink to a directory, then `rm -r` the link and then `rm -r` the directory. Compare what each removes.
5. Copy a file to `/dev/shm` and back, recording `stat -c '%d %i'` at each step. Explain every change.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| These five commands are the most-used file tools | TLC p. 23 | "This chapter will introduce five of the most frequently used Linux commands." |
| A GUI is often easier for simple operations | TLC p. 23 | "some of the tasks performed by these commands are more easily done with a graphical file manager" |
| The command line wins on complicated selections | TLC p. 24 | "The answer is power and flexibility." |
| `cp -u` with a glob does what a file manager cannot | TLC p. 24 | "It's pretty hard with a file manager but pretty easy with the command line." |
| Wildcards are the shell's filename patterns | TLC p. 24 | "These special characters are called wildcards." |
| Globbing selects names by pattern | TLC p. 24 | "Using wildcards (which is also known as globbing) allows you to select filenames based on patterns of characters." |
| Ranges like `[A-Z]` are locale-sensitive | TLC p. 26 | "they will not produce the expected results unless properly configured" |
| `mkdir` creates directories | TLC p. 26 | "The mkdir command is used to create directories." |
| An ellipsis means the argument repeats | TLC p. 26 | "when three periods follow an argument in the description of a command (as in the preceding example), it means that the argument can be repeated" |
| `mkdir` takes a single directory argument | HLW PDF p. 29 | "The mkdir command creates a new directory dir" |
| `cp` copies files and directories | TLC p. 26 | "The cp command copies files or directories." |
| `cp` copies a file to a file | HLW PDF p. 27 | "In its simplest form, cp copies files." |
| `-r` is required for directories | TLC p. 27 | "Recursively copy directories and their contents. This option (or the -a option) is required when copying directories." |
| `cp` overwrites silently by default | TLC p. 27 | "If this option is not specified, cp will silently (meaning there will be no warning) overwrite files." |
| Copies get the copier's default attributes | TLC p. 27 | "Normally, copies take on the default attributes of the user performing the copy." |
| `-u` copies only missing or newer files | TLC p. 27 | "only copy files that either don't exist or are newer than the existing corresponding files in the destination directory" |
| `cp` overwrote without comment | TLC p. 32 | "Notice that cp overwrote the first copy without any warning." |
| `mv` both moves and renames | TLC p. 27 | "The mv command performs both file moving and file renaming, depending on how it is used." |
| The source name disappears after `mv` | TLC p. 27 | "In either case, the original filename no longer exists after the operation." |
| `mv` renames a file in its simplest form | HLW PDF p. 27 | "The mv (move) command is like cp. In its simplest form, it renames a file." |
| A missing destination directory changes `mv`'s meaning | TLC p. 28 | "If directory dir2 does not exist, create directory dir2 and move the contents of directory dir1 into dir2 and delete directory dir1." |
| An existing destination makes `mv` nest | TLC p. 33 | "If dir2 had not existed, mv would have renamed dir1 to dir2." |
| `rm` removes files and directories | TLC p. 28 | "The rm command is used to remove (delete) files and directories" |
| Deleting with `rm` is generally final | HLW PDF p. 27 | "After you remove a file, it's gone from your system and generally cannot be undeleted." |
| There is no undelete | TLC p. 29 | "Unix-like operating systems such as Linux do not have an undelete command." |
| Deletion is immediate and complete | TLC p. 29 | "Once you delete something with rm, it's gone." |
| `-r` is required to delete a directory | TLC p. 29 | "To delete a directory, this option must be specified." |
| Test a destructive wildcard with `ls` first | TLC p. 29 | "whenever you use wildcards with rm (besides carefully checking your typing!), test the wildcard first with ls" |
| A space turns one pattern into two arguments | TLC p. 29 | "if you accidentally place a space between the * and the .html like so" |
| The typo deletes everything and then fails | TLC p. 29 | "the rm command will delete all the files in the directory and then complain that there is no file called .html." |
| `ln` makes both kinds of link | TLC p. 30 | "The ln command is used to create either hard or symbolic links." |
| Every file starts with one hard link | TLC p. 30 | "By default, every file has a single hard link that gives the file its name." |
| A hard link is an extra directory entry | TLC p. 30 | "When we create a hard link, we create an additional directory entry for a file." |
| Hard links cannot cross filesystems | TLC p. 30 | "A hard link cannot reference a file outside its own file system." |
| Hard links cannot point at directories | TLC p. 30 | "A hard link may not reference a directory." |
| A hard link cannot be distinguished from the file | TLC p. 30 | "A hard link is indistinguishable from the file itself." |
| Data lives until the last link goes | TLC p. 30 | "the contents of the file itself continue to exist (that is, its space is not deallocated) until all links to the file are deleted" |
| Symlinks exist to lift the hard-link limits | TLC p. 31 | "Symbolic links were created to overcome the limitations of hard links." |
| A symlink is a file containing a path | TLC p. 31 | "They work by creating a special type of file that contains a text pointer to the referenced file or directory." |
| Deleting a symlink leaves the target | TLC p. 31 | "When you delete a symbolic link, however, only the link is deleted, not the file itself." |
| A symlink outliving its target dangles | TLC p. 31 | "If the file is deleted before the symbolic link, the link will continue to exist but will point to nothing." |
| Such a link is called broken | TLC p. 31 | "the link is said to be broken" |
| The link count is the number of names | TLC p. 33 | "both the second fields in the listings for fun and fun-hard contain a 4, which is the number of hard links that now exist for the file" |
| The inode associates blocks with a name | TLC p. 34 | "The system assigns a chain of disk blocks to what is called an inode, which is then associated with the name part." |
| Each hard link names the same inode | TLC p. 34 | "Each hard link therefore refers to a specific inode containing the file's contents." |
| Shared inode number proves shared file | TLC p. 34 | "both fun and fun-hard share the same inode number, which confirms they are the same file" |
| A symlink's size is its path length | TLC p. 35 | "the length of the symbolic link file is 6, the number of characters in the string ../fun rather than the length of the file to which it is pointing" |
| Relative symlinks survive moving the tree | TLC p. 35 | "using relative pathnames is more desirable because it allows a directory tree containing symbolic links and their referenced files to be renamed and/or moved without breaking the links" |
| Symlinks may point at directories | TLC p. 35 | "In addition to regular files, symbolic links can also reference directories." |
| Operations follow links, except `rm` | TLC p. 36 | "most file operations are carried out on the link's target, not the link itself. rm is an exception." |
| `rm` deletes the link, not the target | TLC p. 36 | "When you delete a link, it is the link that is deleted, not the target." |
| The playground exercise is the way to learn this | TLC p. 37 | "Perform the playground exercise over and over until it makes sense." |
| `touch` creates a file | HLW PDF p. 27 | "The touch command creates a file." |
| `touch` updates the modification time | HLW PDF p. 27 | "If the file already exists, touch does not change it, but it does update the file's modification time stamp" |
| `echo` prints its arguments | HLW PDF p. 28 | "The echo command prints its arguments to the standard output." |
