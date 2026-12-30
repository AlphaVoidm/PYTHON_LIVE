# Text processing: sorting, slicing, joining, comparing

The previous three lessons treated text as a stream to be moved, matched and counted. This one treats it as a *table*: lines are records, whitespace or a delimiter splits each line into fields, and a handful of small programs sort, slice, join and compare those tables.

That is not a metaphor. "So far, we have learned a couple of text editors (nano and vim), looked at a bunch of configuration files, and have witnessed the output of dozens of commands, all in text." (TLC p. 246). Configuration files, `/etc/passwd`, `ls -l`, `du`, log lines — all of them are rows of fields, and the tools in this lesson are the ones that make them queryable from a pipeline.

## First, look at the bytes

Every slicing tool in this lesson depends on *what separates the fields*, and the separator is invisible in a terminal. `cat -A` makes it visible: "One example is the -A option, which is used to display non-printing characters in the text." (TLC p. 247).

```console
$ head -3 distros.txt | cat -A
SUSE^I10.2^I12/07/2006$
Fedora^I10^I11/25/2008$
SUSE^I11.0^I06/19/2008$
```

`^I` is a tab, and `$` "appears at the true end of the line, indicating that our text contains trailing spaces" (TLC p. 247) — or, as here, that the line ends exactly here. This file is genuinely tab-separated: three fields per line, no padding spaces. That single check decides whether `cut -f` will work.

The same inspection catches the other invisible separator, the carriage return:

```console
$ printf 'a\r\nb\r\n' > dos.txt && cat -A dos.txt
a^M$
b^M$
$ tr -d '\r' < dos.txt | cat -A
a$
b$
```

"Unix ends a line with a linefeed character (ASCII 10), while MS-DOS and its derivatives use the sequence carriage return (ASCII 13) and linefeed to terminate each line of text." (TLC p. 248). A stray `^M` breaks shell comparisons, adds a character to every field, and makes `#!/bin/bash^M` an unrunnable script. `tr -d '\r'` is the poor man's `dos2unix`, and `dos2unix` is not installed here.

`cat` also edits, modestly: "The two most prominent are -n, which numbers lines, and -s, which suppresses the output of multiple blank lines." (TLC p. 248).

```console
$ printf 'The quick brown fox\n\n\njumped over the lazy dog.\n' > two.txt
$ cat -ns two.txt
     1	The quick brown fox
     2	
     3	jumped over the lazy dog.
```

## sort

"The sort program sorts the contents of standard input, or one or more files specified on the command line, and sends the results to standard output." (TLC p. 248). Without options it sorts whole lines lexically, which is almost never what you want for numbers:

```console
$ sort distros.txt | head -6
Fedora	10	11/25/2008
Fedora	5	03/20/2006
Fedora	6	10/24/2006
Fedora	7	05/31/2007
Fedora	8	11/08/2007
Fedora	9	05/13/2008
```

"Because 1 comes before 5 in the character set, version 10 ends up at the top while version 9 falls to the bottom." (TLC p. 252) — the same lexical-vs-numeric gap that lesson 5's glob padding avoided, appearing here in a sort.

### Fields and keys

To fix it you need to sort on a *field*, and first you need to know how sort defines one. "This means that whitespace characters (spaces and tabs) are used as delimiters between fields and that the delimiters are included in the field when sorting is performed." (TLC p. 251). For a tab-separated file, each line has three fields: name, version, date.

```console
$ sort --key=1,1 --key=2n distros.txt | head -6
Fedora	5	03/20/2006
Fedora	6	10/24/2006
Fedora	7	05/31/2007
Fedora	8	11/08/2007
Fedora	9	05/13/2008
Fedora	10	11/25/2008
```

`-k 1,1` is "start at field 1, end at field 1"; `-k 2n` is "field 2, numerically". The rule for the missing range matters: "If no range is specified (as has been the case with our previous examples), sort uses a key that begins with the specified field and extends to the end of the line." (TLC p. 252). That is why `-k 2n` alone would sort by version *and* date, and why the explicit `1,1` is there.

### Offsets inside a field

The date field is `MM/DD/YYYY`, which sorts wrongly for the same reason the versions did. "The key option allows specification of offsets within fields, so we can define keys within fields." (TLC p. 253):

