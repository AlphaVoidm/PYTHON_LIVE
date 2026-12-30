# Loops: while, until and for

Loops are where the shell stops being a convenient way to run commands and starts being a programming language. All three loop forms in bash rest on the same mechanism as lesson 27's `if` — an exit status decides whether to go round again — plus one construct, `for`, that exists purely to walk a list.

## The shape of a loop

TLC's carrot: steps 1–6, where "steps 4 through 7 form a loop. The actions within the loop are repeated until the condition, 'entire carrot sliced,' is reached." (TLC p. 376). In bash:

```bash
#!/bin/bash
# while-count: display a series of numbers
count=1
while [[ "$count" -le 5 ]]; do
      echo "$count"
      count=$((count + 1))
done
echo "Finished."
```

```console
$ ./while-count
1
2
3
4
5
Finished.
```

"Like if, while evaluates the exit status of a list of commands. As long as the exit status is zero, it performs the commands inside the loop." (TLC p. 377). The trace is worth following exactly: count starts at 1; `[[ ]]` succeeds; the body prints and increments; "At the end of each cycle, the [[]] command is repeated. After 5 iterations of the loop, the value of count has increased to 6, the [[]] command no longer returns an exit status of zero, and the loop terminates." (TLC p. 377).

Three things to notice in five lines of bash:

- `[[ ]]` is evaluated **before** each iteration, not after — so a loop can run zero times.
- The increment is `count=$((count + 1))`, not `count++`: arithmetic expansion is lesson 25's `$(( ))`, and `((count++))` works too but returns a status that trips people up when the value is 0.
- The exit status of the *last* command in the body is irrelevant to whether the loop continues; only the condition matters.

## until: the same loop, negated

```console
$ bash -c 'count=1; until [[ "$count" -gt 5 ]]; do echo "$count"; count=$((count+1)); done; echo Finished.'
1
2
3
4
5
Finished.
```

TLC's version uses the same body and the opposite test, and the book's advice on choosing between them is refreshingly practical: "The decision of whether to use the while or until loop is usually a matter of choosing the one that allows the clearest test to be written." (TLC p. 380).

## break and continue

"bash provides two builtin commands that can be used to control program flow inside loops. The break command immediately terminates a loop, and program control resumes with the next statement following the loop. The continue command causes the remainder of the loop to be skipped, and program control resumes with the next iteration of the loop." (TLC p. 378).

```console
$ bash -c 'for i in 1 2 3 4 5; do [[ $i == 3 ]] && continue; [[ $i == 5 ]] && break; echo "i=$i"; done'
i=1
i=2
i=4
```

`3` was skipped by `continue`, `4` printed, and `5` never printed because `break` ended the loop. (If `5` had merely been skipped it would look the same — so when you use `break`, put something after the loop to prove it was reached.)

The idiom that makes `break` necessary is the endless loop:

```bash
while true; do
      ...
      if [[ "$REPLY" == 0 ]]; then break; fi
done
```

"In this version of the script, we set up an endless loop (one that never terminates on its own) by using the true command to supply an exit status to while. Since true will always exit with an exit status of zero, the loop will never end. This is a surprisingly common scripting technique." (TLC p. 379). It is also a four-line recipe for a hung script if the `break` is unreachable — which is why the condition belongs where a reader can see it, not buried three `if`s deep.

`continue` in TLC's menu script is used for a subtle reason: "The continue command has been included at the end of the other script choices to allow for more efficient execution. By using continue, the script will skip over code that is not" (TLC p. 379) needed for that branch.

Both take a count (`break 2` leaves two levels of loop), which matters as soon as you nest — and nesting is where shell loops start to look like a bad idea.

## for: the traditional form

"The original for command's syntax is as follows: `for variable [in words]; do commands done`" (TLC p. 413) — "where variable is the name of a variable that will increment during the execution of the loop, words is an optional list of items that will be sequentially assigned to variable" (TLC p. 414).

```console
$ for i in A B C D; do echo $i; done
A
B
C
D
$ for i in {A..D}; do echo $i; done
A
B
C
D
$ for i in distros*.txt; do echo "$i"; done
distros-a.txt
distros-b.txt
```

"The really powerful feature of for is the number of interesting ways we can create the list of words." (TLC p. 414) — brace expansion (lesson 06), pathname expansion (lesson 06 again), and command substitution. All three produce a list of words; all three can produce the *wrong* list:

