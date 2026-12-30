# Users, groups and becoming root

Lesson 14 ended with a refusal: `chown root foo.txt` → `Operation not permitted`. This lesson explains who is allowed to do that, what "root" actually is, and how a shared directory stops being a permission puzzle.

The governing idea is Ward's, and it is worth reading three times: "Unix systems allow for multiple independent users. At the kernel level, users are simply numbers (user IDs), but because it's much easier to remember a name than a number, you'll normally work with usernames (or login names) instead of user IDs. Usernames exist only in user space" (HLW PDF p. 199). The kernel has never heard of `user`, `root` or `karen`. It knows `1001`, `0` and `1002`.

## The three identity files

**`/etc/passwd`** — "The plaintext file /etc/passwd maps usernames to user IDs." (HLW PDF p. 199). Seven colon-separated fields: username, password placeholder, UID, GID, real name (GECOS), home directory, shell.

```console
$ awk -F: 'NR<=2 || $1=="user" {print NR": "$1" uid="$3" gid="$4" home="$6" shell="$7}' /etc/passwd
1: root uid=0 gid=0 home=/root shell=/bin/bash
2: daemon uid=1 gid=1 home=/usr/sbin shell=/usr/sbin/nologin
25: user uid=1001 gid=1001 home=/home/user shell=/bin/bash
```

Three useful facts in two lines. "The superuser (root) always has UID 0 and GID 0" (HLW PDF p. 201) — check with `awk -F: '$3==0 {print $1}' /etc/passwd`, which prints exactly `root`. `daemon` has a home of `/usr/sbin` and a shell of `/usr/sbin/nologin`: "The users that cannot log in are called pseudo-users. Although they can't log in, the system can start processes with their user IDs." (HLW PDF p. 201). And "You can have two entries with the same user ID, but doing this will confuse you… Keep the user ID unique." (HLW PDF p. 200).

The second field is the interesting one. "On most Linux systems, the password is not actually stored in the passwd file, but rather, in the shadow file" (HLW PDF p. 199) — hence the `x`. "A star (*) indicates that the user cannot log in, and if the field is blank (that is, you see two colons in a row, like ::), no password is required to log in. (Beware of blank passwords. You should never have a user without a password.)" (HLW PDF p. 200).

**`/etc/shadow`** — "normally contains user authentication information, including the encrypted passwords and password expiration information that correspond to the users in /etc/passwd" (HLW PDF p. 201). You met its mode last lesson: `-rw-r----- root shadow`, which is why you could not read it. The separation exists so that the world-readable `passwd` does not expose password hashes.

You can still inspect the *policy* fields with privilege:

```console
$ sudo -n useradd -m -s /bin/bash karen
$ sudo -n passwd -S karen
karen L 2026-12-30 0 99999 7 -1
```

`L` means locked — the account exists but has no password, exactly what `useradd` without `passwd` gives you. The remaining numbers are last-change date, minimum age, maximum age, warning period and inactivity (see `man 5 shadow`).

**`/etc/group`** — four fields: name, password (unused), GID, and the *supplementary* member list. "In addition to the users listed here, users with the corresponding group ID in their passwd file entries also belong to the group." (HLW PDF p. 203) — that sentence is the whole subtlety of group membership.

```console
$ id
uid=1001(user) gid=1001(user) groups=1001(user),27(sudo),100(users)
$ groups
user sudo users
$ getent group sudo
sudo:x:27:user
$ getent group users
users:x:100:user
```

Your primary group is `1001(user)` (the GID field of your passwd entry); `sudo` and `users` are supplementary, listed in `/etc/group`. "To see the groups you belong to, run groups." (HLW PDF p. 203). And note the single-member group again — modern distributions "often create a new group for each new user added, with the same name as the user" (HLW PDF p. 203).

## Effective and real identity

Lesson 14 said setuid "changes the effective user ID… to that of the program's owner". Ward explains why that phrasing matters: "every process has more than one user ID" (HLW PDF p. 210), and "Think of the effective user ID as the actor and the real user ID as the owner." (HLW PDF p. 211).

You can watch both on this machine, because it happens to grant passwordless `sudo` (a sandbox convenience, **not** a normal desktop configuration — more on that below). Copy `sleep`, make it setuid root, run it, and ask `ps`:

