# Functions, subshells and keeping a script running

The report script from lesson 25 works, but it is one flat list of commands with no internal structure. This lesson gives it structure: functions for the steps, local variables to keep those functions from colliding, and — critically — the discipline of keeping the program runnable while it is being built.

## Top-down design

TLC frames the whole chapter with a mundane task: going to the market, broken into steps, then one step ("park car") broken into further steps. "This process of identifying the top-level steps and developing increasingly detailed views of those steps is called top-down design." (TLC p. 340), and "Top-down design is a common method of designing programs and one that is well suited to shell programming in particular." (TLC p. 340).

Applied to the report: steps 1–9 are the HTML skeleton, and the new work goes between "output timestamp" and "close page body" — "System uptime and load", "Disk space", "Home space" (TLC p. 341). With a command for each, "we could add them to our script simply through command substitution":

```bash
                $(report_uptime)
                $(report_disk_space)
                $(report_home_space)
```

The names are placeholders for commands that do not exist yet. That is the next decision: "We could create these additional commands in two ways. We could write three separate scripts and place them in a directory listed in our PATH, or we could embed the scripts within our program as shell functions." (TLC p. 341).

## Shell functions

"shell functions are 'mini-scripts' that are located inside other scripts and can act as autonomous programs." (TLC p. 341). Two forms exist:

```bash
function name {
      commands
      return
}
```

and the simpler one, which TLC calls "the simpler (and generally preferred) form" (TLC p. 342):

```bash
name () {
      commands
      return
}
```

"Both forms are equivalent and may be used interchangeably." (TLC p. 342). A function is called like any command:

```console
$ cat step.sh
#!/bin/bash
function step2 {
    echo "Step 2"
    return
}
# Main program starts here
echo "Step 1"
step2
echo "Step 3"
$ ./step.sh
Step 1
Step 2
Step 3
```

The shell reads the file top to bottom, and the definition of `step2` produces no output — it *defines* the name. Execution starts at the first command after the definition, which is why "for function calls to be recognized as shell functions and not interpreted as the names of external programs, shell function definitions must appear in the script before they are called." (TLC p. 342). Proved by moving the call above the definition:

```console
$ cat order.sh
#!/bin/bash
early
early () { echo "defined later"; }
$ ./order.sh
./order.sh: line 2: early: command not found
```

Note the error is about a *command*, not a parse problem: the shell had not yet learned the name, so it went looking in `PATH` and found nothing.

`return` is the exit, and it carries a status like any command:

```console
$ f () { return 7; }; f; echo "rc=$?"
rc=7
```

That matters in lesson 27: a function is a condition-testing tool, because its `return` value is its `$?`.

The functions also satisfy a syntax rule that surprises people: "Shell function names follow the same rules as variables. A function must contain at least one command. The return command (which is optional) satisfies the requirement." (TLC p. 343). An empty body `f () { }` is a syntax error.

## Stubs: keeping the program runnable

The first version of the new report adds three functions that do nothing but `return`. This is not laziness, it is method:

"While developing our program, it is useful to keep the program in a runnable state. By doing this, and testing frequently, we can detect errors early in the development process." (TLC p. 344). "By adding the empty functions, called stubs in programmer-speak, we can verify the logical flow of our program at an early stage." (TLC p. 344).

The output with empty stubs shows a suspicious gap:

```html
            <p>Generated 03/19/2018 04:02:10 PM EDT, by me</p>
       </body>
```

"we see that there are some blank lines in our output after the timestamp, but we can't be sure of the cause." (TLC p. 345). So the stubs get voices:

```bash
report_uptime () {
        echo "Function report_uptime executed."
        return
}
```

"we now see that, in fact, our three functions are being executed." (TLC p. 345). That is the whole value of a stub: it turns "nothing happened" into "the function ran and produced nothing", which are different bugs.

Filling them in is then mechanical, and each one is a here document around a command:

```bash
report_uptime () {
      cat <<- _EOF_
              <h2>System Uptime</h2>
              <pre>$(uptime)</pre>
              _EOF_
      return
}
```