```console
$ for i in nope*.xyz; do echo "iter: $i"; done
iter: nope*.xyz
```

"Pathname expansion provides a nice, clean list of pathnames that can be processed in the loop. The one precaution needed is to check that the expansion actually matched something." (TLC p. 414). With no match, the literal pattern is passed through and the loop runs once with a nonsense filename — which in a `rm` or `mv` loop is how data disappears. Two fixes: test inside (`[[ -e "$i" ]] || continue`), or turn on the option that makes an unmatched glob expand to nothing:

```console
$ bash -c 'shopt -s nullglob; for i in nope*.xyz; do echo "iter: $i"; done; echo "loop done, nullglob on"'
loop done, nullglob on
```

Now the loop body never runs. `nullglob` is one of the few shell options worth putting in a script permanently.

Without `in words`, a `for` loop iterates over the **positional parameters**, which is the standard way to process a script's arguments (lesson 30 will lean on this):

```bash
for arg; do echo "$arg"; done
```

TLC's `longest-word` script shows the other direction — `for` over command substitution — and a deliberate exception to the quoting rule: "contrary to our usual practice, we do not surround the command substitution $(strings \"$1\") with double quotes. This is because we actually want word splitting to occur to give us our list." (TLC p. 415). Quoting it would make the list a single word containing the entire file.

That is the general principle: **quoting suppresses word splitting, and word splitting is exactly what `for` needs to see a list.** When you want one item, quote; when you want a list, do not.

## for: the C form

"Recent versions of bash have added a second form of the for command" (TLC p. 416), equivalent to a three-part C loop:

```c
for (( expression1 )); do ... done
```

TLC spells out the mapping — `expression1` initialises, `expression2` decides when to stop, `expression3` runs after each iteration (TLC p. 417):

```console
$ for (( i=0; i<5; i=i+1 )); do echo $i; done
0
1
2
3
4
```

"The C language form of for is useful anytime a numeric sequence is needed." (TLC p. 417). In practice it is the right choice for counted loops and the wrong choice for lists; `for i in $(seq 1 5)` works too but starts a subprocess and makes the loop's bounds harder to read.

### Why the variable is called `i`

TLC wastes half a page on this, and it is the most charming digression in the book: `i` comes from Fortran, where "undeclared variables starting with the letters I, J, K, L, and M are automatically typed as integers" (TLC p. 416), so programmers used I, J, K for temporary variables. Along with the Fortran witticism TLC quotes, the practical takeaway is the opposite of tradition: `for file in …` documents itself, and short loop variables are a habit inherited from a language nobody in this course writes.

## Loops over files and streams

"while and until can process standard input. This allows files to be processed with while and until loops." (TLC p. 380):

```console
$ cat distros.txt
slackware 14.1 2013
debian 12 2023
ubuntu 22.04 2022
$ while read distro version release; do
>   printf "Distro: %s\tVersion: %s\tReleased: %s\n" "$distro" "$version" "$release"
> done < distros.txt
Distro: slackware	Version: 14.1	Released: 2013
Distro: debian	Version: 12	Released: 2023
Distro: ubuntu	Version: 22.04	Released: 2022
```

"To redirect a file to the loop, we place the redirection operator after the done statement." (TLC p. 380) — not after `while`, and not inside the body. `read` splits on `IFS` (default: space, tab, newline) into the named variables, with the last variable taking the rest of the line.

"The read command will exit after each line is read, with a zero exit status until the end-of-file is reached. At that point, it will exit with a non-zero exit status, thereby terminating the loop." (TLC p. 380):

```console
$ printf 'a\n' | { read x; echo "first rc=$?"; read y; echo "second rc=$?"; }
first rc=0
second rc=1
```

That is the loop's stopping condition, and it is why `while read` is the canonical way to read a file line by line in shell.

### The pipe trap, again (and its fixes)

"It is also possible to pipe standard input into a loop" (TLC p. 380) — but "since a pipe will execute the loop in a subshell, any variables created or assigned within the loop will be lost when the loop terminates." (TLC p. 381):

```console
$ n=0; sort distros.txt | while read d v r; do n=$((n+1)); done; echo "n=$n"
n=0
```

