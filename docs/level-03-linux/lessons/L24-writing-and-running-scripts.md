# Writing and running your first script

"In the simplest terms, a shell script is a file containing a series of commands." (TLC p. 323). That is the whole idea, and everything else in this lesson is about the three conditions that turn a text file into a program: an interpreter line, the executable bit, and a place the shell can find it.

## Why the shell can do this at all

"The shell is somewhat unique, in that it is both a powerful command line interface to the system and a scripting language interpreter." (TLC p. 323), and "most of the things that can be done on the command line can be done in scripts" (TLC p. 324). HLW says it even more plainly: "A shell script is a series of commands written in a file; the shell reads the commands from the file just as it would if you typed them into a terminal." (HLW PDF p. 324).

Everything on the command line is therefore already a script fragment — including the comment:

```console
$ echo 'Hello World!' # This is a comment too
Hello World!
```

"Though comments are of little use on the command line, they will work." (TLC p. 325). "A # character at the beginning of a line indicates that the line is a comment; that is, the shell ignores anything on a line after a #." (HLW PDF p. 325).

## The shebang

TLC's first script is three lines:

```bash
#!/bin/bash
# This is our first script.
echo "Hello World!"
```

"The first line of our script is a little mysterious. It looks as if it should be a comment since it starts with #" (TLC p. 325) — but "The #! character sequence is, in fact, a special construct called a shebang." (TLC p. 325), and "The shebang is used to tell the kernel the name of the interpreter that should be used to execute the script that follows." (TLC p. 325). HLW adds the detail that trips people up: "Make sure that no whitespace appears at the beginning of the script file." (HLW PDF p. 324) — a leading space makes `#!` an ordinary comment and leaves the kernel guessing.

The kernel is not guessing about the shell, though. `#!/bin/sh` names whatever `/bin/sh` is, and on Debian that is a different program from bash:

```console
$ ls -l /bin/sh
lrwxrwxrwx 1 root root 4 Jan  5  2023 /bin/sh -> dash
$ ./shline
shell=./shline
BASH=none
```

So a script that says `#!/bin/sh` and uses bash syntax fails — and it fails *at parse time*, before a single command runs:

```console
$ cat ism
#!/bin/sh
arr=(a b); echo "${arr[1]}"
$ ./ism
./ism: 2: Syntax error: "(" unexpected
```

That error message has dash's accent (`./ism: 2:`, no `/bin/sh:` prefix) — a reliable tell for "my script ran under the wrong interpreter". This is the modern form of the oldest shell-scripting bug, and it is why the shebang line matters: it is the only place a script states which language it is written in.

The interpreter lookup does not use `PATH` for the script itself, only for the program named in the shebang:

```console
$ env -i /tmp/s24/hello_world
Hello World!
```

An otherwise empty environment, and the script still runs: the kernel opened the file, read `#!/bin/bash`, and executed `/bin/bash` with the script as an argument.

## Making it executable

"The system is rather fussy about not letting any old text file be treated as a program, and for good reason!" (TLC p. 324). Before `chmod`:

```console
$ ls -l hello_world
-rw-r--r-- 1 user user 63 Dec 30 20:41 hello_world
$ ./hello_world
/bin/bash: line 3: ./hello_world: Permission denied
```

"The next thing we have to do is make our script executable. This is easily done using chmod." (TLC p. 325):

```console
$ chmod 755 hello_world
$ ls -l hello_world
-rwxr-xr-x 1 user user 63 Dec 30 20:41 hello_world
$ ./hello_world
Hello World!
```

"There are two common permission settings for scripts: 755 for scripts that everyone can execute and 700 for scripts that only the owner can execute." (TLC p. 325) — the same 755/700 arithmetic as lesson 12.

And the sentence that explains more failed scripts than any other: "Note that scripts must be readable to be executed." (TLC p. 325). HLW states the mechanism: "you need to set the executable bit for a shell script file, but you must also set the read bit in order for the shell to read the file." (HLW PDF p. 325). Proof, by removing only the read bit:

