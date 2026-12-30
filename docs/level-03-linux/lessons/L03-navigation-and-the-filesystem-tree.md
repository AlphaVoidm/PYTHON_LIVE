# Navigation and the filesystem tree

Every language has a place where its nouns live. For the shell, that place is one tree of directories, and your position in it is a property of your process — not of the terminal, not of the file manager, and not of the disk.

Lesson 2's boundaries explain why: the kernel owns the tree, a process owns a *view* of it, and the current working directory is part of that view. This lesson teaches you to move, to look, and to know exactly where you are.

## What the tree is

"Unix has a directory hierarchy that starts at /, sometimes called the root directory." (HLW PDF p. 28). Shotts describes the same shape in the terms most people arrive with: "Linux organizes its files in what is called a hierarchical directory structure" (TLC p. 7), a tree "which may contain files and other directories" — and "The first directory in the file system is called the root directory." (TLC p. 7).

Two consequences of the design are worth stating before any command, because they are what makes Linux feel different from what most people know:

**There is one tree, not one per disk.** "Unix-like systems such as Linux always have a single file system tree, regardless of how many drives or storage devices are attached to the computer." (TLC p. 8). A second disk does not become `D:`; it is *mounted* somewhere in the one tree — the subject of lesson 18.

**The separator is a forward slash.** "The directory separator is the slash (/), not the backslash (\\)" (HLW PDF p. 28). This is not cosmetic: `\` is an escape character in the shell, so a path written Windows-style is a different, usually wrong, expression.

## Your position: the current working directory

A prompt tells you where you are, but the truth is a property of the process: "The current working directory is the directory that a process (such as the shell) is currently in." (HLW PDF p. 29). Shotts gives the mental picture he uses for the whole chapter — you are standing inside an upside-down maze, seeing the files in the room, the way to the room above (the parent), and the rooms below. "The directory we are standing in is called the current working directory." (TLC p. 8).

`pwd` prints it, and it exists as a command rather than an ornament because there are two ways to be confused: your prompt can lie (it is just a string, lesson 1), and a script's working directory is inherited, not chosen.

```console
$ mkdir -p /tmp/nav/demo && cd /tmp/nav/demo
$ pwd
/tmp/nav/demo
$ ls -a
.
..
$ mkdir -p projects/alpha/bin
$ ls -R projects
projects:
alpha

projects/alpha:
bin