The loop ran three times and the counter died with the subshell. This is lesson 26's `COUNT=` bug in its natural habitat, and there are three honest fixes:

```console
$ n=0; while read d v r; do n=$((n+1)); done < <(sort distros.txt); echo "n=$n"
n=3
$ shopt -s lastpipe; n=0; sort distros.txt | while read d v r; do n=$((n+1)); done; echo "n=$n"
n=3
```

`done < <(command)` is process substitution: the loop stays in the current shell and only the *input* comes from a child. `lastpipe` makes the last stage of a pipeline run in the current shell. Both are bash-specific, and both are better than the third option — echoing the answer out of the loop and capturing it — which works everywhere but makes the code harder to read:

```bash
n=$(sort distros.txt | wc -l)
```

## A real loop, end to end

TLC's final rewrite of `report_home_space` is the most honest example in the chapter, because it combines everything so far and admits the cost (TLC p. 418):

```bash
report_home_space () {
      local format="%8s%10s%10s\n"
      local i dir_list total_files total_dirs total_size user_name
      if [[ "$(id -u)" -eq 0 ]]; then
            dir_list=/home/*
            user_name="All Users"
      else
            dir_list="$HOME"
            user_name="$USER"
      fi
      echo "<h2>Home Space Utilization ($user_name)</h2>"
      for i in $dir_list; do
            total_files="$(find "$i" -type f | wc -l)"
            total_dirs="$(find "$i" -type d | wc -l)"
            total_size="$(du -sh "$i" | cut -f 1)"
            ...
      done
}
```

"We still test for the superuser, but instead of performing the complete set of actions as part of the if, we set some variables used later in a for loop." (TLC p. 418). That refactor — compute the list first, loop over it — is the single most useful structural idea in the chapter, because the loop body then contains no policy, only work.

Note also `local format=… "…\n"` with a real backslash-n, and `printf "$format"` to expand it. Lesson 25's warning applies: `\n` in a double-quoted string is *not* a newline until `printf` interprets it, which is exactly what happens here.

## Temporary files and trap

HLW's loop chapter closes with the thing that goes wrong when a loop is interrupted: "if the script is aborted, the temporary files could be left behind." (HLW PDF p. 343). The tool is `mktemp`, whose "argument is a template. The mktemp command converts the XXXXXX to a unique set of characters and creates an empty file with that name." (HLW PDF p. 343):

```console
$ T1=$(mktemp /tmp/im1.XXXXXX); echo "$T1"
/tmp/im1.18xCuJ
$ ls -l "$T1" | cut -c1-10
-rw-------
$ mktemp
/tmp/tmp.Ts2KfRtC9w
```

Two facts worth keeping: the file is created with mode 600 (unlike `> /tmp/foo`, which is world-readable and racy), and with no template the system picks the whole name. "When making such a file, make sure that the filename is distinct enough that no other programs will accidentally write to it." (HLW PDF p. 342).

Cleanup on interrupt is a signal handler — "use the trap command to create a signal handler to catch the signal that CTRL-C generates and remove the temporary files" (HLW PDF p. 343):

```bash
TMPFILE1=$(mktemp /tmp/im1.XXXXXX)
trap "rm -f $TMPFILE1; exit 1" INT
```

"You must use exit in the handler to explicitly end script execution, or the shell will continue running as usual after running the signal handler." (HLW PDF p. 343). That last sentence is the whole difference between a cleanup routine and a cleanup routine that lets the script keep going with a file it just deleted.

## Why it works

Every loop is "run a command list, read `$?`, decide". `while` and `until` differ only in which status continues. `for` adds a word list, expanded before the loop starts — which is why a glob in `for i in *.txt` is frozen at loop entry, and why creating a matching file inside the loop does not add iterations.

And the process model explains the traps: a loop that reads from a pipe lives in a subshell; a loop that reads from a redirected file does not. Same syntax, different process tree, different scope for your variables.

## When to use what

| Need | Use |
| --- | --- |
| Walk a list of files/words | `for x in …` |
| Count from A to B | `for ((i=A; i<B; i++))` |
| Loop while a condition holds | `while [[ … ]]` |
| Loop until a condition holds | `until [[ … ]]` |
| Read a file line by line | `while read …; done < file` |
| Read a command's output line by line | `while read …; done < <(cmd)` |
| Run forever with an exit condition | `while true; do … break; done` |
| Accumulate a count or a list from a pipe | process substitution or `lastpipe` |
| Loop over a script's arguments | `for arg; do … done` or `shift` |
| More than two levels of nesting | probably not a shell script |

