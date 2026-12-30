# Permissions: mode bits, chmod, umask, special bits

Lesson 13's security audit tested for `0600` and `0700` and found 2702 files that failed. This lesson explains what those numbers are, why they are what they are, and what the kernel does with them.

The motivation is historical and still current: Unix was built so that "The computer would support many users at the same time. To make this practical, a method had to be devised to protect the users from each other." (TLC p. 82). "After all, the actions of one user could not be allowed to crash the computer, nor could one user interfere with the files belonging to another user." (TLC p. 82).

Every file on this machine is subject to that protection, including you reading `/etc/shadow`:

```console
$ ls -l /etc/shadow
-rw-r----- 1 root shadow 635 Jun 15  2026 /etc/shadow
$ cat /etc/shadow
cat: /etc/shadow: Permission denied
```

`root` can read and write it; members of the `shadow` group can read it; **you** are neither, so you get nothing. That is the whole system: three audiences, three sets of bits, one kernel check.

## Who you are

Access is decided against your identity, so start there.

```console
$ id
uid=1001(user) gid=1001(user) groups=1001(user),27(sudo),100(users)
```

"When user accounts are created, users are assigned a number called a user ID (uid)" (TLC p. 82) — a number, mapped to a name for humans. "The user is assigned a group ID (gid) and may belong to additional groups." (TLC p. 83).

"User accounts are defined in the /etc/passwd file, and groups are defined in the /etc/group file." (TLC p. 83) — "For each user account, the /etc/passwd file defines the user (login) name, uid, gid, account's real name, home directory, and login shell."

```console
$ wc -l < /etc/passwd
25
$ ls -l /etc/passwd /etc/group
-rw-r--r-- 1 root root 1207 Jun 15  2026 /etc/passwd
-rw-r--r-- 1 root root  541 Jun 15  2026 /etc/group
```

Twenty-five accounts on a machine with one human — the rest are system users, and the next lesson shows them working. Note the mode on both: `644`, world-readable. "While many Unix-like systems assign regular users to a common group such as users, modern Linux practice is to create a unique, single-member group with the same name as the user." (TLC p. 83) — which is why your gid is `1001(user)`, identical to your uid's name.

## Reading a mode: ten characters

`ls -l` prints a ten-character attribute string, and Ward's decomposition is the clearest: "There are four parts to the mode… The first character of the mode is the file type." (HLW PDF p. 51). "The rest of a file's mode contains the permissions, which break down into three sets: user, group, and other, in that order." (HLW PDF p. 51).

```
-  rw-  r--  r--
│   │    │    └── other (world)
│   │    └─────── group
│   └──────────── user (owner)
└──────────────── file type
```

The file-type letters (TLC Table 9-1, p. 84): `-` regular file, `d` directory, `l` symbolic link, `c` character device, `b` block device. For a symlink, "the remaining file attributes are always rwxrwxrwx and are dummy values. The real file attributes are those of the file the symbolic link points to."

Each permission letter (TLC Table 9-2, p. 84), and the difference between files and directories is the part people get wrong:

| | on a **file** | on a **directory** |
| --- | --- | --- |
| `r` | open and read it | list its contents (with `x`) |
| `w` | write to or truncate it — **not** rename or delete it | create, delete, rename entries (with `x`) |
| `x` | run it as a program | enter it, e.g. `cd` |

"The ability to delete or rename files is determined by directory attributes." (TLC p. 84) — that single sentence explains why you can delete a file you cannot read, and why a read-only file in a writable directory is not protected at all.

Ward compresses the common cases into a memorisation table (HLW PDF p. 53): `644` files, `600` private files, `755` directories and programs, `700` private directories, `711` directories you can enter but not list.

## What the bits actually do: four experiments

The letters are less intuitive than the behaviour, so here are four directories with one file in each, at four different modes.

**755** — normal:

```console
$ mkdir permtest && echo hello > permtest/known.txt && chmod 755 permtest
$ ls permtest
known.txt
```

**444** — readable, not enterable:

```console
$ chmod 444 permtest
$ ls permtest
known.txt
$ ls -l permtest
ls: cannot access 'permtest/known.txt': Permission denied
total 0
-????????? ? ? ? ?            ? known.txt
$ cat permtest/known.txt
cat: permtest/known.txt: Permission denied
```