```console
$ chmod 111 hello_world
$ ./hello_world
/bin/bash: ./hello_world: Permission denied
```

Execute without read is useless for a script — the *interpreter* has to open and read the file, and it is not root. HLW's shorthand is `chmod +rx script`, "If you don't want that, use the absolute mode 700 instead" (HLW PDF p. 325).

## Finding it: the script name problem

```console
$ ./hello_world
Hello World!
$ hello_world
/bin/bash: line 4: hello_world: command not found
```

"For the script to run, we must precede the script name with an explicit path." (TLC p. 325). "Why is this? What makes our script different from other programs? As it turns out, nothing." (TLC p. 325) — `/bin/ls` is also only reachable because `/bin` is in `PATH`, and lesson 23 showed that `PATH` is a colon-separated list searched in order.

TLC's fix is the one to internalise: "if we create the bin directory and place our script within it, it should start to work like other programs." (TLC p. 326):

```console
$ mkdir ~/bin && cp hello_world ~/bin/
$ hello_world
/bin/bash: line 7: hello_world: command not found
$ export PATH=~/bin:$PATH
$ hello_world
Hello World!
```

The second failure is the instructive one: the directory existed, the file was executable, and it *still* did not run, because this shell's `PATH` was built before `~/bin` existed. That is lesson 23's `~/.profile` test firing only at login. TLC's remedy is the permanent one: "we can easily add it by including this line in our .bashrc file" (TLC p. 326) — `export PATH=~/bin:"$PATH"` — and "To apply the change to the current terminal session, we must have the shell reread the .bashrc file. This can be done by 'sourcing' it." (TLC p. 326), with `. .bashrc`. "The dot (.) command is a synonym for the source command, a shell builtin that reads a specified file of shell commands and treats it like input from the keyboard." (TLC p. 326).

HLW gives the three placements in one sentence: "you can run it by placing the script file in one of the directories in your command path and then running the script name on the command line. You can also run ./script if the script is located in your current working directory, or you can use the full pathname." (HLW PDF p. 325).

### The two ways a script can fail to start

Both of these produce the same unhelpful message — `cannot execute: required file not found` — and neither is about the script's contents:

```console
$ ./badint
/bin/bash: ./badint: cannot execute: required file not found
$ ./crlf | cat -A
#!/bin/bash^M$
/bin/bash: ./crlf: cannot execute: required file not found$
```

The first has `#!/bin/nonesuch`, an interpreter that does not exist. The second has Windows line endings: "required file not found" is the kernel looking for `/bin/bash\r`, which is exactly what a file with `\r\n` line endings asks for. Fix one with the right path, the other with `dos2unix` (or `sed -i 's/\r$//'`). This is why `cat -A` and `file` are debugging tools for scripts.

A file with *no* shebang still runs — the kernel falls back to `/bin/sh` — but you are then relying on an unstated assumption:

```console
$ ./nosb
no-shebang-ok
```

It worked here because `echo` is a shell builtin. It would not work for bash syntax, and it silently changes interpreter between systems.

## Formatting for maintenance

"One of the key goals of serious script writing is ease of maintenance" (TLC p. 327) — and readability is the mechanism. Three concrete techniques from the book, all verified here.

**Long options in scripts, short options at the prompt.** "the following: ls -ad is equivalent to this: ls --all --directory" (TLC p. 327), and "The interests of reduced typing, short options are preferred when entering options on the command line, but when writing scripts, long options can provide improved readability." (TLC p. 327). In practice:

```console
$ ls -ad /tmp/s24
/tmp/s24
$ ls --all --directory /tmp/s24
/tmp/s24
```

Identical output, and the second one does not require the reader to remember that `-a` is `--all`.

**Line continuation.** A long `find` becomes readable when each argument gets its own line, joined by a trailing backslash:

```bash
#!/bin/bash
find /tmp/s24 \
     -maxdepth 0 \
     -name s24 \
     -type d
```