## Limits and failure modes

- **Unmatched globs pass the pattern through** — guard with `[[ -e ]]` or `nullglob`.
- **Piped loops lose their variables** (subshell).
- **`read` without `-r`** mangles backslashes; without `IFS=` it strips leading/trailing whitespace.
- **A file whose last line lacks a newline** makes `while read` skip the final record — the classic `while read -r … || [[ -n $x ]]` idiom exists for this.
- **`while true` with an unreachable `break`** hangs, and a script has no timeout unless you add one.
- **`break`/`continue` inside `if` inside loop** reads ambiguously; prefer restructuring to a `case` with `break`.
- **Command substitution in `for`** splits on whitespace, so filenames with spaces split into several iterations.
- **Globs are expanded once, at loop entry.**
- **Arithmetic `((i++))` returns nonzero when the pre-increment value is 0**, so `set -e` plus `((i++))` exits on the first iteration.

## Connections

- **Lesson 27**'s exit statuses and `[[ ]]` are the loop conditions; this chapter is that machinery with a jump.
- **Lesson 06**'s globs and brace expansion supply `for`'s word lists.
- **Lesson 26**'s subshells explain the pipe trap; its functions are where loops are usually packaged.
- **Lesson 25**'s `$( )` and `$(( ))` are the two expansions loops run on.
- **Lesson 30**'s `shift` loops over arguments; **lesson 29**'s `read` loops over records.
- **Lesson 21**'s timers and **lesson 38**'s deploy script both loop over hosts and files.

## Check yourself

1. What decides whether a `while` loop body runs at all?
2. `for i in *.log` with no `.log` files — what happens, and why is it dangerous?
3. Why does `cmd | while read x; do n=$((n+1)); done` lose `n`, and what are two fixes?
4. What is the difference between `break` and `continue`, and where does each land?
5. `for ((i=0;i<3;i++))` versus `for i in 0 1 2` — when would you prefer each?
6. Why does `while read line; do …; done < file` keep its variables while `… | while read line` does not?
7. Why must a `trap` handler call `exit`?

### Answers

1. The exit status of the condition command, evaluated *before* the first iteration. If it is nonzero on entry, the body never runs.
2. The glob does not expand, so `i` takes the literal value `*.log` and the body runs once with a nonexistent filename. If the body deletes or moves `"$i"`, you may act on a path that a later file could legitimately have.
3. The pipe puts the `while` loop in a subshell; the counter is a copy. Fixes: `done < <(cmd)` (process substitution) or `shopt -s lastpipe` (bash runs the last pipeline stage in the current shell); a portable third option is to emit results from the loop and capture them.
4. `break` ends the loop and continues after `done`; `continue` ends the current iteration and re-tests the condition.
5. The C form when the count is derived from numbers (ranges, steps, bounds in variables); the list form when you are iterating over things. `seq`-based loops are a distant third.
6. `< file` is a redirection of an already-open file into the *current* shell's loop; `cmd |` runs each pipeline stage in its own process, so the loop is a child.
7. A signal handler runs, then the interrupted script resumes where it was. Without `exit`, the script continues with its temporary file deleted underneath it — the worst of both worlds.

## Exercises

