# Redirection: three streams, files, and `/dev/null`

Every process on a Linux system starts life holding three open files. Not "the screen" and "the keyboard" — three file descriptors, numbered 0, 1 and 2, pointing somewhere. Redirection is the act of changing where they point *before* the program starts.

This is the lesson where the shell's most quoted promise ("everything is a file") becomes a mechanism you can watch. It is also where a whole class of silent data loss is born, including one that empties a file you were trying to sort.

## Two kinds of output, three streams

Shotts starts with the observation that `ls` prints two things: "The program's results; that is, the data the program is designed to produce" and "Status and error messages that tell us how the program is getting along" (TLC p. 50). They look identical on a terminal, and they are not.

"programs such as ls actually send their results to a special file called standard output (often expressed as stdout) and their status messages to another file called standard error (stderr)" (TLC p. 50) — and "By default, both standard output and standard error are linked to the screen and not saved into a disk file." (TLC p. 50). Input is the third: standard input, attached to the keyboard.

The shell names them by number: "the shell references them internally as file descriptors 0, 1, and 2, respectively" (TLC p. 52). A process's descriptor table is visible in `/proc`, and printed here it says more than any diagram:

```console
$ ls -l /proc/self/fd
total 0
lr-x------ 1 user user 64 Dec 30 15:05 0 -> /dev/null
l-wx------ 1 user user 64 Dec 30 15:05 1 -> pipe:[471675]
l-wx------ 1 user user 64 Dec 30 15:05 2 -> pipe:[471675]
lr-x------ 1 user user 64 Dec 30 15:05 3 -> /proc/155655/fd
...
```

