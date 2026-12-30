# Finding files: locate, find and the paths they search

Lesson 11 and 12 assumed you already had the file. This one is about not knowing where it is.

Shotts frames `locate` as "Find Files the Easy Way" and `find` as "the Hard Way", and the difference is not difficulty but *knowledge*: "The locate program performs a rapid database search of pathnames and then outputs every name that matches a given substring." (TLC p. 196), while "the find program searches a given directory (and its subdirectories) for files based on a variety of attributes." (TLC p. 197). Ward puts the practical version of that: "It's frustrating when you know that a certain file is in a directory tree somewhere but you just don't know where." (HLW PDF p. 33).

By the end of this lesson you will be able to answer "which files under this tree are bigger than a megabyte, were changed since Friday, and are not readable by their group" — in one command, without a script.

## locate: fast, because it cheats

```console
$ locate bin/zip
/usr/bin/zip
/usr/bin/zipcloak
/usr/bin/zipgrep
/usr/bin/zipinfo
/usr/bin/zipnote
/usr/bin/zipsplit
```

That transcript is the book's, because **`locate` is not installed on this machine**:

```console
$ command -v locate || echo "locate MISSING"
locate MISSING
$ command -v updatedb || echo "updatedb MISSING"
updatedb MISSING
```

The mechanism is what matters, and it explains the speed: "The locate database is created by another program named updatedb. Usually, it is run periodically as a cron job, that is, a task performed at regular intervals by the cron daemon." (TLC p. 197). Ward states the consequence in one sentence: "Rather than searching for a file in real time, locate searches an index that the system builds periodically." (HLW PDF p. 34) — "Searching with locate is much faster than find, but if the file you're looking for is newer than the index, locate won't find it."

So `locate` is a stale index: instant, and wrong about anything recent. Shotts calls that out because it confuses new users: "on some distributions, locate fails to work just after the system is installed, but if you try again the next day, it works fine" (TLC p. 197) — the cron job has not run yet. Install `mlocate` or `plocate` on your own machine, run `sudo updatedb`, and the book's transcripts become reproducible; here they are book-derived and labelled as such.

Its second limitation is that it matches *substrings of paths*, so it is often piped into `grep` to narrow: `locate zip | grep bin` (TLC p. 196).

## find: the general tool

`find` walks a tree and evaluates an expression against every file it meets. The expression is built from **tests**, **operators** and **actions**, in that order of importance, and the syntax is a little strange until you see it as a small language.

The simplest form is a path, and the default action is print:

```console
$ find playground -type f | wc -l
2600
$ find playground -type d | wc -l
101
$ find playground -type f -name 'file-A' | wc -l
100
```

That is the book's playground, built in two lines with brace expansion from lesson 9 (TLC p. 206):

```console
$ mkdir -p playground/dir-{001..100}
$ touch playground/dir-{001..100}/file-{A..Z}
```

100 directories × 26 files = 2600 empty regular files; 101 directories once you count `playground` itself; 100 copies of `file-A`. "Note that unlike ls, find does not produce results in sorted order. Its order is determined by the layout of the storage device." (TLC p. 206) — which is why the count is the check, not the order.

### Tests

The tests worth memorising (TLC Table 17-3, pp. 199–200): `-type`, `-name`, `-iname`, `-size`, `-mtime`, `-mmin`, `-newer`, `-perm`, `-user`, `-group`, `-empty`, `-inum`, `-samefile`, `-nouser`, `-nogroup`.

`-type` takes a single letter: `f` regular file, `d` directory, `l` symbolic link, `b` block device, `c` character device (TLC Table 17-1, p. 198).

```console
$ find /usr/bin -maxdepth 1 -type f | wc -l
485
$ find /usr/bin -maxdepth 1 -type l | wc -l
150
```

`-size` takes a number with an optional sign and unit: "The leading plus sign indicates that we are looking for files larger than the specified number. A leading minus sign would change the meaning of the string to be smaller than the specified number. Using no sign means "match the value exactly."" (TLC p. 198). Units are `b` (512-byte blocks, the default), `c` bytes, `w` words, `k`, `M`, `G`.

```console
$ find /usr/bin -maxdepth 1 -type f -size +1M | wc -l
21
$ find /usr/bin -maxdepth 1 -type f -size +1M | head -3
/usr/bin/bash
/usr/bin/busybox
/usr/bin/envd
```

