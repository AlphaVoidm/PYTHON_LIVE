# Commands are programs: types, help, aliases, history, editing

Lesson 1 established that most of what you type is the name of a program the shell finds on `PATH`. This lesson makes that concrete — what the shell thinks a word *is*, how it finds it, how you get documentation for each kind, and the two features that turn typing into an interface: aliases and history.

It is also the lesson where a book's assumptions visibly break. Shotts spends five pages on `man`, `apropos`, `whatis` and `info`; on the machine running this course, **none of those four programs exists**. That is not a reason to skip them — they are on every full distribution, and you will meet them — but it is a reason to be precise about what is book, what is machine, and what you can do instead.

## A command is one of four things

"A command can be one of four different things." (TLC p. 40), and the list is worth memorising because each kind has its own documentation, its own precedence, and its own failure modes:

1. **An executable program** — a file in `/usr/bin`, `/bin`, `/usr/local/bin`, compiled or a script.
2. **A shell builtin** — "bash supports a number of commands internally called shell builtins." (TLC p. 40); `cd` is the archetype.
3. **A shell function** — "miniature shell scripts incorporated into the environment", written in lessons 26.
4. **An alias** — "commands that we can define ourselves, built from other commands." (TLC p. 40).

The shell resolves a word through that list in order: aliases first, then functions, then builtins, then a `PATH` search. Everything odd about "why did my alias not apply" follows from that ordering.

## Finding out which one you have: `type`

"The type command is a shell builtin that displays the kind of command the shell will execute, given a particular command name." (TLC p. 40). `type -a` asks the harder question — *everything* by that name, in resolution order:

```console
$ type -a ls
ls is /usr/bin/ls
ls is /bin/ls
$ type -t ls
file
$ type -a cd
cd is a shell builtin
```

`ls` is a program, twice over (`/bin` is a symlink to `/usr/bin` here, lesson 3). `cd` is a builtin — and it has to be: a child process cannot change its parent's working directory, so `cd` must run *inside* the shell (lesson 2's process model again).

`which` is the older, narrower tool: "To determine the exact location of a given executable, the which command is used." (TLC p. 41), and crucially "which works only for executable programs, not builtins or aliases that are substitutes for actual executable programs." (TLC p. 41). Ask it about `cd` and you get "a fancy way of saying "command not found."" (TLC p. 41).

`command -v` is the POSIX-portable question "how would the shell run this?", and its exit status is usable in a script:

```console
$ command -v ls bash
/usr/bin/ls
/usr/bin/bash
$ command -v nosuchcmd
$ echo $?
1
```

Three tools, three scopes: `type -a` for understanding, `which` for programs only, `command -v` for scripts that need an answer they can test.

## `PATH`: how the shell finds a program

Ward's definition is the one to keep: "PATH is a special environment variable that contains the command path (or path for short)." (HLW PDF p. 36). "A command path is a list of system directories that the shell searches when trying to locate a command", the components are separated by colons — "the path components are separated by colons (:)" (HLW PDF p. 36) — and the ordering rule decides everything: "If programs with the same name appear in several directories in the path, the shell runs the first matching program." (HLW PDF p. 36).

```console
$ echo "$PATH" | tr ':' '\n'
/usr/local/bin
/usr/bin
/bin
/usr/local/games
/usr/games
```

Now the rule, demonstrated. A three-line script named `ls` placed in an earlier directory takes over the name entirely:

```console
$ cat /tmp/fake/ls
#!/bin/sh
echo "FAKE ls reporting for duty"
$ PATH=/tmp/fake:$PATH ls
FAKE ls reporting for duty
$ PATH=/tmp/fake:$PATH type -a ls
ls is /tmp/fake/ls
ls is /usr/bin/ls
ls is /bin/ls
$ PATH=/tmp/fake:$PATH which ls
/tmp/fake/ls
```

This is simultaneously how virtualenvs, `pyenv`, `nvm` and every "activate" script work, and why `PATH` order is a security boundary — a directory you can write to, earlier in `PATH`, is a place to plant a command someone else will run.

Prepending and appending are one line each: `PATH=dir:$PATH` searches `dir` first, `PATH=$PATH:dir` last. Ward's warning is worth quoting in full because the mistake is common: "Be careful when modifying the path because you can accidentally wipe out your entire path if you mistype $PATH." (HLW PDF p. 37) — the damage is per-shell, so a new terminal fixes it, but the same typo in a startup file survives logins (lesson 23).