1. Write `while-count` and then rewrite it as `until`. Which reads better, and why?
2. Make a loop that prints 1–10 but skips 5 and stops at 8. Use both `continue` and `break`, and prove the loop exited early by printing something after `done`.
3. Create a directory with files named `a b.txt` and `c.txt`. Loop over `*.txt` unquoted inside the body and see what breaks; fix it.
4. Reproduce the unmatched-glob problem and fix it with `nullglob`. Then check that `shopt -s nullglob` did not break anything else in the same shell.
5. Read `distros.txt` three ways (`< file`, `< <(sort …)`, `sort … |`), and count iterations in a variable. Which two give the right count?
6. Write a `while true` menu loop that exits on `0`, rejects invalid input, and can be interrupted with ctrl-C without leaving a temp file. Add the `trap`.
7. Time `for i in $(seq 1 1000)` against `for ((i=1;i<=1000;i++))`. Explain the difference.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Loops repeat until a condition | TLC p. 376 | "Steps 4 through 7 form a loop. The actions within the loop are repeated until the condition, “entire carrot sliced,” is reached." |
| while evaluates exit status | TLC p. 377 | "Like if, while evaluates the exit status of a list of commands. As long as the exit status is zero, it performs the commands inside the loop." |
| The condition is re-run each cycle | TLC p. 377 | "At the end of each cycle, the [[]] command is repeated. After 5 iterations of the loop, the value of count has increased to 6, the [[]] command no longer returns an exit status of zero, and the loop terminates." |
| break and continue defined | TLC p. 378 | "bash provides two builtin commands that can be used to control program flow inside loops. The break command immediately terminates a loop, and program control resumes with the next statement following the loop. The continue command causes the remainder of the loop to be skipped, and program control resumes with the next iteration of the loop." |
| Endless loops are normal | TLC p. 379 | "In this version of the script, we set up an endless loop (one that never terminates on its own) by using the true command to supply an exit status to while. Since true will always exit with an exit status of zero, the loop will never end. This is a surprisingly common scripting technique." |
| continue for efficiency | TLC p. 379 | "The continue command has been included at the end of the other script choices to allow for more efficient execution. By using continue, the script will skip over code that is not" |
| Clarity chooses while or until | TLC p. 380 | "The decision of whether to use the while or until loop is usually a matter of choosing the one that allows the clearest test to be written." |
| Loops can read stdin | TLC p. 380 | "while and until can process standard input. This allows files to be processed with while and until loops." |
| Redirect after done | TLC p. 380 | "To redirect a file to the loop, we place the redirection operator after the done statement." |
| read stops at EOF | TLC p. 380 | "The read command will exit after each line is read, with a zero exit status until the end-of-file is reached. At that point, it will exit with a non-zero exit status, thereby terminating the loop." |
| Pipes can feed loops | TLC p. 380 | "It is also possible to pipe standard input into a loop." |
| Pipes cost you the variables | TLC p. 381 | "since a pipe will execute the loop in a subshell, any variables created or assigned within the loop will be lost when the loop terminates." |
| for syntax | TLC p. 413 | "The original for command's syntax is as follows: for variable [in words]; do commands done" |
| for parts | TLC p. 414 | "where variable is the name of a variable that will increment during the execution of the loop, words is an optional list of items that will be sequentially assigned to variable" |
| Word lists are the power | TLC p. 414 | "The really powerful feature of for is the number of interesting ways we can create the list of words." |
| Unmatched globs pass through | TLC p. 414 | "Pathname expansion provides a nice, clean list of pathnames that can be processed in the loop. The one precaution needed is to check that the expansion actually matched something." |
| Unquoted substitution for lists | TLC p. 415 | "contrary to our usual practice, we do not surround the command substitution $(strings \"$1\") with double quotes. This is because we actually want word splitting to occur to give us our list." |
| C form arrives | TLC p. 416 | "Recent versions of bash have added a second form of the for command" |
| C form semantics | TLC p. 417 | "expression1 is used to initialize conditions for the loop, expression2 is used to determine when the loop is finished, and expression3 is carried out at the end of each iteration of the loop." |
| C form suits counting | TLC p. 417 | "The C language form of for is useful anytime a numeric sequence is needed." |
| Why i | TLC p. 416 | "undeclared variables starting with the letters I, J, K, L, and M are automatically typed as integers" |
| Refactor: list then loop | TLC p. 418 | "We still test for the superuser, but instead of performing the complete set of actions as part of the if, we set some variables used later in a for loop." |
| temp files leak | HLW PDF p. 343 | "if the script is aborted, the temporary files could be left behind." |
| mktemp takes a template | HLW PDF p. 343 | "The argument to mktemp is a template. The mktemp command converts the XXXXXX to a unique set of characters and creates an empty file with that name." |
| unique names matter | HLW PDF p. 342 | "When making such a file, make sure that the filename is distinct enough that no other programs will accidentally write to it." |
| trap for cleanup | HLW PDF p. 343 | "use the trap command to create a signal handler to catch the signal that CTRL-C generates and remove the temporary files" |
| handlers must exit | HLW PDF p. 343 | "You must use exit in the handler to explicitly end script execution, or the shell will continue running as usual after running the signal handler." |