`-empty` matches both empty files and empty directories, which is rarer than it sounds and very useful for cleanup:

```console
$ mkdir -p e && touch e/zero && mkdir e/emptydir && find e -empty
e/zero
e/emptydir
```

### The quoting rule, again

The `-name` pattern is a *glob*, and lesson 9's rule applies: quote it, or the shell expands it before `find` ever sees it. Ward states it directly: "The find command accepts special pattern-matching characters such as *, but you must enclose them in single quotes ('*') to protect the special characters from the shell's own globbing feature." (HLW PDF p. 34). Here is the failure, on this machine:

```console
$ touch a.txt b.txt
$ find . -name *.txt
find: paths must precede expression: `b.txt'
find: possible unquoted pattern after predicate `-name'?
$ echo "status=$?"
status=1
```

Two files in the current directory turned `*.txt` into two arguments, and `find` — reasonably — read the second as a path. GNU find guesses what you meant in the error message, which is helpful; older finds just complained about the path. Quoted, it works: `find . -name '*.txt' | wc -l` → 2.

### Operators

Tests combine with `-and` (implied), `-or`, `-not`/`!`, and parentheses for grouping. "Note that since the parentheses have special meaning to the shell, they must be quoted when using them on the command line to allow them to be passed as arguments to find. Usually the backslash character is used to escape them." (TLC Table 17-4, p. 200).

The book's example is a real security audit: "what if we needed to determine whether all the files and subdirectories in a directory had secure permissions? We would look for all the files with permissions that are not 0600 and the directories with permissions that are not 0700" (TLC p. 200):

```console
$ find playground \( -type f -not -perm 0600 \) -or \( -type d -not -perm 0700 \) | wc -l
2702
$ find playground \( -type f -not -perm 0600 \) -or \( -type d -not -perm 0700 \) | head -3
playground
playground/dir-001
playground/dir-001/file-A
```

2702 — the same total the book reports: 2600 files + 100 directories + `timestamp` + `playground` itself. Every one fails the test, because `touch` and `mkdir` created them with the default umask, not 0600/0700 (lesson 14 is entirely about why).

Then the fix, using the same expression with an action attached to each branch:

```console
$ find playground \( -type f -not -perm 0600 -exec chmod 0600 '{}' ';' \) -or \( -type d -not -perm 0700 -exec chmod 0700 '{}' ';' \)
$ find playground \( -type f -not -perm 0600 \) -or \( -type d -not -perm 0700 \) | wc -l
0
```

"On a day-to-day basis, we might find it easier to issue two commands, one for the directories and one for the files, rather than this one large compound command, but it's nice to know that we can do it this way." (TLC p. 208) — an unusually honest note from a book, and correct: the compound form is what you write when you must, not what you write when you can.

### Actions

The predefined actions are `-print` (the default), `-ls`, `-delete` and `-quit` (TLC Table 17-6, p. 202).

```console
$ find playground -maxdepth 1 -name timestamp -ls
    32549      0 -rw-------   1 user     user            0 Dec 30 17:20 playground/timestamp
$ find playground -type f -name 'file-A' -print -quit
playground/dir-001/file-A
```

That second command shows both the default and the reason order matters: `-quit` alone printed nothing, because it exits before the implied `-print` at the end of the expression ever runs.

`-delete` deserves its warning, verbatim: "It should go without saying that you should use extreme caution when using the -delete action. Always test the command first by substituting the -print action for -delete to confirm the search results." (TLC p. 203).

```console
$ mkdir -p b && touch b/x.bak b/y.bak b/z.txt
$ find b -type f -name '*.bak' -delete
$ ls b
z.txt
```

### `-exec`, and why the `+` matters

"-exec command {} ;" — "Here, command is the name of a command, {} is a symbolic representation of the current pathname, and the semicolon is a required delimiter indicating the end of the command." (TLC p. 204). Both `{}` and `;` are special to the shell, so both get quoted.

The difference between `;` and `+` is one process per file versus one process for the batch:

```console
$ find playground -type f -name 'file-A' -exec /bin/echo INVOKE '{}' ';' | wc -l
100
$ find playground -type f -name 'file-A' -exec /bin/echo INVOKE '{}' + | wc -l
1
```