## Documentation, in four places

Shotts' tour moves from the narrowest to the widest tool. What follows keeps his order, and marks where this machine has nothing to run.

**Builtins: `help`.** "bash has a built-in help facility available for each of the shell builtins." (TLC p. 41).

```console
$ help cd | head -2
cd: cd [-L|[-P [-e]] [-@]] [dir]
    Change the shell working directory.
```

`help` is itself a builtin and only knows builtins; `help ls` says so.

**Programs: `--help`.** "Many executable programs support a --help option that displays a description of the command's supported syntax and options." (TLC p. 42).

```console
$ ls --help | head -3
Usage: ls [OPTION]... [FILE]...
List information about the FILEs (the current directory by default).
Sort entries alphabetically if none of -cftuvSUX nor --sort is specified.
```

The bracket notation is standard and Shotts defines it: "When square brackets appear in the description of a command's syntax, they indicate optional items." (TLC p. 42). Ward's practical note points at the same tool: "If you're just looking for a certain option for a command, try entering a command name followed by --help or -h" (HLW PDF p. 42).

**Man pages.** Shotts introduces them as the formal documentation of a command, and describes the shape: "Man pages vary somewhat in format but generally contain the following:" (TLC p. 43) — a title, a synopsis, a description, and the options. The format is a reference, not a tutorial — "Man pages, however, do not usually include examples and are intended as a reference, not a tutorial." (TLC p. 43) — and it is displayed through a pager: "On most Linux systems, man uses less to display the manual page, so all of the familiar less commands work while displaying the page." (TLC p. 43).

The numbering is the part that repays memorising, because the same word can mean different things. "Manual pages are referenced by numbered sections." (HLW PDF p. 41) — 1 user commands, 2 system calls, 3 library interfaces, 4 devices, 5 file formats, 7 miscellaneous conventions, 8 administration. Which is why `man 5 passwd` is the *file format* and `man 1 passwd` is the *command*: "Without specifying a section number, we will always get the first instance of a match, probably in section 1." (TLC p. 43), and "man displays the first manual page that it finds when matching a particular search term" (HLW PDF p. 42).

**Search:** `apropos` and `whatis`. "It is also possible to search the list of man pages for possible matches based on a search term." (TLC p. 44); "The whatis program displays the name and a one-line description of a man page matching a specified keyword." (TLC p. 44), and "the man command with the -k option performs the same function as apropos" (TLC p. 44). **`info`** is GNU's alternative, and "Info pages are hyperlinked much like web pages." (TLC p. 45). Shotts also points at plain files: "Many software packages installed on your system have documentation files residing in the /usr/share/doc directory." (TLC p. 46) — text you can `less`, which is the one form that always works.

**And now the machine.** None of the four readers is installed here:

```console
$ man ls
/bin/bash: line 1: man: command not found
$ command -v man apropos whatis info
$ echo $?
1
$ ls /usr/share/man/man1 | wc -l
0
```

The directory tree exists (`man1`, `man5`, `man7`, `man8`) with **zero pages in it** — the image was built without them. This section is therefore book-derived for the description and honest about the test: if you are on a full distribution, `man ls` will work exactly as Shotts says; on a minimal image or a slim container, `--help` and `/usr/share/doc` are what you have. A deployment script that assumes `man` exists is a script with a hidden dependency.

## Aliases: your own commands, for this session

"Now for our first experience with programming!" (TLC p. 46) — and before the alias, the separator, because the alias is built from it: "It's possible to put more than one command on a line by separating each command with a semicolon." (TLC p. 46).

```console
$ cd /usr; ls | head -2; cd -
bin
games
/tmp/fake
```

Three commands, one line, and the shell returned to where it started. Turn that into a name and you have written a command:

```console
$ alias ll='ls -l'
$ type ll
ll is aliased to `ls -l'
$ ll /tmp/pg | head -3
total 8
drwxr-xr-x 5 user user 4096 Dec 30 14:54 playground
drwxr-xr-x 4 user user 4096 Dec 30 14:54 wc
```

The syntax is strict: "we give our alias a name followed immediately (no whitespace allowed) by an equal sign, followed immediately by a quoted string containing the meaning to be assigned to the name" (TLC p. 47). `alias` with no arguments lists them all, and "To remove an alias, the unalias command is used" (TLC p. 47).

Two limits matter more than the syntax. First, aliases are **lexical and interactive**: a non-interactive shell does not expand them unless `shopt -s expand_aliases`, which is why every script in this level runs the real command — and why `alias rm='rm -i'` protects you at a prompt and not inside your deployment script. Second, "They vanish when your shell session ends." (TLC p. 48); persisting them is a startup-file job (lesson 23).

## Editing the line

The terminal is a text editor whether you think of it as one or not. "bash uses a library (a shared collection of routines that different programs can use) called Readline to implement command line editing." (TLC p. 74). Ward's advice is the one that pays off over years: "it's a good idea to forget about the arrow keys and use control key sequences instead" (HLW PDF p. 39), because those same keystrokes work in `psql`, `python`, `mysql` and every other Readline-linked program.

The four you will actually use: `ctrl-A` (start of line), `ctrl-E` (end), `ctrl-K` (kill to end of line), `ctrl-Y` (yank it back). That last pair is a real clipboard: "Items that are cut are stored in a buffer (a temporary storage area in memory) called the kill-ring." (TLC p. 75) — one buffer, not the system clipboard, and it is what makes editing a long command bearable.

Completion is the other half: "Completion occurs when you press the tab key while typing a command." (TLC p. 76), and it works on paths, variables, usernames, commands and `/etc/hosts` hostnames. Modern bash adds rule-based completion for specific commands ("programmable completion"), which is why `git ch<Tab>` offers branches rather than filenames.

None of this can be demonstrated from a pipe — it is key-by-key interaction, and this lesson's transcripts are not a terminal — so the honest form is the description above plus one exercise where you try it. The history *file*, however, is ordinary text, and that is where the next section starts.

## History

"bash maintains a history of commands that have been entered." (TLC p. 77), kept "in your home directory in a file called bash_history" (TLC p. 77). "By default, bash stores the last 500 commands we have entered, though most modern distributions set this value to 1,000." (TLC p. 78) — the same 1,000 that lesson 1 quoted.

Because it is a file, history is inspectable and scriptable. Seeded with two lines and then used interactively:

```console
$ printf 'echo alpha\necho beta\n' > /tmp/hh
$ printf 'echo alpha\necho beta\nhistory | tail -3\n' | HISTFILE=/tmp/hh bash --norc -i
alpha
beta
    3  echo alpha
    4  echo beta
    5  history | tail -3