"we use a here document to output a section header and the output of the uptime command, surrounded by <pre> tags to preserve the formatting of the command." (TLC p. 346). `report_disk_space` wraps `df -h` the same way. `report_home_space` wraps `du -sh /home/*` — "This, however, is not a complete solution to the problem." (TLC p. 346), because many systems make home directories unreadable to others, so the function "will work only if our script is run with superuser privileges" (TLC p. 346). On this machine, as it happens, `/home` has exactly one user directory and `du -sh ~` works, but a multi-user server would show permission errors for every other home. TLC's fix — make the script adapt to the user's privileges — is `id -u` checks, which lesson 21's `getty-static.service` used for a different purpose.

## Local variables

"In the scripts we have written so far, all the variables (including constants) have been global variables." (TLC p. 343). "Inside shell functions, it is often desirable to have local variables. Local variables are accessible only within the shell function in which they are defined and cease to exist once the shell function terminates." (TLC p. 343).

```console
$ ./local-vars
global:  foo = 0
funct_1: foo = 1
global:  foo = 0
funct_2: foo = 2
global:  foo = 0
```

Two functions, the same variable name, both `local foo`; neither disturbs the global `foo=0`. Without `local`, the same script would be a bug:

```console
$ bash -c 'foo=0; f () { foo=9; }; f; echo "after=$foo"'
after=9
```

"Having local variables allows the programmer to use variables with names that may already exist, either in the script globally or in other shell functions, without having to worry about potential name conflicts." (TLC p. 343). The payoff is stated as portability: "It also allows shell functions to be written so that they can be portable. That is, they may be cut and pasted from script to script, as needed." (TLC p. 344).

Two habits worth adopting on top of the book:

- Declare **all** function-local variables with `local`, including loop counters, and declare them on one line (`local i rc=0`) so the intent is visible at the top of the function.
- Remember `local` is bash-specific. Under `#!/bin/sh` (dash), `local` exists but with different semantics — another reason lesson 24's shebang matters.

## Functions versus aliases

"Shell functions make excellent replacements for aliases and are actually the preferred method of creating small commands for personal use." (TLC p. 347), because "Aliases are limited in the kind of commands and shell features they support, whereas shell functions allow anything that can be scripted." (TLC p. 347). TLC's example adds `ds` to `.bashrc`:

```bash
ds () {
      echo "Disk Space Utilization For $HOSTNAME"
      df -h
}
```

That is lesson 23's advice — HLW's "avoid aliases when you can write a function" — arrived at from the other book.

## Subshells

"Say you need to alter the environment in a shell slightly but don't want a permanent change." (HLW PDF p. 348). The answer is "a subshell, an entirely new shell process that you can create just to run a command or two. The new shell has a copy of the original shell's environment, and when the new shell exits, any changes you made to its shell environment disappear" (HLW PDF p. 348).

```console
$ (cd /tmp; echo "inside: $PWD"); echo "outside: $PWD"
inside: /tmp
outside: /tmp/s26
$ X=1; (X=2; echo "in: $X"); echo "out: $X"
in: 2
out: 1
```

"To use a subshell, put the commands to be executed by the subshell in parentheses." (HLW PDF p. 348). Both `cd` and variable assignment are contained. That is a much better tool than the `cd … ; cd -` dance.

For a *single* command, the same effect has a built-in syntax that avoids the subshell entirely: "There is even a built-in syntax that avoids the subshell: `PATH=/usr/confusing:$PATH uglyprogram`" (HLW PDF p. 348). Verified:

```console
$ (PATH=/usr/confusing:$PATH; echo "in: $PATH"); echo "out: $PATH"
in: /usr/confusing:/usr/local/bin:/usr/bin:/bin
out: /usr/local/bin:/usr/bin:/bin
```

"Pipes and background processes work with subshells, too." (HLW PDF p. 348) — HLW's example is `tar cf - orig | (cd target; tar xvf -)`, which copies a tree. That is a genuinely useful pattern and also a genuinely dangerous one, hence the book's own warning: "Double-check this sort of command before you run it to make sure that the target directory exists and is completely separate from the orig directory." (HLW PDF p. 349). I did not run it here — a typo in that command can overwrite a tree.

