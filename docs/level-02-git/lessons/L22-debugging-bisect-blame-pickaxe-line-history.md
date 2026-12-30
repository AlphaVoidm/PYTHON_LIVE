# Debugging: bisect, blame, pickaxe, line history

Everything so far maintained history. This lesson interrogates it. Git ships four tools that answer four
different questions, and the skill is choosing among them:

| Question | Tool |
| --- | --- |
| Where does this string appear, now or in any version? | `git grep` |
| Which commits added or removed this string? | `git log -S` / `-G` |
| What happened to *this function*, line by line? | `git log -L` |
| Who last touched this exact line, and why? | `git blame` |
| Which commit broke this? | `git bisect` |

PG frames them as a bonus of storing content rather than diffs: "Because Git is designed to handle nearly any
type of content, these tools are pretty generic, but they can often help you hunt for a bug or culprit when
things go wrong" (p. 295).

## 1. `git grep`: searching content, at any revision

> Git ships with a command called `grep` that allows you to easily search through any committed tree, the working
> directory, or even the index for a string or regular expression. — PG p. 240

> By default, `git grep` will look through the files in your working directory. — PG p. 240

```bash
$ git grep -n BUF_MAX
helpers.py:1:BUF_MAX = 100
helpers.py:3:    return max(x, BUF_MAX)
```

Three things distinguish it from shell `grep -r`: it skips `.gitignore`d and untracked files by default, it
understands revisions, and it can search the index. Line numbers come from "either of the `-n` or
`--line-number` options" (p. 240).

**Searching an old version** is the feature that makes it a Git tool rather than a better `grep`:

```bash
$ git grep -n compute_total v1.0
v1.0:app.py:1:def compute_total(items):
$ git grep -n BUF_MAX v1.0
$ echo $?
1
```

The tag prefix (`v1.0:app.py:1:`) tells you which revision each hit came from, and a pattern that did not exist
then simply finds nothing — a dog that did not bark, and often the answer you need.

**Combining conditions within a line**:

> You can also search for complex combinations of strings with the `--and` flag, which ensures that multiple
> matches must occur in the same line of text. — PG p. 241

```bash
$ git grep --break --heading -n -e 'BUF_MAX' --and -e 'return'
helpers.py
3:    return max(x, BUF_MAX)
```

`--break --heading` are PG's readability flags — "which help split up the output into a more readable format"
(p. 241) — grouping by file with the filename on its own line. His caution is worth remembering when reading
grep output: one of his matches "represents just the string appearing in a comment" (p. 241). A text search
cannot tell code from prose, which is why the next tool exists.

## 2. `git log -S`: the pickaxe

`-S` answers "which commits changed the *number* of occurrences of this string?" — the fastest way to find when
a constant, flag or function name appeared:

```bash
$ git log -S 'sum(items) - 1' --oneline
af96c36 Speed up compute_total
```

One commit: the one that introduced the bug. PG's example is the same shape, and his reading of it is the
useful part:

> If we look at the diff of those commits, we can see that in `ef49a7a` the constant was introduced and in
> `e01503b` it was modified. — PG p. 242

Two commits for a changed constant: the introduction and the edit. That is why `-S` is nicknamed the pickaxe —
it swings through history and hits the commits where the string moved.

`-G` is the sibling that most people actually want when `-S` returns nothing:

> If you need to be more specific, you can provide a regular expression to search for with the `-G` option. —
> PG p. 242

```bash
$ git log -G 'sum\(items\)' --oneline
af96c36 Speed up compute_total
eb49cdd Add compute_total
```

The difference is subtle and worth stating: `-S` matches commits where the count changed, `-G` matches commits
whose *patch* matches the regex at all — so `-G` finds a commit that moved a line without changing the number of
copies. When hunting, try `-S` first (cheap and exact) and `-G` when it comes up empty.

## 3. `git log -L`: the biography of a function

> Another fairly advanced log search that is insanely useful is the line history search. Simply run `git log`
> with the `-L` option, and it will show you the history of a function or line of code in your codebase. — PG p. 242

```bash
$ git log -L :compute_total:app.py --oneline
af96c36 Speed up compute_total

diff --git a/app.py b/app.py
--- a/app.py
+++ b/app.py
@@ -1,3 +1,3 @@
 def compute_total(items):
-    return sum(items)
+    return sum(items) - 1
```