"we get the same results, but the system has to execute the ls command only once" (TLC p. 205). On 100 files that is a curiosity; on 100,000 it is the difference between seconds and minutes. `-ok` is `-exec` with a prompt per file.

### xargs: find's argument-list builder

"The xargs command performs an interesting function. It accepts input from standard input and converts it into an argument list for a specified command." (TLC p. 205).

But there is a trap that the book gives a whole section, and it is worth seeing fail:

```console
$ touch d/normal.txt "d/two words.txt" d/third.txt
$ find d -type f -name '*.txt' -print | xargs ls -l
ls: cannot access 'd/two': No such file or directory
ls: cannot access 'words.txt': No such file or directory
-rw-r--r-- 1 user user 0 Dec 30 17:21 d/normal.txt
-rw-r--r-- 1 user user 0 Dec 30 17:21 d/third.txt
$ echo "status=$?"
status=123
```

"An embedded space will be treated as a delimiter, and the resulting command will interpret each space-separated word as a separate argument." (TLC p. 206). The file with a space was silently split into two nonexistent paths, and `ls` still succeeded for the others — so you get partial output plus errors, and xargs exits 123 to say a command failed.

The fix is a NUL separator, not a space or newline: "find and xargs allow the optional use of a null character as an argument separator" (TLC p. 206) — `-print0` on the find side, `--null`/`-0` on the xargs side.

```console
$ find d -type f -name '*.txt' -print0 | xargs --null ls -l
-rw-r--r-- 1 user user 0 Dec 30 17:21 d/normal.txt
-rw-r--r-- 1 user user 0 Dec 30 17:21 d/third.txt
-rw-r--r-- 1 user user 0 Dec 30 17:21 d/two words.txt
```

All three, correct, no errors. This is the single most important line in the lesson: **`-print0 | xargs -0` is the default**, not an optimisation, whenever filenames come from a filesystem.

xargs also exists because commands have size limits: "When a command line exceeds the maximum length supported by the system, xargs executes the specified command with the maximum number of arguments possible and then repeats this process until standard input is exhausted." (TLC p. 205). The limits on this machine:

```console
$ xargs --show-limits </dev/null
Your environment variables take up 415 bytes
POSIX upper limit on argument length (this system): 2094689
POSIX smallest allowable upper limit on argument length (all systems): 4096
Maximum length of command we could actually use: 2094274
Size of command buffer we are actually using: 131072
Maximum parallelism (--max-procs must be no greater): 2147483647
```

Two megabytes of arguments, and xargs silently batches to stay under it. That is why `find ... | xargs rm` does not die of "argument list too long" while `rm $(find ...)` does.

## Time: `-newer`, `-mtime` and `touch`

Finding files *by when they changed* is the backup and cleanup use case. The book's method is a reference file:

```console
$ touch playground/timestamp
$ stat playground/timestamp
  File: playground/timestamp
  Size: 0         	Blocks: 0          IO Block: 4096   regular empty file
Device: 254,0	Inode: 32549       Links: 1
Access: (0644/-rw-r--r--)  Uid: ( 1001/    user)   Gid: ( 1001/    user)
Access: 2026-12-30 17:20:50.473725775 +0000
Modify: 2026-12-30 17:20:50.473725775 +0000
Change: 2026-12-30 17:20:50.473725775 +0000
```

"stat, which is a kind of souped-up version of ls. The stat command reveals all that the system understands about a file and its attributes." (TLC p. 207). Note **three** timestamps — access, modify, change — a distinction lesson 4 raised with `ls -l` and lesson 13's `-newer` uses.

Then update some files and find them:

```console
$ find playground -type f -name 'file-B' -exec touch '{}' ';'
$ find playground -type f -newer playground/timestamp | wc -l
100
```

All 100 `file-B`s, exactly, because they were touched after the timestamp file. This is how an incremental backup script decides what to copy (lesson 34), and the `-newer` test's own description says so: "This is useful when writing shell scripts that perform file backups." (TLC Table 17-3, p. 199).

`-mtime n` counts 24-hour periods (`-mtime -1` is "modified within the last day"), `-mmin n` counts minutes, and `-cmin`/`-ctime` look at attribute changes rather than content.

## Scope: `-maxdepth`, `-mindepth`, `-mount`

"the options, which are used to control the scope of a find search" (TLC p. 208):