**The subshell trap that bites every shell programmer** is the pipeline. Each side of a `|` runs in a subshell, so variable changes on the left are lost:

```console
$ printf 'x\n' | while read l; do COUNT=$((COUNT+1)); done; echo "COUNT=$COUNT"
COUNT=
```

The loop ran (in a subshell), incremented a copy, and the copy died. Fixes: process substitution (`while read l; do …; done < <(printf …)`), or `shopt -s lastpipe` in bash, or restructure so the accumulation happens inside the subshell and prints.

## Including other files

"If you need to include another file in your shell script, use the dot (.) operator." (HLW PDF p. 349):

```console
$ cat config.sh
GREETING="hello from config.sh"
$ bash -c '. ./config.sh; echo "$GREETING"'
hello from config.sh
```

"This 'include' file syntax does not start a subshell, and it can be useful for a group of scripts that need to use a single configuration file." (HLW PDF p. 349). The "does not start a subshell" part is the whole point, and it is testable: sourcing keeps you in the same process, while *executing* the file spawns one.

```console
$ bash -c '. ./config.sh; echo "after source: pid=$$"'
after source: pid=172281
$ bash -c 'bash -c "echo child: \$\$"; echo "parent: $$"'
child: 172283
parent: 172282
```

That is also why `./config.sh` failed with `Permission denied` here — it is a data file, not a program, and it has no execute bit. Configuration files are *sourced*, not run. (The same distinction makes lesson 23's `source ~/.bashrc` work at all.)

## Reading user input

"The read command reads a line of text from the standard input and stores the text in a variable." (HLW PDF p. 349):

```console
$ printf 'first line\nsecond\n' | { read a; read b; echo "a=$a b=$b"; }
a=first line b=second
```

`read` returns nonzero at end of input, which is why `while read line; do …; done < file` terminates. `-p` supplies a prompt, `-r` stops backslash mangling (`read -r` is what you want in loops), and with no variable name the line lands in `REPLY`:

```console
$ printf 'abc\n' | { read -p "" REPLY; echo "REPLY=$REPLY"; }
REPLY=abc
```

"The shell is so feature-rich that it's difficult to condense its important elements into a single chapter." (HLW PDF p. 349) — and the warning that follows is the most valuable sentence in the section: "at a certain point (especially when you start using the read builtin), you have to ask yourself if you're still using the right tool for the job." (HLW PDF p. 349).

## When not to write a shell script

"Remember what shell scripts do best: manipulate simple files and" (HLW PDF p. 349) commands. "if you find yourself writing something that looks convoluted, especially if it involves complicated string or arithmetic operations, you should probably look to a scripting language like Python, Perl, or awk." (HLW PDF p. 350).

The practical test I use: if the script needs more than one data structure beyond strings and arrays of strings, it is already past the point where bash is the cheap choice. Interactive menus, arithmetic-heavy reports, string parsing with edge cases — all of those are cheaper in Python, and *maintaining* them is much cheaper.

## Why it works

A function is not a new process. It is a name bound to a block of text that the shell executes *in the current shell*, which is why a function can change your current directory, set variables and alter your environment — and why `local` is needed to undo that power. A subshell, by contrast, is a real `fork()`: a new process with a copy of the environment, immune to everything you do inside it. `source`/`.` is the third case: the text is read and executed by the current shell *without* a fork, which is how configuration works and how a function library gets loaded.

Three mechanisms, three different scopes — and the whole vocabulary of shell programming follows from picking the right one.

## When to use what

| Need | Use | Scope |
| --- | --- | --- |
| A named block reused in one script | function | current shell |
| A variable that must not leak | `local` inside a function | function |
| Temporary `cd` or `PATH` change | `( … )` | subshell |
| One command with a modified environment | `VAR=x command` | that command |
| Shared configuration for several scripts | `. config.sh` | current shell |
| A private command for yourself | function in `~/.bashrc` | your shell |
| Something beyond strings and simple arithmetic | another language | — |

## Limits and failure modes

- **A function must be defined before it is called**; otherwise bash looks in `PATH` and reports `command not found`.
- **`return` is not `exit`.** `return` leaves the function, `exit` leaves the script (and, if sourced, your shell).
- **A function's "return value" is a status, not data.** Data comes back via stdout and `$( )`.
- **`local` is bash-specific**, and its behaviour under `sh` differs.
- **Empty function bodies are syntax errors** — put `return` (or `:` ) in a stub.
- **Pipeline subshells lose variable changes** — the `COUNT=` bug above.
- **`$(``function`)` runs it in a subshell**, so a function that `cd`s has no effect on the caller.
- **`source`ing an executable-looking file can run it twice** if you also execute it.
- **Deep `read` loops without `-r`** mangle backslashes; without `IFS=` they strip leading whitespace.

## Connections

- **Lesson 25**'s variables and `$?` are the vocabulary; `local` and `return 7` are its scope and status rules.
- **Lesson 24**'s shebang decides whether `local`/`function` even exist.
- **Lesson 23**'s `.bashrc` is where a personal function library lives; lesson 06's `PATH` explains why a bare name is looked up there.
- **Lesson 21**'s unit files call scripts; a script that "keeps running" is a service that stays up.
- **Lesson 27** uses `return`/`exit` statuses for every `if`, and **lesson 38** assembles the deploy script from these parts.

## Check yourself

1. Why must a function definition appear before its call in a script?
2. What is the difference between `return` in a function and `exit` in a script?
3. A function sets `x=5` without `local`; another function reads `x`. Is that a bug?
4. Why does `printf 'x\n' | while read l; do n=$((n+1)); done; echo $n` print nothing useful?
5. `( cd /tmp; pwd )` versus `cd /tmp; pwd` — what is the difference, and which one is reversible?
6. What does `. config.sh` do that `./config.sh` does not?
7. Why are stubs with `echo` better than stubs with nothing?

### Answers

1. bash resolves a name at execution time: definitions create names as the shell reads them, so a call encountered earlier is looked up as an external command and fails with `command not found`.
2. `return` ends the function and hands a status to the caller, which continues; `exit` ends the whole shell/script.
3. Yes, if either expects its own value. Without `local`, the assignment is global and the other function sees it. This is exactly the `after=9` transcript.
4. The `while` loop runs in a subshell (the right side of a pipe), so `n` is incremented in a child that exits. The parent's `n` is untouched (empty).
5. The first runs `cd` in a subshell: the parent's directory is unchanged. The second changes the current shell's directory permanently. The parenthesised form is reversible by construction.
6. `.` reads and executes the file in the *current* shell, so variables and functions it defines survive; `./config.sh` requires execute permission and runs it as a separate program, so its variables die with it.
7. A silent stub is indistinguishable from a stub that never ran, or from a function that was never defined. The `echo` proves the call happened, which is precisely what stub testing is trying to establish.

## Exercises

1. Write `step.sh` with the function defined *after* the call, run it, and read the error carefully. Then move the definition and confirm.
2. Reproduce `local-vars` and then delete both `local` lines. Predict each line of output before running.
3. Make a stub for one report function that echoes its name, run it, then replace the stub with `df -h` inside a here document and compare outputs.
4. Demonstrate the pipeline-subshell problem, then fix it two ways: process substitution and `shopt -s lastpipe`.
5. Put a `ds` function in `~/.bashrc`, source it, and call it. Then try to call it from a script — what happens, and why?
6. Write two scripts that `. config.sh` and show that a variable set there is visible in both. Then run `config.sh` directly and explain the error.
7. Take a 40-line script with no functions and split it into three functions with `local` variables. Measure the line count before and after, and say honestly whether it got easier to read.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Top-down design named | TLC p. 340 | "This process of identifying the top-level steps and developing increasingly detailed views of those steps is called top-down design." |
| Well suited to shell | TLC p. 340 | "Top-down design is a common method of designing programs and one that is well suited to shell programming in particular." |
| The three new sections | TLC p. 341 | "We could create these additional commands in two ways. We could write three separate scripts and place them in a directory listed in our PATH, or we could embed the scripts within our program as shell functions." |
| Functions are mini-scripts | TLC p. 341 | "shell functions are “mini-scripts” that are located inside other scripts and can act as autonomous programs." |
| Preferred form | TLC p. 342 | "Here is the simpler (and generally preferred) form:" |
| Both forms equivalent | TLC p. 342 | "Both forms are equivalent and may be used interchangeably." |
| Define before calling | TLC p. 342 | "Note that for function calls to be recognized as shell functions and not interpreted as the names of external programs, shell function definitions must appear in the script before they are called." |
| Names follow variable rules | TLC p. 343 | "Shell function names follow the same rules as variables. A function must contain at least one command. The return command (which is optional) satisfies the requirement." |
| Globals so far | TLC p. 343 | "In the scripts we have written so far, all the variables (including constants) have been global variables." |
| What locals are | TLC p. 343 | "Inside shell functions, it is often desirable to have local variables. Local variables are accessible only within the shell function in which they are defined and cease to exist once the shell function terminates." |
| Why locals | TLC p. 343 | "Having local variables allows the programmer to use variables with names that may already exist, either in the script globally or in other shell functions, without having to worry about potential name conflicts." |
| Locals aid portability | TLC p. 344 | "It also allows shell functions to be written so that they can be portable. That is, they may be cut and pasted from script to script, as needed." |
| Stay runnable | TLC p. 344 | "While developing our program, it is useful to keep the program in a runnable state. By doing this, and testing frequently, we can detect errors early in the development process." |
| Stubs | TLC p. 344 | "By adding the empty functions, called stubs in programmer-speak, we can verify the logical flow of our program at an early stage." |
| Blank lines are ambiguous | TLC p. 345 | "we see that there are some blank lines in our output after the timestamp, but we can’t be sure of the cause." |
| Feedback proves execution | TLC p. 345 | "we now see that, in fact, our three functions are being executed." |
| <pre> preserves formatting | TLC p. 346 | "we use a here document to output a section header and the output of the uptime command, surrounded by <pre> tags to preserve the formatting of the command." |
| Home space is incomplete | TLC p. 346 | "This, however, is not a complete solution to the problem." |
| Needs root | TLC p. 346 | "will work only if our script is run with superuser privileges" |
| Functions beat aliases | TLC p. 347 | "Shell functions make excellent replacements for aliases and are actually the preferred method of creating small commands for personal use." |
| Aliases are limited | TLC p. 347 | "Aliases are limited in the kind of commands and shell features they support, whereas shell functions allow anything that can be scripted." |
| Subshells for temporary change | HLW PDF p. 348 | "Say you need to alter the environment in a shell slightly but don’t want a permanent change." |
| Subshell definition | HLW PDF p. 348 | "a subshell, an entirely new shell process that you can create just to run a command or two. The new shell has a copy of the original shell’s environment, and when the new shell exits, any changes you made to its shell environment disappear" |
| Parentheses make a subshell | HLW PDF p. 348 | "To use a subshell, put the commands to be executed by the subshell in parentheses." |
| Single-command form | HLW PDF p. 348 | "There is even a built-in syntax that avoids the subshell:" |
| Pipes use subshells | HLW PDF p. 348 | "Pipes and background processes work with subshells, too." |
| tar warning | HLW PDF p. 349 | "Double-check this sort of command before you run it to make sure that the target directory exists and is completely separate from the orig directory." |
| Including files | HLW PDF p. 349 | "If you need to include another file in your shell script, use the dot (.) operator." |
| No subshell for includes | HLW PDF p. 349 | "This “include” file syntax does not start a subshell, and it can be useful for a group of scripts that need to use a single configuration file." |
| read definition | HLW PDF p. 349 | "The read command reads a line of text from the standard input and stores the text in a variable." |
| Shell is feature-rich | HLW PDF p. 349 | "The shell is so feature-rich that it’s difficult to condense its important elements into a single chapter." |
| Ask if it is the right tool | HLW PDF p. 349 | "at a certain point (especially when you start using the read builtin), you have to ask yourself if you’re still using the right tool for the job." |
| What scripts do best | HLW PDF p. 349 | "Remember what shell scripts do best: manipulate simple files and" |
| When to switch languages | HLW PDF p. 350 | "if you find yourself writing something that looks convoluted, especially if it involves complicated string or arithmetic operations, you should probably look to a scripting language like Python, Perl, or awk." |