```console
$ sort -k 3.7nbr -k 3.1nbr -k 3.4nbr distros.txt | head -6
Fedora	10	11/25/2008
Ubuntu	8.10	10/30/2008
SUSE	11.0	06/19/2008
Fedora	9	05/13/2008
Ubuntu	8.04	04/24/2008
Fedora	8	11/08/2007
```

Read `3.7nbr` as: field 3, character 7, numeric, ignore leading blanks, reverse. Year first, then month, then day — a hand-written index into a string. "The b option is included to suppress the leading spaces (whose numbers vary from line to line, thereby affecting the outcome of the sort) in the date field." (TLC p. 253).

### A different delimiter

"sort provides the -t option to define the field separator character." (TLC p. 254). `/etc/passwd` is colon-separated, so:

```console
$ sort -t: -k7 /etc/passwd | cut -d: -f7 | head -5
/bin/bash
/bin/bash
/bin/bash
/bin/sync
/usr/sbin/nologin
```

Sorted by login shell — the seventh field. `cut` is doing the column extraction; we get to it below.

The other options you will actually type (TLC Table 20-1, p. 249): `-n` numeric, `-r` reverse, `-f` case-insensitive, `-b` ignore leading blanks, `-u` unique, `-m` merge pre-sorted files, `-o file` write to a file *safely* — the one option that avoids lesson 7's self-clobber when the input and output are the same file.

```console
$ printf 'b\nA\na\nB\n' > case.txt && sort case.txt && sort -f case.txt
A
B
a
b
A
a
B
b
```

## uniq

"When given a sorted file (or standard input), it removes any duplicate lines and sends the results to standard output." (TLC p. 254). The condition in that sentence is the whole lesson: uniq compares **adjacent** lines only.

```console
$ printf 'a\nb\nc\na\nb\nc\n' > foo.txt
$ uniq foo.txt
a
b
c
a
b
c
```

Nothing happened. "For uniq to do its job, the input must be sorted first." (TLC p. 255) — "This is because uniq only removes duplicate lines that are adjacent to each other."

```console
$ sort foo.txt | uniq
a
b
c
$ sort foo.txt | uniq -c
      2 a
      2 b
      2 c
$ sort foo.txt | uniq -d
a
b
c
```

`-c` counts occurrences, `-d` shows only the repeated ones, `-u` only the singletons, `-i` ignores case, `-f n` skips leading fields (TLC Table 20-2, p. 255). GNU `sort -u` does the same job as `sort | uniq` in one process, and the book flags it as an extension.

## cut

"The cut program is used to extract a section of text from a line and output the extracted section to standard output." (TLC p. 256). Two modes: fields (`-f`) or characters (`-c`).

```console
$ cut -f 3 distros.txt | head -4
12/07/2006
11/25/2008
06/19/2008
04/24/2008
$ cut -f 1,2 distros.txt | head -3
SUSE	10.2
Fedora	10
SUSE	11.0
$ cut -f 2 --complement distros.txt | head -3
SUSE	12/07/2006
Fedora	11/25/2008
SUSE	06/19/2008
```

Note what `cut` did *not* do: it preserved the tab between fields 1 and 2. It slices; it does not reformat. "Because our distros file is tab-delimited, it is best to use cut to extract fields rather than characters." (TLC p. 257) — but character offsets are fine once the field widths are fixed, which the date field happens to be:

```console
$ cut -f 3 distros.txt | cut -c 7-10 | head -4
2006
2008
2008
2008
```

Two cuts in a pipeline: field 3, then characters 7–10 of that field — the year.

Character extraction needs fixed-width columns, and tabs are not fixed width *in characters*. `expand` turns them into spaces: "Named expand, this program accepts either one or more file arguments or standard input and outputs the modified text to standard output." (TLC p. 258).

```console
$ expand distros.txt | head -2 | cat -A
SUSE    10.2    12/07/2006$
Fedora  10      11/25/2008$
$ expand distros.txt | cut -c 23- | head -3
2006
2008
2008
```

Column 23 to end of line is now reliably the date.

For anything not space- or tab-separated, `-d` sets the delimiter. "Using the -d option, we are able to specify the colon character as the field delimiter." (TLC p. 258):

```console
$ cut -d: -f1 /etc/passwd | head -5
root
daemon
bin
sys
sync
```