projects/alpha/bin:
```

Note what `ls -a` showed before anything existed: `.` and `..` are real directory entries in every directory, which is why `ls -a` on an "empty" directory is never empty.

"Most of us" start in the wrong place, so Shotts states the default: "When we first log in to our system (or start a terminal emulator session), our current working directory is set to our home directory." (TLC p. 8). He adds the constraint that catches beginners later: "it is the only place a regular user is allowed to write files" (TLC p. 8). That is a permissions statement, lesson 14's subject, and it explains a great many "permission denied" surprises in `/` and `/usr`.

## Moving: `cd`, and the two kinds of path

A pathname is the route to a node, and there are exactly two ways to write one (TLC p. 9, HLW PDF p. 28):

- **Absolute** — starts at the root. "An absolute pathname begins with the root directory and follows the tree branch by branch until the path to the desired directory or file is completed." (TLC p. 9). Shotts unpacks `/usr/bin` precisely: "This means from the root directory (represented by the leading slash in the pathname) there is a directory called usr that contains a directory called bin." (TLC p. 9). Ward: "When a path starts with / (such as /usr/lib), it's a full or absolute path." (HLW PDF p. 28).
- **Relative** — starts wherever you are. "a relative pathname starts from the working directory" (TLC p. 9), and "A path not beginning with / is called a relative path." (HLW PDF p. 28).

The two notations that make relative paths work are one dot and two: "The . notation refers to the working directory, and the .. notation refers to the working directory's parent directory." (TLC p. 10), or as Ward puts it, "A path component identified by two dots (..) specifies the parent of a directory." (HLW PDF p. 28). So from `/usr/lib`, `..` is `/usr` and `../bin` is `/usr/bin`.

Here is the whole of it, on a real system:

```console
$ cd /usr/bin; pwd
/usr/bin
$ cd ..; pwd
/usr
$ cd ./bin; pwd
/usr/bin
$ cd /usr; cd bin; pwd
/usr/bin
```

The third and fourth prove the same point: "In almost all cases, we can omit the ./ part because it is implied." (TLC p. 10), and more generally "if we do not specify a pathname to something, the working directory will be assumed." (TLC p. 10). `cd bin` means `cd ./bin` means `/usr` + `bin`.

Three shortcuts do most of the typing for you (TLC p. 11). With no argument, `cd` goes home — "If you omit dir, the shell returns to your home directory, the directory you started in when you first logged in." (HLW PDF p. 29). `cd -` returns to the previous directory, and prints it:

```console
$ cd /usr/bin
$ cd -
/usr
$ pwd
/usr
```

Two lines for one move, because `cd -` echoes the directory it switched to. `cd ~user` goes to another user's home, if permissions allow.

## Looking: `ls`, inside and out

"To list the files and directories in the current working directory, we use the ls command." (TLC p. 9) — and, as he notes immediately, it lists any directory you name, which is why `ls /etc/ssh` works from anywhere. Lesson 4 takes the long format apart; here, only three facts are load-bearing.

**Hidden means "starts with a dot".** "Filenames that begin with a period character are hidden." (TLC p. 11) — hidden from `ls` unless you ask with `-a`. Hidden is a display convention, not security: the file is readable to anyone who can read the directory.

```console
$ touch .hidden && mkdir -p .config && touch .config/settings.ini
$ ls
File1
NOTES.txt
file1
projects
$ ls -a
.
..
.config
.hidden
File1
NOTES.txt
file1
projects
```

**Names are case-sensitive.** "Filenames and commands in Linux, like Unix, are case sensitive." (TLC p. 11). The transcript above contains both `File1` and `file1`, and they are not the same file:

```console
$ stat -c '%i %n' File1 file1 NOTES.txt
29668 File1
29669 file1
29670 NOTES.txt
```

Different inodes — three separate objects, three separate inodes. On a case-insensitive filesystem (the default on macOS and Windows) these two names would be one file, and code that works there can break here, or silently overwrite.

**Spaces are legal and a bad idea.** "Though Linux supports long filenames that may contain embedded spaces and punctuation characters" — Shotts' advice is to avoid it: "do not embed spaces in filenames." (TLC p. 11). A space is a word separator to the shell (lesson 9), so `my report.txt` is two arguments until you quote it.

Related: "Linux has no concept of a "file extension" like some other operating systems." (TLC p. 11). The kernel stores bytes and a name; what a file *is* gets decided by programs, and by the first bytes of the file (lesson 4's `file`).

## Globbing: the shell, not the command

The single most useful thing in this chapter is also the most misunderstood: `*` is not a feature of `ls`.

"The shell can match simple patterns to file and directory names, a process known as globbing." (HLW PDF p. 29). The mechanism is spelled out exactly: "The shell matches arguments containing globs to filenames, substitutes the filenames for those arguments, and then runs the revised command line." (HLW PDF p. 30). This is lesson 1's expansion step, made concrete.

```console
$ touch at1.txt at2.txt bat boat brat data.txt '*.log'
$ echo *
*.log File1 NOTES.txt at1.txt at2.txt bat boat brat data.txt file1 projects
$ echo at*
at1.txt at2.txt
$ echo b?at
boat brat
$ echo dfkdsafh*
dfkdsafh*
$ echo '*'
*
```

Four rules, each visible above:

1. `*` matches any run of characters, including none. The glob sorted its matches — globbing returns filenames in collation order, which is why the output looks alphabetised.
2. `?` matches exactly one character: "the question mark (?), instructs the shell to match exactly one arbitrary character" (HLW PDF p. 30) — `b?at` catches `boat` and `brat`, not `bat`.
3. No match means no expansion at all: "If no files match a glob, the shell performs no expansion, and the command runs with literal characters such as *." (HLW PDF p. 30). That is why `echo dfkdsafh*` echoes itself — and why "it worked in my directory" is a real category of bug, since a glob that matches nothing is passed to the command as text.
4. Quoting turns it off: "If you don't want the shell to expand a glob in a command, enclose the glob in single quotes ('')" (HLW PDF p. 30). `echo '*'` prints a star.

And the rule that makes all of this predictable: "the shell performs expansions before running commands, and only then" (HLW PDF p. 30). A `*` that reaches a program unexpanded stays a star, and then it is that program's business — which is how `grep 'a*'` and `find -name '*.txt'` do something entirely different from what `ls *` does.

One more destructive caution, from the same page block: `rmdir` only removes empty directories — "If dir isn't empty, this command fails." (HLW PDF p. 29):

```console
$ rmdir projects
rmdir: failed to remove 'projects': Directory not empty
```

which is a safety feature, and exactly why people reach for `rm -rf`. Ward's warning is worth quoting rather than paraphrasing: "This is one of the few commands that can do serious damage, especially if you run it as the superuser." and "Don't use the -rf flags with globs such as a star (*)." (HLW PDF p. 29). Combining `rm -rf` with a glob is how a typo becomes a lost evening.

## The tree's conventions: the FHS

The tree is not arbitrary; it follows a written standard. "The details of the Linux directory structure are outlined in the Filesystem Hierarchy Standard" (HLW PDF p. 59), and Ward walks the root of it: "/bin Contains ready-to-run programs" (HLW PDF p. 60), `/etc` as "This core system configuration directory (pronounced EHT-see) contains the user password, boot, device, networking, and other setup files." (HLW PDF p. 60), `/proc` which "Provides system statistics through a browsable directory-and-file interface." (HLW PDF p. 60), `/sbin` as "The place for system executables." (HLW PDF p. 61), `/var` as "The variable subdirectory, where programs record runtime information." (HLW PDF p. 61), and `/usr`, which — "Although pronounced "user," this subdirectory has no user files." (HLW PDF p. 61) — is "where most of the user-space programs and data reside" (HLW PDF p. 62).

Two of his observations are worth carrying into practice. The duplication between `/` and `/usr` is deliberate: "Notice that the directory structure under /usr contains some of the same directory names as /." (HLW PDF p. 59). And `/tmp` is not storage: "If something is extremely important, don't put it in /tmp" (HLW PDF p. 61), because most distributions clear it.

Now the part where the book and a real machine disagree, in a way that is not a mistake:

```console
$ ls -ld /bin /sbin /lib /lib64
lrwxrwxrwx 1 root root 7 Jun 10  2026 /bin -> usr/bin
lrwxrwxrwx 1 root root 7 Jun 10  2026 /lib -> usr/lib
lrwxrwxrwx 1 root root 9 Jun 10  2026 /lib64 -> usr/lib64
lrwxrwxrwx 1 root root 8 Jun 10  2026 /sbin -> usr/sbin
```

`/bin` is a symlink to `/usr/bin` on modern distributions (the "usrmerge" that several distributions completed in the 2010s). Ward's description of `/bin` as "ready-to-run programs" is still correct — it is just that the directory now resolves into `/usr/bin`. Read the FHS as a contract about *meaning*, not about literal directories.

The same lesson applies to the kernel's own files:

```console
$ ls -l /vmlinuz
ls: cannot access '/vmlinuz': No such file or directory
$ ls /lib/modules
ls: cannot access '/lib/modules': No such file or directory
```

Ward says "On Linux systems, the kernel is normally in /vmlinuz or /boot/vmlinuz" and that loadable modules are "located under /lib/modules" (HLW PDF p. 62). Both statements are true of a *bootable host*; this is a container, which borrows the host's kernel and therefore ships neither the image nor the module tree. When a book's filesystem fact does not reproduce, check what kind of machine you are on before assuming the book is wrong — lesson 2's layers are usually the explanation.

## Why it works

Three properties, all inherited from lesson 2:

**Paths are resolved by the kernel, one component at a time**, relative to the process's working directory (or to `/` for absolute paths). `..` is not string manipulation: it is a real entry that points at the parent directory's inode, resolved during the walk. That is why `cd ..` at `/` stays at `/`.

**The working directory is per-process.** Two shells in the same terminal can sit in different directories; `cd` in a script does not move your shell, because the script is a different process (lesson 24 makes this concrete with subshells).

**Globbing is the shell's job, and it happens before anything runs.** That ordering — expand, then execute — is why `*` is so useful and so easy to misuse, and it is why quoting is a skill rather than a habit.

## When this matters, and when it does not

You need this model the moment a command says *no such file or directory* about a file you can see in a file manager, the moment a script works interactively and fails from `cron` (different working directory, lesson 22), and every time you write a path in a config file.

You do not need to navigate by hand very often. `cd` histories, shells that complete paths on `Tab`, and editors with file pickers all spare you most of it. What none of them spare you is the reasoning: absolute versus relative, `.` versus `..`, hidden files, and the fact that `*` was already replaced before your program ever saw the command line.

## Limits and failure modes

- **`cd` cannot fail quietly in a script.** If `cd /srv/app` fails, the following commands run in the *old* directory — often one that exists and is wrong. Check the status (lesson 27) or use `cd /srv/app || exit 1`.
- **`..` is not always the parent you expect inside symlinks.** `cd` follows a logical path by default; `cd -P` and `pwd -P` show the physical one.
- **A glob that matches nothing is passed through literally** — the rule that makes `rm *.log` in an empty directory fail loudly rather than do nothing, and the reason `echo *` is a debugging tool.
- **Filenames are bytes, not text.** A filename with a newline in it will break line-oriented pipelines (lesson 8 shows the tools that survive it).
- **The FHS is a convention, not an enforcement.** `/bin` is a symlink here, `/vmlinuz` does not exist, and containers break the "one machine" picture in ways the book's diagrams do not cover.

## Connections

- **Lesson 4** is the long format of `ls`: what the columns mean, and what a file actually is.
- **Lesson 5** adds the commands that change the tree (`cp`, `mv`, `rm`, `ln`) and the arithmetic of overwriting.
- **Lesson 9** is globbing's real home: brace, tilde and parameter expansion, and the quoting rules that turn them off.
- **Lesson 18** mounts other filesystems into this tree; **lesson 24** shows why a script's `cd` is not yours.

## Check yourself

1. Why is there no `/D:` on Linux, and what happens to a second disk instead?
2. From `/usr/share/doc`, what do `..`, `../..`, and `../../bin` refer to?
3. `touch File1 file1` creates two files. What difference does that make to `stat`, and where would this bite you?
4. `echo dfkdsafh*` prints `dfkdsafh*`. What would `ls dfkdsafh*` do, and why is the difference dangerous in a script?
5. `/bin` contains no binaries on this machine. Is Ward wrong?

### Answers

1. Linux has one tree with mount points; the second disk is mounted at some directory in the tree (TLC p. 8, HLW PDF p. 28), not given its own root.
2. `/usr`, `/`, and `/bin` — which on this system is a symlink to `/usr/bin`.
3. They are separate inodes with separate contents and metadata (the `stat` output shows 29668 and 29669); on a case-insensitive filesystem they would collide, so code ported from such a system can overwrite data here.
4. `ls` receives the literal string, tries to list a file with that name and fails with *No such file or directory*. In a script, a glob that matched nothing silently becomes an argument, so the command may act on a filename that happens to be the pattern itself.
5. No: `/bin` is a symlink to `/usr/bin` (usrmerge). His statement about what `/bin` means is right; the literal directory has moved.

## Exercises

1. From your home directory, reach `/usr/bin` three ways: absolutely, relatively, and with `..`. Write down each pathname before you run it.
2. Create a directory with a file named `.hidden` and one named `hidden`. Compare `ls`, `ls -a`, and `ls -A`. What does `-A` change, and why does it exist?
3. In a scratch directory, create `at1.txt`, `at2.txt`, `bat`, `brat`, `boat`, then evaluate `echo at*`, `echo *at`, `echo b?at`, `echo '*'`. Explain each result in one sentence.
4. Use `ls -ld /bin /lib` and `readlink -f /bin` to see usrmerge for yourself. What would a script that hardcodes `/bin/foo` do differently before and after a distribution performed the merge?
5. Make `rmdir` fail on purpose (`mkdir d; touch d/f; rmdir d`). Then write the `rm` command you would need, and say why Ward warns against combining it with a glob.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Linux organises files in a hierarchy | TLC p. 7 | "Linux organizes its files in what is called a hierarchical directory structure" |
| The top of the tree is the root directory | TLC p. 7 | "The first directory in the file system is called the root directory." |
| Unix has a single root, written with a slash | HLW PDF p. 28 | "Unix has a directory hierarchy that starts at /, sometimes called the root directory." |
| The separator is a forward slash | HLW PDF p. 28 | "The directory separator is the slash (/), not the backslash (\)" |
| There is one tree for all devices | TLC p. 8 | "Unix-like systems such as Linux always have a single file system tree, regardless of how many drives or storage devices are attached to the computer." |
| Where you stand is the working directory | TLC p. 8 | "The directory we are standing in is called the current working directory." |
| The working directory belongs to a process | HLW PDF p. 29 | "The current working directory is the directory that a process (such as the shell) is currently in." |
| You start in your home directory | TLC p. 8 | "When we first log in to our system (or start a terminal emulator session), our current working directory is set to our home directory." |
| A regular user may only write in a few places | TLC p. 8 | "it is the only place a regular user is allowed to write files" |
| `ls` lists a directory's contents | TLC p. 9 | "To list the files and directories in the current working directory, we use the ls command." |
| An absolute path starts at the root | TLC p. 9 | "An absolute pathname begins with the root directory and follows the tree branch by branch until the path to the desired directory or file is completed." |
| `/usr/bin` decomposes into two components | TLC p. 9 | "there is a directory called usr that contains a directory called bin" |
| A relative path starts from the working directory | TLC p. 9 | "a relative pathname starts from the working directory" |
| Absolute paths begin with a slash | HLW PDF p. 28 | "When a path starts with / (such as /usr/lib), it's a full or absolute path." |
| Relative paths are the other kind | HLW PDF p. 28 | "A path not beginning with / is called a relative path." |
| Dot-dot means the parent directory | TLC p. 10 | "The . notation refers to the working directory, and the .. notation refers to the working directory's parent directory." |
| `..` names a parent path component | HLW PDF p. 28 | "A path component identified by two dots (..) specifies the parent of a directory." |
| The `./` prefix is usually optional | TLC p. 10 | "In almost all cases, we can omit the ./ part because it is implied." |
| An unqualified name means the current directory | TLC p. 10 | "In general, if we do not specify a pathname to something, the working directory will be assumed." |
| Bare `cd` goes home | HLW PDF p. 29 | "If you omit dir, the shell returns to your home directory, the directory you started in when you first logged in." |
| `cd` with no argument returns home | TLC p. 11 | "Changes the working directory to your home directory." |
| `cd -` returns to the previous directory | TLC p. 11 | "Changes the working directory to the previous working directory." |
| Dotfiles are hidden from `ls` | TLC p. 11 | "Filenames that begin with a period character are hidden." |
| Filenames are case-sensitive | TLC p. 11 | "Filenames and commands in Linux, like Unix, are case sensitive." |
| Spaces in filenames are legal but unwise | TLC p. 11 | "do not embed spaces in filenames" |
| Extensions are not a filesystem concept | TLC p. 11 | "Linux has no concept of a "file extension" like some other operating systems." |
| Globbing is shell pattern matching over filenames | HLW PDF p. 29 | "The shell can match simple patterns to file and directory names, a process known as globbing." |
| The shell substitutes matches, then runs | HLW PDF p. 30 | "The shell matches arguments containing globs to filenames, substitutes the filenames for those arguments, and then runs the revised command line." |
| An unmatched glob is passed literally | HLW PDF p. 30 | "If no files match a glob, the shell performs no expansion, and the command runs with literal characters such as *." |
| `?` matches exactly one character | HLW PDF p. 30 | "the question mark (?), instructs the shell to match exactly one arbitrary character" |
| Single quotes suppress expansion | HLW PDF p. 30 | "If you don't want the shell to expand a glob in a command, enclose the glob in single quotes ('')" |
| Expansion happens before execution | HLW PDF p. 30 | "the shell performs expansions before running commands, and only then" |
| `rmdir` refuses non-empty directories | HLW PDF p. 29 | "If dir isn't empty, this command fails." |
| `rm -rf` is dangerous as root | HLW PDF p. 29 | "This is one of the few commands that can do serious damage, especially if you run it as the superuser." |
| Never combine `rm -rf` with a glob | HLW PDF p. 29 | "Don't use the -rf flags with globs such as a star (*)." |
| The tree follows a written standard | HLW PDF p. 59 | "The details of the Linux directory structure are outlined in the Filesystem Hierarchy Standard" |
| `/` and `/usr` deliberately duplicate names | HLW PDF p. 59 | "Notice that the directory structure under /usr contains some of the same directory names as /." |
| `/bin` holds ready-to-run programs | HLW PDF p. 60 | "/bin Contains ready-to-run programs" |
| `/etc` is the configuration directory | HLW PDF p. 60 | "This core system configuration directory (pronounced EHT-see) contains the user password, boot, device, networking, and other setup files." |
| `/proc` exposes kernel and process data as files | HLW PDF p. 60 | "/proc Provides system statistics through a browsable directory-and-file interface." |
| `/sbin` is for system executables | HLW PDF p. 61 | "/sbin The place for system executables." |
| `/var` holds runtime data | HLW PDF p. 61 | "/var The variable subdirectory, where programs record runtime information." |
| `/usr` holds no user files | HLW PDF p. 61 | "Although pronounced "user," this subdirectory has no user files." |
| `/usr` is where user-space programs live | HLW PDF p. 62 | "/usr is where most of the user-space programs and data reside" |
| `/tmp` is not for anything important | HLW PDF p. 61 | "If something is extremely important, don't put it in /tmp" |
| The kernel image lives in `/vmlinuz` | HLW PDF p. 62 | "On Linux systems, the kernel is normally in /vmlinuz or /boot/vmlinuz." |
| Kernel modules live under `/lib/modules` | HLW PDF p. 62 | "Called loadable kernel modules, they are located under /lib/modules." |
| The chapter is about how the shell treats the tree | TLC p. 12 | "This chapter explained how the shell treats the directory structure of the system." |