```

Two facts fall out. The numbering continues from what the file already had, and the commands run *and* are recorded — a shell that is not interactive records nothing, which is why a script's commands never pollute your history.

Three ways to reuse an entry, in increasing efficiency. `history | grep /usr/bin` to find it; `!88` to run entry 88 (the `!` expansion); and `ctrl-R` for a reverse incremental search — "Reverse incremental search. This searches incrementally from the current command line up the history list." (TLC p. 79). The last one is the reason to learn the keystroke: it is a search box for your own recent work, available at every prompt.

One security note that belongs to this lesson and not to a later one: history is a file in your home directory, and it records whatever you typed — including passwords pasted into a command. A leading space can be made to skip recording (`HISTCONTROL=ignorespace`), and `history -c` clears the current list. Neither is a guarantee; the safe rule is not to put secrets on a command line.

## Why it works

Because a command line is a *name resolution* problem before it is anything else. The shell takes the first word, checks aliases, then functions, then builtins, then walks `PATH` in order — and this is the same resolution order you can inspect with `type -a`, which is why that command exists. Documentation is fragmented for the same reason: `help` knows builtins because builtins are the shell's own code; `--help` and `man` know programs because programs carry their own strings and pages; `info` exists because GNU preferred another format. One name, four possible owners, four different places to look.

## When to use each, and when not to

- `type -a` before you debug anything odd; it is instant and it tells you whether you are fighting a shell builtin, an alias, or a program.
- `command -v` in scripts; it is testable and POSIX.
- `--help` when you want a flag now; the `man` page when you want the whole contract; `/usr/share/doc` when you want examples and changelogs; `info` almost never, unless the package documents itself that way (GNU tools do).
- Aliases at the prompt for muscle memory; **functions** (lesson 26) when the thing needs arguments, conditionals or a name you will use in a script.

## Limits and failure modes

- **Aliases are not inherited by scripts.** `expand_aliases` is off in non-interactive shells. A protection you rely on interactively (`alias rm='rm -i'`) does not exist inside the deploy script (lesson 24).
- **`which` and the shell can disagree.** `which` is an external program with its own idea of `PATH` and no knowledge of builtins or functions; `type -a` is the shell's own answer. Prefer `command -v` in code.
- **`PATH` is per-process.** Editing it in one shell does not change another, and a wrong `PATH` in a startup file breaks every new login shell (lesson 23).
- **`!88` runs history immediately, with no confirmation.** In a shared or recorded session, that is a command you did not read before running.
- **The documentation may be absent.** This machine has zero man pages; slim container images often have none, and `man` itself is a package. Scripts should degrade, not fail.
- **History is a file, and files leak.** Treat it as a log of your typing, because that is what it is.

## Connections

- **Lesson 1** introduced builtins versus programs; this lesson is the full taxonomy.
- **Lesson 14** and **lesson 23** make `PATH` and aliases persistent in startup files.
- **Lesson 26** replaces aliases with functions, where arguments and logic are possible.
- **Lesson 30** is the script that must not assume an alias, a `man` page, or an interactive shell.

## Check yourself

1. `type -a ls` prints two lines on this machine. Why two, and which one wins?
2. Why can `cd` not be an ordinary program?
3. `which cd` fails. Is the shell broken? Which command answers the real question?
4. You define `alias rm='rm -i'`. Does a script you run in the same terminal get the protection?
5. `man 5 passwd` and `man 1 passwd` show different things. What decides which page you get without the number?
6. Why is `help ls` useless while `ls --help` is not?

### Answers

1. `/usr/bin/ls` and `/bin/ls`, which are the same file through the usrmerge symlink. The first match on `PATH` wins — here `/usr/bin` comes before `/bin`.
2. Because the working directory is a property of the process (lesson 2). A child process cannot change its parent's directory, so `cd` must be executed by the shell itself.
3. No: `which` only looks for executable files, and `cd` is a builtin. `type -a cd`, or `command -v cd`, answers correctly.
4. No. Aliases are expanded only in interactive shells unless `expand_aliases` is set, so the script runs the real `rm` — and the alias would also be the wrong tool for a script, since scripts should be explicit.
5. Without a section number `man` returns the first match, which is almost always section 1; with the number you choose the page (5 = file formats, 1 = user commands).
6. `help` only knows the shell's builtins; `ls` is a program, so its documentation comes from the program itself (`--help`, `man ls`).

## Exercises

1. Run `type -a` on ten commands you use daily and classify each as builtin, function, alias or program.
2. Build the `PATH` shadowing demo yourself: a directory with your own `hello` script, prepended to `PATH`. Then append it instead and explain the difference with `type -a`.
3. Use `help`, `--help` and (if your system has it) `man` on the same command, say `mkdir`. Write down one fact you learned from each that the others did not tell you.
4. Set `HISTSIZE=5` in a new shell, run eight commands, and look at `history`. Which five survive, and why those?
5. Define an alias with arguments in mind, observe that `alias x='echo $1'` does not do what you want, and note what you would need instead (lesson 26 answers it).

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| A command is one of four kinds | TLC p. 40 | "A command can be one of four different things." |
| Builtins are commands inside the shell | TLC p. 40 | "bash supports a number of commands internally called shell builtins." |
| Functions are miniature scripts in the environment | TLC p. 40 | "Shell functions are miniature shell scripts incorporated into the environment." |
| Aliases are user-defined commands | TLC p. 40 | "Aliases are commands that we can define ourselves, built from other commands." |
| `type` reports how the shell would run a name | TLC p. 40 | "The type command is a shell builtin that displays the kind of command the shell will execute, given a particular command name." |
| Programs resolve to a path | TLC p. 40 | "cp is /bin/cp" |
| `which` locates an executable | TLC p. 41 | "To determine the exact location of a given executable, the which command is used." |
| `which` knows nothing of builtins or aliases | TLC p. 41 | "which works only for executable programs, not builtins or aliases that are substitutes for actual executable programs." |
| A failed `which` means not found | TLC p. 41 | "This result is a fancy way of saying "command not found."" |
| `help` documents builtins | TLC p. 41 | "bash has a built-in help facility available for each of the shell builtins." |
| `--help` prints syntax and options | TLC p. 42 | "Many executable programs support a --help option that displays a description of the command's supported syntax and options." |
| Square brackets mean optional | TLC p. 42 | "When square brackets appear in the description of a command's syntax, they indicate optional items." |
| A man page has a fixed shape | TLC p. 43 | "Man pages vary somewhat in format but generally contain the following" |
| Man pages are reference, not tutorial | TLC p. 43 | "Man pages, however, do not usually include examples and are intended as a reference, not a tutorial." |
| `man` pages through `less` | TLC p. 43 | "On most Linux systems, man uses less to display the manual page, so all of the familiar less commands work while displaying the page." |
| Without a section, the first match wins | TLC p. 43 | "Without specifying a section number, we will always get the first instance of a match, probably in section 1." |
| Man pages are numbered by section | HLW PDF p. 41 | "Manual pages are referenced by numbered sections." |
| `man` returns the first matching page | HLW PDF p. 42 | "man displays the first manual page that it finds when matching a particular search term" |
| `--help` or `-h` for a quick answer | HLW PDF p. 42 | "If you're just looking for a certain option for a command, try entering a command name followed by --help or -h" |
| `apropos` searches man page descriptions | TLC p. 44 | "It is also possible to search the list of man pages for possible matches based on a search term." |
| `whatis` gives the one-line description | TLC p. 44 | "The whatis program displays the name and a one-line description of a man page matching a specified keyword." |
| `man -k` is `apropos` | TLC p. 44 | "the man command with the -k option performs the same function as apropos" |
| `info` pages are hyperlinked | TLC p. 45 | "Info pages are hyperlinked much like web pages." |
| Packages ship docs under `/usr/share/doc` | TLC p. 46 | "Many software packages installed on your system have documentation files residing in the /usr/share/doc directory." |
| Semicolons separate commands | TLC p. 46 | "It's possible to put more than one command on a line by separating each command with a semicolon." |
| Alias syntax is name=quoted string, no spaces | TLC p. 47 | "we give our alias a name followed immediately (no whitespace allowed) by an equal sign, followed immediately by a quoted string containing the meaning to be assigned to the name" |
| `unalias` removes one | TLC p. 47 | "To remove an alias, the unalias command is used" |
| Aliases last only for the session | TLC p. 48 | "They vanish when your shell session ends." |
| Editing is implemented by Readline | TLC p. 74 | "bash uses a library (a shared collection of routines that different programs can use) called Readline to implement command line editing." |
| Cut text goes to the kill-ring | TLC p. 75 | "Items that are cut are stored in a buffer (a temporary storage area in memory) called the kill-ring." |
| Tab triggers completion | TLC p. 76 | "Completion occurs when you press the tab key while typing a command." |
| bash keeps a command history | TLC p. 77 | "bash maintains a history of commands that have been entered." |
| History is stored in a file in your home directory | TLC p. 77 | "a file called bash_history" |
| The default history size is 500, often raised to 1000 | TLC p. 78 | "By default, bash stores the last 500 commands we have entered, though most modern distributions set this value to 1,000." |
| `ctrl-R` searches history incrementally | TLC p. 79 | "Reverse incremental search. This searches incrementally from the current command line up the history list." |
| `PATH` is the command path | HLW PDF p. 36 | "PATH is a special environment variable that contains the command path (or path for short)." |
| `PATH` entries are colon-separated | HLW PDF p. 36 | "the path components are separated by colons (:)" |
| The first match wins | HLW PDF p. 36 | "If programs with the same name appear in several directories in the path, the shell runs the first matching program." |
| Mistyping `PATH` can wipe it | HLW PDF p. 37 | "Be careful when modifying the path because you can accidentally wipe out your entire path if you mistype $PATH." |
| Arrows edit and scroll | HLW PDF p. 39 | "you can edit the command line using the left and right arrow keys, as well as page through previous commands using the up and down arrows" |
| Control keys are more portable than arrows | HLW PDF p. 39 | "it's a good idea to forget about the arrow keys and use control key sequences instead" |
