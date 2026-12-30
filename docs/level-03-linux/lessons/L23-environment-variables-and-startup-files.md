# Your shell's environment: variables, startup files and dot files

Every command you type runs inside an environment that someone else built. This lesson is about that environment: the variables in it, the files that create it, and the surprising number of ways it can be wrong — including one genuine bug in this image's stock startup files that no amount of reading the manual would have told you about.

## Two kinds of variable

"The shell stores two basic types of data in the environment" (TLC p. 116): "Shell variables are bits of data placed there by bash, and environment variables are everything else." (TLC p. 116). In bash the difference is one word — `export` — and the consequences are large:

```console
$ FOO=bar; echo "$FOO"
bar
$ bash -c 'echo "child sees: [$FOO]"'
child sees: []
$ export FOO
$ bash -c 'echo "after export: [$FOO]"'
after export: [bar]
```

A shell variable lives in this process only. An exported one is copied into the environment block that `exec` passes to every child — which is why "The export command tells the shell to make the contents of PATH available to child processes of this shell." (TLC p. 121), and why a variable that works in your prompt disappears inside the script you launch from it.

The three ways to look are not interchangeable:

```console
$ printenv | wc -l
17
$ set | wc -l
45
$ alias | wc -l
0
```

"The set command will show both the shell and environment variables, while printenv will display only the latter." (TLC p. 116), and "Unlike printenv, its output is courteously sorted in alphabetical order." (TLC p. 117). The 45 − 17 difference is bash's own housekeeping variables (`BASH_VERSION`, `IFS`, `PS2`, `PIPESTATUS`, `RANDOM`, …). "One element of the environment that neither set nor printenv displays is aliases." (TLC p. 117) — hence the third command, which returns nothing here because a non-interactive shell has no aliases to show.

### The variables that matter

Some of them, as they are on this machine:

```console
$ for v in USER HOME SHELL PATH PWD SHLVL LANG TERM PAGER EDITOR; do
>   printf '%-8s=%s\n' "$v" "$(printenv $v)"; done
USER    =user
HOME    =/home/user
SHELL   =/bin/bash
PATH    =/usr/local/bin:/usr/bin:/bin:/usr/local/games:/usr/games
PWD     =/home/user/PYTHON_LIVE
SHLVL   =1
LANG    =
TERM    =
PAGER   =
EDITOR  =
```

Several are empty, and that is information: `TERM` is empty because this shell is not attached to a terminal, and `EDITOR`/`PAGER` are unset because nothing has needed them yet. `SHELL` is your *login* shell from `/etc/passwd` — it does not change if you `exec zsh`, which is why scripts that want "the shell running me" use `$0` and `$BASH_VERSION` instead.

`SHLVL` reports nesting depth: "1" here, still "1" inside a `( … )` subshell (`paren=1`), and "2" in a shell started at the end of a pipeline (`pipe=2`) — though a plain `bash -c` in the same run reported `child=1`, so it is a hint rather than an exact counter. Treat it as the cheap way to notice that you are not the first shell, and that a `cd` you ran may have happened in a child that has already exited.

### A warning the machine gave me

`printenv` on this sandbox also lists a GitHub token and several sandbox-identifying variables, which I have not reproduced above. They are there because **the environment is inherited by every process you start**, and any of those processes — or anything that dumps its own environment into a log, a crash report or a bug tracker — can leak them. That is the real reason "Never set LD_LIBRARY_PATH in a shell startup file" (HLW PDF p. 381) is a rule and not a preference: startup files are the widest-blast-radius place you can put anything.

## PATH: how a name becomes a program

"The most important part of any shell startup file is the command path." (HLW PDF p. 372). When you type `ls`, "it searches a list of directories that are contained in the PATH variable" (TLC p. 120) — in order, left to right. HLW's minimum, in this order, is `/usr/local/bin`, `/usr/bin`, `/bin`, because "This order ensures that you can override standard default programs with site-specific variants located in /usr/local." (HLW PDF p. 372).

This machine's PATH is shorter than the book's and the reason is a two-line test in `/etc/profile`:

```console
$ grep -A5 'id -u' /etc/profile
if [ "$(id -u)" -eq 0 ]; then
  PATH="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
else
  PATH="/usr/local/bin:/usr/bin:/bin:/usr/local/games:/usr/games"
fi
export PATH
```