And the honest warning that comes with `cut`: "cut is best used to extract text from files that are produced by other programs, rather than text directly typed by humans." (TLC p. 256). It has no notion of "runs of whitespace as one delimiter" — `cut -d' ' -f2` on space-aligned columns returns empties. `awk` (lesson 12) is the tool for human-formatted tables.

## paste

"The paste command does the opposite of cut." (TLC p. 258) — it merges files column-wise, line by line.

```console
$ sort -k 3.7nbr -k 3.1nbr -k 3.4nbr distros.txt > bydate.txt
$ cut -f 3 bydate.txt > dates.txt
$ cut -f 1,2 bydate.txt > vers.txt
$ paste dates.txt vers.txt | head -4
11/25/2008	Fedora	10
10/30/2008	Ubuntu	8.10
06/19/2008	SUSE	11.0
05/13/2008	Fedora	9
```

That is the book's "chronological list" rebuild: sort once, slice into columns, paste back in a different order. The result is only correct because all three files have the same number of lines in the same order — `paste` aligns by line number, not by content.

## join

"A join is an operation usually associated with relational databases where data from multiple tables with a shared key field is combined to form a desired result. The join program performs the same operation. It joins data from multiple files based on a shared key field." (TLC p. 260).

Two files with a common first field:

```console
$ cut -f 1,1 bydate.txt > names.txt
$ paste dates.txt names.txt > keynames.txt
$ cut -f 2,2 bydate.txt > vnums.txt
$ paste dates.txt vnums.txt > keyvernums.txt
$ join keynames.txt keyvernums.txt | head -4
11/25/2008 Fedora 10
10/30/2008 Ubuntu 8.10
06/19/2008 SUSE 11.0
05/13/2008 Fedora 9
```

"It is important to point out that the files must be sorted on the key field for join to work properly." (TLC p. 261). This is the single most dangerous line in the chapter, because the failure is not an error. Sort one input backwards and join it to the other:

```console
$ sort -r keynames.txt > badnames.txt
$ join badnames.txt keyvernums.txt
join: keyvernums.txt:3: is not sorted: 06/19/2008	11.0
join: badnames.txt:2: is not sorted: 11/25/2008	Fedora
join: input is not in sorted order
12/07/2006 SUSE 10.2
```

GNU join *warns* on stderr — but it still exits **0**, and still prints a line, so a pipeline that only checks `$?` records success on a file it has silently gutted. Sixteen rows became one. If you take one habit from this lesson: check that join inputs are sorted, with `sort -c`, before trusting the output.

Also note the output format: "by default, join uses whitespace as the input field delimiter and a single space as the output field delimiter" (TLC p. 262) — the tabs are gone, which is why the result looks different from the `paste` version.

## comm

"The comm program compares two text files and displays the lines that are unique to each one and the lines they have in common." (TLC p. 262). Two sorted files, three columns:

```console
$ printf 'a\nb\nc\nd\n' > file1.txt; printf 'b\nc\nd\ne\n' > file2.txt
$ comm file1.txt file2.txt | cat -A
a$
^I^Ib$
^I^Ic$
^I^Id$
^Ie$
```

`cat -A` again, because the columns are tab-indented rather than labelled. Line `a$` has no leading tab: column 1, unique to `file1.txt`. Line `^I^Ib$` has **two** tabs: columns 1 and 2 are empty and the content sits in column 3, shared by both files. Line `^Ie$` has one tab: column 2, unique to `file2.txt`. Empty columns are still printed as tabs, which is exactly why the book's output looks misaligned in a terminal. The options select columns rather than print them:

```console
$ comm -12 file1.txt file2.txt
b
c
d
$ comm -23 file1.txt file2.txt
a
```

`-12` suppresses columns 1 and 2, leaving the shared lines; `-23` leaves only file1's unique lines. Both files must be sorted, for the same reason `join` must.

## diff and patch

"To see the differences between two text files, use diff" (HLW PDF p. 33), and "diff is a much more complex tool, supporting many output formats and the ability to process large collections of text files at once." (TLC p. 263).

```console
$ diff file1.txt file2.txt
1d0
< a
4a4
> e
$ echo "status=$?"
status=1
```

"we see its default style of output: a terse description of the differences between the two files." (TLC p. 263). `1d0` means "delete line 1 from the first file, at position 0 in the second"; `4a4` means "after line 4 of the first file, append line 4 of the second". `<` is the first file, `>` the second.