```console
$ sudo -n cp /bin/sleep /tmp/idt/sl && sudo -n chown root:root /tmp/idt/sl && sudo -n chmod 4755 /tmp/idt/sl
$ ls -l /tmp/idt/sl
-rwsr-xr-x 1 root root 43888 Dec 30 17:53 /tmp/idt/sl
$ /tmp/idt/sl 3 &
$ ps -eo pid,euser,ruser,comm | grep -E ' sl$'
 163937 root     user     sl
```

The process is running as `euser=root` (it can do root things) but `ruser=user` (you started it, and you own it). That is the mechanism `su`, `sudo`, `passwd` and every setuid program share, and the kernel enforces it in exactly three rules:

> "A process running as root (userid 0) can use setuid() to become any other user. A process not running as root has severe restrictions on how it may use setuid(); in most cases, it cannot. Any process can execute a setuid program as long as it has adequate file permissions." (HLW PDF p. 210)

And the warning that follows is the one to internalise: "If you make a copy of the bash shell that is setuid root, any local user can execute it and have complete run of the system. It's really that simple." (HLW PDF p. 212). (The demonstration above used `sleep`, in `/tmp`, and the copy was deleted immediately afterwards — a setuid binary left lying around is a backdoor, even when you made it.)

"User switching has nothing to do with passwords or usernames. Those are strictly user-space concepts" (HLW PDF p. 210), and the other half of that: "the kernel does not know anything about authentication: usernames, passwords, and so on. Practically everything related to authentication happens in user space." (HLW PDF p. 213). The kernel checks numbers; programs check passwords.

## su: become someone else

"From within our own shell session, the su command allows you to assume the identity of another user and either start a new shell session with that user's ID or issue a single command as that user." (TLC p. 92). The syntax is `su [-] [-c command] [user]`, and "If the -l option is included, the resulting shell session is a login shell for the specified user. This means the user's environment is loaded and the working directory is changed to the user's home directory." (TLC p. 92) — "Notice that (strangely) the -l may be abbreviated as -, which is how it is most often used."

```console
$ su -
Password:
[root@linuxbox ~]#
```

The book's transcript, not this machine's: `su` here demands a terminal and a password we do not have. The distinction to remember is in the prompt — `#` for root, `$` for you.

For one command: "su -c 'command'" and "It is important to enclose the command in quotes, as we do not want expansion to occur in our shell but rather in the new shell." (TLC p. 93) — lesson 9's quoting rule deciding *whose* `$PATH` gets expanded.

## sudo: borrow root for one command

"The sudo command is like su in many ways but has some important additional capabilities." (TLC p. 93). The four that matter:

1. **It authenticates with *your* password**, not root's: "the use of sudo does not require access to the superuser's password. Authenticating using sudo requires the user's own password." (TLC p. 93).
2. **It runs one command, not a shell**: "sudo does not start a new shell, nor does it load another user's environment." (TLC p. 93) — so quoting works normally.
3. **It is configurable per user and per command** in `/etc/sudoers`: "the system doesn't let just any user run commands as the superuser; you must configure the privileged users in your /etc/sudoers file" (HLW PDF p. 63).
4. **It logs**: "When you run this command, sudo logs this action with the syslog service under the local2 facility." (HLW PDF p. 63) — which is the answer to su's first disadvantage, "You have no record of system-altering commands." (HLW PDF p. 63).

"To see what privileges are granted by sudo, use the -l option to list them." (TLC p. 93):

```console
$ sudo -n -l
Matching Defaults entries for user on e2b:
    env_reset, mail_badpass, secure_path=/usr/local/sbin\:/usr/local/bin\:/usr/sbin\:/usr/bin\:/sbin\:/bin, use_pty

User user may run the following commands on e2b:
    (ALL : ALL) ALL
    (ALL : ALL) NOPASSWD: ALL
```

Two things to read there. `secure_path` is why `sudo` sometimes cannot find a program your own `PATH` can — it resets `PATH` to a trusted list. `NOPASSWD: ALL` is why every `sudo` in this lesson runs without a password: **this sandbox grants it, a normal desktop does not.** On a real system you would see `(ALL : ALL) ALL` and be prompted. `-n` ("non-interactive") is the right flag in scripts: it fails immediately instead of hanging on a prompt.