Root gets the three `sbin` directories; ordinary users do not. That is why lesson 16's `ps`, `mount` and friends were reachable but some system tools in `/sbin` were not: they exist, they are simply not on this user's path. HLW's advice to add `/usr/local/sbin`, `/usr/sbin`, `/sbin` "If you're interested in systems utilities" (HLW PDF p. 372) is exactly this decision, made per distribution.

Two more real details:

```console
$ ls -d ~/bin ~/.local/bin
ls: cannot access '/home/user/bin': No such file or directory
ls: cannot access '/home/user/.local/bin': No such file or directory
$ grep -A2 'HOME/bin' ~/.profile
if [ -d "$HOME/bin" ] ; then
    PATH="$HOME/bin:$PATH"
fi
```

The logic is installed and never fires, because neither directory exists — "PATH is modified to add the directory $HOME/bin to the end of the list." (TLC p. 120) is the older idiom, and "$HOME/bin" / "$HOME/.local/bin" is the modern one: "A newer convention is to place binaries in $HOME/.local/bin." (HLW PDF p. 372). Create the directory and log in again, and your private scripts become commands. This is "an example of parameter expansion" (TLC p. 120) — `PATH=$HOME/bin:$PATH` rebuilds the string with the new directory in front, which is why order matters.

**And the failure mode, which I produced by accident while preparing this lesson.** I set `PATH` without keeping the old value:

```console
$ PATH=/tmp/pathtest/a:/tmp/pathtest/b
$ touch /tmp/pathtest/f22
-bash: touch: command not found
$ mkdir d22
-bash: mkdir: command not found
```

`touch`, `mkdir`, `ls` and `cut` all live in `/usr/bin`, which I had just deleted from the search path. The shell was fine; it had simply lost the ability to find anything. Recovery is the same assignment done properly:

```console
$ export PATH=/usr/local/bin:/usr/bin:/bin
$ ls -ld /tmp/pathtest/f22
```

**The rule: always write `PATH=/new/dir:$PATH`, never `PATH=/new/dir`.**

### Which of two identically named programs wins

```console
$ PATH=/tmp/pathtest/a:/tmp/pathtest/b
$ prog
I am a/prog
$ type -a prog
prog is /tmp/pathtest/a/prog
prog is /tmp/pathtest/b/prog
$ PATH=/tmp/pathtest/b:/tmp/pathtest/a; prog
I am b/prog
```

`type -a` shows every match in order; the first is what runs. Bash also caches the resolved path — `type prog` reports `prog is hashed (/tmp/pathtest/b/prog)` — so after moving or replacing a binary, `hash -r` clears the cache and guarantees the lookup is fresh. Reassigning `PATH` also invalidates the cache, which is why the third command above found the new winner without help.

## Login, non-login, interactive, non-interactive

This is the part everyone gets wrong once. There are two independent distinctions:

- **Interactive or not** — is a human typing, or is this a script?
- **Login or not** — is this the first shell of a session?

"A login shell session" is "one in which we are prompted for our username and password" (TLC p. 118); a non-login shell "typically occurs when we launch a terminal session in the GUI" (TLC p. 118). HLW's test is mechanical: "You can tell if a shell is a login shell by running echo $0" (HLW PDF p. 376) — a leading `-` means login.

```console
$ bash -c 'shopt -q login_shell && echo "login shell: yes"'
$ bash -lc 'shopt -q login_shell && echo "login shell: yes"'
login shell: yes
$ bash -lc 'echo $0'
bash
$ bash -c 'exec -a -bash bash -c "echo \$0"'
-bash
```

The first `-lc` case is instructive: `bash -lc` *is* a login shell (`shopt` confirms) even though `$0` is plain `bash`, because `$0` only gets the dash when the program is *invoked* with that name — which is what `login` and `sshd` do, and what the `exec -a` line above fakes. Trust `shopt -q login_shell` or the `$-` test; do not trust `$0` unless you know how the shell was started.

### What gets read, proved rather than claimed

The book states the rules — "When bash runs as a login shell, it runs /etc/profile." (HLW PDF p. 376), then "running only the first one that it sees" (HLW PDF p. 376) among `.bash_profile`, `.bash_login` and `.profile`; a non-login shell gets "bash runs /etc/bash.bashrc and then runs the" user's `~/.bashrc`. Rather than quote it, here is the experiment. A fake home, four startup files, each printing its own name:

```console
$ H=/tmp/envhome
$ printf 'echo "read .bash_profile"\n' > $H/.bash_profile
$ printf 'echo "read .bash_login"\n'   > $H/.bash_login
$ printf 'echo "read .profile"\n'       > $H/.profile
$ printf 'echo "read .bashrc"\n'        > $H/.bashrc
$ env -i HOME=$H bash -l -c 'true'
read .bashrc
read .profile
read .bash_profile
```

Three files read, in that order. Then remove one at a time:

```console
$ rm $H/.bash_profile; env -i HOME=$H bash -l -c 'true'
read .bashrc
read .profile
read .bash_login
$ rm $H/.bash_login;  env -i HOME=$H bash -l -c 'true'
read .bashrc
read .profile
read .profile
```

1. **`.bash_profile` wins when it exists**, and `.bash_login` is ignored — the "only the first one" rule, observed.
2. **`.profile` is read twice** in the last case. That is not bash being odd; it is this image's `/etc/profile` ending with:

```bash
export PS1='\w $ '
if [ -f ~/.bashrc ]; then source ~/.bashrc; fi; if [ -f ~/.profile ]; then source ~/.profile; fi
```

A site-local line appended to `/etc/profile` sources `~/.bashrc` and `~/.profile` unconditionally — and then bash's *own* login-file logic finds `~/.profile` (because the two higher-priority names are missing) and sources it again. Anything in that file which appends to `PATH` therefore runs twice, and anything that is not idempotent runs twice. This is precisely HLW's warning that "Sometimes the default startup files interact with other files in /etc." (HLW PDF p. 371).

The remaining two cases need no `-l`:

```console
$ env -i HOME=$H TERM=dumb bash -i -c 'true' 2>/dev/null
read .bashrc
$ env -i HOME=$H bash -c 'true'
$
```

Interactive non-login: `~/.bashrc` only. Non-interactive non-login: **nothing at all** — which is why a script cannot rely on your aliases or your `PATH` tweaks, and why "you need to set up your entire environment (path, manual path, and so on) in your .bashrc" (HLW PDF p. 377) if your graphical session never gives you a proper login shell.

### The guard that makes one file serve both

Real `~/.bashrc` files on Debian open with a test, and this machine's is the textbook version:

```bash
case $- in
    *i*) ;;
      *) return;;
esac
```

"checks the shell's $- variable for an i character" (HLW PDF p. 378) — if the shell is not interactive, stop reading this file. `return` inside a *sourced* file leaves the file, not the shell:

```console
$ printf 'case $- in\n *i*) ;;\n *) return;;\nesac\necho reached-the-end\n' > /tmp/envhome3/.bashrc
$ bash -c '. /tmp/envhome3/.bashrc; echo "after source, exit=$?"'
after source, exit=0
```

`reached-the-end` never printed; the shell carried on. That is the difference between `return` and `exit`, and the reason the guard is safe in a file that login shells also source.

Because a non-login shell does not read `.bash_profile` at all, the standard trick is to make one point at the other: either a symlink, or a one-liner `. $HOME/.bashrc` in `.bash_profile`. With no `.bash_profile` on this machine at all, `~/.profile` does the job instead by sourcing `~/.bashrc` itself, and `/etc/profile` does it a third time — belt, braces and a duplicate.

## Editing the environment

"Before making a change to a startup file, ask yourself whether you really should be making that change." (HLW PDF p. 371). When the answer is yes, the book's two goals are "Simplicity. Keep the number of startup files small" (HLW PDF p. 371) and "Readability. Use extensive comments in files so that the users get a good picture of what each part of a file does." (HLW PDF p. 371).

The procedure, from TLC, is unchanged since the 1970s: back up first — "Whenever we edit an important configuration file, it is always a good idea to create a backup copy of the file first." (TLC p. 122) — edit, then activate.

```console
$ cp .bashrc .bashrc.bak
$ nano .bashrc
```

And activation is the step people forget: "The changes we have made to our .bashrc will not take effect until we close our terminal session and start a new one" (TLC p. 125), "we can force bash to reread the modified .bashrc file with the following command" (TLC p. 125) — `. ~/.bashrc` or `source ~/.bashrc`. Demonstrated:

```console
$ env -i HOME=$H TERM=dumb bash -i -c '
>   alias hi; printf "alias hi=\"echo hi there\"\n" >> ~/.bashrc
>   alias hi; . ~/.bashrc; alias hi' 2>&1 | grep -v 'job control'
bash: alias: hi: not found
bash: alias: hi: not found
alias hi='echo hi there'
```

Appending to the file changed nothing; sourcing it changed everything, in the shell you were already in.

TLC's own additions to `.bashrc` are a good starter set, and every line is still valid: `umask 0002`, `export HISTCONTROL=ignoredups`, `export HISTSIZE=1000`, and the aliases `l.` and `ll`. "Shell scripts and bash startup files use a # symbol to begin a comment." (TLC p. 124), and the inverse trick — "a technique called uncommenting, you will activate the aliases" (TLC p. 124) — is why distro `.bashrc` files are full of commented-out examples.

### umask: the environment's default permissions

"A shell's built-in umask (permissions mask) facility sets your default permissions." (HLW PDF p. 375). It is a *mask*: bits set in the mask are removed from new files.

```console
$ umask
0022
$ ( umask 0022; touch f22; mkdir d22 ); ls -ld f22 d22
drwxr-xr-x
-rw-r--r--
$ ( umask 0077; touch f77; mkdir d77 ); ls -ld f77 d77
drwx------
-rw-------
```

Files start at 666 and directories at 777 before the mask is applied — 666 & ~022 = 644, 777 & ~022 = 755; with 077 you get 600 and 700. HLW's two reasonable choices are these exact values: "This mask is the most restrictive permissions mask" (HLW PDF p. 375) for 077, and "This mask gives other users read access to new files and directories." (HLW PDF p. 375) for 022, with the practical warning that daemons running as pseudo-users may be unable to read a 077 tree. TLC's `umask 0002` is the group-sharing variant from lesson 12: it makes new files group-writable, which only works if the group is set correctly.

## Dot files and globs

"These are files and directories whose names begin with a dot" (HLW PDF p. 35): `.bashrc`, `.profile`, `.ssh`, `.local`. "There is nothing special about dot files or directories." (HLW PDF p. 35) — the dot is a convention enforced by `ls` and by the shell's globbing, not by the kernel. Lesson 06's `ls -a` is the only difference between "my home is empty" and "my home has eleven files".

HLW warns that `.*` matches `.` and `..` and suggests `.[^.]*` instead. On this system that warning is **out of date**:

```console
$ echo .*
.bashrc .profile
$ shopt dotglob globskipdots
dotglob         off
globskipdots    on
```

bash 5.2 added `globskipdots`, on by default, which stops `.*` from matching `.` and `..`. The book's `.[^.]*` still works and is still worth knowing, because older shells and other programs do not have the fix.

## What goes in, and what must not

HLW's pitfalls list is worth memorising, because every item is a bug someone shipped: no graphical commands in shell startup files, no `DISPLAY`, no terminal type, no commands that print to standard output (it corrupts `scp`, `ssh` and anything else that parses output), and "Never set LD_LIBRARY_PATH in a shell startup file" (HLW PDF p. 381). "set the DISPLAY environment variable in a shell startup file" is in that list for the same reason: it makes programs try to open windows that are not there.

Sane defaults, per the book: bash as the login shell, `vi`/`emacs`/`nano` as `EDITOR`, and "set the default PAGER environment variable to less" (HLW PDF p. 381). A user can "change his or her shell with the chsh command to suit individual preferences" (HLW PDF p. 380) — and that only changes the `/etc/passwd` field, which is why lesson 15's file matters here.

The prompt is the visible part of all this. `PS1='\u\$ '` uses substitutions: `\u` username, `\h` short hostname, `\w` current directory (`\W` the last component), `\!` history number, `\$` `$` or `#`. "Experienced users tend to avoid long, complicated, useless prompts." (HLW PDF p. 373) and "Take extra care to avoid the > character" (HLW PDF p. 373), which redirects if you paste it. This machine's `/etc/profile` sets `PS1='\w $ '` — the path and nothing else, which is honest about how little a prompt can know.

## Why it works

The environment is a single array of `NAME=value` strings passed through `exec`, and every child gets a copy. Nothing is shared: `export` is just "put this in the copy my children will receive". That single design decision explains every rule in this lesson — why aliases and functions do not survive into a script (they are shell state, not environment), why startup files run once per session instead of once per command (they are ordinary scripts run by the shell at start-up), and why a bad `PATH` is not an error but a silent loss of capability.