That **exit status 1** is a feature, not a failure: `diff` returns 0 for identical, 1 for different, 2 for error. It is how `diff -q` is used as a test in scripts.

The format you will actually read and send is unified: "The unified format is similar to the context format but is more concise. It is specified with the -u option." (TLC p. 264).

```console
$ diff -u file1.txt file2.txt
--- file1.txt	2026-12-30 17:02:16.195551526 +0000
+++ file2.txt	2026-12-30 17:02:16.195551526 +0000
@@ -1,4 +1,4 @@
-a
 b
 c
 d
+e
```

`@@ -1,4 +1,4 @@` is "lines 1–4 of the first file, lines 1–4 of the second", with three lines of context; `-` removed, `+` added, space unchanged. Ward's practical note is the reason `-u` wins: "most programmers prefer the output from diff -u when they need to send the output to someone else because automated tools can make better use of it" (HLW PDF p. 33).

"The patch program is used to apply changes to text files." (TLC p. 265). Diff, then patch, then patch in reverse:

```console
$ cp file1.txt old.txt
$ diff -u old.txt file2.txt > change.patch
$ patch old.txt < change.patch
patching file old.txt
$ cat old.txt
b
c
d
e
$ patch -R old.txt < change.patch
patching file old.txt
$ cat old.txt
a
b
c
d
```

`patch -R` reverses the change. This is the mechanism behind every kernel patch and every `git diff | patch` in the wild, and Shotts gives the reason it exists: "The diff file is small, compared to the full size of the source tree" and "The diff file concisely shows the change being made, allowing reviewers of the patch to quickly evaluate it." (TLC p. 265).

The recipe for producing a patch that `patch` will accept without argument questions is the GNU one: `diff -Naur old_file new_file > diff_file` (TLC p. 265) — `-N` treats absent files as empty, `-a` forces text, `-u` unified, `-r` recurses directories. Run `patch --dry-run` first when you care about the tree you are patching.

## tr

The one non-table tool in the chapter, and the one that appears in half of all shell one-liners: `tr` translates or deletes *characters* — it is the only filter here that does not know what a line is.

```console
$ echo 'Hello World' | tr a-z A-Z
HELLO WORLD
$ echo 'a-b:c' | tr -d ':-'
abc
$ printf 'a  b\n' | tr -s ' '
a b
```