```console
$ ./cont
/tmp/s24
```

"By using line continuations" (TLC p. 327) the shell sees one command; the human sees its structure. The backslash must be the *last* character on the line — no trailing space, or it escapes the newline's nothing and you get a confusing "command not found" on the next line.

**Indentation, with tabs where possible.** "One difference between a script and a command line is that the script may employ tab characters to achieve indentation, whereas the command line cannot since tabs are used to activate completion." (TLC p. 328).

```bash
#!/bin/bash
if true; then
	echo tab-indented
fi
```

Indentation is cosmetic to the shell and structural to the reader; it is the cheapest maintenance investment in the file.

### Editors, and what "syntax highlighting" buys you

"You can list any commands that you want the shell to execute following the #!/bin/sh line." (HLW PDF p. 324) — and TLC recommends an editor that colours them: "The best text editors will provide syntax highlighting, allowing us to see a color-coded view of the elements of the script." (TLC p. 324), which "will help us spot certain kinds of common errors." (TLC p. 324). TLC then shows the vim settings that make script writing bearable (`:syntax on`, `:set hlsearch`, `:set tabstop=4`, `:set autoindent`) — and notes that "for this feature to work, you must have a complete version of vim installed, and the file you are editing must have a shebang" (TLC p. 328). **Neither vim nor nano exists on this machine**, which is why every script in this lesson was written with `printf` and read with `cat` — the same files, no colour.

## The limits of the medium

HLW devotes a subsection to this: "the shell script is only one tool for Unix programming, and although scripts have considerable power, they also have limitations." (HLW PDF p. 325). The ones that show up immediately:

- **No types.** Everything is a string; `[ "10" -lt "9" ]` and `[ "10" < "9" ]` disagree for good reasons (lesson 27).
- **Whitespace is syntax.** `FOO = bar` is a command called `FOO`, and `[ $x = y ]` breaks when `$x` is empty — the quoting rules of lesson 27 exist for this.
- **No error handling by default.** The shell runs the next command whatever the previous one returned unless you use `&&`, `||` or `set -e`.
- **Performance.** A loop that launches a process per iteration is thousands of times slower than the same loop in awk or Python.
- **Portability cuts both ways** — `#!/bin/sh` is portable but dash-limited; `#!/bin/bash` is powerful but bash-only, and `/bin/sh -> dash` here proves the difference is real.

None of that is a reason to avoid scripts. It is a reason to keep them short, and to reach for another tool when they stop being short.

## Why it works

Three kernel-level facts do all the work. First, executing a file is a permission check (`x`) followed by a format check: the two bytes `#!` mean "run the named interpreter with this file as its first argument". Second, the interpreter must be able to `open()` the file, which is the read bit. Third, `PATH` is a *user-space* convenience — the shell, not the kernel, does the directory search — which is why `./script` always works and `script` may not.

That separation explains the whole lesson's error catalogue: `Permission denied` is the kernel refusing `execve`, `command not found` is the shell failing to find a candidate in `PATH`, and `cannot execute: required file not found` is the kernel failing to find the *interpreter*.

## When to use what

- One or two commands you run often → an alias or function in `~/.bashrc`.
- A sequence you run more than twice a week → a script in `~/bin`.
- Anything with arguments, options, loops and error handling → a script with `#!/bin/bash` and a usage message.
- Anything that needs data structures, floating point or libraries → not a shell script.
- Anything other people will run as root → the smallest script you can write, with `set -euo pipefail` and comments.

## Limits and failure modes (the checklist)

- Executable but **not readable** → `Permission denied` from the interpreter.
- **No shebang** → runs as `/bin/sh`, so bashisms fail or behave differently.
- **CRLF line endings** → `required file not found` (the interpreter is `/bin/bash\r`).
- **Wrong interpreter** → dash syntax errors on bash syntax, or subtle behavioural differences in `echo`, `[ ]` and `local`.
- **`PATH` not reloaded** after creating `~/bin` → `command not found` even though the file is perfect.
- **Backslash continuation with a trailing space** → the next line becomes a separate, broken command.
- **`cd` inside a script** affects only that script's process; the caller's directory is untouched.
- **A script run without `./` or a `PATH` entry** is not found, even in the current directory — and putting `.` in `PATH` to fix that is the security hole lesson 23 warned about.