Read the targets, not the numbers. Standard input is `/dev/null` (this session has no terminal — lesson 1's point), and **1 and 2 point at the same pipe**, which is why their lines can interleave in the order they were written. On your terminal those two point at `/dev/pts/0` instead. "The screen" was never a place; it was whatever file descriptor 1 happened to reference.

"I/O redirection allows us to change where output goes and where input comes from." (TLC p. 50). That is the whole lesson.

## `>`: stdout, and the clobber

"To redirect standard output to another file instead of the screen, we use the > redirection operator followed by the name of the file." (TLC p. 50).

```console
$ ls /usr/bin > listing.txt
$ wc -l listing.txt
635 listing.txt
$ ls -l listing.txt | awk '{print $5}'
6131
```

The overwrite rule is stated twice, by both books, because it is the one that surprises people. Ward: "The shell creates file if it does not already exist. If file exists, the shell erases (clobbers) the original file first." (HLW PDF p. 43). Shotts: "when we redirect output with the > redirection operator, the destination file is always rewritten from the beginning" (TLC p. 51).

That "from the beginning" is precise, and it explains Shotts' demonstration — redirect `ls` at a directory that does not exist, and the error appears on the *screen* while the file is truncated to nothing:

```console
$ ls /nonexistent > out.txt
ls: cannot access '/nonexistent': No such file or directory
$ echo "file bytes: $(wc -c < out.txt)"
file bytes: 0
```

"The answer is that the ls program does not send its error messages to standard output." (TLC p. 51) — `>` only moved descriptor 1, so the message went out on descriptor 2 and reached the terminal. And the file is empty because `>` truncated it at the moment the shell set up the redirection, before `ls` ran at all.

Since truncation happens first, truncation is available as a tool: "Simply using the redirection operator with no command preceding it will truncate an existing file or create a new, empty file." (TLC p. 51).

```console
$ echo 'some text' > f.txt; wc -c < f.txt
10
$ > f.txt; wc -c < f.txt
0
```

## `>>`: append

"Using the >> operator will result in the output being appended to the file." (TLC p. 51) — and Ward adds the reason you will use it: "This is a handy way to collect output in one place when executing sequences of related commands." (HLW PDF p. 43).

```console
$ ls /usr/bin >> listing.txt
$ wc -l listing.txt
1270 listing.txt
```

635 lines plus 635 more. If the file had not existed, `>>` would have created it exactly as `>` does.

## `2>`: moving stderr

There is no dedicated operator for stderr; you name the descriptor. "Because standard error is the same as file descriptor number 2, we can redirect standard error with this notation" (TLC p. 52): `2>` puts the descriptor number immediately before the operator.

```console
$ ls /nonexistent 2> err.txt
$ cat err.txt
ls: cannot access '/nonexistent': No such file or directory
$ echo "out.txt still: $(wc -c < out.txt) bytes"
out.txt still: 0 bytes
```

Note what did *not* happen: this command had no `>` at all, so descriptor 1 was untouched and `out.txt` was not re-truncated. Redirection is per-run, not a mode you turn on.

## Both streams, and the order that matters

The classic idiom is `> file 2>&1`, and its meaning is not "send both to the file" but a two-step: point descriptor 1 at the file, then make descriptor 2 a *duplicate of descriptor 1's current target*.

```console
$ ls /nonexistent > both.txt 2>&1
$ cat both.txt
ls: cannot access '/nonexistent': No such file or directory
```

Swap the order and the second redirection duplicates the *old* descriptor 1 — the terminal — and then descriptor 1 is moved to the file:

```console
$ ls /nonexistent 2>&1 > wrong.txt
ls: cannot access '/nonexistent': No such file or directory
$ echo "wrong.txt bytes: $(wc -c < wrong.txt)"
wrong.txt bytes: 0
```

The message went to the screen; the file stayed empty. Shotts flags exactly this: "The redirection of standard error must always occur after redirecting standard output or it doesn't work." (TLC p. 52).

bash offers a shorter form that cannot be written in the wrong order: "we use the single notation &> to redirect both standard output and standard error", and `&>>` to append (TLC p. 53).

```console
$ ls /nonexistent &> amp.txt; cat amp.txt
ls: cannot access '/nonexistent': No such file or directory
$ ls /nonexistent &>> amp.txt; wc -l amp.txt
2 amp.txt
```

`2>&1` is portable and worth understanding; `&>` is what you should type in bash.

## `/dev/null`: the bit bucket

"This file is a system device often referred to as a bit bucket, which accepts input and does nothing with it." (TLC p. 53). "To suppress error messages from a command, we do this" — `2> /dev/null`:

```console
$ ls /nonexistent 2> /dev/null
$ echo "silenced status=$?"
silenced status=2
$ ls -l /dev/null
crw-rw-rw- 1 root root 1, 3 Jun 15  2026 /dev/null
```

Two things to keep. The device is a **character device** (`c`) with major/minor numbers 1,3 — the kernel throws the bytes away, so writes are cheap and nothing accumulates. And the **exit status survives**: status 2 is GNU `ls` reporting a usage/file error. Silencing output is not silencing failure, which is why `>/dev/null` in a script must be paired with a status check (lesson 27).

## `<`: stdin

"To channel a file to a program's standard input, use the < operator" (HLW PDF p. 44) — though Ward immediately notes that "because most Unix commands accept filenames as arguments, this isn't very common." Shotts demonstrates it with `cat`:

```console
$ printf 'gamma\nalpha\nbeta\n' > names.txt
$ sort < names.txt
alpha
beta
gamma
$ wc -l < names.txt
3
```

`sort names.txt` would have done the same. `<` earns its place later, when the *input* is generated rather than named (lesson 25's here documents) or when a loop must not consume its own stdin (lesson 28's `while read`).

`cat` itself is the best illustration of what stdin means: "In the absence of filename arguments, cat copies standard input to standard output, so we see our line of text repeated." (TLC p. 54). Shotts demonstrates with a keyboard and `ctrl-D`; with no terminal, the same code path reads the pipe:

```console
$ printf 'x\ny\n' | cat
x
y
```

And `cat` with a glob is how you join split files, with one caveat Shotts draws attention to: "Because wildcards always expand in sorted order, the arguments will be arranged in the correct order." (TLC p. 54) — which is true only while the numbering is zero-padded.

## Descriptors of your own

The shell can open any number. Two lines create descriptor 3, write through it, close it, and prove the file is ordinary:

```console
$ bash -c 'exec 3>fd3.txt; echo "written through descriptor 3" >&3; exec 3>&-; cat fd3.txt'
written through descriptor 3
```

`exec 3>file` opens a file and attaches it to descriptor 3 in the current shell; `>&3` redirects a command's stdout to it; `3>&-` closes it. This is the machinery behind "lock the script to one instance" and "log to two places", and it returns in lesson 32's traps.

## Reading the error messages

Ward's chapter section on errors arrives here because redirection is what shows you *which* stream a message came from: stderr, not stdout. And his claim about their quality is worth taking seriously: "Unix errors usually tell you exactly what went wrong." (HLW PDF p. 44).

The anatomy has three parts: the program name, the path in question, and the reason. `ls /dsafsda` prints `ls: cannot access /dsafsda: No such file or directory` — and the third part is the diagnosis.

```console
$ ls /dsafsda
ls: cannot access '/dsafsda': No such file or directory
$ touch a; touch a/b
touch: cannot touch 'a/b': Not a directory
```

The second is Ward's own example, and his reading of it is the lesson: "Notice that the error message only applies to the a part of a/b." (HLW PDF p. 46) — `a` exists and is not a directory, so the *path component* is wrong, not the file. His hit parade is worth knowing verbatim, because these strings recur for the rest of your career: *No such file or directory* ("You tried to access a file that doesn't exist."), *File exists*, *Not a directory / Is a directory*, *No space left on device*, *Permission denied* — which "also shows when you try to execute a file that does not have the execute bit set (even if you can read the file)" (HLW PDF p. 46) — *Operation not permitted*, which "usually happens when you try to kill a process that you don't own" (HLW PDF p. 47), and *Segmentation fault*.

Two working rules come with them. "When troubleshooting errors, always address the first error first." (HLW PDF p. 45) — the cascade after the first failure is usually noise. And "Don't confuse error messages with warning messages." (HLW PDF p. 45): a warning means the program kept going.

## Why it works

Redirection is not an instruction to the program; it is an edit to the program's file-descriptor table made by the shell *before* `exec`. The shell opens the file, then uses `dup2` to make descriptor 1 (or 2, or 3) refer to the new open file, then execs. The program starts, writes to descriptor 1, and never learns whether that is a terminal, a file, or a pipe — which is why the same binary works in a pipeline, in a script, and at a prompt.

That model explains every ordering rule in this lesson. `2>&1` copies the *current* target of descriptor 1 at the moment it is evaluated, so its position among the redirections is meaningful. `&>` is a single operator that does both, in the only order that works. And `/dev/null` is just a file whose writes the kernel discards.

## When to use redirection, and when not to

Use it to separate a program's answer from its chatter — `cmd 2>/dev/null` for expected noise, `1>out 2>err` in scripts that need to report failures, `>>` for logs that must accumulate.

Do not use `>` when you mean `>>`: a cron job whose log rotates to empty every night is an accidental `>`. Do not silence stderr to make a script "clean" — that is where the diagnosis lives. And do not redirect a command's output onto its own input; the next section shows why.

## Limits and failure modes

- **`>` clobbers before the command runs.** "The shell erases (clobbers) the original file first" (HLW PDF p. 43) — even if the command then fails.
- **The self-clobber.** `sort < same.txt > same.txt` empties the file: the shell truncates `same.txt` first, so `sort` reads nothing.

  ```console
  $ printf 'c\na\nb\n' > same.txt; sort < same.txt > same.txt; wc -c < same.txt
  0
  ```

  Write to a different file, or use a tool with a temp-file-and-rename step, or `sponge`.
- **`set -C` (noclobber) protects you**, and `>|` overrides it: "enter set -C to avoid clobbering in bash" (HLW PDF p. 43).

  ```console
  $ echo keep > existing.txt; set -C; echo overwrite > existing.txt
  bash: line 13: existing.txt: cannot overwrite existing file
  $ echo overwrite >| existing.txt; cat existing.txt
  overwrite
  ```
- **Redirection does not change the exit status.** The command's status survives `2>/dev/null`; check `$?` (lesson 27).
- **Silencing stderr hides data loss too.** The same `2>/dev/null` that hides "permission denied" hides "no space left on device".
- **`2>&1 | less` and `|&`** are the pipeline versions of this lesson; the ordering rules carry over exactly (lesson 8).

## Connections

- **Lesson 1** established that a shell needs three streams; this lesson moves them.
- **Lesson 4** used `less` as a pager; `| less` is the next lesson.
- **Lesson 5** showed `>` as truncation in passing; here it is the mechanism behind a data-loss bug.
- **Lesson 8** composes descriptors through pipes; **lesson 27** reads the status that redirection preserves.
- **Lesson 32** uses `exec` and descriptors for logging and cleanup traps.

## Check yourself

1. `ls /nonexistent > out.txt` leaves `out.txt` empty. Why — and what would `2> out.txt` have done differently?
2. Why does `2>&1 > f` send the error to the screen while `> f 2>&1` sends it to the file?
3. What does `ls -l /proc/self/fd` show about "the screen"?
4. `ls /nonexistent 2>/dev/null` prints nothing. Did it succeed?
5. `sort < same.txt > same.txt` empties the file. Which command destroyed the data?

### Answers

1. `>` truncates the file when the shell sets up descriptor 1, before `ls` runs; `ls` then writes its error to descriptor 2, which still pointed at the terminal. `2> out.txt` would have created/truncated the file and put the *message* in it.
2. Redirections are evaluated left to right: in `2>&1 > f`, descriptor 2 is first made a copy of descriptor 1 (the terminal), then descriptor 1 is moved to `f`. In `> f 2>&1` the file is attached first, so the copy of descriptor 1 is the file.
3. That "the screen" is just the current target of descriptor 1 — here a pipe, on a terminal a `/dev/pts/N` device.
4. No. The output was discarded, not the status: `$?` is 2, GNU `ls`'s code for an access problem.
5. The shell, when it truncated `same.txt` to set up the `>` redirection — before `sort` read a byte.

## Exercises

1. Run `ls /usr/bin > a 2> b` and compare the two files. Then run `ls /nonexistent > a 2> b` and compare again.
2. Predict the contents of `f` and the screen for each of: `cmd > f 2>&1`, `cmd 2>&1 > f`, `cmd &> f`, `cmd > f 2> err`. Then test all four with `cmd` = `ls /nonexistent`.
3. Time `dd if=/dev/zero of=/dev/null bs=1M count=500` and explain why writing 500 MB took so little time.
4. Reproduce the self-clobber, then fix it two ways: an intermediate file, and `sort -o same.txt same.txt`. Which is safer under an interruption, and why?
5. Set `noclobber`, then use `>>` and `>|` against an existing file. Which succeeds, and what does that tell you about the option's scope?

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Programs produce results and status messages | TLC p. 50 | "Many of the programs that we have used so far produce output of some kind." |
| Results go to stdout, messages to stderr | TLC p. 50 | "programs such as ls actually send their results to a special file called standard output (often expressed as stdout) and their status messages to another file called standard error (stderr)" |
| Both are the screen by default | TLC p. 50 | "By default, both standard output and standard error are linked to the screen and not saved into a disk file." |
| Redirection changes where output goes and input comes from | TLC p. 50 | "I/O redirection allows us to change where output goes and where input comes from." |
| `>` redirects stdout | TLC p. 50 | "To redirect standard output to another file instead of the screen, we use the > redirection operator followed by the name of the file." |
| `ls` does not write errors to stdout | TLC p. 51 | "The answer is that the ls program does not send its error messages to standard output." |
| `>` rewrites from the beginning | TLC p. 51 | "when we redirect output with the > redirection operator, the destination file is always rewritten from the beginning" |
| Truncation is available as a trick | TLC p. 51 | "if we ever need to actually truncate a file (or create a new, empty file), we can use a trick like this" |
| A bare `>` truncates or creates | TLC p. 51 | "Simply using the redirection operator with no command preceding it will truncate an existing file or create a new, empty file." |
| `>>` appends | TLC p. 51 | "Using the >> operator will result in the output being appended to the file." |
| The streams are descriptors 0, 1 and 2 | TLC p. 52 | "the shell references them internally as file descriptors 0, 1, and 2, respectively" |
| stderr is descriptor 2 and is redirected by number | TLC p. 52 | "Because standard error is the same as file descriptor number 2, we can redirect standard error with this notation" |
| Order of redirections matters | TLC p. 52 | "The redirection of standard error must always occur after redirecting standard output or it doesn't work." |
| `&>` sends both to one file | TLC p. 53 | "we use the single notation &> to redirect both standard output and standard error to the file ls-output.txt" |
| `/dev/null` is a bit bucket | TLC p. 53 | "This file is a system device often referred to as a bit bucket, which accepts input and does nothing with it." |
| Silencing errors is `2> /dev/null` | TLC p. 53 | "To suppress error messages from a command, we do this" |
| `cat` with no arguments copies stdin to stdout | TLC p. 54 | "In the absence of filename arguments, cat copies standard input to standard output, so we see our line of text repeated." |
| Globs expand in sorted order | TLC p. 54 | "Because wildcards always expand in sorted order, the arguments will be arranged in the correct order." |
| `<` changes the source of stdin | TLC p. 55 | "Using the < redirection operator, we change the source of standard input from the keyboard to the file lazy_dog.txt." |
| `>` clobbers an existing file | HLW PDF p. 43 | "The shell creates file if it does not already exist. If file exists, the shell erases (clobbers) the original file first." |
| `set -C` prevents clobbering | HLW PDF p. 43 | "enter set -C to avoid clobbering in bash" |
| `>>` appends instead of overwriting | HLW PDF p. 43 | "You can append the output to the file instead of overwriting it with the >> redirection syntax" |
| stderr is the diagnostics stream | HLW PDF p. 44 | "This is called standard error (stderr); it's an additional output stream for diagnostics and debugging." |
| Stream 1 is stdout, 2 is stderr | HLW PDF p. 44 | "The number 2 specifies the stream ID that the shell modifies. Stream ID 1 is standard output (the default), and 2 is standard error." |
| `<` channels a file into stdin | HLW PDF p. 44 | "To channel a file to a program's standard input, use the < operator" |
| `<` is rarely necessary because programs take filenames | HLW PDF p. 44 | "because most Unix commands accept filenames as arguments, this isn't very common" |
| Unix errors are informative | HLW PDF p. 44 | "Unix errors usually tell you exactly what went wrong." |
| Fix the first error first | HLW PDF p. 45 | "When troubleshooting errors, always address the first error first." |
| Warnings are not errors | HLW PDF p. 45 | "Don't confuse error messages with warning messages." |
| The most common error | HLW PDF p. 46 | "You tried to access a file that doesn't exist." |
| Permission denied also covers a missing execute bit | HLW PDF p. 46 | "This error also shows when you try to execute a file that does not have the execute bit set (even if you can read the file)." |
| "Not a directory" names the bad component | HLW PDF p. 46 | "Notice that the error message only applies to the a part of a/b." |
| "Operation not permitted" is usually a foreign process | HLW PDF p. 47 | "This usually happens when you try to kill a process that you don't own." |