Startup files are also the one place where *other people's* choices arrive in your session: `/etc/profile` decides your `PATH` by asking whether you are root, and then a line someone appended decides that your `~/.profile` runs twice.

## When to use what

- Temporary change for one command: `VAR=value command`.
- Change for this session: `export VAR=value` at the prompt.
- Change forever, for you: `~/.bashrc` (interactive) and `~/.profile`/`~/.bash_profile` (login), then `source` it.
- Change for everyone: `/etc/profile` or `/etc/profile.d/*.sh` — with a backup and a comment, and knowing every login will re-run it.
- A private command: `~/bin` or `~/.local/bin`, and make sure the directory exists.
- A complex shortcut: a shell *function* or a script, not an alias.
- A new default permission: `umask` in a startup file, never `chmod` after the fact.

## Limits and failure modes

- **`PATH=/dir` destroys the search path**; always append `:$PATH`.
- **Hashed command locations** survive a binary being replaced; `hash -r` when in doubt.
- **Non-interactive shells read nothing**, so scripts need explicit paths or their own environment.
- **A `.bashrc` guard that returns early hides real errors** — a broken `.bashrc` can look empty.
- **Duplicate sourcing** of `~/.profile` (as above) doubles side effects.
- **`umask` is inherited and sticky**: a program that sets 077 changes only its own children, but a startup file sets it for everything you launch afterwards.
- **`printenv` shows more than you expect**, including secrets other tools put in the environment.
- **`.*` behaviour depends on the bash version**; `globskipdots` is new.
- **Editing `/etc/profile` affects every future login**, including the one you will need to fix it with.

## Connections

- **Lesson 06**'s globbing and `ls -a` are what make dot files invisible.
- **Lesson 12**'s permissions and **lesson 17**'s `umask` arithmetic explain the 644/755 results above.
- **Lesson 15**'s `/etc/passwd` field 7 is `SHELL`; `chsh` edits it.
- **Lesson 21**'s `getty` → `login` → shell chain is exactly where a *login* shell comes from.
- **Lesson 22**'s `TZ`, `PAGER`, `EDITOR` and `systemd`'s own environment handling are the same variables in another layer.
- **Lesson 24**'s scripts inherit all of this, and will be the first place a missing `export` bites.

## Check yourself

1. `FOO=bar` at the prompt, then `bash -c 'echo $FOO'` prints nothing. Why, and what fixes it?
2. Why does `set` print more lines than `printenv`?
3. Your `.bash_profile` says `PATH=$HOME/bin:$PATH` with no `export`. What breaks?
4. You log in and `~/.profile` runs twice. Name two places that could cause it.
5. `umask` is 0022. What are the permissions of a new file and a new directory, and why are they different?
6. Why does `bash -lc 'echo $0'` print `bash` while a real login prints `-bash`?
7. What does `return` do inside `~/.bashrc`, and how is it different from `exit`?

### Answers

1. The variable is a shell variable; only exported ones enter the environment children receive. `export FOO` (or `export FOO=bar`) fixes it.
2. `set` includes bash's shell variables (`IFS`, `PS2`, `RANDOM`, `BASH_VERSION`, …) and functions; `printenv` shows only the exported environment block.
3. The parent shell's `PATH` works in that shell, but `$HOME/bin` is absent from the environment handed to any child, so scripts and programs you launch cannot find your private commands. Add `export PATH`.
4. `/etc/profile` (or a file it sources, e.g. `/etc/profile.d/*.sh`) sourcing `~/.profile` explicitly, plus bash's own login-file logic finding `~/.profile` because `.bash_profile` and `.bash_login` do not exist. A `.bash_profile` that sources `.profile` would be a third.
5. File 644 and directory 755 — the mask is subtracted from 666 and 777 respectively. Directories need `x` to be traversable, which is why they never start from 666.
6. `$0` is the invoked name. `bash -lc` is invoked as `bash`, so it is a login shell (`shopt -q login_shell` says yes) with a plain `$0`; `login`/`sshd` invoke it as `-bash`.
7. `return` leaves the sourced file and lets the shell continue; `exit` ends the shell. In `.bashrc`, `return` is what makes the interactivity guard safe.

## Exercises

