# What a shell is, and what a terminal is not

Most people who say "the command line" mean three different things at once. They mean the window with the blinking cursor, they mean the program that reads what you type inside it, and they mean the operating system that eventually does the work. Those are three separate pieces of software, and nearly every confusing thing about the command line becomes obvious once you can tell them apart.

This lesson separates them, then proves the separation with commands you can re-run.

## What a shell is

A shell is a program. Not a mode, not a driver, not the operating system — a program, sitting in user space like any other, whose job is to read a line of text, decide what it means, and get it done.

Shotts puts it in one sentence: "The shell is a program that takes keyboard commands and passes them to the operating system to carry out." (TLC p. 3). Ward says the same thing in different words — "A shell is a program that runs commands, like the ones that users enter." (HLW PDF p. 23) — and then adds the part that makes the shell unusual among programs: "The shell also serves as a small programming environment." (HLW PDF p. 23). That second half is why this level has nine lessons on scripting: the thing you type into is also a language.

On Linux the shell you will meet is almost always `bash`. "Almost all Linux distributions supply a shell program from the GNU Project called bash." (TLC p. 3), and the name unpacks as *Bourne-again shell*, because it is a rewrite of Steve Bourne's original `sh`. Ward is equally direct: "The bash shell is the default shell on most Linux distributions" (HLW PDF p. 23).

Here is the shell that ran the commands in this lesson, describing itself:

```console
$ echo "0=$0"
0=bash
$ echo "bash=$BASH_VERSION"
bash=5.2.15(1)-release
$ ps -o pid=,ppid=,comm= -p $$
 152696  152694 bash
$ echo "exe=$(readlink -f /proc/$$/exe)"
exe=/usr/bin/bash
```

Read that carefully, because all three lines are evidence.

`$$` is the shell's own process ID: 152696 (PIDs differ on every run; the shape does not). So the shell has a PID — it is a process, scheduled and tracked by the kernel like any other. Its parent is 152694, some other program that started it. Its `comm` is `bash`, and `/proc/$$/exe` resolves to `/usr/bin/bash`: a file on disk, executable, that the kernel loaded. That is the whole claim of this section, verified in four commands.

## What a terminal is not

The window is not the shell. It is a terminal emulator, a program that pretends to be a piece of hardware, and its only job is to give a shell somewhere to talk.

"When using a graphical user interface (GUI), we need another program called a terminal emulator to interact with the shell." (TLC p. 3). Shotts names the common ones — konsole on KDE, gnome-terminal on GNOME — and says "they all basically do the same thing: give us access to the shell" (TLC p. 3).

The cleanest proof that a shell does not need a terminal is a shell that has none. This lesson's transcripts were produced by a `bash` process whose standard input is not a terminal at all:

```console
$ tty
not a tty
$ ps -o tty= -p $$
?
$ date
Wed Dec 30 14:42:24 UTC 2026
$ echo "no terminal needed" > /tmp/no-tty.txt
$ cat /tmp/no-tty.txt
no terminal needed
```