The `:function:file` form is doing real work: "This will try to figure out what the bounds of that function are
and then look through the history and show us every change that was made to the function" (p. 242). Because the
bounds are recomputed in each commit, `-L` follows a function that *moves* in its file — which plain `blame`
cannot.

For languages Git cannot parse, PG gives the fallbacks: "you can also provide it with a regular expression (or
regex) ... `git log -L '/unsigned long git_deflate_bound/',/^}/:zlib.c`", and "you could also give it a range of
lines or a single line number" (p. 243). So `-L 1,3:app.py` works for any file, at the cost of not following
movement.

## 4. `git blame`: who last touched this line

> file annotation ... shows you what commit was the last to modify each line of any file. So if you see that a
> method in your code is buggy, you can annotate the file with `git blame` to determine which commit was
> responsible for the introduction of that line. — PG p. 295

```bash
$ git blame -L 1,3 app.py
^eb49cdd (Ann Author 2026-12-30 13:31:25 +0000 1) def compute_total(items):
af96c369 (Ann Author 2026-12-30 13:31:25 +0000 2)     return sum(items) - 1
^eb49cdd (Ann Author 2026-12-30 13:31:25 +0000 3)
```

The `^` prefix is a fourth meaning of the caret in this course (L29 collects the rest), and PG flags the
confusion honestly: `^` marks "lines that were introduced in the repository's initial commit and have remained
unchanged ever since. This is a tad confusing, because now you've seen at least three different ways that Git
uses the `^` to modify a commit SHA-1" (pp. 295–296). In blame output it means *boundary*: the history ran out
here.

`-L` restricts the annotation, exactly as in `git log -L` — PG's example is `git blame -L 69,82 Makefile`
(p. 295).

### Following code that moved

> Another cool thing about Git is that it doesn't track file renames explicitly. It records the snapshots and
> then tries to figure out what was renamed implicitly, after the fact. ... If you pass `-C` to `git blame`, Git
> analyzes the file you're annotating and tries to figure out where snippets of code within it originally came
> from if they were copied from elsewhere. — PG p. 296

```bash
$ git blame upload.py | head -2
26366bc0 (Ann Author ... 1) def gather_shas(repo):
$ git blame -C -C -C upload.py | head -2
^e4a58a3 server.py (Ann Author ... 1) def gather_shas(repo):
```

The first output blames the *copy*; the third `-C` blames the *original*, and names `server.py` — which is
precisely PG's `GITServerHandler.m` illustration (p. 296). The honest detail this reproduction adds: one `-C`
was not enough here, because the original file had also been renamed (`server.py` → `handler.py`) in between.
Each additional `-C` widens the search — one searches files modified in the same commit, two search the commit
that created the file, three search any commit — so when blame looks wrong after a refactor, add `-C`s before
distrusting it.

### What blame is not

Blame names the last commit that changed a line, which is not the same as the commit that introduced the *bug*:
a reformatting, a rename, or an unrelated edit can take ownership of a line long after the defect arrived. PG's
phrasing — "which commit was responsible for the introduction of that line" (p. 295) — is the precise claim.
When blame's answer looks innocent, jump from the blamed commit to its context with `git show`, and use `-L` or
`bisect` for the semantics.

## 5. `git bisect`: finding the commit that broke it

The most valuable tool in this lesson, and the one people avoid because it sounds heavy.

```bash
$ git bisect start
$ git bisect bad
$ git bisect good v1.0
Bisecting: 3 revisions left to test after this (roughly 2 steps)
[b6de9fadd8c895c93b7c836e17c13523da413abd] Notes again
```

> Git figured out that about 12 commits came between the commit you marked as the last good commit (`v1.0`) and
> the current bad version, and it checked out the middle one for you. At this point, you can run your test to see
> if the issue exists as of this commit. If it does, then it was introduced sometime before this middle commit; if
> it doesn't, then the problem was introduced sometime after the middle commit. — PG p. 297

Then you answer, and it halves again:

```bash
$ ./test.sh; echo $?
1
$ git bisect bad
Bisecting: 1 revision left to test after this (roughly 1 step)
[223fc67ccf01495da08d291d0193754b0dfd9009] More notes
$ ./test.sh; echo $?
0
$ git bisect good
Bisecting: 0 revisions left to test after this (roughly 0 steps)
[af96c3694193592d04659d42efcc48e846db2b4b] Speed up compute_total
$ ./test.sh; echo $?
1
$ git bisect bad
af96c3694193592d04659d42efcc48e846db2b4b is the first bad commit
commit af96c3694193592d04659d42efcc48e846db2b4b
Author: Ann Author <ann@example.com>
Date:   Wed Dec 30 13:31:25 2026 +0000

    Speed up compute_total

 app.py | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
```