1. Reproduce the fake-home experiment: create `/tmp/h1` with `.bashrc`, `.profile`, `.bash_login` and `.bash_profile`, each echoing its name, and run `env -i HOME=/tmp/h1 bash -l -c true`. Then delete them one at a time and predict the output before running.
2. Make `~/bin`, put a script in it that prints `$PATH`, log out and in, and check whether `/etc/profile` or `~/.profile` added it. Which one fired on your system?
3. Set `umask 0077`, create a file, then `umask 0022` and create another. Confirm with `ls -l`. Which of lesson 12's group-sharing scenarios breaks under 077?
4. Break your `PATH` on purpose in a subshell (`PATH=/tmp`), show what stops working, and recover without restarting the shell. Which commands still work, and why?
5. Add `alias ll='ls -l'` to `~/.bashrc`, then test it in a script, in `bash -c`, and after `source ~/.bashrc`. Explain the three results.
6. Find the duplicate-sourcing line in `/etc/profile` on this machine and describe the smallest change that would stop `~/.profile` running twice without breaking `~/.bashrc` being read.
7. Using `printenv`, list five variables whose existence you did not know about. Which of them would be dangerous in a public log?

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Two kinds of data | TLC p. 116 | "The shell stores two basic types of data in the environment" |
| Shell vs environment variables | TLC p. 116 | "Shell variables are bits of data placed there by bash, and environment variables are everything else." |
| set vs printenv | TLC p. 116 | "The set command will show both the shell and environment variables, while printenv will display only the latter." |
| printenv one variable | TLC p. 117 | "The printenv command can also list the value of a specific variable." |
| set output is sorted | TLC p. 117 | "Unlike printenv, its output is courteously sorted in alphabetical order." |
| aliases are separate | TLC p. 117 | "One element of the environment that neither set nor printenv displays is aliases." |
| PATH definition | TLC p. 118 | "A colon-separated list of directories that are searched when you enter the name of a executable program." |
| Startup files define the environment | TLC p. 118 | "When we log on to the system, the bash program starts and reads a series of configuration scripts called startup files" |
| Login shell session | TLC p. 118 | "This is one in which we are prompted for our username and password." |
| Non-login shell session | TLC p. 118 | "This typically occurs when we launch a terminal session in the GUI." |
| Fallback order | TLC p. 119 | "If ~/.bash_profile is not found, bash attempts to read this script." |
| .profile is Debian's default | TLC p. 119 | "This is the default in Debian-based distributions, such as Ubuntu." |
| .bashrc matters most | TLC p. 119 | "The ~/.bashrc file is probably the most important startup file from the ordinary user" |
| Comments | TLC p. 120 | "Lines that begin with a # are comments and are not read by the shell." |
| PATH is searched | TLC p. 120 | "it searches a list of directories that are contained in the PATH variable" |
| $HOME/bin appended | TLC p. 120 | "PATH is modified to add the directory $HOME/bin to the end of the list." |
| Parameter expansion | TLC p. 120 | "This is an example of parameter expansion" |
| export reaches children | TLC p. 121 | "The export command tells the shell to make the contents of PATH available to child processes of this shell." |
| Where to put PATH changes | TLC p. 121 | "As a general rule, to add directories to your PATH or define additional environment variables, place those changes in .bash_profile" |
| Back up before editing | TLC p. 122 | "Whenever we edit an important configuration file, it is always a good idea to create a backup copy of the file first." |
| Editors create files | TLC p. 122 | "the editor will assume that we want to create a new file" |
| ^X notation | TLC p. 123 | "This is a common notation for control characters used by many programs." |
| # comments in startup files | TLC p. 124 | "Shell scripts and bash startup files use a # symbol to begin a comment." |
| Uncommenting | TLC p. 124 | "a technique called uncommenting, you will activate the aliases" |
| Changes need a new session | TLC p. 125 | "The changes we have made to our .bashrc will not take effect until we close our terminal session and start a new one" |
| source rereads | TLC p. 125 | "we can force bash to reread the modified .bashrc file with the following command" |
| Dot files defined | HLW PDF p. 35 | "These are files and directories whose names begin with a dot" |
| Nothing magic about dots | HLW PDF p. 35 | "There is nothing special about dot files or directories." |
| Common dot files | HLW PDF p. 35 | "Common dot files are .bashrc and .login, and there are dot directories, too, such as .ssh." |
| Shell variables hold strings | HLW PDF p. 35 | "The shell can store temporary variables, called shell variables, containing the values of text strings." |
| Dot file name origin | HLW PDF p. 370 | "These are sometimes called dot files because they nearly always start with a dot (.)" |
| Startup files set defaults | HLW PDF p. 370 | "Startup files play an important role at this point, because they set defaults for the shell and other interactive programs." |
| Keep startup files simple | HLW PDF p. 371 | "Simplicity. Keep the number of startup files small" |
| Comment startup files | HLW PDF p. 371 | "Readability. Use extensive comments in files so that the users get a good picture of what each part of a file does." |
| Ask before changing | HLW PDF p. 371 | "Before making a change to a startup file, ask yourself whether you really should be making that change." |
| The prompt is a reason to edit | HLW PDF p. 371 | "You want to change the default prompt." |
| Defaults interact with /etc | HLW PDF p. 371 | "Sometimes the default startup files interact with other files in /etc." |
| Path is the core of the file | HLW PDF p. 372 | "The most important part of any shell startup file is the command path." |
| Order gives /usr/local priority | HLW PDF p. 372 | "This order ensures that you can override standard default programs with site-specific variants located in /usr/local." |
| Symlinks in /usr/local/bin | HLW PDF p. 372 | "A cheap way to accommodate separate installation directories is to use symbolic links in /usr/local/bin." |
| ~/.local/bin convention | HLW PDF p. 372 | "A newer convention is to place binaries in $HOME/.local/bin." |
| Dot in PATH is risky | HLW PDF p. 373 | "You should never put a dot at the front of the path." |
| Never dot at the front | HLW PDF p. 373 | "You should never put a dot at the front of the path." |
| MANPATH is derived | HLW PDF p. 373 | "The traditional manual page path was determined by the MANPATH environment variable" |
| Avoid baroque prompts | HLW PDF p. 373 | "Experienced users tend to avoid long, complicated, useless prompts." |
| Avoid > in the prompt | HLW PDF p. 373 | "Take extra care to avoid the > character" |
| \u is the username | HLW PDF p. 374 | "The \u is a substitution for the current username" |
| Aliases substitute text | HLW PDF p. 374 | "a shell feature that substitutes one string for another before executing a command" |
| Aliases do not travel | HLW PDF p. 374 | "They are frowned upon in subshells and noninteractive shells; they do not work in other shells." |
| umask sets defaults | HLW PDF p. 375 | "sets your default permissions" |
| 077 is restrictive | HLW PDF p. 375 | "This mask is the most restrictive permissions mask" |
| 022 shares read access | HLW PDF p. 375 | "This mask gives other users read access to new files and directories." |
| Detecting a login shell | HLW PDF p. 376 | "You can tell if a shell is a login shell by running echo $0" |
| Login reads /etc/profile | HLW PDF p. 376 | "When bash runs as a login shell, it runs /etc/profile." |
| Only the first user file | HLW PDF p. 376 | "running only the first one that it sees" |
| Terminals start non-login shells | HLW PDF p. 376 | "Windowing system terminal programs (xterm, GNOME Terminal, and so on) start non-login shells unless you specifically ask for a login shell." |
| Display managers keep the model | HLW PDF p. 377 | "Most of these start with one noninteractive login shell in order to preserve the login versus non-login model described above." |
| Put everything in .bashrc if needed | HLW PDF p. 377 | "you need to set up your entire environment (path, manual path, and so on) in your .bashrc" |
| Testing for interactive shells | HLW PDF p. 378 | "you want to define different actions for login and non-login shells" |
| Default umask in the example | HLW PDF p. 378 | "By default, give other users read-only access to most new files." |
| tcsh startup file | HLW PDF p. 378 | "Upon startup, tcsh looks for a .tcshrc file." |
| bash is the default shell | HLW PDF p. 380 | "The default shell for any new user on a Linux system should be bash because:" |
| chsh changes the login shell | HLW PDF p. 380 | "A user can change his or her shell with the chsh command to suit individual preferences." |
| PAGER should be less | HLW PDF p. 381 | "set the default PAGER environment variable to less" |
| Never set LD_LIBRARY_PATH | HLW PDF p. 381 | "Never set LD_LIBRARY_PATH in a shell startup file" |
| Keep GUI files simple | HLW PDF p. 381 | "The same tenet of keeping things simple in shell startup files" |