This is the case the book's table simplifies. With `r` and no `x`, `ls` can read the directory's list of *names* — so a bare `ls` succeeds — but every `stat` on an entry fails, so `ls -l` shows `?????????`, and `cat` cannot traverse into the directory at all. Read the table as "listing works *if* x is also set" for the useful sense of listing.

**111** — enterable, not listable:

```console
$ chmod 111 permtest
$ ls permtest
ls: cannot open directory 'permtest': Permission denied
$ cat permtest/known.txt
hello
$ cd permtest && pwd && cd ..
/tmp/pm/permtest
```

You cannot discover the names, but a name you already know works perfectly. This is exactly the mode you want for a directory whose contents are fetched by a known path, and exactly the mode that makes `ls` useless.

**555** — enterable and listable, not writable:

```console
$ chmod 555 permtest
$ ls permtest
known.txt
$ mkdir permtest/new
mkdir: cannot create directory 'permtest/new': Permission denied
```

**777** — everything, which is why nobody should.

```console
$ chmod 777 permtest && mkdir permtest/new && echo created
created
```

The relevant `w` is on the *directory*, not on `known.txt`: creating or deleting an entry modifies the directory, and that is what the directory's write bit controls.

## File permissions and the execute bit

For files the rules are simpler, but `x` has one wrinkle:

```console
$ echo 'echo hi' > script.sh && chmod 644 script.sh && ./script.sh
/bin/bash: line 8: ./script.sh: Permission denied
$ echo "status=$?"
status=126
$ chmod 755 script.sh && ./script.sh
hi
```

126 is "found but not executable", and it is distinct from 127 ("not found") — a useful signal when diagnosing scripts. And a script needs `r` as well as `x`: "Program files written in scripting languages must also be set as readable to be executed." (TLC p. 84).

```console
$ chmod 111 script.sh && ./script.sh
/bin/bash: ./script.sh: Permission denied
```

The file is executable and the kernel hands it to bash, which then cannot read it. A compiled binary with mode `111` runs fine, because the kernel loads it directly; an interpreted script does not.

## chmod: octal

"With octal notation, we use octal numbers to set the pattern of desired permissions. Because each digit in an octal number represents three binary digits, this maps nicely to the scheme used to store the file mode." (TLC p. 85).

| octal | binary | mode | | octal | binary | mode |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 000 | `---` | | 4 | 100 | `r--` |
| 1 | 001 | `--x` | | 5 | 101 | `r-x` |
| 2 | 010 | `-w-` | | 6 | 110 | `rw-` |
| 3 | 011 | `-wx` | | 7 | 111 | `rwx` |

(TLC Table 9-4, p. 87.) "By using three octal digits, we can set the file mode for the owner, group owner, and world." You will use five digits' worth of values: "7 (rwx), 6 (rw-), 5 (r-x), 4 (r--), and 0 (---)."

```console
$ > foo.txt && ls -l foo.txt
-rw-r--r-- 1 user user 0 Dec 30 17:35 foo.txt
$ chmod 600 foo.txt && ls -l foo.txt
-rw------- 1 user user 0 Dec 30 17:35 foo.txt
$ chmod 755 foo.txt && ls -l foo.txt
-rwxr-xr-x 1 user user 0 Dec 30 17:35 foo.txt
```

Ward calls this "an absolute change because it sets all permission bits at once" (HLW PDF p. 53) — absolute is the right word, and the reason `chmod 644` on a directory is a classic accident: it *removes* the execute bits that let anyone enter it.

## chmod: symbolic

"Symbolic notation is divided into three parts. Who the change will affect; Which operation will be performed; What permission will be set." (TLC p. 87). Who: `u` owner, `g` group, `o` others/world, `a` all (TLC Table 9-5, p. 87). Operation: `+` add, `-` remove, `=` set exactly.

```console
$ chmod go-r foo.txt && ls -l foo.txt
-rwx--x--x 1 user user 0 Dec 30 17:35 foo.txt
$ chmod u+x,go=rx foo.txt && ls -l foo.txt
-rwxr-xr-x 1 user user 0 Dec 30 17:35 foo.txt
```