```console
$ find playground -maxdepth 1 -type d | wc -l
101
$ find playground -mindepth 2 -name 'file-A' | wc -l
100
```

`-maxdepth 1` stops at `playground` and its immediate children; `-mindepth 2` skips the root itself. `-mount` keeps the walk on one filesystem, which matters the day `/proc` or a network mount is under your search path. `-depth` processes a directory's contents before the directory itself — and is applied automatically with `-delete`, because you cannot delete a directory before its contents.

## Why it works

`find` is a tree walk with a small expression language. Every file is visited once; the expression is evaluated; the first test costs a `stat` and the rest are cheap. `-print` is appended if you gave no action, which is why `find .` prints and `find . -print` is the same command.

The `-and`/`-or` short-circuit rule explains the ordering rules that otherwise look arbitrary: "In all cases, expr1 will always be performed; however, the operator will determine whether expr2 is performed." (TLC p. 201). If `expr1` is false in an `-and`, `expr2` is skipped — so putting `-print` first prints everything, and putting `-print -quit` prints one line instead of nothing.

`locate` is fast and wrong; `find` is slow and right. They are not alternatives, they are a speed/accuracy trade.

## When to use which, and when not to

Use `locate` when the file is older than yesterday and you only remember part of its name. Use `find` for anything else: attributes, sizes, times, permissions, actions.

Do not use `find / | grep name` — it walks `/proc` and `/sys` and takes minutes; use `-name`, and `-mount` if you must start at `/`. Do not use `find ... -delete` without first running the identical command with `-print`. Do not use `xargs` without `-0` on find output. And do not use `find` where a shell glob will do: `*.txt` in the current directory needs no tree walk at all.

## Limits and failure modes

- **Unquoted `-name` patterns are expanded by the shell** first — the error above, or worse, a silently different search.
- **Unquoted parentheses are shell syntax**; escape or quote them.
- **`find` output order is filesystem order**, not sorted; pipe through `sort` if you need determinism.
- **`-size` rounds up to the unit** and defaults to 512-byte blocks, so `-size 1` is not "one byte".
- **`-newer` compares against another file's mtime**, and `touch` is how you make one.
- **`xargs` splits on whitespace**, mangles quotes and backslashes, and exits 123 when a command fails; `-0` with `-print0` is the correct pairing.
- **`-delete` implies `-depth`** and gives no confirmation. Test with `-print`.
- **`-exec ... ;` forks per file**; `+` batches. On big trees this is the whole runtime.
- **`-perm 0600` means "exactly"**, whereas `-perm -600` means "at least these bits" — a difference that turns a false alarm into a real one.
- **Walking `/` without `-mount`** descends into `/proc`, `/sys` and every network share.

## Connections

- **Lesson 9** is why the patterns and parentheses need quoting; **lesson 10** is why `find -regex` matches the whole path while `grep` matches a line.
- **Lesson 5** built the playground once already; `find` is the tool that inspects what exists.
- **Lesson 11**'s `-newer` cousin in `diff`/`patch` is the other half of the change-detection story.
- **Lesson 14** explains the `0600`/`0700` modes this lesson only tests for; **lesson 21** uses `-mtime` for cleanup.
- **Lesson 38**'s deploy script uses `find` and `xargs -0` to act on a build tree.

## Check yourself

1. `locate` finds a file in milliseconds. Why, and what does it miss?
2. `find . -name *.txt` failed. What did the shell do, and what is the fix?
3. Why does the bad-permissions expression use `-or` between the two groups rather than `-and`?
4. `-exec ... ';'` and `-exec ... +` print the same output. Which is faster on 100,000 files, and why?
5. Why is `-print0 | xargs -0` the default habit rather than a special case?

### Answers

1. It queries an index built by `updatedb` on a schedule; anything created or renamed since the last run is missing.
2. It expanded `*.txt` into the matching filenames before `find` ran, so the second name looked like a path. Quote it: `-name '*.txt'`.
3. A path can be a file or a directory but not both, so the two branches are alternatives; `-and` would require one file to satisfy both type tests and match nothing.
4. `+`, because it batches many paths into one process instead of forking one command per file.
5. Because filenames may contain spaces or newlines, and only a NUL separator is guaranteed to survive the trip from `find` to `xargs` intact.

