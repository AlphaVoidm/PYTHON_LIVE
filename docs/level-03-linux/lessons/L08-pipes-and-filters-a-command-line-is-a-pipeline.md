# Pipes and filters: a command line is a pipeline

Lesson 7 moved a stream to a file. This lesson connects two processes directly, with no file in between: "Using the pipe operator |, the standard output of one command can be piped into the standard input of another." (TLC p. 55).

That single sentence is the reason Unix survived. It is also the sentence that makes the next thirty lessons possible, because it turns a set of small programs into a language.

## Two kinds of connection

Shotts draws the distinction that beginners blur: "the redirection operator connects a command with a file, while the pipeline operator connects the output of one command with the input of a second command" (TLC p. 56).

```
command1 > file1        # this command's output becomes a file
command1 | command2     # this command's output becomes another command's input
```

Both look like plumbing, and one of them is a trap. His warning is worth the paragraph he gives it: "A lot of people will try the following when they are learning about pipelines, "just to see what happens":" — `command1 > command2` — and the answer is "sometimes something really bad." (TLC p. 56). His case study is a reader who, as root in `/usr/bin`, typed `ls > less` and destroyed the `less` program by replacing it with a directory listing. "The lesson here is that the redirection operator silently creates or overwrites files, so you need to treat it with a lot of respect." (TLC p. 56).

Safely, in a scratch directory, that is exactly what happens:

```console
$ echo precious > victim.txt; ls > victim.txt; head -2 victim.txt
ls.txt
nums.txt
```

`victim.txt` no longer contains the word "precious"; it contains the directory listing. The shell opened the file for writing *before* `ls` ran, and `ls` then listed a directory that contained the file it was emptying.

## Filters

"Filters take input, change it somehow, and then output it." (TLC p. 55). The canonical example is `sort`, and Shotts' first pipeline is a real task: list the executables in two directories, sort them into one list, and page it.

```console
$ ls /bin /usr/bin | sort | uniq | wc -l
638
```

Four commands, one line, no temporary file. Each one did one thing: `ls` produced names (two lists, since two directories were named), `sort` merged them into one ordered list, `uniq` removed adjacent duplicates, `wc -l` counted. "Using this technique, we can conveniently examine the output of any command that produces standard output." (TLC p. 55) — including `less`, which becomes a pager for *any* command: `ls /usr/bin | less`.

And one detail that matters more than it looks. `uniq` only removes *adjacent* duplicates — "uniq accepts a sorted list of data from either standard input or a single filename argument" (TLC p. 56) and "by default, removes any duplicates from the list", which is why "we use uniq to remove any duplicates from the output of the sort command" (TLC p. 57), in that order. `uniq` without `sort` is a command that quietly does nothing useful on unsorted input.

`uniq -d` shows the duplicates instead — and on this machine it shows something surprising:

```console
$ ls /bin /usr/bin | sort | uniq -d | wc -l
635
```