"Symbolic notation does offer the advantage of allowing you to set a single attribute without disturbing any of the others." (TLC p. 88) — which is the reason to prefer it in a script that may run twice: `chmod +x` is idempotent, `chmod 755` is not.

One caution from the book that later bites in deployments: "a word of caution regarding the --recursive option: it acts on both files and directories, so it's not as useful as we would hope because we rarely want files and directories to have the same permissions." (TLC p. 88). `chmod -R 755` on a tree gives every file an execute bit it does not need.

## umask: where permissions come from

New files are not created with the mode you asked for; they are created with the mode the program requests *minus* your mask. "The umask command controls the default permissions given to a file when it is created. It uses octal notation to express a mask of bits to be removed from a file's mode attributes." (TLC p. 89).

The arithmetic, from the book (TLC p. 90): requested mode minus mask, bitwise, where a 1 in the mask removes the corresponding attribute.

| umask | file created (666 − mask) | directory created (777 − mask) |
| --- | --- | --- |
| `0000` | `666` `-rw-rw-rw-` | `777` `drwxrwxrwx` |
| `0022` | `644` `-rw-r--r--` | `755` `drwxr-xr-x` |
| `0027` | `640` `-rw-r-----` | `750` `drwxr-x---` |
| `0077` | `600` `-rw-------` | `700` `drwx------` |

All four rows are real output from this machine, from `for m in 0000 0022 0027 0077; do umask $m; > t.txt; stat -c '%a %A' t.txt; done`. Note the file column starts at **666**, not 777: files are never created executable, so `umask` cannot add what was never requested.

```console
$ umask
0022
$ > foo.txt && ls -l foo.txt
-rw-r--r-- 1 user user 0 Dec 30 17:35 foo.txt
```

Ward's advice is blunt and correct: "use umask 022 if you want everyone to be able to see all of the files and directories that you create, and use umask 077 if you don't." (HLW PDF p. 54). And, as he notes, put it in a startup file to make it stick across sessions.

Two things `umask` does not do: it does not change existing files, and it does not survive a new shell unless exported/set in a profile. That is why "it worked in my terminal" is a common deployment surprise.

## Special bits: setuid, and a preview of the rest

"Though we usually see an octal permission mask expressed as a three-digit number, it is more technically correct to express it in four digits." (TLC p. 90) — because there are three more bits above the permissions.

"The first of these is the setuid bit (octal 4000). When applied to an executable file, it changes the effective user ID from that of the real user (the user actually running the program) to that of the program's owner." (TLC p. 90). Ward describes the effect from the user's side: "when you execute the program, it runs as though the file owner is the user instead of you. Many programs use this setuid bit to run as root in order to get the privileges they need to change system files. One example is the passwd program, which needs to change the /etc/passwd file." (HLW PDF p. 52).

You can set it on a file you own and watch the mode string change:

```console
$ cp /bin/true myprog && chmod 4755 myprog && ls -l myprog
-rwsr-xr-x 1 user user 35664 Dec 30 17:35 myprog
$ stat -c '%a %A' myprog
4755 -rwsr-xr-x
```

The `s` replaces the owner's `x` — exactly the case Ward warned about ("Some executable files have an s in the user permissions listing instead of an x"), and it means nothing at all here, because the file's owner is you. Setuid matters when the owner is root: it is the mechanism behind `passwd`, `sudo` and `ping`, and the reason "the number of setuid programs must be held to an absolute minimum" (TLC p. 90).

Setgid (2000) and the sticky bit (1000) appear in the next lesson's pages. You can already see one of them at work on this machine, because every directory listing of `/tmp` shows it:

```console
$ ls -ld /tmp
drwxrwxrwt 1091 root root 28672 Dec 30 17:35 /tmp
```

That trailing `t` is the sticky bit: world-writable, but only the file's owner (or root) may delete a file in it. Lesson 15 covers the pair properly; for now, recognise `s`, `S`, `t`, `T` in a mode string as "one of the four-digit bits", and read position to know which.

## chown, chgrp, and what you cannot do

"The chown command is used to change the owner of a file or directory", and it needs privilege you do not have:

```console
$ chown root foo.txt
chown: changing ownership of 'foo.txt': Operation not permitted
$ echo "status=$?"
status=1
```

