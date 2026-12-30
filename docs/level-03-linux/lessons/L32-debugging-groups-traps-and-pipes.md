# Troubleshooting, and the exotic corners: groups, subshells, traps, fifos

Two chapters in one lesson, because they answer the same question from opposite ends. TLC's troubleshooting chapter is how to find out why a script is wrong. TLC's "exotica" chapter is the handful of features — group commands, process substitution, traps, `wait`, named pipes — that you reach for when the simple version of a script is not enough.

## Three kinds of error

"One general class of errors is syntactic. Syntactic errors involve mistyping some element of shell syntax. The shell will stop executing a script when it encounters this type of error." (TLC p. 383).

TLC uses one small script and damages it three ways. The pristine version:

```bash
#!/bin/bash
number=1
if [ $number = 1 ]; then
      echo "Number is equal to 1."
else
      echo "Number is not equal to 1."
fi
```

### Missing quote

Delete the closing quote after the first `echo`:

```console
$ ./trouble
./trouble: line 6: unexpected EOF while looking for matching `"'
```

"It generates two errors. Interestingly, the line numbers reported by the error messages are not where the missing quote was removed but rather much later in the program." (TLC p. 384). The reason is exact: "subsequent if command is broken because the fi statement is now inside a quoted (but open) string." (TLC p. 385). Everything after the stray quote is data, so the shell keeps reading — past `else`, past the second `echo`, past `fi` — and only complains at end of file.

That is why the line number is a clue rather than an answer: **the error is where the shell noticed, not where the mistake is.** "In long scripts, this kind of error can be quite hard to find. Using an editor with syntax highlighting will help since, in most cases, it will display quoted strings in a distinctive manner from other kinds of shell syntax." (TLC p. 385) — one more reason lesson 24 cared about editors.

### Missing token

Remove the `;` before `then`:

```console
$ ./t2
./t2: line 5: syntax error near unexpected token `else'
./t2: line 5: `else'
```

"Again, the error message points to an error that occurs later than the actual problem." (TLC p. 385). Without the semicolon, `then` became an argument to `[`, so the `if` never got its `then` — and the parser only dies when it meets `else` in a place where no `if` body is open.

### Unanticipated expansion

The third error is the dangerous one, because the script *runs*:

```console
$ ./t3
./t3: line 3: [: =: unary operator expected
Number is not equal to 1.
```

"It's possible to have errors that occur only intermittently in a script. Sometimes the script will run fine, and other times it will fail because of the results of an expansion." (TLC p. 386). With `number=` (empty), the test `[ $number = 1 ]` becomes `[ = 1 ]` after expansion — lesson 27's unary-operator error. Note the second line: the script **continued** and printed the `else` branch, so a careless reader sees plausible output and a nonzero-looking message.

The fix is the rule from lesson 25: "It's easy to incorrectly code … Make it a rule to always enclose variables and command substitutions in double quotes unless word splitting is needed." (TLC p. 387):

```bash
if [ "$number" = 1 ]; then
```

## Syntax checking without running

Before looking for logic errors, check the parse. `bash -n` reads the whole file and executes nothing:

```console
$ bash -n ok && echo "syntax OK"
syntax OK
$ bash -n t2 || echo "t2 fails -n"
t2 fails -n
```

This catches the missing-quote and missing-token classes in one second, with no side effects. It does **not** catch the `[ = 1 ]` class, because that is an expansion error that only exists at runtime.

## Tracing

"When things go wrong, tracing can show you exactly what the shell is doing: `bash -x script` prints each command *after* expansion, prefixed with `+`:

```console
$ bash -x ok
+ number=1
+ '[' 1 = 1 ']'
+ echo equal
equal
```

Three facts appear that the script never shows you: the assignment happened, the test's expanded arguments were `1`, `=`, `1`, and the `if` was true. Almost every shell bug is visible in that output — an argument that is empty, a glob that expanded, a variable that is the wrong value.

The prefix is controllable: `PS4='+ $LINENO: '` gives line numbers, and `set -x`/`set +x` inside a script confines tracing to the suspicious part. TLC's advice for the general problem — "Finding the Problem Area" and "Examining Values During Execution" — comes down to inserting `echo` statements and using tracing to see the actual arguments rather than the ones you assumed.

## Logical errors and defensive programming

"Unlike syntactic errors, logical errors do not prevent a script from running. The script will run, but it will not produce the desired result because of a problem with its logic." (TLC p. 387). The two common kinds TLC names: "Incorrect conditional expressions" and "'Off by one' errors" (TLC p. 387).

TLC's example is a file-deletion script, which is the right example because it is the mistake that loses data. Starting point:

```bash
cd $dir_name
rm *
```

Improvements, in the book's order: quote it and make `rm` conditional — `cd "$dir_name" && rm *` — "This way, if the cd command fails, the rm command is not carried out." (TLC p. 388). Then check that the directory exists at all: `[[ -d "$dir_name" ]] && cd "$dir_name" && rm *` (TLC p. 388). Then the honest version:

```bash
if [[ ! -d "$dir_name" ]]; then
      echo "No such directory: '$dir_name'" >&2
      exit 1
fi
if ! cd "$dir_name"; then
      echo "Cannot cd to '$dir_name'" >&2
      exit 1
fi
if ! rm *; then
      echo "File deletion failed. Check results" >&2
fi
```

"Often, it is best to include logic to terminate the script and report an error when a situation such as the one shown previously occurs." (TLC p. 388). The unquoted `cd $dir_name` is the killer: with `dir_name` empty, `cd` goes home and `rm *` deletes the user's files. The `[[ ! -d ]]` guard is what turns that into an error message.

## Filenames are hostile

"Of particular concern are leading hyphens. For example, it's perfectly legal to have a file named -rf ~. Consider for a moment what happens when that filename is passed to rm." (TLC p. 389).

The defence is one character: `rm ./*` instead of `rm *`. "This will prevent a filename starting with a hyphen from being interpreted as a command option. As a general rule, always precede wildcards (such as * and ?) with ./ to prevent misinterpretation by commands." (TLC p. 389).

Two related habits worth adding:

- `rm -- *` uses the standard end-of-options marker (lesson 30 mentioned it for `xargs`).
- `find . -maxdepth 1 -name '*.tmp' -delete` avoids the glob entirely.

TLC's "Portable Filenames" sidebar also argues for constraining names to the POSIX set — `A–Z a–z 0–9 . _ -` — because everything else eventually breaks *some* program, and lesson 19's inode-with-a-slash story is the same lesson from the filesystem side.

## Testing

"Testing is an important step in every kind of software development, including scripts." (TLC p. 390). The cheap version of testing for shell scripts: replace the destructive command with `echo`, run it on real data, read the output, then remove the `echo`:

```bash
echo rm "$dir_name"/*     # safe dry run
```

"we place an exit command to conclude the test and prevent any other part of the script from being carried out" (TLC p. 391) — and marker comments so you can find the test scaffolding again.

"To perform useful testing, it's important to develop and apply good test cases. This is done by carefully choosing input data or operating conditions that reflect edge and corner cases." (TLC p. 391). For the deletion script the three cases are stated plainly: "dir_name contains the name of an existing directory", "dir_name contains the name of a nonexistent directory", "dir_name is empty" (TLC p. 391). That is the whole discipline: enumerate the states the variable can be in, and run each one. The empty case is the one that deletes your home directory.

"Design Is a Function of Time" (TLC p. 390) is the honest framing: a throwaway script needs nothing, a production script needs guards, comments and tests, and neither is wrong — the error is confusing the two.

## Group commands and subshells

TLC's vocabulary here is worth getting straight, since lesson 26 covered subshells from HLW's side:

| Form | Runs in | Changes persist? |
| --- | --- | --- |
| `{ cmd1; cmd2; }` | current shell | yes |
| `( cmd1; cmd2 )` | a child shell | no |

"Whereas a group command executes all of its commands in the current shell, a subshell (as the name suggests) executes its commands in a child copy of the current shell. This means the environment is copied and given to a new instance of the shell. When the subshell exits, the copy of the environment is lost, so any changes made to the subshell's environment (including variable assignment) are lost as well. Therefore, in most cases, unless a script requires a subshell, group commands are preferable to subshells." (TLC p. 451).

Measured:

```console
$ ( cd /tmp; echo "subshell pwd=$PWD" ); echo "parent pwd=$PWD"
subshell pwd=/tmp
parent pwd=/tmp/s32
$ x=0; (x=1; echo "subshell x=$x"); echo "after subshell x=$x"
subshell x=1
after subshell x=0
$ { x=2; echo "group x=$x"; }; echo "after group x=$x"
group x=2
after group x=2
```

Two syntax details that produce the most confusing error messages in shell: the braces need a space after `{` and a semicolon (or newline) before `}`, and the parentheses do not. `{cd /tmp;}` is a "command not found" for a program called `{cd`.

The real use of a group command is to send a *whole block's* output into one pipe:

```bash
{ for i in "${!owners[@]}"; do printf "%s\n" "$i"; done } | sort
```

TLC's line-by-line walk through that script explains why the braces are needed: "This permits the entire output of the loop to be piped into the sort command. This is necessary because the expansion of the array elements is not sorted." (TLC p. 451). A `for` loop cannot be piped directly; a group command wrapping it can.

## Process substitution

"Process substitution allows us to treat the output of a subshell as an ordinary file for purposes of redirection. In fact, since it is a form of expansion, we can examine its real value." (TLC p. 452):

```console
$ echo <(echo "foo")
/dev/fd/63
```

"By using echo to view the result of the expansion, we see that the output of the subshell is being provided by a file named /dev/fd/63." (TLC p. 452). That is lesson 18's `/dev/fd` (a symlink to `/proc/self/fd`) doing something useful: the shell started a background process, connected its stdout to a pipe, and handed you the pipe's path as a filename.

"Process substitution is often used with loops containing read" (TLC p. 452):

```console
$ while read k v; do echo "k=$k v=$v"; done < <(sort pairs)
k=a v=1
k=b v=2
```

That is lesson 28's fix for the piped-loop variable loss, and this is the syntax it comes from. It is also the only way to feed *two* streams to a command that takes two filenames:

```console
$ diff <(cat f1) <(cat f2)
2c2
< two
---
> three
```

`diff` needs two file arguments; `<(...)` manufactures two that do not exist on disk. The classic real-world version is `diff <(ssh host cat /etc/conf) /etc/conf`.

## Traps

"We can add this capability to our scripts, too." (TLC p. 453) — respond to signals. The simplest form replaces the default behaviour:

```bash
#!/bin/bash
trap 'echo "I am ignoring you."' INT
for i in {1..3}; do echo "Iteration $i of 3"; done
```

`trap 'command' SIGNAL` runs the command when the signal arrives, instead of dying. TLC's demo prints the message on ctrl-C and keeps looping. "Constructing a string to form a useful sequence of commands can be awkward, so it is common practice to specify a shell function as the command." (TLC p. 454):

```bash
exit_on_signal_SIGTERM () { echo "Script terminated." 2>&1; exit 0; }
trap exit_on_signal_SIGTERM SIGTERM
```

Verified by sending the signal to ourselves:

```console
$ ./trap2
start
cleaning up
rc=0
```

`kill -TERM $$` delivered TERM; the handler ran, printed, and `exit 0` ended the script — `not reached` never printed. Without the `exit`, the handler would run and the script would **continue**, which is lesson 28's warning about trap handlers in its native habitat.

`trap … EXIT` is the special case that fires however the script ends:

```console
$ bash -c 'trap "echo bye" EXIT; echo hi'
hi
bye
```

That is the right place for cleanup of temporary files: one handler, always runs, no matter which `exit` path was taken.

Signal numbers versus names: names (`INT`, `TERM`, `HUP`, `EXIT`) are portable and readable; numbers are a legacy. `kill -l` lists the mapping — and lesson 16's signal table is the reference for which ones can be caught (`KILL` and `STOP` cannot).

## Temporary files, again

"One reason signal handlers are included in scripts is to remove temporary files" (TLC p. 455), and TLC's naming advice predates `mktemp`:

```bash
tempfile=/tmp/$(basename $0).$$.$RANDOM
```

"However, since the directory is shared, this poses certain security concerns, particularly for programs running with superuser privileges … it is important to give temporary files nonpredictable file names. This avoids an exploit known as a temp race attack." (TLC p. 455). `$$` and `$RANDOM` make it unlikely; `mktemp` (lesson 28) makes it safe *and* creates the file atomically with mode 600. Prefer `mktemp`; use this form only when you need a name you can reconstruct.

## Asynchronous execution with `wait`

"It is sometimes desirable to perform more than one task at the same time." (TLC p. 456) — background jobs plus `wait`:

```console
$ bash -c 'sleep 0.2 & pid=$!; echo "child=$pid"; wait $pid; echo "child done, rc=$?"'
child=174048
child done, rc=0
```

"the pid variable [is assigned] the value of the $! shell parameter, which will always contain the process ID of the last job put into the background" (TLC p. 457), and "The parent script continues and then executes a wait command with the PID of the child process. This causes the parent script to pause until the child script exits" (TLC p. 457).

`wait` with no arguments waits for *all* children, and its exit status is the status of the last one — which is a classic source of "my script succeeded although one job failed". Collect PIDs in an array (lesson 31) and `wait` each one if you need per-job status. And note `wait $pid` returns the child's exit status, which is how a parallel wrapper reports failure at all.

## Named pipes

"In most Unix-like systems, it is possible to create a special type of file called a named pipe." (TLC p. 457). "First, we must create a named pipe. This is done using the mkfifo command." (TLC p. 458):

```console
$ mkfifo pipe1; ls -l pipe1 | cut -c1-11
prw-r--r--
$ ( echo "hello through the pipe" > pipe1 & ); cat < pipe1
hello through the pipe
```

"the first letter in the attributes field is p, indicating that it is a named pipe." (TLC p. 458) — lesson 19's file-type letters, and lesson 18's notion of a file that is not on disk.

The behaviour that surprises everyone the first time: "After we press enter, the command will appear to hang. This is because there is nothing receiving data from the other end of the pipe yet. When this occurs, it is said that the pipe is blocked." (TLC p. 458). An `open()` for write on a fifo blocks until a reader appears, and vice versa. That is a feature — it is how two unrelated processes rendezvous without knowing each other's PIDs — and a footgun when a script hangs with no output.

Modern uses: a fifo as a tee for a command that takes a filename but you have a stream; a socket-like rendezvous between a service and a client; and `mkfifo` plus `exec 3<>` as a way to avoid the piped-loop subshell.

## Why it works

All five features come from the same Unix vocabulary lesson 18 and 20 established. `{ }` and `( )` differ only in whether `fork()` happens. `<(...)` is `/dev/fd/N` plus a background process — the kernel's procfs doing the work. `trap` is `sigaction(2)` exposed as a shell builtin, so handlers run between commands, never inside one. `wait` is `waitpid(2)`. A fifo is a pipe with a name in the filesystem, so unrelated processes can find it.

None of this is shell-specific magic; it is the process and file model, with syntax on top.

## When to use what

| Need | Use |
| --- | --- |
| Pipe a block's output | `{ …; } \| cmd` |
| Temporary `cd`/variable change | `( … )` |
| Feed a command from a command | `< <(cmd)` |
| Two inputs to one command | `diff <(a) <(b)` |
| Clean up on any exit | `trap cleanup EXIT` |
| Ignore a signal | `trap '' INT` |
| Run jobs in parallel | `cmd &` + `wait` |
| Rendezvous without a server | `mkfifo` |
| Safe temp file | `mktemp` |
| Find a bug | `bash -n`, then `bash -x`, then `set -x` |

## Limits and failure modes

- **Error line numbers point after the mistake** for quoting and token errors.
- **`bash -n` cannot catch runtime expansion errors** — `[ = 1 ]` passes the parse.
- **Unquoted `$var` in `[ ]`** produces "unary operator expected" and a script that keeps going.
- **`cd $dir && rm *` with an empty variable deletes your home.**
- **`rm *` with a file named `-rf`** does what you fear; use `./*` or `--`.
- **`{ }` needs spaces and a semicolon; `( )` does not.**
- **Subshells lose variable changes** — the same trap as lessons 26 and 28.
- **A trap handler that does not `exit` lets the script continue** after the "cleanup".
- **`wait` with no PID returns the last job's status**, not the first failure.
- **`$!` is only the *most recent* background job.**
- **Reading from a fifo with no writer blocks forever**; a script that hangs may simply be waiting for its other end.
- **`trap ''` (ignore) versus `trap -` (restore default)** are different and easy to swap.

## Connections

- **Lesson 27**'s unary-operator error is the unanticipated-expansion case in full.
- **Lesson 26** and **28** gave the subshell semantics; this lesson adds the group-command alternative and the syntax that avoids the whole problem.
- **Lesson 18**'s `/dev/fd` and **19**'s file types are what `<(...)` and `prw-` actually are.
- **Lesson 16**'s signals are what `trap` catches.
- **Lesson 21**'s unit files have their own `ExecStartPre` cleanup and `KillMode`, the service-manager version of `trap` and `wait`.
- **Lesson 38**'s deploy script uses all of it: a group command to sort a report, a trap to remove its staging directory, and `wait` to run two uploads at once.

## Check yourself

1. A script reports `unexpected EOF while looking for matching "` on its last line. Why is the last line not where the bug is?
2. What does `bash -n` check, and what can it never find?
3. In `bash -x` output, why is the trace line more useful than the source line?
4. `{ cd /tmp; }` versus `( cd /tmp )` — which changes your shell?
5. What is `/dev/fd/63`, and who made it?
6. Why must a `trap` handler that cleans up call `exit`?
7. `cmd & pid=$!; wait $pid` — what does `$?` hold afterwards, and what does `wait` with no arguments return?
8. Why does `cat < pipe1` hang if nothing is writing?

### Answers

1. The quote was opened but never closed, so everything after it — including the real mistake's neighbourhood — was consumed as string data; the shell only detects the problem at EOF.
2. It parses the file without executing it: missing quotes, unbalanced `if`/`fi`, bad tokens. It cannot find anything that depends on values — empty variables, wrong arguments, logic errors.
3. The trace shows the command *after* expansion, so you see the actual arguments: an empty one, a glob that became three files, a variable that is the wrong value. The source line shows only your intention.
4. The group command — `{ }` runs in the current shell. The subshell's `cd` dies with the child.
5. A file descriptor path created by the shell for a process substitution: a background process writes into a pipe, and `/dev/fd/N` is the readable end, symlinked through `/proc/self/fd`.
6. Because a signal handler is just a command: when it returns, the interrupted script resumes where it was, now missing the resources the handler "cleaned up".
7. `$?` after `wait $pid` is the child's exit status. `wait` with no arguments waits for all children and returns the status of the last one to finish — which may hide an earlier failure.
8. Opening a fifo for reading blocks until a writer opens it. With no writer, `cat` waits — the same "blocked pipe" the book describes from the writing side.

## Exercises

1. Break TLC's `trouble` script three ways (quote, semicolon, empty variable) and record the exact error and line number for each. Explain each line number.
2. Run `bash -n` on all three, then `bash -x` on the third. Which error did each tool catch?
3. Write a deletion script with no guards, run it with an empty directory variable in a scratch `HOME`, and then add the three guards. Show both behaviours.
4. Create a file called `-rf` in a scratch directory and demonstrate `rm *` versus `rm ./*`. (Do it in `/tmp`, and check your `pwd` first.)
5. Pipe a `for` loop into `sort` with and without `{ }`. Explain the two outputs.
6. Replace `cmd | while read …` with `while read …; done < <(cmd)` in a script of yours and confirm that a counter now survives.
7. Write a script with `trap cleanup EXIT` that creates a `mktemp` file, and verify the file is gone whether the script succeeds, fails, or is interrupted with SIGINT.
8. Launch three `sleep` jobs, record their PIDs in an array, `wait` each, and print each one's status. Then do it with a bare `wait` and compare.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Syntactic errors stop the script | TLC p. 383 | "One general class of errors is syntactic. Syntactic errors involve mistyping some element of shell syntax. The shell will stop executing a script when it encounters this type of error." |
| Error line is not the mistake | TLC p. 384 | "Interestingly, the line numbers reported by the error messages are not where the missing quote was removed but rather much later in the program." |
| Why the rest is swallowed | TLC p. 385 | "subsequent if command is broken because the fi statement is now inside a quoted (but open) string." |
| Highlights help | TLC p. 385 | "In long scripts, this kind of error can be quite hard to find. Using an editor with syntax highlighting will help since, in most cases, it will display quoted strings in a distinctive manner from other kinds of shell syntax." |
| Tokens report late too | TLC p. 385 | "Again, the error message points to an error that occurs later than the actual problem." |
| Intermittent expansion errors | TLC p. 386 | "It’s possible to have errors that occur only intermittently in a script. Sometimes the script will run fine, and other times it will fail because of the results of an expansion." |
| Quote everything | TLC p. 387 | "Make it a rule to always enclose variables and command substitutions in double quotes unless word splitting is needed." |
| Logical errors still run | TLC p. 387 | "Unlike syntactic errors, logical errors do not prevent a script from running. The script will run, but it will not produce the desired result because of a problem with its logic." |
| Conditional and off-by-one | TLC p. 387 | "Incorrect conditional expressions. It’s easy to incorrectly code an if/then/else expression and have the wrong logic carried out." |
| cd && rm | TLC p. 388 | "This way, if the cd command fails, the rm command is not carried out." |
| -d guard | TLC p. 388 | "This could also be avoided by checking to see that dir_name actually contains the name of an existing directory." |
| Terminate on error | TLC p. 388 | "Often, it is best to include logic to terminate the script and report an error when a situation such as the one shown previously occurs." |
| Hyphen filenames | TLC p. 389 | "Of particular concern are leading hyphens. For example, it’s perfectly legal to have a file named -rf ~. Consider for a moment what happens when that filename is passed to rm." |
| Use ./ before wildcards | TLC p. 389 | "This will prevent a filename starting with a hyphen from being interpreted as a command option. As a general rule, always precede wildcards (such as * and ?) with ./ to prevent misinterpretation by commands." |
| Testing matters | TLC p. 390 | "Testing is an important step in every kind of software development, including scripts." |
| Time determines design | TLC p. 390 | "The amount of design on a project was determined by the amount of time given to the designer." |
| exit in test scaffolding | TLC p. 391 | "we place an exit command to conclude the test and prevent any other part of the script from being carried out" |
| Good test cases | TLC p. 391 | "To perform useful testing, it’s important to develop and apply good test cases. This is done by carefully choosing input data or operating conditions that reflect edge and corner cases." |
| Three cases for dir_name | TLC p. 391 | "dir_name contains the name of an existing directory." |
| Group runs in this shell | TLC p. 451 | "Whereas a group command executes all of its commands in the current shell, a subshell (as the name suggests) executes its commands in a child copy of the current shell." |
| Subshell loses changes | TLC p. 451 | "When the subshell exits, the copy of the environment is lost, so any changes made to the subshell’s environment (including variable assignment) are lost as well. Therefore, in most cases, unless a script requires a subshell, group commands are preferable to subshells." |
| Group to pipe a loop | TLC p. 451 | "This permits the entire output of the loop to be piped into the sort command. This is necessary because the expansion of the array elements is not sorted." |
| Process substitution treats a stream as a file | TLC p. 452 | "Process substitution allows us to treat the output of a subshell as an ordinary file for purposes of redirection. In fact, since it is a form of expansion, we can examine its real value." |
| /dev/fd/63 | TLC p. 452 | "By using echo to view the result of the expansion, we see that the output of the subshell is being provided by a file named /dev/fd/63." |
| Loops with read | TLC p. 452 | "Process substitution is often used with loops containing read." |
| Scripts can catch signals | TLC p. 453 | "we can add this capability to our scripts, too" |
| Functions as handlers | TLC p. 454 | "Constructing a string to form a useful sequence of commands can be awkward, so it is common practice to specify a shell function as the command." |
| Temp file cleanup motive | TLC p. 455 | "One reason signal handlers are included in scripts is to remove temporary files" |
| Temp race | TLC p. 455 | "However, since the directory is shared, this poses certain security concerns, particularly for programs running with superuser privileges" |
| Unpredictable names | TLC p. 455 | "it is important to give temporary files nonpredictable file names. This avoids an exploit known as a temp race attack." |
| Parallel tasks | TLC p. 456 | "It is sometimes desirable to perform more than one task at the same time." |
| $! is the last background pid | TLC p. 457 | "which will always contain the process ID of the last job put into the background" |
| wait pauses the parent | TLC p. 457 | "The parent script continues and then executes a wait command with the PID of the child process. This causes the parent script to pause until the child script exits" |
| Named pipes exist | TLC p. 457 | "In most Unix-like systems, it is possible to create a special type of file called a named pipe." |
| mkfifo | TLC p. 458 | "First, we must create a named pipe. This is done using the mkfifo command." |
| p in ls -l | TLC p. 458 | "the first letter in the attributes field is p, indicating that it is a named pipe." |
| Blocked pipe | TLC p. 458 | "After we press enter, the command will appear to hang. This is because there is nothing receiving data from the other end of the pipe yet. When this occurs, it is said that the pipe is blocked." |