`-d` deletes the characters in the set, `-s` squeezes runs of them into one. That first command is Ward's `head /proc/cpuinfo | tr a-z A-Z` from lesson 8. And note the quoting: `tr -d '-:'` fails with `tr: invalid option -- ':'`, because a leading `-` looks like an option — `':-'` works. `tr` is where lesson 9's quoting rules bite hardest, since its arguments *are* character sets, often containing `-`, `\` and `[`.

## Why it works

Every tool in this lesson is a filter with the same contract: read lines, transform them, write lines. `sort`, `uniq`, `cut`, `paste`, `join`, `comm` and `tr` have no idea whether their input is a file, a pipe, or a terminal, and no state beyond what the algorithm needs. That is why they compose — and why the assumptions they make (sorted input for `uniq`/`join`/`comm`, a single delimiter character for `cut`, equal line counts for `paste`) are silently assumed rather than checked. `uniq` on unsorted input is not an error; `join` on unsorted input is a warning and a wrong answer.

The field model is the second half. Once lines are records and delimiters are fields, `/etc/passwd` is a table you can sort by column 7, and a directory listing is a table you can sort by column 5 — which is exactly what Shotts does with `ls -l /usr/bin | sort -nrk 5 | head` to find the largest binaries.

## When to use these, and when not to

Use them on machine-generated text with a stable delimiter: configuration files, `/etc/passwd`, `du`, `ls -l`, logs. Use `cut` when the delimiter is a single character and the columns are fixed; reach for `awk` (lesson 12) when columns are space-padded or the logic is conditional.

Do not use `cut` on human-aligned tables, `uniq` without `sort`, `join` without sorted keys, or `diff` on binaries (`cmp` is the tool). Do not use `patch` on a tree you have not committed or backed up — the first thing `patch` does with a wrong offset is apply it somewhere plausible.

## Limits and failure modes

- **Sort order is locale-dependent.** This machine runs with no locale set (lesson 10's `locale` output), so sorts are ASCII: uppercase before lowercase. On a UTF-8 desktop `sort -f` and `sort` disagree more often.
- **`uniq` only sees neighbours** — unsorted input passes through unchanged.
- **`join` on unsorted input warns and exits 0**, printing a truncated result. Check with `sort -c` first; that is the difference between a data pipeline and a data loss.
- **`cut` has one delimiter character**, no notion of runs of whitespace, and no reordering of the output fields by position (`--output-delimiter` changes the separator, not the order).
- **`paste` aligns by line number**, so mismatched lengths silently produce a ragged join with empty cells.
- **`diff` exits 1 for "different"**, which most shells and CI systems treat as failure; wrap it in `if diff -q a b >/dev/null; then` when you mean a test.
- **`tail +n` (the old syntax Ward's book shows) still works in GNU coreutils but is deprecated**; use `tail -n +3`, which produced identical output here.
- **`patch` can apply at an offset** ("Hunk #1 succeeded at 12") — convenient when the file moved, dangerous when it did not.

## Connections

- **Lesson 8** introduced `sort`, `uniq` and `wc` as pipeline stages; this lesson is their field model.
- **Lesson 10** gave `grep`; `grep` finds lines, `sort`/`cut`/`join` reorganise the fields inside them.
- **Lesson 12** is `sed` and `awk` — the tools that replace `cut` on irregular input and `diff`-style edits at scale.
- **Lesson 13** finds the files these tools operate on.
- **Lesson 22** reads logs with `tail -f | grep`; **lesson 33** uses `diff`/`patch` on configuration during a deploy, and **lesson 38** rolls back with them.

## Check yourself

1. Why did `sort distros.txt` put version 10 above version 5, and what two-part key fixes it?
2. `uniq foo.txt` changed nothing. Why, and what is the shortest correct command?
3. What does `-k 3.7nbr` mean, character by character?
4. `join` on two unsorted files printed one line and exited 0. Why is that worse than an error?
5. `diff` exits 1 on files that differ. Why does that matter in a script?

### Answers

1. It compared characters, and `1` sorts before `5`. `--key=1,1 --key=2n` — alphabetic on the name, numeric on the version.
2. The duplicate lines were not adjacent. `sort foo.txt | uniq` (or `sort -u foo.txt`).
3. Field 3, offset 7 within the field, numeric comparison, ignore leading blanks, reverse order — the year-first date sort.
4. Because the pipeline reports success while silently discarding most of the data; only stderr carries the warning, and status 0 means nothing upstream will notice.
5. Because `set -e` or an `&&` chain treats status 1 as failure, so a legitimate "files differ" result aborts the script; test with `diff -q` inside an `if`.

## Exercises

1. Rebuild `distros.txt` from the book's table, verify with `cat -A` that it is tab-separated, then produce the chronological listing two ways: the `sort -k 3.7nbr` route and the `paste` route. Do they agree line for line?
2. Use `cut` and `sort | uniq -c` to list the login shells in `/etc/passwd` with counts, most common first.
3. Take any two versions of a file you have (or make two), create a unified diff, apply it to a copy, reverse it, and check `md5sum` matches the original at each stage.
4. Produce a `join` failure on purpose: sort one input in reverse and confirm the exit status. Then add `sort -c` as a guard and show that the guard fails loudly.
5. Convert a CRLF file to LF with `tr`, then verify with `cat -A` and `od -c` that no `^M` and no byte 13 remain.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Text is what the system is made of | TLC p. 246 | "So far, we have learned a couple of text editors (nano and vim), looked at a bunch of configuration files, and have witnessed the output of dozens of commands, all in text." |
| `cat -A` reveals non-printing characters | TLC p. 247 | "One example is the -A option, which is used to display non-printing characters in the text." |
| `$` in `cat -A` marks the true line end | TLC p. 247 | "We also see that a $ appears at the true end of the line, indicating that our text contains trailing spaces." |
| Unix and DOS differ on line endings | TLC p. 248 | "Unix ends a line with a linefeed character (ASCII 10), while MS-DOS and its derivatives use the sequence carriage return (ASCII 13) and linefeed to terminate each line of text." |
| `cat -n` numbers, `-s` squeezes blank lines | TLC p. 248 | "The two most prominent are -n, which numbers lines, and -s, which suppresses the output of multiple blank lines." |
| `sort` reads files or stdin and writes stdout | TLC p. 248 | "The sort program sorts the contents of standard input, or one or more files specified on the command line, and sends the results to standard output." |
| Fields are whitespace-delimited and keep their delimiters | TLC p. 251 | "This means that whitespace characters (spaces and tabs) are used as delimiters between fields and that the delimiters are included in the field when sorting is performed." |
| Lexical order puts 10 before 5 | TLC p. 252 | "Because 1 comes before 5 in the character set, version 10 ends up at the top while version 9 falls to the bottom." |
| A key without a range extends to end of line | TLC p. 252 | "If no range is specified (as has been the case with our previous examples), sort uses a key that begins with the specified field and extends to the end of the line." |
| Keys can address offsets inside fields | TLC p. 253 | "The key option allows specification of offsets within fields, so we can define keys within fields." |
| `b` removes variable leading spaces | TLC p. 253 | "The b option is included to suppress the leading spaces (whose numbers vary from line to line, thereby affecting the outcome of the sort) in the date field." |
| `-t` sets the field separator | TLC p. 254 | "sort provides the -t option to define the field separator character." |
| `uniq` removes duplicate lines | TLC p. 254 | "When given a sorted file (or standard input), it removes any duplicate lines and sends the results to standard output." |
| Unsorted input defeats `uniq` | TLC p. 255 | "For uniq to do its job, the input must be sorted first." |
| `uniq` compares adjacent lines only | TLC p. 255 | "This is because uniq only removes duplicate lines that are adjacent to each other." |
| `cut` extracts a section of each line | TLC p. 256 | "The cut program is used to extract a section of text from a line and output the extracted section to standard output." |
| `cut` is for machine-shaped text | TLC p. 256 | "cut is best used to extract text from files that are produced by other programs, rather than text directly typed by humans." |
| Tab-delimited files want `-f`, not `-c` | TLC p. 257 | "Because our distros file is tab-delimited, it is best to use cut to extract fields rather than characters." |
| `-d` changes the cut delimiter | TLC p. 258 | "Using the -d option, we are able to specify the colon character as the field delimiter." |
| `expand` turns tabs into spaces | TLC p. 258 | "Named expand, this program accepts either one or more file arguments or standard input and outputs the modified text to standard output." |
| `paste` is the inverse of `cut` | TLC p. 258 | "The paste command does the opposite of cut." |
| `join` is a relational operation on a key | TLC p. 260 | "A join is an operation usually associated with relational databases where data from multiple tables with a shared key field is combined to form a desired result." |
| `join` requires sorted inputs | TLC p. 261 | "It is important to point out that the files must be sorted on the key field for join to work properly." |
| `join`'s default delimiters | TLC p. 262 | "by default, join uses whitespace as the input field delimiter and a single space as the output field delimiter" |
| `comm` shows unique and shared lines | TLC p. 262 | "The comm program compares two text files and displays the lines that are unique to each one and the lines they have in common." |
| `diff` is bigger than `comm` | TLC p. 263 | "diff is a much more complex tool, supporting many output formats and the ability to process large collections of text files at once." |
| Default `diff` output is terse | TLC p. 263 | "we see its default style of output: a terse description of the differences between the two files." |
| `-u` is the unified format | TLC p. 264 | "The unified format is similar to the context format but is more concise. It is specified with the -u option." |
| `patch` applies diffs | TLC p. 265 | "The patch program is used to apply changes to text files." |
| Patches are small | TLC p. 265 | "The diff file is small, compared to the full size of the source tree." |
| Patches are reviewable | TLC p. 265 | "The diff file concisely shows the change being made, allowing reviewers of the patch to quickly evaluate it." |
| The GNU patch recipe | TLC p. 265 | "diff -Naur old_file new_file > diff_file" |
| `diff` compares two text files | HLW PDF p. 33 | "To see the differences between two text files, use diff" |
| `-u` is what tools and people prefer | HLW PDF p. 33 | "most programmers prefer the output from diff -u when they need to send the output to someone else because automated tools can make better use of it" |
| `sort` puts lines in alphanumeric order | HLW PDF p. 34 | "The sort command quickly puts the lines of a text file in alphanumeric order." |
| `-n` sorts numerically | HLW PDF p. 34 | "If the file's lines start with numbers and you want to sort in numerical order, use the -n option." |
| `head`/`tail` view a portion | HLW PDF p. 34 | "To quickly view a portion of a file or stream of data, use the head and tail commands." |