Handing files to another user is an administrative act, by design — otherwise anyone could give away a file with setuid on it. Like `su` and `sudo`, `chown`/`chgrp`/`passwd` are lesson 15's territory; they are listed here because they belong to the same mental model: **who you are, what you own, and what the kernel checks.**

## Why it works

Every file has an owner uid and a group gid. Every process has a uid, a gid and a set of supplementary groups. When a process opens a file, the kernel walks the path, and at each step compares the process's credentials against that directory's mode bits — owner bits first, then group (including supplementary groups), then other, taking the *first* match and ignoring the rest. That is why adding `g+w` to a file owned by you changes nothing for you: your access is decided by the owner bits alone.

The order explains the two most common misconceptions. Permissions are not cumulative — the groups do not add up; the first matching class decides. And deleting a file is a write operation on its *directory*, not on the file, which is why `chmod 444 file` does not protect it.

## When to use what

`chmod 600` for private files (keys, tokens, `~/.ssh`), `644` for documents and config that others should read, `700`/`755` for directories depending on whether others may enter, `+x` for scripts in a repository where the rest of the mode is set by umask, and `umask 077` on any machine that generates secrets.

Do not `chmod -R 777` to "make it work" — it makes everything work for everyone, including the thing you did not think about. Do not `chmod -R 755` on a tree of data files. Do not rely on file permissions inside a directory others can write to, and do not use permissions as a substitute for not putting secrets on a shared box.

## Limits and failure modes

- **root bypasses the checks** (except for execute, which still needs one `x` bit set).
- **`r` without `x` on a directory** lets names be listed but not accessed — the `?????????` output above.
- **`x` without `r` on a directory** lets known names be used but hides the list.
- **`w` on a file does not permit deletion**; the directory's `w` does.
- **Octal is absolute** and wipes bits you did not mention; symbolic is relative and composable.
- **`umask` affects only new objects**, and only for the process that sets it.
- **Scripts need `r` *and* `x`**; binaries need only `x`.
- **Symlink modes are meaningless** — change the target.
- **Mount options can override everything** (`nosuid`, `noexec`, `ro`), which is why a setuid binary on a `nosuid` mount does nothing.
- **ACLs and SELinux/AppArmor** sit beyond the nine bits; `ls -Z`, `getfacl` and `setfacl` are the tools when bits are not enough.

## Connections

- **Lesson 4** read the mode as data; this lesson explains what it *means*.
- **Lesson 13** tested for `0600`/`0700`; the 2702 failures are `umask 0022` doing its job.
- **Lesson 15** is users, groups, `su`, `sudo`, setgid and sticky — the rest of this chapter.
- **Lesson 16** introduces processes, whose uid/gid is what the kernel actually compares.
- **Lesson 34** and **lesson 38** care about `umask` and modes in deploys, where a wrong `644` on a key is a real incident.

## Check yourself

1. `ls permtest` succeeds on a `444` directory but `cat permtest/known.txt` fails. Why?
2. What does `umask 0027` do to a new file, and why is the file not `777` minus the mask?
3. `chmod 644 dir` — what breaks, and why is that worse than `chmod go-r dir`?
4. You own a file with mode `600` in a directory with mode `777`. Can someone else delete it?
5. What does the `s` in `-rwsr-xr-x` change, and why does it matter only if the owner is root?

### Answers

1. `r` lets the directory's list of names be read; `x` is required to traverse into it and `stat`/open the entries.
2. It creates files as `640` (`-rw-r-----`): the base for files is `666`, not `777`, because files are never created executable.
3. It removes all execute bits, so nobody (not even you) can enter the directory or open a file inside it — whereas `go-r` only removes the group/other read bit and leaves traversal intact.
4. Yes — deletion is controlled by the directory's write bit, which is set for everyone.
5. It makes the process run with the file owner's effective uid instead of the caller's; if the owner is not privileged, that changes nothing.

## Exercises