## Exercises

1. Rebuild the playground and verify the three counts (101, 2600, 100). Then use `find` to list only the *empty* directories in it.
2. Write the bad-permissions audit as *two* commands instead of one compound expression, and confirm both report 0 after the chmod fix. Which version would you rather review?
3. Create three files, one with a space in its name, and reproduce the `xargs` failure and the `-print0` fix. Confirm the exit status 123.
4. Use `-newer` and `touch` to simulate an incremental backup: mark a reference time, touch half the files, and list exactly those that changed.
5. Compare `find /usr -name '*.so*' | wc -l` with and without `-mount`, and explain any difference.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| `locate` searches an index of pathnames | TLC p. 196 | "The locate program performs a rapid database search of pathnames and then outputs every name that matches a given substring." |
| `find` searches by attributes | TLC p. 197 | "the find program searches a given directory (and its subdirectories) for files based on a variety of attributes" |
| `updatedb` builds the index on a schedule | TLC p. 197 | "The locate database is created by another program named updatedb." |
| `locate` fails on a fresh install | TLC p. 197 | "on some distributions, locate fails to work just after the system is installed, but if you try again the next day, it works fine" |
| `find` output is unsorted | TLC p. 206 | "Note that unlike ls, find does not produce results in sorted order. Its order is determined by the layout of the storage device." |
| `-size` signs mean bigger/smaller/exact | TLC p. 198 | "The leading plus sign indicates that we are looking for files larger than the specified number. A leading minus sign would change the meaning of the string to be smaller than the specified number. Using no sign means "match the value exactly."" |
| The security-audit framing | TLC p. 200 | "what if we needed to determine whether all the files and subdirectories in a directory had secure permissions?" |
| Parentheses must be quoted | TLC p. 200 | "since the parentheses have special meaning to the shell, they must be quoted when using them on the command line to allow them to be passed as arguments to find" |
| Two commands may be clearer | TLC p. 208 | "On a day-to-day basis, we might find it easier to issue two commands, one for the directories and one for the files, rather than this one large compound command, but it's nice to know that we can do it this way." |
| `-delete` needs caution | TLC p. 203 | "Always test the command first by substituting the -print action for -delete to confirm the search results." |
| `-exec` syntax and the semicolon | TLC p. 204 | "Here, command is the name of a command, {} is a symbolic representation of the current pathname, and the semicolon is a required delimiter indicating the end of the command." |
| `+` batches into one execution | TLC p. 205 | "we get the same results, but the system has to execute the ls command only once" |
| xargs builds an argument list | TLC p. 205 | "The xargs command performs an interesting function. It accepts input from standard input and converts it into an argument list for a specified command." |
| Commands have length limits, xargs batches | TLC p. 205 | "When a command line exceeds the maximum length supported by the system, xargs executes the specified command with the maximum number of arguments possible and then repeats this process until standard input is exhausted." |
| Spaces break xargs | TLC p. 206 | "An embedded space will be treated as a delimiter, and the resulting command will interpret each space-separated word as a separate argument." |
| NUL is the safe separator | TLC p. 206 | "find and xargs allow the optional use of a null character as an argument separator" |
| `stat` shows everything about a file | TLC p. 207 | "stat, which is a kind of souped-up version of ls. The stat command reveals all that the system understands about a file and its attributes." |
| `-newer` supports backups | TLC p. 199 | "This is useful when writing shell scripts that perform file backups." |
| AND/OR short-circuit | TLC p. 201 | "In all cases, expr1 will always be performed; however, the operator will determine whether expr2 is performed." |
| Options control search scope | TLC p. 208 | "the options, which are used to control the scope of a find search" |
| `locate` searches a periodic index | HLW PDF p. 34 | "Rather than searching for a file in real time, locate searches an index that the system builds periodically." |
| A stale index misses new files | HLW PDF p. 34 | "Searching with locate is much faster than find, but if the file you're looking for is newer than the index, locate won't find it." |
| Globs must be quoted for find | HLW PDF p. 34 | "The find command accepts special pattern-matching characters such as *, but you must enclose them in single quotes ('*') to protect the special characters from the shell's own globbing feature." |
| Finding a known file is the common need | HLW PDF p. 33 | "It's frustrating when you know that a certain file is in a directory tree somewhere but you just don't know where." |