Every name is a duplicate. `/bin` is a symlink to `/usr/bin` here (lesson 3's usrmerge), so `ls /bin /usr/bin` lists the same directory twice. Shotts' example assumes two distinct directories; on a merged system the same command measures the merge. A pipeline does not know what you meant — it does what you typed.

## `grep`, `wc`, `head`, `tail`: four filters that do most of the work

**`wc`.** "The wc (word count) command is used to display the number of lines, words, and bytes contained in files." (TLC p. 57), and "The -l option limits its output to report only lines." — which is the option you use in pipelines, because counting is the most common terminal step.

```console
$ printf 'a b c\nd e\n' > w.txt
$ wc w.txt
 2  5 10 w.txt
$ wc -l w.txt
2 w.txt
$ wc -c w.txt
10 w.txt
```

Two lines, five words, ten bytes — including the newline after `d e`, which is why the byte count is one more than the visible characters.

**`grep`.** "grep is a powerful program used to find text patterns within files." (TLC p. 57), and "When grep encounters a "pattern" in the file, it prints out the lines containing it." Piped, it becomes a filter:

```console
$ ls /bin /usr/bin | sort | uniq | grep zip
bunzip2
bzip2
bzip2recover
funzip
gunzip
gzip
streamzip
unzip
unzipsfx
zip
zipcloak
zipdetails
zipgrep
zipinfo
zipnote
zipsplit
```

Sixteen lines, and every one is a real program on this machine whose name contains "zip". Two options carry most of the weight: "-i, which causes grep to ignore case when performing the search" and "-v, which tells grep to print only those lines that do not match the pattern" (TLC p. 58). Lesson 10 makes `grep` proper — regular expressions, anchors, whole-word matching; here it is only a filter.

**`head` and `tail`.** "The head command prints the first 10 lines of a file, and the tail command prints the last 10 lines. By default, both commands print 10 lines of text, but this can be adjusted with the -n option." (TLC p. 58).

```console
$ seq 1 12 > nums.txt
$ head -n 3 nums.txt
1
2
3
$ tail -n 2 nums.txt
11
12
```

`tail -f` is the same command watching instead of reading: "tail has an option that allows you to view files in real time." (TLC p. 58) — "Using the -f option, tail continues to monitor the file, and when new lines are appended, they immediately appear on the display." (TLC p. 59). That is how you watch a log during a deployment, and it is lesson 22's territory.

## `tee`: a tap in the pipeline

"The tee program reads standard input and copies it to both standard output (allowing the data to continue down the pipeline) and to one or more files. This is useful for capturing a pipeline's contents at an intermediate stage of processing." (TLC p. 59).

```console
$ ls /usr/bin | tee ls.txt | grep -c zip
16
$ wc -l < ls.txt
635
```

The count went on down the pipe; the full listing was saved. Without `tee` you would have to run the expensive command twice, or interrupt the pipeline with a redirection that ends it.

## The ordering rule, and what a pipe actually is

Everything in Shotts' chapter follows from three facts about `|`:

1. **The shell creates the pipe first.** A pipe is a kernel buffer with two ends; the shell creates it, starts both processes, and connects one end to the left command's descriptor 1 and the other to the right command's descriptor 0.
2. **Both commands run at the same time.** A pipeline is not "run this, then run that"; it is two processes and a buffer. That is why `tail -f big.log | grep ERROR` shows new lines as they arrive, and why the left side gets a SIGPIPE when the right side exits (see `yes | head -n 2` below).
3. **There is no size limit, only back-pressure.** The buffer is finite; when it fills, the writer blocks until the reader drains it. A pipeline over 100 GB of data moves 100 GB through a few kilobytes of kernel memory.

You can chain as far as you like: "You can send output through as many piped commands as you wish; just add another pipe before each additional command." (HLW PDF p. 43). Ward's own example is the shortest useful one — uppercase a file's head — `head /proc/cpuinfo | tr a-z A-Z` — and it is a filter in one character range.

```console
$ yes | head -n 2
y
y
```

`yes` writes "y" forever; `head` takes two lines and exits; `yes` dies of SIGPIPE. Nothing buffers forever, and nothing has to be told to stop. That behaviour is the pipeline working correctly, not an error.

## Why it works

A program that reads stdin and writes stdout knows nothing about its neighbours. It does not know whether stdin is a terminal, a file, or the output of `grep`; it does not know whether stdout is a pipe, and it is not supposed to care. Lesson 7's descriptor table is the whole interface: descriptor 0 in, descriptor 1 out, descriptor 2 for complaints.

That ignorance is what makes composition possible. `sort` was written decades before your shell existed and works perfectly in a pipeline with `uniq` and `wc` because all three agree on the same three descriptors and on text as the interchange format. Shotts' own summary at the end of the chapter ties it to the level's theme: "almost all command line programs use standard error to display their informative messages" (TLC p. 60), so a pipeline can carry pure data while the diagnostics still reach the human.

## When to use a pipeline, and when not to

Use one when the answer is a *transformation of a stream*: filter, sort, count, take the top ten, find the unique values. That is the shape of most operational one-liners, and it is what makes the shell worth learning before any programming language.

Do not use one when you need to inspect an intermediate stage (use `tee`), when one step must complete before the next begins (pipelines are concurrent — a `>` is ordered, a `|` is not), or when the transformation has branching or structured data (that is what a script with variables is for, lessons 24–31).

And do not confuse a pipeline with a program. `ls | wc -l` counts lines; `find . -type f -print0 | xargs -0 du -ch` is already a program written in punctuation, and lesson 13 will show where that style stops being readable.

## Limits and failure modes

- **The exit status is the *last* command's.** `false | true` reports success:

  ```console
  $ false | true; echo "pipeline status=$?"
  pipeline status=0
  $ # with bash's pipefail, the pipeline fails if any stage does
  $ set -o pipefail; false | true; echo "pipefail status=$?"
  pipefail status=1
  ```

  This is the single most common bug in shell scripts: a failing `grep` in the middle of a pipeline is invisible unless `pipefail` is set (lesson 32).
- **`|` cannot carry stderr**, only stdout. `cmd 2>&1 | less` is lesson 7's ordering rule applied to a pipe.
- **`uniq` needs sorted input** to remove all duplicates; unsorted input gets adjacent-only removal and silent under-counting.
- **A missing tool kills the pipeline at that stage**, but the status you see may still be the last command's — another reason for `pipefail` and for checking `command -v` (lesson 6).
- **`>` where you meant `|` destroys a file**, as `ls > less` did. The damage is done by the shell before the left-hand command produces a byte.
- **Output interleaves when stdout is a pipe.** Programs buffer differently when they are not talking to a terminal, which is why a pipeline can reorder lines that looked ordered on screen (lesson 7's `forkdemo` showed the same buffering at work).

## Connections

- **Lesson 7** defined descriptors 0, 1 and 2; a pipe is just a different target for them.
- **Lesson 10** is `grep` properly; **lesson 11** is `sort`, `uniq`, `cut`, `join` and the rest of the text toolbox.
- **Lesson 13** composes `find` with `xargs` when a pipeline needs to act on files rather than lines.
- **Lesson 22** uses `tail -f` on logs; **lesson 32** uses `pipefail` and `PIPESTATUS` to make pipelines report honestly.
- **Lesson 38** is the deploy script, which is a pipeline with a rollback.

## Check yourself

1. `command1 > command2` and `command1 | command2` differ in what two ways?
2. Why does `uniq` need `sort` in front of it, and what does it do wrong without it?
3. `ls /bin /usr/bin | sort | uniq | wc -l` prints 638 here, and `uniq -d` shows 635 duplicates. What does that tell you about `/bin`?
4. `false | true` exits 0. Why, and what fixes it?
5. `yes | head -n 2` prints two lines and stops. What happened to `yes`?

### Answers

1. `>` connects a command to a *file* and will overwrite it; `|` connects one command's stdout to another's stdin, and neither end is a file.
2. It removes only *adjacent* duplicates, so with unsorted input the same value can survive several times; sorting first puts all equal lines together.
3. `/bin` is a symlink to `/usr/bin`, so the two directories listed are the same one and every name appears twice.
4. A pipeline's status is the last command's status, and `true` succeeded. `set -o pipefail` makes the pipeline fail if any stage fails.
5. It was killed by SIGPIPE when `head` closed the pipe after two lines — the normal, intended way a long producer is stopped.

## Exercises

1. Build the four-stage pipeline from this lesson and add `tee before-sort.txt` before `sort`. Which lines are in the file, and why are they ordered differently from the final output?
2. Count how many commands on your system contain "conf" using two pipelines: one with `grep`, one with `grep -v`. Check that the two counts add up to the total.
3. Reproduce the `victim.txt` destruction in a scratch directory, then again with `>>`. Explain the difference in one sentence.
4. Compare `set -o pipefail` on and off with `ls /nonexistent | wc -l`. Which status do you get in each case, and which one would a script want?
5. Time `seq 1 10000000 | wc -l` and `seq 1 10000000 > /tmp/big; wc -l < /tmp/big`. Explain the difference in memory, not just in time.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| A pipe connects stdout of one command to stdin of another | TLC p. 55 | "Using the pipe operator \|, the standard output of one command can be piped into the standard input of another." |
| Piping to `less` pages any command's output | TLC p. 55 | "Using this technique, we can conveniently examine the output of any command that produces standard output." |
| Filters change input into output | TLC p. 55 | "Filters take input, change it somehow, and then output it." |
| Redirection targets a file; a pipe targets a command | TLC p. 56 | "the redirection operator connects a command with a file, while the pipeline operator connects the output of one command with the input of a second command" |
| `>` between two commands is a common mistake | TLC p. 56 | "A lot of people will try the following when they are learning about pipelines, "just to see what happens":" |
| Redirection silently creates or overwrites | TLC p. 56 | "The lesson here is that the redirection operator silently creates or overwrites files, so you need to treat it with a lot of respect." |
| `uniq` reads sorted input from stdin or a file | TLC p. 56 | "uniq accepts a sorted list of data from either standard input or a single filename argument" |
| `uniq` removes duplicates by default | TLC p. 56 | "by default, removes any duplicates from the list" |
| `uniq` follows `sort` to remove all duplicates | TLC p. 57 | "we use uniq to remove any duplicates from the output of the sort command" |
| `wc` counts lines, words and bytes | TLC p. 57 | "The wc (word count) command is used to display the number of lines, words, and bytes contained in files." |
| `wc -l` counts lines only | TLC p. 57 | "The -l option limits its output to report only lines." |
| `grep` finds text patterns | TLC p. 57 | "grep is a powerful program used to find text patterns within files." |
| `grep` prints matching lines | TLC p. 57 | "When grep encounters a "pattern" in the file, it prints out the lines containing it." |
| `grep -i` ignores case | TLC p. 58 | "-i, which causes grep to ignore case when performing the search" |
| `grep -v` inverts the match | TLC p. 58 | "-v, which tells grep to print only those lines that do not match the pattern" |
| `head` and `tail` default to ten lines | TLC p. 58 | "The head command prints the first 10 lines of a file, and the tail command prints the last 10 lines." |
| `-n` changes how many lines | TLC p. 58 | "By default, both commands print 10 lines of text, but this can be adjusted with the -n option." |
| `tail` can follow a file | TLC p. 58 | "tail has an option that allows you to view files in real time." |
| `tail -f` shows appended lines immediately | TLC p. 59 | "Using the -f option, tail continues to monitor the file, and when new lines are appended, they immediately appear on the display." |
| `tee` copies stdin to stdout and to files | TLC p. 59 | "The tee program reads standard input and copies it to both standard output (allowing the data to continue down the pipeline) and to one or more files." |
| `tee` captures an intermediate stage | TLC p. 59 | "This is useful for capturing a pipeline's contents at an intermediate stage of processing." |
| Diagnostics travel on stderr, not through the pipe | TLC p. 60 | "almost all command line programs use standard error to display their informative messages" |
| `\|` sends one command's stdout into another's stdin | HLW PDF p. 43 | "To send the standard output of a command to the standard input of another command, use the pipe character (\|)." |
| A pipeline can be arbitrarily long | HLW PDF p. 43 | "You can send output through as many piped commands as you wish; just add another pipe before each additional command." |