Ubuntu's default policy is worth knowing because so many servers use it: "Ubuntu disables logins to the root account (by failing to set a password for the account) and instead uses sudo to grant superuser privileges." (TLC p. 94). Shotts' opinion of the alternative is blunt: users who operated as root exclusively, "since it does away with all those annoying "permission denied" messages… is how you reduce the security of a Linux system to that of a Windows system. Not a good idea." (TLC p. 94).

## chown and chgrp

"The chown command is used to change the owner and group owner of a file or directory. Superuser privileges are required to use this command." (TLC p. 94). The argument forms (TLC Table 9-7, pp. 94–95) are `bob`, `bob:users`, `:admins`, `bob:` — owner, owner and group, group only, owner plus their login group.

```console
$ touch f.txt && ls -l f.txt
-rw-r--r-- 1 user user 0 Dec 30 17:53 f.txt
$ sudo -n chown nobody:users f.txt && ls -l f.txt
-rw-r--r-- 1 nobody users 0 Dec 30 17:53 f.txt
$ echo "status=$?"
status=0
```

Same command, same file, and this time it succeeds — the only difference is the credentials of the process. "In older versions of Unix, the chown command changed only file ownership, not group ownership. For that purpose, a separate command, chgrp, was used." (TLC p. 95); `chgrp` still exists and is what you use when you only want the group.

Shotts also documents the convenience that makes `sudo` bearable: "after the first use of sudo, janet was not prompted for her password. This is because sudo, in most configurations, "trusts" you for several minutes until its timer runs out." (TLC p. 95).

## The shared directory, solved properly

The chapter's worked example is the best thing in it, because every step is a permissions lesson. Two users want a shared music directory. Start with the directory:

```console
$ sudo -n mkdir -p share && sudo -n chown root:users share && sudo -n chmod 2775 share
$ ls -ld share
drwxrwsr-x 2 root users 60 Dec 30 17:53 share
```

`2775` — the leading `2` is the **setgid bit**: "If the setgid bit is set on a directory, newly created files in the directory will be given the group ownership of the directory rather the group ownership of the file's creator." (TLC p. 91). That is the fix for the problem Shotts identifies: "each file and directory created by one member will be set to the primary group of the user rather than the group music." (TLC p. 97).

Watch it work:

```console
$ touch share/mine.txt && mkdir share/mydir && ls -l share
-rw-r--r-- 1 user users  0 Dec 30 17:53 mine.txt
drwxr-sr-x 2 user users 60 Dec 30 17:53 mydir
```

Your primary group is `user`, yet both new objects have group `users` — inherited from the directory. The subdirectory inherited the setgid bit too, so the property propagates down the tree.

The second ingredient is `umask`: with the default `0022`, files arrive `644` and only you can write them, "which prevents group members from writing files belonging to other members of the group" (TLC p. 96). Shotts sets `umask 0002`, and so should every member of a shared group. "The one remaining issue is umask. The necessary setting lasts only until the end of session and must be reset." (TLC p. 97) — hence a line in `~/.bashrc`.

### The sticky bit, demonstrated

A world-writable shared directory has a second problem: anyone can delete anyone's files. The **sticky bit** fixes that: "if applied to a directory, it prevents users from deleting or renaming files unless the user is either the owner of the directory, the owner of the file, or the superuser. This is often used to control access to a shared directory, such as /tmp." (TLC p. 91).

```console
$ sudo -n mkdir -p sticky && sudo -n chmod 1777 sticky && ls -ld sticky
drwxrwxrwt 2 root root 60 Dec 30 17:53 sticky
$ touch sticky/userfile.txt
$ sudo -n -u karen rm sticky/userfile.txt
rm: cannot remove 'sticky/userfile.txt': Operation not permitted
$ echo "status=$?"
status=1
$ sudo -n rm sticky/userfile.txt && echo "root deleted it"
root deleted it
```

A second user (`karen`, created with `useradd` for this demonstration and removed afterwards) cannot delete your file even though the directory is world-writable. Root can. The trailing `t` in `drwxrwxrwt` is the sticky bit — the same `t` you saw on `/tmp` last lesson.

### Reading the special bits in `ls`

| mode | meaning |
| --- | --- |
| `-rwsr-xr-x` | setuid: execute as the owner |
| `-rwxr-sr-x` | setgid on a file: run with the file's group |
| `drwxrwsr-x` | setgid on a directory: new entries inherit the group |
| `drwxrwxrwt` | sticky: only owners may delete |
| `-rwSr--r--` / `drwxr-Sr-x` | the capital letter means the bit is set but `x` is not |