1. Reproduce the four directory modes (`755`, `444`, `111`, `555`) and record for each whether `ls`, `ls -l`, `cat`, `cd` and `mkdir` succeed. Build a table.
2. Write the umask table from scratch: for `0000`, `0022`, `0027`, `0077`, create a file and a directory and compare `stat -c '%a'` against your prediction.
3. Set `umask 077`, create a file, then `chmod 644` it and explain why the umask did not prevent that.
4. Copy `/bin/true`, set `4755`, and explain the mode string. Then set `2755` and `1755` and explain the `s`, `s`, `t` positions.
5. Find every setuid file on the system with `find / -perm -4000 -type f 2>/dev/null` (lesson 13) and describe what each one does.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Multiuser systems needed protection between users | TLC p. 82 | "The computer would support many users at the same time." |
| Users must not interfere with each other | TLC p. 82 | "After all, the actions of one user could not be allowed to crash the computer, nor could one user interfere with the files belonging to another user." |
| Users are identified by a numeric uid | TLC p. 82 | "When user accounts are created, users are assigned a number called a user ID (uid)" |
| Users get a gid and may join more groups | TLC p. 83 | "The user is assigned a group ID (gid) and may belong to additional groups." |
| Accounts live in /etc/passwd, groups in /etc/group | TLC p. 83 | "User accounts are defined in the /etc/passwd file, and groups are defined in the /etc/group file." |
| passwd records six fields | TLC p. 83 | "For each user account, the /etc/passwd file defines the user (login) name, uid, gid, account's real name, home directory, and login shell." |
| Single-member groups are the modern default | TLC p. 83 | "modern Linux practice is to create a unique, single-member group with the same name as the user" |
| Mode has type plus three permission sets | HLW PDF p. 51 | "The first character of the mode is the file type." |
| The sets are user, group, other | HLW PDF p. 51 | "The rest of a file's mode contains the permissions, which break down into three sets: user, group, and other, in that order." |
| Symlink modes are dummy values | TLC p. 84 | "with symbolic links, the remaining file attributes are always rwxrwxrwx and are dummy values" |
| Delete/rename is a directory permission | TLC p. 84 | "The ability to delete or rename files is determined by directory attributes." |
| Scripts must be readable to run | TLC p. 84 | "Program files written in scripting languages must also be set as readable to be executed." |
| Octal maps three bits per digit | TLC p. 85 | "Because each digit in an octal number represents three binary digits, this maps nicely to the scheme used to store the file mode." |
| Three digits cover owner, group, world | TLC p. 87 | "By using three octal digits, we can set the file mode for the owner, group owner, and world." |
| Five values cover daily use | TLC p. 87 | "you will usually have to use only a few common ones: 7 (rwx), 6 (rw-), 5 (r-x), 4 (r--), and 0 (---)" |
| Symbolic notation has three parts | TLC p. 87 | "Symbolic notation is divided into three parts." |
| `u` is the owner | TLC p. 87 | "Short for "user" but means the file or directory owner." |
| Symbolic changes one attribute at a time | TLC p. 88 | "Symbolic notation does offer the advantage of allowing you to set a single attribute without disturbing any of the others." |
| `-R` is a trap for mixed trees | TLC p. 88 | "it acts on both files and directories, so it's not as useful as we would hope because we rarely want files and directories to have the same permissions" |
| umask removes bits from the requested mode | TLC p. 89 | "The umask command controls the default permissions given to a file when it is created." |
| A 1 in the mask unsets an attribute | TLC p. 90 | "Everywhere a 1 appears in the binary value of the mask, an attribute is unset." |
| Use 022 or 077 | HLW PDF p. 54 | "use umask 022 if you want everyone to be able to see all of the files and directories that you create, and use umask 077 if you don't" |
| Four digits express the special bits | TLC p. 90 | "it is more technically correct to express it in four digits" |
| setuid changes the effective uid | TLC p. 90 | "When applied to an executable file, it changes the effective user ID from that of the real user (the user actually running the program) to that of the program's owner." |
| Keep setuid programs rare | TLC p. 90 | "the number of setuid programs must be held to an absolute minimum" |
| `s` appears in place of `x` | HLW PDF p. 52 | "Some executable files have an s in the user permissions listing instead of an x." |
| passwd is setuid root | HLW PDF p. 52 | "One example is the passwd program, which needs to change the /etc/passwd file." |
| Numbers are absolute changes | HLW PDF p. 53 | "This is called an absolute change because it sets all permission bits at once." |
| Common modes table | HLW PDF p. 53 | "644 user: read/write; group, other: read files" |
| Directories need `x` to be entered | HLW PDF p. 53 | "you can only access a file in a directory if the directory is executable" |