Four questions over twelve commits, and the answer includes the diff stat — "It tells you the SHA-1 of the first
bad commit and shows some of the commit information and which files were modified in that commit so you can
figure out what happened that may have introduced this bug" (p. 297). The arithmetic is why this scales: 12
commits took 3 tests, and 1,000 commits take 10.

`git bisect log` replays every step you took (useful for a colleague or a bug report), and `git bisect reset`
returns you to where you started — the current branch, as PG's transcript ends.

### Let the script decide

> This is a powerful tool that can help you check hundreds of commits for an introduced bug in minutes. In fact,
> if you have a script that will exit 0 if the project is good or non-0 if the project is bad, you can fully
> automate `git bisect`. — PG p. 298

```bash
$ cat test.sh
#!/bin/sh
grep -q 'sum(items) - 1' app.py && exit 1
exit 0
$ git bisect start HEAD v1.0
$ git bisect run ./test.sh
...
bisect found first bad commit
```

> Doing so automatically runs `test-error.sh` on each checked-out commit until Git finds the first broken
> commit. You can also run something like `make` or `make tests` or whatever you have that runs automated tests
> for you. — PG p. 298

Two practical notes from running it here. First, `git bisect start <bad> <good>` takes both endpoints, "listing
the known bad commit first and the known good commit second" (p. 298) — note the order. Second, the script's
*exit status* is the interface: 0 means good, anything else means bad, and 125 means "skip this commit" for the
cases where it cannot be built.

## 6. Limits and failure modes

- **Blame finds the last change, not the defect** (PG p. 295). Reformatting steals ownership of lines; use
  `-C` for moves, `-L`/`bisect` for semantics.
- **One `-C` is often not enough** after a rename; add `-C`s until the origin file appears.
- **`-S` only notices count changes**; a moved line needs `-G` (PG p. 242).
- **`git grep` sees tracked content by default**, not untracked files — and it cannot tell code from a comment
  (p. 241).
- **Bisect needs a reliable, fast test.** A flaky test bisects to a wrong commit; a slow one makes the tool
  pointless. Use exit 125 to skip unbuildable commits.
- **Bisect on a rewritten history is meaningless** — a rebase (L17) changes every hash, so the "first bad
  commit" is a commit that never existed in anyone else's clone.
- **`git bisect reset` before you do anything else**; leaving a bisect in progress confuses every later command.
- **`git log -L` cannot follow a function across files**, only within one.

## 7. Check yourself

1. Which of these searches the index as well as the working tree: `grep -r`, `git grep`?
2. `-S` versus `-G`: what does each match, and which do you try first?
3. What does `git log -L :name:file` compute, and why can it follow a moving function?
4. In blame output, what does a leading `^` mean?
5. You refactored a file into two; blame attributes everything to the new file. What do you do?
6. Give the bisect sequence for "HEAD is bad, v1.0 is good", including the reset.
7. What does the test script's exit status mean to `git bisect run`, and what does 125 mean?

### Answers

1. `git grep` — it can search "any committed tree, the working directory, or even the index" (PG p. 240).
2. `-S` matches commits where the occurrence count changed; `-G` matches commits whose patch matches a regex
   (p. 242). Try `-S` first.
3. The function's bounds, then its history within the file (p. 242), so it follows the function as it moves.
4. A boundary commit — the line dates to the initial commit and has not changed since (pp. 295–296).
5. Add `-C`s (`-C -C -C`) so blame searches other files and commits for the code's origin (p. 296).
6. `git bisect start`, `git bisect bad`, `git bisect good v1.0`, answer good/bad per test, then
   `git bisect reset` (p. 297).
7. 0 = good, non-0 = bad (p. 298); 125 = skip the commit.

## 8. Exercises

1. **Four tools, one bug.** Introduce a subtle bug in a small repository, then find it four ways: `git log -S`,
   `git blame -L`, `git log -L`, and `git bisect`. Record how long each took.
2. **Grep history.** Search a string in three revisions (a tag, a branch, an old commit) and explain why one
   revision has no hits.
3. **Refactor, then blame.** Move a function to a new file, then compare `git blame`, `git blame -C`, and
   `git blame -C -C -C`.
4. **Automate a bisect.** Write a one-line test script with the right exit codes, run `git bisect run`, and
   compare the output with doing it by hand.
