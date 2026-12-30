# Reading history: log, formats, filters, ranges

L07 wrote commits. This lesson reads them back — not just `git log` scrolling past, but the four separate
decisions a log invocation makes: **what to show** (patch, stats, file names), **how to format it**
(one line, custom format, graph), **which commits** (count, date, author, message, content, path), and
**how to keep it manageable** (pager, limits, merges).

PG calls `git log` "the most basic and powerful tool" for looking back at what happened (p. 40). The
"powerful" part is entirely in the options, and this lesson is organised around them.

## 1. The default, and what each line is

> By default, with no arguments, git log lists the commits made in that repository in reverse
> chronological order; that is, the most recent commits show up first. — PG p. 40

and it "lists each commit with its SHA-1 checksum, the author's name and email, the date written, and the
commit message" (p. 40). From a small repository built for this lesson (two authors, dates set
explicitly so the filters below are demonstrable):

```bash
$ git log
commit fa5b24ecc3afee205173b716c5709b420ab9a777
Author: Ann Author <ann@example.com>
Date:   Thu Dec 10 10:00:00 2026 +0000

    Add notes

commit ae1a6439c024d662247b39e608db03d68cd06138
Author: Junio Hamano <junio@example.com>
Date:   Tue Dec 1 10:00:00 2026 +0000

    Fix testcase failure when extended attributes are in use
```

Five fields per commit, and they are the ones every formatting option re-arranges: full hash, author,
date, message, and (implicitly) the parent link that decides the order. The last one becomes visible in
§4.

## 2. What to show: patch, stats, file names

### 2.1 The patch

> One of the more helpful options is -p or --patch, which shows the difference (the patch output)
> introduced in each commit. — PG p. 41

"This option displays the same information but with a diff directly following each entry", and PG says
what it is for: it "is very helpful for code review or to quickly browse what happened during a series of
commits that a collaborator has added" (p. 41).

```bash
$ git log -p -2
commit fa5b24ecc3afee205173b716c5709b420ab9a777
Author: Ann Author <ann@example.com>
Date:   Thu Dec 10 10:00:00 2026 +0000

    Add notes

diff --git a/notes.txt b/notes.txt
new file mode 100644
index 0000000..bfa6551
--- /dev/null
+++ b/notes.txt
@@ -0,0 +1 @@
+notes
```

`-2` is the second half of that command, and it is the next section's subject: "You can also limit the
number of log entries displayed, such as using -2 to show only the last two entries" (p. 41). The diff
format itself is L06 §2; here it is attached to each commit rather than to the working tree.

### 2.2 Statistics and file lists

`--stat` gives the summary instead of the patch: "the --stat option prints below each commit entry a list
of modified files, how many files were changed, and how many lines in those files were added and removed.
It also puts a summary of the information at the end" (PG p. 42).

```bash
$ git log --stat
commit fa5b24ecc3afee205173b716c5709b420ab9a777
...
    Add notes

 notes.txt | 1 +
 1 file changed, 1 insertion(+)
```

PG's Table 2 (p. 44) lists the neighbours worth knowing, and they are one-line answers to specific
questions:

| Option | What it adds | When you want it |
| --- | --- | --- |
| `--stat` | per-file counts plus a summary | "how big was this change?" |
| `--shortstat` | only the summary line | "how big, in one number?" |
| `--name-only` | file names after the commit info | "which files were touched?" |
| `--name-status` | names plus added/modified/deleted | "what happened to each file?" |
| `--abbrev-commit` | short hashes instead of 40 characters | reading, not scripting |

Both file-list options are cheap and often exactly enough:

```bash
$ git log -1 --shortstat --oneline
fa5b24e Add notes
 1 file changed, 1 insertion(+)
$ git log -1 --name-only --oneline
fa5b24e Add notes
notes.txt
$ git log -1 --name-status --oneline
fa5b24e Add notes
A	notes.txt
```

`A` there is the same letter as in `git status -s` (L05 §5): added.

## 3. How to format: `--pretty`, and author versus committer