## Connections

- **Lesson 12**'s modes and **lesson 17**'s `umask`/`chmod` are the executable bit's context.
- **Lesson 23**'s `PATH`, `~/.profile` and `source` are how a script becomes a command.
- **Lesson 21**'s `ExecStart=` is a script without a shell — the same commands, a different runner.
- **Lesson 26** onward adds variables, expansions, quoting, conditionals and loops to this skeleton; **lesson 38** assembles a real deploy script from all of it.
- **Lesson 05**'s redirection and **lesson 06**'s globbing are what the script is made of.

## Check yourself

1. Why does `chmod 111 script` make it unrunnable, while `chmod 755` works?
2. `#!/bin/sh` is a comment or not? What decides?
3. A script works with `./script` but not as `script`. Give two different causes.
4. Your script prints `Syntax error: "(" unexpected` with no program name. What is the likely shebang?
5. Why does `env -i ./script` still work?
6. What exactly is the kernel looking for when it says `cannot execute: required file not found`?
7. Why prefer `--all --directory` over `-ad` inside a script?

### Answers

1. A script is executed by its interpreter, which must `open()` and read the file. 111 gives execute without read, so bash cannot read the program text; 755 gives both.
2. It is a shebang only in the first two bytes of the file and only when the kernel is deciding how to execute it. Inside the script body, `#` starts an ordinary comment.
3. (a) The script's directory is not in `PATH`; (b) it is in a `PATH` directory that was added after the shell started its lookup table/`PATH` — reload with `hash -r` or a new login. Neither is about the file's mode.
4. `#!/bin/sh` — likely `/bin/sh -> dash`, which does not understand bash arrays, `[[ ]]`, or process substitution.
5. The kernel reads the shebang and executes the interpreter directly; the script's own path is absolute, so neither `PATH` nor the environment is consulted. (`env -i` shows it is not inheriting your environment to find bash.)
6. The interpreter named on the shebang line — including any stray `\r` at the end of it.
7. Readability and maintenance: the long form documents itself and cannot be misread as a cluster of unrelated flags.

## Exercises