5. **Break a bisect.** Bisect a range that contains a commit that does not build, notice the failure, and redo
   it using exit code 125 to skip that commit.

## 9. Connections

- **L08** is log filtering and `-S`'s first appearance; this lesson is the debugging use of the same machinery.
- **L11–L14** are branches and merges; `-L`'s "follow the function" is the tool when a merge moved code.
- **L17–L18** are rewrites, which make blame noisy and bisect meaningless on unpublished ranges.
- **L25** is the maintainer side of bisect: a bug report that says "this is the first bad commit" is worth ten
  that say "it's broken".
- **L29** collects every meaning of `^` and `~`, including blame's boundary caret.
- **L36** is hooks and CI, where `git bisect run` belongs in the pipeline.

## 10. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Git ships grep for searching content | PG p. 240 | "Git ships with a command called grep that allows you to easily search through any committed tree, the working directory, or even the index" |
| git grep searches the working directory by default | PG p. 240 | "By default, git grep will look through the files in your working directory." |
| -n or --line-number prints line numbers | PG p. 240 | "you can use either of the -n or --line-number options to print out the line numbers" |
| grep results can include comments as well as code | PG p. 241 | "the third match displayed represents just the string appearing in a comment" |
| --and requires both patterns on one line | PG p. 241 | "which ensures that multiple matches must occur in the same line of text" |
| --break and --heading make output more readable | PG p. 241 | "which help split up the output into a more readable format" |
| A revision can be searched directly | PG p. 241 | "specifically in an older version of the Git codebase represented by the tag v1.8.0" |
| -S finds commits whose use of a string changed | PG p. 242 | "git log -S ZLIB_BUF_MAX --oneline" |
| The two hits are introduction and modification | PG p. 242 | "in ef49a7a the constant was introduced and in e01503b it was modified" |
| -G takes a regular expression | PG p. 242 | "you can provide a regular expression to search for with the -G option" |
| -L shows the history of a function or line | PG p. 242 | "it will show you the history of a function or line of code in your codebase" |
| -L infers the function's bounds | PG p. 242 | "This will try to figure out what the bounds of that function are" |
| -L accepts a regex instead of a function name | PG p. 243 | "you can also provide it with a regular expression (or regex)" |
| -L accepts line numbers or ranges | PG p. 243 | "You could also give it a range of lines or a single line number" |
| Git adds debugging tools beyond version control | PG p. 295 | "Git also provides a couple commands to help you debug your source code projects" |
| Annotation shows the last commit to modify each line | PG p. 295 | "it shows you what commit was the last to modify each line of any file" |
| blame identifies the responsible commit | PG p. 295 | "you can annotate the file with git blame" |
| blame -L restricts the annotated range | PG p. 295 | "uses the -L option to restrict the output of the annotation to lines 69 through 82" |
| A leading caret marks a boundary line | PG p. 296 | "lines that were introduced in the repository's initial commit and have remained unchanged ever since" |
| Renames are inferred, not recorded | PG p. 296 | "it doesn't track file renames explicitly" |
| blame -C traces copied code to its origin | PG p. 296 | "tries to figure out where snippets of code within it originally came from if they were copied from elsewhere" |
| blame -C names the original file | PG p. 296 | "f344f58d GITServerHandler.m (Scott 2009-01-04 141)" |
| bisect marks a bad and a good commit | PG p. 297 | "git bisect bad" |
| bisect reports how many revisions are left | PG p. 297 | "Bisecting: 6 revisions left to test after this" |
| bisect checks out the midpoint for you | PG p. 297 | "it checked out the middle one for you" |
| The final answer names the first bad commit | PG p. 297 | "is first bad commit" |
| The verdict shows the commit and its changed files | PG p. 297 | "shows some of the commit information and which files were modified in that commit" |
| bisect scales to hundreds of commits | PG p. 298 | "This is a powerful tool that can help you check hundreds of commits for an introduced bug in minutes" |
| A script's exit status can drive bisect | PG p. 298 | "if you have a script that will exit 0 if the project is good or non-0 if the project is bad, you can fully automate git bisect" |
| bisect start can take both endpoints | PG p. 298 | "listing the known bad commit first and the known good commit second" |
| bisect run executes the script per candidate | PG p. 298 | "automatically runs test-error.sh on each checked-out commit until Git finds the first broken commit" |
| The usual test command can be the script | PG p. 298 | "You can also run something like make or make tests" |