> This option changes the log output to formats other than the default. — PG p. 42

The prebuilt values PG names are `oneline`, `short`, `full`, `fuller` and `format`, where "The oneline
value for this option prints each commit on a single line, which is useful if you're looking at a lot of
commits", and "the short, full, and fuller values show the output in roughly the same format but with
less or more information" (p. 42).

```bash
$ git log --pretty=oneline
fa5b24ecc3afee205173b716c5709b420ab9a777 Add notes
ae1a6439c024d662247b39e608db03d68cd06138 Fix testcase failure when extended attributes are in use
```

`--oneline` is the same thing plus abbreviated hashes (PG's Table 2, p. 44: "Shorthand for
--pretty=oneline --abbrev-commit used together"). `fuller` is where the author/committer split becomes
visible, because it prints both:

```bash
$ git log -1 --pretty=fuller
commit 19df7ce66345062bbc35663c0b5bed324772785e
Merge: fa5b24e 5a110be
Author:     Ann Author <ann@example.com>
AuthorDate: Wed Dec 30 12:30:18 2026 +0000
Commit:     Ann Author <ann@example.com>
CommitDate: Wed Dec 30 12:30:18 2026 +0000

    Merge branch 'feature'
```

PG's explanation of the distinction is the one to remember: "The author is the person who originally
wrote the work, whereas the committer is the person who last applied the work" (p. 43). In a
patch-based project they differ — you author the change, a maintainer commits it — which is why
`git log --author` (message metadata from §5) may not match who is listed as having committed it.

### 3.1 Custom formats, and why they exist

> The most interesting option value is format, which allows you to specify your own log output format.
> This is especially useful when you're generating output for machine parsing — because you specify the
> format explicitly, you know it won't change with updates to Git. — PG p. 42

The stability argument is the real one: default output is for humans and may be reworded; a format string
is a contract. PG's specifier table (p. 43) is long; the ones this course uses are:

| Specifier | Output |
| --- | --- |
| `%H` / `%h` | full / abbreviated commit hash |
| `%T` / `%t` | tree hash (L36) |
| `%P` / `%p` | parent hashes |
| `%an` / `%ae` | author name / email |
| `%ad` / `%ar` | author date / author date, relative |
| `%s` | subject (the message's first line) |

```bash
$ git log --pretty=format:"%h - %an, %ar : %s"
fa5b24e - Ann Author, 3 weeks ago : Add notes
ae1a643 - Junio Hamano, 4 weeks ago : Fix testcase failure when extended attributes are in use
a28010d - Ann Author, 6 weeks ago : Add timeout protection to grit
c637bdf - Ann Author, 3 months ago : Initial commit
$ git log --pretty=format:'%H|%an|%ae|%s' -2
19df7ce66345062bbc35663c0b5bed324772785e|Ann Author|ann@example.com|Merge branch 'feature'
5a110be15f45ea9cf7f3049b2f4e08c11a7bc2ea|Ann Author|ann@example.com|feature work
```

The pipe-delimited version is the shape to use when another program will read the output: one record per
line, fields in a fixed order, no prose.

## 4. The graph

`--graph` "adds a nice little ASCII graph showing your branch and merge history" (PG p. 43), and his
sample output is the reason the option exists:

```text
* 2d3acf9 Ignore errors from SIGCHLD on trap
* 5e3ee11 Merge branch 'master' of https://github.com/dustin/grit.git
|\
| * 420eac9 Add method for getting the current branch
* | 30e367c Timeout code and tests
```

The `|\` and `| *` characters are the two parents of a merge being drawn side by side — L11–L16 explain
what they mean; here the point is that history is not a list, and `--graph` is what makes that visible.
As PG says, "This type of output will become more interesting as we go through branching and merging"
(p. 44). On a linear repository the graph is just a column of `*`:

```bash
$ git log --oneline --graph --decorate
* 19df7ce (HEAD -> main) Merge branch 'feature'
*   5a110be feature work
```

(`--decorate` adds the branch labels in the parentheses. It is the option that makes `--graph` worth
using daily — own knowledge; PG's Table 2 lists `--graph` and `--abbrev-commit` but not `--decorate`.)

## 5. Which commits: the limiting options

> In addition to output-formatting options, git log takes a number of useful limiting options; that is,
> options that let you show only a subset of commits. — PG p. 44

These are the options this lesson exists for. Grouped by what they filter on:

### 5.1 By count, and by time

- `-<n>`: "you can do -<n>, where n is any integer to show the last n commits" (p. 44). PG also notes why
  you rarely need it: "Git by default pipes all output through a pager so you see only one page of log
  output at a time" (p. 44).
- `--since` / `--until`: "the time-limiting options ... are very useful" (p. 44), and the date can be
  absolute or relative — "you can specify a specific date like '2008-01-15', or a relative date such as
  '2 years 1 day 3 minutes ago'" (p. 44). `--after` and `--before` are synonyms (Table 3, p. 45).

```bash
$ git log --since=2.weeks --oneline
19df7ce Merge branch 'feature'
5a110be feature work
$ git log --since=2.months --oneline
19df7ce Merge branch 'feature'
5a110be feature work
fa5b24e Add notes
ae1a643 Fix testcase failure when extended attributes are in use
a28010d Add timeout protection to grit
$ git log --until=2026-11-01 --oneline
c637bdf Initial commit
```

Read the two `--since` outputs together: the window is not "recent commits", it is a comparison against
each commit's date. Three commits are older than two months and one is between two weeks and two months,
so widening the window adds exactly that one.

### 5.2 By author and by message

> The --author option allows you to filter on a specific author, and the --grep option lets you search for
> keywords in the commit messages. — PG p. 45

```bash
$ git log --author=Junio --oneline
ae1a643 Fix testcase failure when extended attributes are in use
$ git log --grep=timeout --oneline
a28010d Add timeout protection to grit
```

Both can be given more than once, and then PG's rule and the option that tightens it:

> You can specify more than one instance of both the --author and --grep search criteria, which will limit
> the commit output to commits that match any of the --author patterns and any of the --grep patterns;
> however, adding the --all-match option further limits the output to just those commits that match all
> --grep patterns. — PG p. 45

So repeats are OR by default and `--all-match` turns the `--grep` set into an AND. (That asymmetry —
authors OR always, messages switchable — is worth remembering before you trust a filtered list.)

### 5.3 By content: the pickaxe

`--grep` searches messages. To search **what changed**, PG gives the option with the memorable name:

> Another really helpful filter is the -S option (colloquially referred to as Git's "pickaxe" option),
> which takes a string and shows only those commits that changed the number of occurrences of that
> string. — PG p. 45

```bash
$ git log -S 'v3' --oneline
ae1a643 Fix testcase failure when extended attributes are in use
$ git log -S timeout --oneline
```

The contrast is the lesson. `-S 'v3'` finds the commit that added a line containing `v3`, even though no
message mentions it. `-S timeout` finds nothing, even though a commit *message* says "timeout protection"
— because `timeout` never appears in the content. Wrong tool, empty result, no error message: `--grep`
for what people said, `-S` for what the code does.

### 5.4 By path

> If you specify a directory or file name, you can limit the log output to commits that introduced a change
> to those files. This is always the last option and is generally preceded by double dashes (--) to
> separate the paths from the options — PG p. 45

```bash
$ git log --oneline -- notes.txt
fa5b24e Add notes
```

The `--` is not decoration. Without it, a path that happens to look like an option or a branch name is
ambiguous, and `git log` may interpret it as a revision instead of a file (own knowledge; L29 covers
disambiguation properly).

### 5.5 Putting them together

PG's worked example is the template for a real investigation — one command, five filters:

```bash
$ git log --pretty="%h - %s" --author='Junio C Hamano' --since="2008-10-01" \
  --before="2008-11-01" --no-merges -- t/
```

and his punchline is a number: "Of the nearly 40,000 commits in the Git source code history, this command
shows the 6 that match those criteria" (p. 46). That is the point of the limiting options: not to hide
history, but to make a question about 40,000 commits answerable in one line.

`--no-merges` is in that command for a reason PG explains in a note: merge commits "typically aren't very
informative", and to "prevent the display of merge commits cluttering up your log history, simply add the
log option `--no-merges`" (p. 46). Demonstrated on this repository:

```bash
$ git log --oneline | head -3
19df7ce Merge branch 'feature'
5a110be feature work
fa5b24e Add notes
$ git log --no-merges --oneline | head -3
5a110be feature work
fa5b24e Add notes
ae1a643 Fix testcase failure when extended attributes are in use
```

## 6. A working set to keep

Assembled from the above, four invocations cover most real reading:

| Goal | Command |
| --- | --- |
| "where am I, in shape" | `git log --oneline --graph --decorate -20` |
| "what did this change actually do?" | `git log -p -3` |
| "what touched this file?" | `git log --oneline --stat -- path` |
| "when did this string appear or disappear?" | `git log -S 'string' --oneline -p` |

## 7. Limits and failure modes

- **The pager is not a hang.** PG: output goes through a pager "so you see only one page" (p. 44); `q`
  exits (L04 §6).
- **Order is by history, not by date.** `git log` walks parents; a commit with an odd author date can
  appear out of date order. `--date-order` and `--topo-order` exist for this reason (own knowledge).
- **`git log` shows the current branch's reachable commits** by default, not every branch. `--all` widens
  it; `--branches`/`--remotes` narrow it (own knowledge; L11 defines reachability).
- **Renames are not followed** unless you ask with `--follow`, which handles one file at a time (own
  knowledge; PG's rename detection is L09 §4 and L21).
- **Merge commits hide their changes** in `-p` output unless you ask for a combined diff (`-m`, `--cc`)
  (own knowledge; L16/L21).
- **`--since` is not "the last n days of my work"** — it compares the given date to each commit's date,
  and the clock it uses is the commit's, which can be wrong on a badly configured machine.

## 8. Check yourself

1. What five things does the default `git log` print per commit, and in what order are commits listed?
2. Name three options that change *what* is shown, without changing which commits are selected.
3. What is the difference between author and committer, and which `--pretty` value shows both?
4. Which option filters on the message, and which filters on the content of the change? What does each do
   when the string appears only in the other place?
5. Why does `git log -- path` need the `--`?
6. You want the last three commits, filtered to one author, only touching one directory, without merge
   commits. Write the command.

### Answers

1. Hash, author name and email, date, message — and the parent links that make the order; commits are
   listed most recent first (PG p. 40).
2. `-p`/`--patch`, `--stat` (and `--shortstat`, `--name-only`, `--name-status`), and `--pretty`/`--graph`
   change presentation; `-<n>`, dates, author, grep, `-S` and paths change selection (PG pp. 41–46).
3. The author wrote the work; the committer last applied it (PG p. 43). `--pretty=fuller` shows both.
4. `--grep` filters messages, `-S` filters content ("changed the number of occurrences", PG p. 45). Each
   returns nothing when the string appears only in the other place.
5. So Git cannot mistake a path for a revision or an option: "this is always the last option and is
   generally preceded by double dashes" (PG p. 45).
6. `git log -3 --author="Ann" --no-merges -- path/to/dir` (any order, with `--` before the path).

## 9. Exercises

1. **Read the same commit three ways.** Pick any commit and run `git log -1`, `git log -1 --stat`, and
   `git log -1 -p`. Write one sentence per command saying what question it answered.
2. **Make a format for a script.** Produce `hash|short-hash|author-email|subject` for the last five
   commits, one record per line, and explain why this shape is safer than parsing the default output.
3. **Filter by three axes.** Find commits by one author, in one date window, touching one path. Then add
   `--no-merges` and note what disappeared.
4. **grep versus pickaxe.** Choose a word that appears in a commit message but not in any file, and one
   that appears in a file but not in any message. Predict each result, then run `--grep` and `-S` and
   check.

## 10. Connections

- **L06** taught the diff format that `-p` prints; this lesson attaches it to commits.
- **L09** undoes things; `git log` is how you find what you want to undo or return to.
- **L11–L16** make `--graph` readable, and give `--all` and `--no-merges` their meaning.
- **L22** is the investigative version of this lesson: `blame`, `bisect`, `-S`, and line history.
- **L29** formalises revision syntax (`HEAD~2`, ranges, `A..B`), which `git log` accepts everywhere.

## 11. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| git log is the basic tool for looking back at history | PG p. 40 | "The most basic and powerful tool to do this is the git log command" |
| Default log is reverse chronological | PG p. 40 | "lists the commits made in that repository in reverse chronological order" |
| Default log prints hash, author, date and message | PG p. 40 | "lists each commit with its SHA-1 checksum, the author's name and email, the date written, and the commit message" |
| The rename/rm equivalence is explained where add and rm are covered | PG p. 40 | "Git figures out that it's a rename implicitly" |
| -p shows the patch introduced by each commit | PG p. 41 | "One of the more helpful options is -p or --patch, which shows the difference (the patch output) introduced in each commit" |
| -2 limits output to two entries | PG p. 41 | "You can also limit the number of log entries displayed, such as using -2 to show only the last two entries" |
| Patch output follows each log entry | PG p. 41 | "This option displays the same information but with a diff directly following each entry" |
| Patch output suits review of a series of commits | PG p. 41 | "This is very helpful for code review" |
| --stat prints per-file and total change statistics | PG p. 42 | "the --stat option prints below each commit entry a list of modified files, how many files were changed, and how many lines in those files were added and removed" |
| oneline prints one commit per line | PG p. 42 | "The oneline value for this option prints each commit on a single line" |
| format allows a custom, parseable output | PG p. 42 | "The most interesting option value is format, which allows you to specify your own log output format" |
| A custom format is stable across Git updates | PG p. 42 | "because you specify the format explicitly, you know it won't change with updates to Git" |
| %h is the abbreviated commit hash | PG p. 43 | "Abbreviated commit hash" |
| %an and %s map to author name and subject | PG p. 43 | "Author name" |
| Author and committer are different roles | PG p. 43 | "The author is the person who originally wrote the work, whereas the committer is the person who last applied the work" |
| --graph draws branch and merge structure | PG p. 43 | "This option adds a nice little ASCII graph showing your branch and merge history" |
| The graph becomes more meaningful with branching | PG p. 44 | "This type of output will become more interesting as we go through branching and merging" |
| -n shows the last n commits | PG p. 44 | "you can do -<n>, where n is any integer to show the last n commits" |
| Output goes through a pager by default | PG p. 44 | "Git by default pipes all output through a pager so you see only one page of log output at a time" |
| --since and --until limit by date | PG p. 44 | "the time-limiting options such as --since and --until are very useful" |
| Dates can be absolute or relative | PG p. 44 | "you can specify a specific date like "2008-01-15", or a relative date such as "2 years 1 day 3 minutes ago"" |
| --relative-date exists as a formatting shortcut | PG p. 44 | "Display the date in a relative format (for example, "2 weeks ago") instead of using the full date format" |
| --author and --grep filter on author and message | PG p. 45 | "The --author option allows you to filter on a specific author, and the --grep option lets you search for keywords in the commit messages" |
| Repeated grep patterns are OR unless --all-match is given | PG p. 45 | "adding the --all-match option further limits the output to just those commits that match all --grep patterns" |
| -S finds commits that changed the number of occurrences of a string | PG p. 45 | "shows only those commits that changed the number of occurrences of that string" |
| Path filters come last and follow -- | PG p. 45 | "This is always the last option and is generally preceded by double dashes (--) to separate the paths from the options" |
| Filters turn a huge history into a handful of commits | PG p. 46 | "this command shows the 6 that match those criteria" |
| Merge commits are usually uninformative and can be hidden | PG p. 46 | "which typically aren't very informative" |