`tty` reports that its own input is not a terminal, and `ps` shows the shell's controlling terminal as `?`, meaning none. The shell still ran `date`, still expanded `$$`, still redirected output into a file. The terminal is one possible *attachment point* for the shell's three standard streams, not a requirement (this is Ward's "very flexible" streams argument, HLW PDF p. 25, and the whole subject of lesson 7).

Two consequences follow, and both appear in the books. First, the same shell is reachable without any graphical window: "We can access these sessions, called virtual consoles, by pressing ctrl-alt-F1 through ctrl-alt-F6 on most Linux distributions." (TLC p. 6). Second, mouse behaviour belongs to the terminal emulator, not the shell: "Don't be tempted to use ctrl-C and ctrl-V to perform copy and paste inside a terminal window." (TLC p. 5). `ctrl-C` is a signal to a running process, not a copy command; it was assigned that meaning long before Windows existed.

## Not the kernel either

If the shell were the operating system, every command would have to be built into it. It is not, and most are not.

```console
$ type -a echo date
echo is a shell builtin
echo is /usr/bin/echo
echo is /bin/echo
date is /usr/bin/date
date is /bin/date
```

The shell reports two different kinds of thing. `echo` exists as a shell builtin — code inside `bash` itself — and also as a compiled program on disk. `date` has no builtin at all: when you type `date`, the shell finds `/usr/bin/date`, starts it as a new process, waits for it, and prints its output.

That distinction is the reason a "command not found" is a statement about search, not about the language:

```console
$ kaekfjaeifj
bash: kaekfjaeifj: command not found
$ echo "status=$?"
status=127
```

Shotts shows exactly this failure at the prompt, with the shell's own diagnosis `bash: kaekfjaeifj: command not found`, and reads it as reassurance: "Because this command makes no sense, the shell tells us so and gives us another chance." (TLC p. 4). Exit status 127 is the shell's code for "I could not find that program" — a number you will meet again in lesson 27, where `if` is built out of nothing but such numbers.

## Which shell, exactly

"The shell" is not a standard. It is a particular program, and different programs that all call themselves shells disagree about syntax.

Ward makes a specific, verifiable claim: "/bin/sh is normally a link to bash on a Linux system" (HLW PDF p. 23). On the machine that produced these transcripts, it is not:

```console
$ readlink -f /bin/sh
/usr/bin/dash
$ ls -l /bin/sh
lrwxrwxrwx 1 root root 4 Jan  5  2023 /bin/sh -> dash
```

`/bin/sh` points at `dash`, the Debian Almquist shell — a small, fast, strictly POSIX shell. Ward's sentence describes Red Hat-family systems and older distributions; the book is careful elsewhere to say you should use `bash` for its examples, and this is why. A claim about a symlink is a claim about a distribution, not about Linux.

The difference is observable in one line. Brace expansion is a `bash` feature; `dash` has no idea what it is:

```console
$ bash -c 'echo {1..3}'
1 2 3
$ sh -c 'echo {1..3}'
{1..3}
$ sh -c 'echo $0'
sh
```

Same characters, same kernel, different program reading them, different answer. Every quoting rule in lesson 9 and every `[[ ]]` in lesson 27 depends on knowing which program is on the other side of your keyboard. The portable habit is to write `#!/bin/bash` when you mean bash and `#!/bin/sh` when you mean POSIX — the subject of lesson 24.

## The prompt is a program's output, not a feature of the screen

Shotts describes the prompt you will see: "This is called a shell prompt, and it will appear whenever the shell is ready to accept input." (TLC p. 4) — typically `user@machine`, the current directory, and a `$`. Ward shows the same idea with distribution differences: "On Ubuntu, that prompt should look like name@host:path$, and on Fedora, it's [name@host path]$." (HLW PDF p. 24). And the last character carries privilege information: "If the last character of the prompt is a hash mark (#) rather than a dollar sign, the terminal session has superuser privileges." (TLC p. 4).

A prompt exists only when the shell is interactive. The shell in this lesson never printed one, because it never had a terminal to print it to:

```console
$ bash -c 'printf "flags=%s\nPS1=[%s]\n" "$-" "$PS1"'
flags=hBc
PS1=[]
$ bash -ic 'printf "PS1=[%s]\n" "$PS1"' 2>/dev/null
PS1=[${debian_chroot:+($debian_chroot)}\u@\h:\w\$ ]
```

`$-` lists the shell's option letters: `h` for hash-all-commands, `B` for brace expansion, `c` because the command came from `-c`. No `i`, so the shell is not interactive — and `PS1` is empty. Force interactivity with `-i` and the default prompt string appears. The prompt is a variable, rendered by the shell, when and only when there is a human on the other end.

## What the shell does with a line

The step-by-step account, which the rest of the level fills in:

1. **Read.** The shell reads a line from standard input — a terminal, a file, or a pipe. With no terminal there is no prompt, but the reading is the same.
2. **Split into words** on whitespace, respecting the quoting rules of lesson 9.
3. **Expand** what the words contain: `~`, `$VAR`, `$(...)`, `*`, `{a,b}`, `$((...))`. Expansion happens before anything runs, which is why a file named `*` is a bad idea.
4. **Decide the kind of command.** A builtin runs inside the shell. A function runs inside the shell. Anything else is a program to be found on `PATH`.
5. **Find it.** `PATH` is a colon-separated list of directories; the shell tries each in order. Failure here is exit status 127.
6. **Run it** — `fork` a child, `exec` the program in the child, have the parent `wait` — or, for a builtin, just run it.
7. **Collect the exit status** in `$?` and loop.

Most of a shell's apparent weirdness is step 3 happening before step 4. `echo *` is not `echo` being clever with stars; it is the shell replacing `*` with the sorted list of filenames before `echo` ever starts.

## Why it works

Three design decisions carry the whole thing.

**Commands are programs with a uniform interface.** They read standard input, write standard output, report failure through an exit status. Nothing else. That is why `date` and a program you compiled yourself are used identically, and why pipes compose (lesson 8).

**The shell is a language for starting programs.** Its variables are strings, its loops are loops over words, and its "function call" is process creation. Limited — but the limitation is the point: the shell is the glue, not the substance.

**The system is made of shell scripts.** This is not a curiosity, it is an architectural fact: "Many important parts of the system are actually shell scripts—text files that contain a sequence of shell commands." (HLW PDF p. 23). The Debian boot and package tooling you will read in lessons 21 and 37 is largely shell; that is why the shell is the one program you cannot avoid understanding.

## How it is used

The daily pattern, in the order a beginner meets it: type a command, read the answer, type `exit` when done. Shotts demonstrates the two trivial commands first (`date`, `cal`) and two system ones (`df` for disk, `free` for memory), with the instruction that "to display the amount of free memory, enter the free command" (TLC p. 6). The same four on this machine:

```console
$ date
Wed Dec 30 14:42:24 UTC 2026
$ df -h /
Filesystem      Size  Used Avail Use% Mounted on
/dev/root        21G  6.5G   14G  33% /
$ free -h
               total        used        free      shared  buff/cache   available
Mem:           3.8Gi       494Mi       1.9Gi       1.0Mi       1.8Gi       3.4Gi
Swap:             0B          0B          0B
$ exit
```

The numbers are this machine's, not the book's — `free -h` prints the same fields Shotts' `free` does, in MiB/GiB instead of KiB. Ending the session has three equivalent forms, and Shotts lists all three: "We can end a terminal session by closing the terminal emulator window, by entering the exit command at the shell prompt, or by pressing ctrl-D." (TLC p. 6). Ward adds the distinction that matters: "Don't confuse this with CTRL-C, which terminates a program regardless of its input or output." (HLW PDF p. 25). Ctrl-D is end-of-input; Ctrl-C is a signal.

Two small habits pay for themselves immediately. Command history (up arrow) means the previous line is never really lost — Shotts notes that "Most Linux distributions remember the last 1,000 commands by default." (TLC p. 4). And the beginner's first month is mostly reading failure messages, which is why every lesson in this level shows at least one.

## When to use the command line, and when not to

Shotts gives the case for it as a quotation he endorses: "graphical user interfaces make easy tasks easy, while command line interfaces make difficult tasks possible" (TLC p. xxvi). The corollary is the part people skip — a GUI really is better for the easy tasks, and no one should feel obliged to resize a window in `tmux`. His deeper argument is about ownership: "Freedom is the power to decide what your computer does, and the only way to have this freedom is to know what your computer is doing." (TLC p. xxvi).

He is also honest about the cost. "The average Linux system has literally thousands of programs you can employ on the command line." (TLC p. xxvii), and therefore "learning the command line is not a casual endeavor" (TLC p. xxvii). This level is 38 lessons for that reason; there is no shortcut, only a route.

When not to use it:

- **Anything interactive and full-screen.** Editors, `top`, pagers — those are programs *launched from* the shell, not the shell.
- **Data processing with structure.** Once you need real types, or a 10,000-line program, a shell script is the wrong language. Ward says so explicitly in the section assigned to lesson 26.
- **Anything where a mistake is unrecoverable.** `rm -rf` has no undo; the shell will not warn you (lesson 5).

## Limits and failure modes

- **A shell without a terminal is not a broken shell.** It has no prompt, no history, no job control — and it is exactly what `cron` and `systemd` use to run your scripts (lessons 22 and 21). Expect `PS1` to be empty and `$-` to lack `i`.
- **"Command not found" (127) is not "command failed".** 127 means the shell could not find a program; 126 means it found one that was not executable; anything else is the program's own opinion. Mixing these up sends people hunting in the wrong place for hours.
- **`/bin/sh` is not bash.** The book's claim that it is a link to bash (HLW PDF p. 23) is distribution-specific; on Debian and Ubuntu it is `dash`. Scripts written for bash and run with `sh` fail in ways that look like syntax errors in code you did not write.
- **The shell cannot tell you what it will do, only what it did.** There is no type checker. `set -n` (lesson 32) is not one. Read the expansion rules once, carefully; they are cheaper than debugging.
- **Copy-paste advice in books ages.** Shotts' X11 middle-click buffer is real but invisible to many modern terminal emulators, which implement their own paste. The underlying rule — the terminal emulator owns the clipboard, the shell does not — is what survives.

## Connections

- **Lesson 2** puts the shell in the system's layers: kernel below, user space above, the shell as one user-space process among thousands.
- **Lesson 6** is the same question at the level of a single word: how the shell finds a command, and how to ask it what a command is.
- **Lesson 7** replaces "the terminal is where output goes" with file descriptors.
- **Lesson 24** turns the interactive line into a file that the kernel runs for you.

## Check yourself

1. In `ps -o pid=,ppid=,comm= -p $$`, what does `$$` expand to, and what does the `ppid` column tell you?
2. `tty` says `not a tty`, but the shell still ran commands. What does that prove about the relationship between a shell and a terminal?
3. `type -a echo` lists three things. Why does `echo` have a builtin but `date` does not?
4. Why does `bash -c 'echo {1..3}'` print `1 2 3` while `sh -c 'echo {1..3}'` prints `{1..3}`?
5. A command exits with status 127. What does the shell think went wrong?

### Answers

1. `$$` is the PID of the shell doing the expanding — the current process, not the parent. `ppid` is the PID of whatever program started this shell, which is what lets you walk up the process tree.
2. That a terminal is only one possible source of standard input. The shell needs three streams; a terminal is one convenient way to supply them.
3. `echo` is simple and used in every script, so bash implements it internally to avoid a process per line. `date` is a real program with its own code, and the shell only knows where to find it.
4. Because brace expansion is a bash extension, and `sh` on this system is `dash`, which is strictly POSIX. The characters were identical; the program reading them was not.
5. That it could not find a program by that name on `PATH` — not that the program ran and failed.

## Exercises

1. Run `type -a` on five commands you use daily. Sort them into builtins, functions, aliases and programs on disk.
2. Starting from `ps -o ppid= -p $$`, walk up the process tree until you reach PID 1, using `ps -o pid=,comm= -p <pid>` at each step. Write down what started your shell.
3. Find the shell of every user on the system without logging in as them: `getent passwd | cut -d: -f1,7`. Which shells appear? (You will meet `getent` again in lesson 15.)
4. Deliberately break something harmless: type a nonsense word at a prompt, then `echo $?`. Then run a real program with a bad argument and compare the two numbers.
5. Write down, in one sentence each, the difference between the terminal emulator, the shell, and the kernel. Keep the sentence; lesson 2 will test it.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| A shell is a program that reads commands and passes them to the OS | TLC p. 3 | "The shell is a program that takes keyboard commands and passes them to the operating system to carry out." |
| bash is the shell nearly every distribution ships | TLC p. 3 | "Almost all Linux distributions supply a shell program from the GNU Project called bash." |
| A GUI needs a terminal emulator to reach the shell | TLC p. 3 | "When using a graphical user interface (GUI), we need another program called a terminal emulator to interact with the shell." |
| A shell runs commands and is also a programming environment | HLW PDF p. 23 | "A shell is a program that runs commands, like the ones that users enter." |
| The shell doubles as a small programming language | HLW PDF p. 23 | "The shell also serves as a small programming environment." |
| bash is the default shell on most Linux distributions | HLW PDF p. 23 | "The bash shell is the default shell on most Linux distributions" |
| Ward claims /bin/sh is normally a link to bash | HLW PDF p. 23 | "/bin/sh is normally a link to bash on a Linux system" |
| Much of the system is written as shell scripts | HLW PDF p. 23 | "Many important parts of the system are actually shell scripts—text files that contain a sequence of shell commands." |
| The prompt appears when the shell is ready for input | TLC p. 4 | "This is called a shell prompt, and it will appear whenever the shell is ready to accept input." |
| A `#` at the end of the prompt means superuser privileges | TLC p. 4 | "If the last character of the prompt is a hash mark (#) rather than a dollar sign, the terminal session has superuser privileges." |
| Unknown commands are reported and the prompt returns | TLC p. 4 | "Because this command makes no sense, the shell tells us so and gives us another chance." |
| The failure text for an unknown command | TLC p. 4 | "bash: kaekfjaeifj: command not found" |
| Most systems keep the last thousand commands in history | TLC p. 4 | "Most Linux distributions remember the last 1,000 commands by default." |
| Prompt shape differs by distribution | HLW PDF p. 24 | "On Ubuntu, that prompt should look like name@host:path$, and on Fedora, it's [name@host path]$." |
| Don't use ctrl-C / ctrl-V for copy and paste in a terminal | TLC p. 5 | "Don't be tempted to use ctrl-C and ctrl-V to perform copy and paste inside a terminal window." |
| Virtual consoles give shells without a GUI | TLC p. 6 | "We can access these sessions, called virtual consoles, by pressing ctrl-alt-F1 through ctrl-alt-F6 on most Linux distributions." |
| `free` reports memory | TLC p. 6 | "Likewise, to display the amount of free memory, enter the free command." |
| A session can end three ways | TLC p. 6 | "We can end a terminal session by closing the terminal emulator window, by entering the exit command at the shell prompt, or by pressing ctrl-D." |
| Processes read and write through I/O streams | HLW PDF p. 25 | "Unix processes use I/O streams to read and write data." |
| Standard input is what the terminal supplies when no file is named | HLW PDF p. 25 | "the standard input was connected to the terminal in which you ran cat" |
| Ctrl-C is a signal, not end-of-input | HLW PDF p. 25 | "Don't confuse this with CTRL-C, which terminates a program regardless of its input or output." |
| CLIs make hard tasks possible | TLC p. xxvi | "graphical user interfaces make easy tasks easy, while command line interfaces make difficult tasks possible" |
| Knowing what the machine does is the point of the command line | TLC p. xxvi | "Freedom is the power to decide what your computer does, and the only way to have this freedom is to know what your computer is doing." |
| The command line is a large body of programs | TLC p. xxvii | "The average Linux system has literally thousands of programs you can employ on the command line." |
| Learning it takes real effort | TLC p. xxvii | "learning the command line is not a casual endeavor" |