Uppercase `S`/`T` is the detail that catches people: setuid without execute is legal and meaningless.

## passwd, and the policies behind it

"To change your password, just enter the passwd command. You will be prompted for your old password and your new password." (TLC p. 97). And it pushes back: "The passwd command will try to enforce use of "strong" passwords. This means it will refuse to accept passwords that are too short, are too similar to previous passwords, are dictionary words, or are too easily guessed." (TLC p. 98) — with messages like `BAD PASSWORD: it is based on a dictionary word`.

"If you have superuser privileges, you can specify a username as an argument to the passwd command to set the password for another user." (TLC p. 98), which is how an administrator onboards an account. And the mechanism underneath is the setuid bit from the previous page: "The passwd command is an suid-root program, because only the superuser can change the /etc/passwd file." (HLW PDF p. 202).

`passwd` is not the only account tool. Ward's list: `-f` or `chfn` for the real name, `-s` or `chsh` for the shell ("You can change your shell with the chsh command" — HLW PDF p. 35), `adduser`/`userdel` for existence, and `vipw` when editing `/etc/passwd` by hand — "which backs up and locks /etc/passwd while you're editing it as an added precaution." (HLW PDF p. 202). The shell you choose must be listed in `/etc/shells`:

```console
$ cat /etc/shells
# /etc/shells: valid login shells
/bin/sh
/usr/bin/sh
/bin/bash
/usr/bin/bash
/bin/rbash
/usr/bin/rbash
/bin/dash
/usr/bin/dash
$ echo $SHELL
/bin/bash
```

## Why it works

Three layers, and keeping them apart is the point.

**The kernel** compares numbers: the process's effective UID/GID against the file's owner and mode. It knows nothing about names, passwords or `sudo`.

**User space** owns identity: `/etc/passwd` and `/etc/group` map names to numbers, `/etc/shadow` holds the verifiers, and PAM is the plumbing that lets `login`, `su`, `sudo` and `passwd` use them. "To accommodate flexibility in user authentication, in 1995 Sun Microsystems proposed a new standard called Pluggable Authentication Modules (PAM), a system of shared libraries for authentication" (HLW PDF p. 215).

**Setuid binaries** are the bridge: a small, audited set of programs that start as root so they can do the one privileged thing they were written for, and then authenticate the human. `passwd` needs to write `/etc/passwd`; `sudo` needs to check `/etc/sudoers` and switch IDs. Every one of them is a potential hole, which is why the list is short and why "The programs that have setuid permissions" and "What those programs do" are the two things Ward says administrators must be extremely careful about (HLW PDF p. 212).

## When to use what

Use `sudo` for individual privileged commands, always. Use `sudo -i` or `su -` when you genuinely need a root shell for a series of steps, and exit as soon as you are done. Use `-n` in scripts so a missing privilege is a clean failure instead of a hang. Use a shared group plus setgid plus `umask 0002` for collaboration, and the sticky bit for any world-writable directory.

Do not run `chmod -R 777` to fix a permissions problem, do not work as root by default, do not put `NOPASSWD` in `sudoers` for convenience, and do not leave a setuid copy of anything in `/tmp`.

## Limits and failure modes

- **Group membership is cached at login.** Adding a user to a group does not affect their existing shell; they must log out and back in (or use `newgrp`).
- **`sudo` resets `PATH`** via `secure_path`, so `sudo mytool` may fail where `mytool` works.
- **A sudo timestamp lasts minutes** — the "it did not ask for a password" surprise has a security consequence on a shared machine.
- **`/etc/sudoers` syntax errors can lock you out of root**; edit it with `visudo`, never with an editor of your choice.
- **A blank password field means no password**, not "locked" — `*` and `!` are the locked forms.
- **Setuid on scripts is ignored** by Linux; only binaries honour it.
- **`su` without `-`** keeps your environment, which is how people end up running root commands with the wrong `PATH`, `HOME` and `umask`.
- **UID collisions** break ownership silently — the kernel shows the first name that matches.
- **`userdel` without `-r`** leaves the home directory behind, owned by a UID that no longer has a name.

## Connections

- **Lesson 14** is the mode bits; this lesson is the identities they are compared against.
- **Lesson 16** picks up processes, whose `ruid`/`euid` this lesson introduced.
- **Lesson 22** and **lesson 34** are where root privileges are actually needed — services and deploys — and where `sudo -n` belongs.
- **Lesson 38**'s deploy script must never assume it is root; it checks, or it asks once, or it fails clearly.