1. Write `hello_world`, run it three ways (`./`, absolute path, after adding `~/bin` to `PATH`), and record the exact error for each missing step.
2. Reproduce the `chmod 111` failure, then fix it with `chmod +rx`. Which bit was missing?
3. Convert a `\r\n` script with `sed -i 's/\r$//'` and confirm with `cat -A`. Then explain what the kernel was trying to execute before the fix.
4. Write the same script twice, once with `#!/bin/sh` and once with `#!/bin/bash`, using a bash array. Compare the errors.
5. Take a long `find` command and rewrite it with continuations and indentation. Check it still produces identical output.
6. Put a script in `~/bin`, log out and back in, and confirm whether `PATH` picked it up. If not, find which startup file was supposed to do it (lesson 23).
7. Add a comment to a script explaining *why* it exists, not what it does. Then delete the script's first line and see what changes.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| A script is a file of commands | TLC p. 323 | "In the simplest terms, a shell script is a file containing a series of commands." |
| The shell is both interface and interpreter | TLC p. 323 | "The shell is somewhat unique, in that it is both a powerful command line interface to the system and a scripting language interpreter." |
| Command line and script overlap | TLC p. 324 | "most of the things that can be done on the command line can be done in scripts" |
| Comments work at the prompt | TLC p. 325 | "Though comments are of little use on the command line, they will work." |
| Scripts need syntax highlighting | TLC p. 324 | "The best text editors will provide syntax highlighting, allowing us to see a color-coded view of the elements of the script." |
| And it finds errors | TLC p. 324 | "will help us spot certain kinds of common errors." |
| Three steps to a script | TLC p. 324 | "To successfully create and run a shell script, we need to do three things." |
| Executable bit is required | TLC p. 324 | "The system is rather fussy about not letting any old text file be treated as a program, and for good reason!" |
| The first line is odd | TLC p. 325 | "The first line of our script is a little mysterious. It looks as if it should be a comment since it starts with #" |
| Shebang named | TLC p. 325 | "The #! character sequence is, in fact, a special construct called a shebang." |
| Shebang tells the kernel | TLC p. 325 | "The shebang is used to tell the kernel the name of the interpreter that should be used to execute the script that follows." |
| chmod makes it executable | TLC p. 325 | "The next thing we have to do is make our script executable. This is easily done using chmod." |
| 755 and 700 | TLC p. 325 | "There are two common permission settings for scripts: 755 for scripts that everyone can execute and 700 for scripts that only the owner can execute." |
| Scripts must be readable | TLC p. 325 | "Note that scripts must be readable to be executed." |
| Need an explicit path | TLC p. 325 | "For the script to run, we must precede the script name with an explicit path." |
| Nothing makes it special | TLC p. 325 | "Why is this? What makes our script different from other programs? As it turns out, nothing." |
| PATH is searched | TLC p. 326 | "variable contains a colon-separated list of directories to be searched" |
| ~/bin belongs in PATH | TLC p. 326 | "if we create the bin directory and place our script within it, it should start to work like other programs." |
| Add it in .bashrc | TLC p. 326 | "we can easily add it by including this line in our .bashrc file" |
| Source to activate | TLC p. 326 | "To apply the change to the current terminal session, we must have the shell reread the .bashrc file. This can be done by “sourcing” it." |
| Dot equals source | TLC p. 326 | "The dot (.) command is a synonym for the source command, a shell builtin that reads a specified file of shell commands and treats it like input from the keyboard." |
| Maintenance is the goal | TLC p. 327 | "One of the key goals of serious script writing is ease of maintenance" |
| Short and long options | TLC p. 327 | "The interests of reduced typing, short options are preferred when entering options on the command line, but when writing scripts, long options can provide improved readability." |
| Continuations | TLC p. 327 | "By using line continuations" |
| Tabs only in scripts | TLC p. 328 | "One difference between a script and a command line is that the script may employ tab characters to achieve indentation, whereas the command line cannot since tabs are used to activate completion." |
| vim needs a shebang for syntax | TLC p. 328 | "for this feature to work, you must have a complete version of vim installed, and the file you are editing must have a shebang" |
| Scripts are files of commands | HLW PDF p. 324 | "A shell script is a series of commands written in a file; the shell reads the commands from the file just as it would if you typed them into a terminal." |
| Shebang points at /bin/sh | HLW PDF p. 324 | "Bourne shell scripts generally start with the following line, which indicates that the /bin/sh program should execute the commands in the script file." |
| No leading whitespace | HLW PDF p. 324 | "Make sure that no whitespace appears at the beginning of the script file." |
| Commands follow the shebang | HLW PDF p. 324 | "You can list any commands that you want the shell to execute following the #!/bin/sh line." |
| # starts a comment | HLW PDF p. 325 | "A # character at the beginning of a line indicates that the line is a comment; that is, the shell ignores anything on a line after a #." |
| Where the script may live | HLW PDF p. 325 | "you can run it by placing the script file in one of the directories in your command path and then running the script name on the command line. You can also run ./script if the script is located in your current working directory, or you can use the full pathname." |
| Read bit as well as execute | HLW PDF p. 325 | "you need to set the executable bit for a shell script file, but you must also set the read bit in order for the shell to read the file." |
| chmod +rx | HLW PDF p. 325 | "If you don't want that, use the absolute mode 700 instead" |
| Scripts have limits | HLW PDF p. 325 | "the shell script is only one tool for Unix programming, and although scripts have considerable power, they also have limitations." |