## Check yourself

1. Why does `/etc/passwd` contain an `x` instead of a password hash?
2. A setuid-root program is running. What does `ps -eo euser,ruser` show, and what does each column mean?
3. `chown nobody:users f.txt` failed for you but worked with `sudo`. What did the kernel compare, and against what?
4. You added a colleague to a group. Why can they still not write to the shared directory until tomorrow?
5. What does the `2` in `chmod 2775 dir` do, and what problem does it solve?

### Answers

1. Hashes live in `/etc/shadow`, which normal users cannot read; `x` marks the move, `*` marks a locked account, and a blank field would mean no password at all.
2. `euser=root`, `ruser=you`: the effective UID is the identity the kernel uses for permission checks (root, because of the setuid bit), the real UID is who launched it and who may signal it.
3. Its effective UID/GID against the file's owner and mode bits; with `sudo` the process's effective UID was 0, which bypasses the ownership check.
4. Their shell's group list was captured at login; group changes apply to new sessions (or after `newgrp`).
5. It sets the setgid bit, so new files and directories in that directory inherit its group instead of the creator's primary group — the thing that makes a shared directory actually shareable.

## Exercises

1. Parse `/etc/passwd` with `awk` to print every pseudo-user (shell ending in `nologin` or `/bin/false`) and count them. How many of the 25 entries are real humans?
2. Use `id` and `getent group` to list every group you belong to and where each membership is recorded (primary vs supplementary).
3. With `sudo`, create a user, set their password with `passwd <user>`, then check `passwd -S` before and after. Delete the user with and without `-r` and compare what is left behind.
4. Build the shared directory: group, `chown :group`, `chmod 2775`, then create files with `umask 0022` and `umask 0002` and compare the modes.
5. Demonstrate the sticky bit with two accounts, then show that root is exempt. Explain in one sentence why `/tmp` needs it.
6. Run `sudo -l`, then explain each line: what `secure_path` changes, and what `NOPASSWD` would mean on a machine you administer.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| The kernel knows only numbers | HLW PDF p. 199 | "At the kernel level, users are simply numbers (user IDs)" |
| Names live in user space | HLW PDF p. 199 | "Usernames exist only in user space" |
| `/etc/passwd` maps names to UIDs | HLW PDF p. 199 | "The plaintext file /etc/passwd maps usernames to user IDs." |
| Passwords moved to shadow | HLW PDF p. 199 | "On most Linux systems, the password is not actually stored in the passwd file, but rather, in the shadow file" |
| `*` means login disabled, blank means no password | HLW PDF p. 200 | "A star (*) indicates that the user cannot log in" |
| UIDs must be unique | HLW PDF p. 200 | "Keep the user ID unique." |
| root is always 0 | HLW PDF p. 201 | "The superuser (root) always has UID 0 and GID 0" |
| Pseudo-users exist but cannot log in | HLW PDF p. 201 | "The users that cannot log in are called pseudo-users." |
| Shadow holds authentication data | HLW PDF p. 201 | "The shadow password file (/etc/shadow) on a Linux system normally contains user authentication information" |
| passwd is setuid root | HLW PDF p. 202 | "The passwd command is an suid-root program, because only the superuser can change the /etc/passwd file." |
| Groups exist to share with some and not others | HLW PDF p. 202 | "Groups in Unix offer a way to share files with certain users but deny access to all others." |
| Supplementary membership counts too | HLW PDF p. 203 | "In addition to the users listed here, users with the corresponding group ID in their passwd file entries also belong to the group." |
| `groups` lists your groups | HLW PDF p. 203 | "To see the groups you belong to, run groups." |
| Per-user groups are the norm | HLW PDF p. 203 | "Linux distributions often create a new group for each new user added, with the same name as the user." |
| Two ways to change a UID | HLW PDF p. 210 | "There are two ways to change a user ID, and the kernel handles both." |
| root may become anyone | HLW PDF p. 210 | "A process running as root (userid 0) can use setuid() to become any other user." |
| Non-root cannot switch freely | HLW PDF p. 210 | "A process not running as root has severe restrictions on how it may use setuid()" |
| Switching is unrelated to passwords | HLW PDF p. 210 | "User switching has nothing to do with passwords or usernames." |
| Processes have several UIDs | HLW PDF p. 210 | "every process has more than one user ID" |
| euid is the actor, ruid the owner | HLW PDF p. 211 | "Think of the effective user ID as the actor and the real user ID as the owner." |
| setuid programs reset both IDs | HLW PDF p. 212 | "These programs do so because there are often unintended side effects and access problems when all of the user IDs do not match." |
| A setuid shell is a backdoor | HLW PDF p. 212 | "If you make a copy of the bash shell that is setuid root, any local user can execute it and have complete run of the system." |
| The kernel does not authenticate | HLW PDF p. 213 | "the kernel does not know anything about authentication" |
| PAM is the authentication framework | HLW PDF p. 215 | "in 1995 Sun Microsystems proposed a new standard called Pluggable Authentication Modules (PAM), a system of shared libraries for authentication" |
| su starts a shell as another user | TLC p. 92 | "The su command is used to start a shell as another user." |
| `-l` gives a login shell | TLC p. 92 | "If the -l option is included, the resulting shell session is a login shell for the specified user." |
| `-l` may be written `-` | TLC p. 92 | "the -l may be abbreviated as -, which is how it is most often used" |
| `su -c` needs quotes | TLC p. 93 | "It is important to enclose the command in quotes, as we do not want expansion to occur in our shell but rather in the new shell." |
| sudo extends su | TLC p. 93 | "The sudo command is like su in many ways but has some important additional capabilities." |
| sudo uses your own password | TLC p. 93 | "the use of sudo does not require access to the superuser's password. Authenticating using sudo requires the user's own password." |
| sudo does not start a shell | TLC p. 93 | "sudo does not start a new shell, nor does it load another user's environment." |
| `sudo -l` lists privileges | TLC p. 93 | "To see what privileges are granted by sudo, use the -l option to list them." |
| Ubuntu disables the root password | TLC p. 94 | "Ubuntu disables logins to the root account (by failing to set a password for the account) and instead uses sudo to grant superuser privileges." |
| Working as root is a mistake | TLC p. 94 | "This is how you reduce the security of a Linux system to that of a Windows system. Not a good idea." |
| chown needs privilege | TLC p. 94 | "The chown command is used to change the owner and group owner of a file or directory. Superuser privileges are required to use this command." |
| chgrp is the older, narrower tool | TLC p. 95 | "In older versions of Unix, the chown command changed only file ownership, not group ownership." |
| sudo caches its authentication | TLC p. 95 | "sudo, in most configurations, "trusts" you for several minutes until its timer runs out." |
| Default umask blocks group writes | TLC p. 96 | "the default umask on this system is 0022, which prevents group members from writing files belonging to other members of the group" |
| setgid fixes group inheritance | TLC p. 97 | "This can be fixed by setting the setgid bit on the directory." |
| umask settings do not persist | TLC p. 97 | "The necessary setting lasts only until the end of session and must be reset." |
| passwd changes your password | TLC p. 97 | "To change your password, just enter the passwd command." |
| passwd enforces strength | TLC p. 98 | "The passwd command will try to enforce use of "strong" passwords." |
| root can set others' passwords | TLC p. 98 | "If you have superuser privileges, you can specify a username as an argument to the passwd command to set the password for another user." |
| setgid on a directory inherits the group | TLC p. 91 | "newly created files in the directory will be given the group ownership of the directory rather the group ownership of the file's creator" |
| sticky restricts deletion | TLC p. 91 | "it prevents users from deleting or renaming files unless the user is either the owner of the directory, the owner of the file, or the superuser" |
| /tmp is the canonical sticky directory | TLC p. 91 | "This is often used to control access to a shared directory, such as /tmp." |
| sudo is configured in sudoers | HLW PDF p. 63 | "the system doesn't let just any user run commands as the superuser; you must configure the privileged users in your /etc/sudoers file" |
| sudo logs what it runs | HLW PDF p. 63 | "When you run this command, sudo logs this action with the syslog service under the local2 facility." |
| su leaves no audit trail | HLW PDF p. 63 | "You have no record of system-altering commands." |
| chsh changes your shell | HLW PDF p. 35 | "You can change your shell with the chsh command" |
| vipw locks and backs up passwd | HLW PDF p. 202 | "which backs up and locks /etc/passwd while you're editing it as an added precaution" |
