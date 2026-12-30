# Recording changes: status, diff, staging, interactive staging

L05 printed the index. This lesson reads the differences between the three places, and then splits
staging at a level finer than files: first whole files in and out of the index (LG), then individual
*hunks* of one file (PG's interactive mode).

The organising fact is that `git diff` is not one command but three, depending on which two places you
compare.

## 1. Three diffs, and which question each answers

PG poses the two questions that cover most daily use:

> We'll cover git diff in more detail later, but you'll probably use it most often to answer these two
> questions: What have you changed but not yet staged? And what have you staged that you are about to
> commit? — PG p. 33

and the reason `status` is not enough:

> Although git status answers those questions very generally by listing the file names, git diff shows
> you the exact lines added and removed — the patch, as it were. — PG p. 33

Three comparisons exist. Only the first two are in this lesson's reading; the third is ordinary Git and
included so the set is complete:

| Command | Compares | Answers |
| --- | --- | --- |
| `git diff` | working tree ↔ index | "what have I changed but not staged?" |
| `git diff --staged` (or `--cached`) | index ↔ `HEAD` | "what will this commit actually contain?" |
| `git diff HEAD` | working tree ↔ `HEAD` | "everything since the last commit, staged or not" |

The first row is PG's definition, verbatim: "That command compares what is in your working directory
with what is in your staging area. The result tells you the changes you've made that you haven't yet
staged" (p. 34). The second: "If you want to see what you've staged that will go into your next commit,
you can use `git diff --staged`. This command compares your staged changes to your last commit" (p. 34).
The synonym is stated once and worth remembering because both spellings appear in hints: "`--staged` and
`--cached` are synonyms" (PG p. 35).

One consequence of the first row surprises people, and PG states it plainly: "git diff by itself doesn't
show all changes made since your last commit — only changes that are still unstaged. If you've staged all
of your changes, git diff will give you no output" (p. 34). Silence from `git diff` does not mean "no
changes"; it can mean "all changes are staged".

## 2. How to read a diff

A diff is a small format, and reading it is most of the skill. Here is real output from a three-line
file with one word changed:

```bash
$ git diff
diff --git a/a.txt b/a.txt
index 4cb29ea..ddc897f 100644
--- a/a.txt
+++ b/a.txt
@@ -1,3 +1,3 @@
 one
-two
+TWO
 three
```

| Line | Meaning |
| --- | --- |
| `diff --git a/a.txt b/a.txt` | one file section; `a/` is the "before" side, `b/` the "after" |
| `index 4cb29ea..ddc897f 100644` | blob hashes for the two sides (L02 §4), and the file mode |
| `--- a/a.txt` / `+++ b/a.txt` | which side is which below; `/dev/null` would mean the file did not exist |
| `@@ -1,3 +1,3 @@` | a **hunk**: at line 1, three lines, on each side |
| ` one`, ` three` | context — unchanged lines, printed to locate the change |
| `-two` / `+TWO` | removed from the left side, added to the right |

The unit of change is the **hunk**: a contiguous run of changed lines plus a few lines of context around
it. That word matters in §4, because hunk boundaries are what interactive staging operates on. (The
`index` line's hashes, and the `a/`/`b/` prefixes, are Git's machinery; the parts you read while
working are the `@@` header and the `-`/`+` lines.)

## 3. The same file, staged and unstaged

PG's example that makes the two diffs concrete is a file that has been staged and then edited again —
L05's `MM` case, seen as patches. Start with two files, change both, and stage one:

```bash
$ git status --short
M  a.txt
 M b.txt
$ git diff
diff --git a/b.txt b/b.txt
index fbbee86..85c3040 100644
--- a/b.txt
+++ b/b.txt
@@ -1,2 +1,3 @@
 alpha
 beta
+gamma
$ git diff --staged
diff --git a/a.txt b/a.txt
index 4cb29ea..ddc897f 100644
--- a/a.txt
+++ b/a.txt
@@ -1,3 +1,3 @@
 one
-two
+TWO
 three
```

Two commands, two disjoint answers, together the complete picture. `git diff` shows only what is still
unstaged (b.txt); `git diff --staged` shows only what has been staged (a.txt). Neither is "my changes";
the pair is.

PG's version of this scenario uses one file, staged and then edited, and he walks through the two
commands separately (p. 35): `git diff` for "what is still unstaged", `git diff --cached` for "what you've
staged so far". The mechanism from L05 §6 is what makes both outputs exist at once: three versions of the
path, and each command compares a different pair.

## 4. Staging parts of a file

Whole-file staging has one obvious limitation: if two unrelated changes live in the same file, they
cannot be committed separately. PG starts from exactly that frustration:

> These tools are helpful if you modify a number of files extensively, then decide that you want those
> changes to be partitioned into several focused commits rather than one big messy commit. — PG p. 226

### 4.1 The interactive menu

The entry point is `git add -i` (or `--interactive`): "Git enters an interactive shell mode" (PG p. 226)
showing a two-column list of files plus a menu. His sample screen:

```text
$ git add -i
  staged unstaged path
  1: unchanged +0/-1 TODO
  2: unchanged +1/-1 index.html
  3: unchanged +5/-1 lib/simplegit.rb
*** Commands ***
  1: [s]tatus 2: [u]pdate 3: [r]evert 4: [a]dd untracked
  5: [p]atch 6: [d]iff 7: [q]uit 8: [h]elp
What now>
```

PG explains what the columns are: "It lists the changes you've staged on the left and unstaged changes
on the right" (p. 226) — the same left/right logic as `git status -s`, but counted in lines rather than
reported as a letter. The menu's operations, as he describes them: `u` (update) stages selected files,
`r` (revert) unstages them, `d` (diff) shows "the diff of what you've staged" (p. 228), and `p` (patch)
does partial staging. Selection is by number, and "the `*` next to each file means the file is selected
to be staged" (p. 227); pressing Enter with nothing typed applies the selection.

Here is the same screen from this machine, with this Git version's slightly different wording and
spacing — the same information, and worth seeing because the layout is what people misread:

```bash
$ printf 'q\n' | git add -i
           staged     unstaged path
  1:        +1/-1        +1/-1 c.txt

*** Commands ***
  1: [s]tatus	  2: [u]pdate	  3: [r]evert	  4: [a]dd untracked
  5: [p]atch	  6: [d]iff	  7: [q]uit	  8: [h]elp
What now> Bye.
```

`+1/-1 +1/-1` is the L05 `MM` case in line counts: one line staged, one line unstaged.

### 4.2 Patch mode: staging hunks

> It's also possible for Git to stage certain parts of files and not the rest. — PG p. 228

From the menu that is `p`; it is also available directly as `git add -p` (own knowledge: the same mode,
documented on the page after this lesson's range). Git shows one hunk at a time and asks. Here is a real
file with two changes far enough apart to be two hunks, answering `y` to the first and `n` to the second:

```bash
$ printf 'y\nn\n' | git add -p c.txt
diff --git a/c.txt b/c.txt
index 19339a3..3fa96c2 100644
--- a/c.txt
+++ b/c.txt
@@ -1,6 +1,6 @@
 line1
 line2
-line3
+LINE3
 line4
 line5
 line6
(1/2) Stage this hunk [y,n,q,a,d,j,J,g,/,e,?]? @@ -22,7 +22,7 @@ line21
 line22
 line23
 line24
-line25
+LINE25
 line26
 line27
 line28
(2/2) Stage this hunk [y,n,q,a,d,j,J,g,/,e,?]?
```

`(1/2)` and `(2/2)` count hunks in this file. Afterwards the file is partially staged, which is exactly
what PG describes:

> It shows you that a couple of lines are staged and a couple are unstaged. You've partially staged this
> file. — PG p. 229

and the proof is two diffs that show one hunk each:

```bash
$ git diff --staged --unified=0 | grep '^[-+][^-+]'
-line3
+LINE3
$ git diff --unified=0 | grep '^[-+][^-+]'
-line25
+LINE25
$ git status --short
MM c.txt
```

`--unified=0` is own knowledge (it drops context so only changed lines print, which makes the two sets
visible at a glance); the `MM` is L05's two-column code, and it now means something precise: the index
holds the version with `LINE3`, the working tree holds both changes.

The prompt's letters are worth keeping to hand. PG prints the full list at `?` (p. 229), including the
four that solve most real problems:

- `y` — "stage this hunk", `n` — do not;
- `s` — "split the current hunk into smaller hunks": the tool for when two changes landed in one hunk;
- `e` — "manually edit the current hunk": the escape hatch when even splitting cannot separate what you
  want;
- `a` / `d` — stage or skip this and all remaining hunks in the file.

### 4.3 When hunks refuse to separate

My first attempt at the demo above produced **one** hunk for two changes, and the `y` staged both. That
is not a bug: hunks include context lines, so two edits closer together than twice the context (three
lines by default) fall inside one contiguous run. The fixes, in order of preference: `s` to split the
hunk, or `e` to edit it by hand, or make the edits in separate commits. (Behaviour of `s` and `e` beyond
PG p. 229's list is own knowledge.)

## 5. Unstaging: the other direction

PG's interactive mode has `r` (revert) for unstaging (p. 227). On the normal command line, LG supplies
the modern form, and it arrives with a story that shows why you want it. Their scenario: a friend edits
two files and adds both to the staging area, then realises the work should be two commits —
"Therefore, they will have to unstage a file" (LG PDF p. 407).

LG's reason is the staging area's definition doing its job:

> Since the staging area is a rough draft space where I can add and remove modified files in order to
> craft what will be included in the next commit, I'm free to remove the modified chapter_two.txt and
> chapter_three.txt files from this area — LG PDF p. 408

(note the slip in LG's sentence: it says it removes chapter_two and chapter_three, while the intent is
to keep chapter two — the point stands, and the follow-along does the sensible thing.)

The command is in the `git status` hint itself, which LG points out: "In the git status command output
... Git provides the instructions for how to unstage a file: `(use "git restore --staged <file>...>" to
unstage)`" (PDF p. 415). So: "to remove files from the staging area you can use the `git restore` command
with the `--staged` option, passing in the names of any files you want to unstage" (PDF p. 415).

```bash
$ git status --short
MM c.txt
$ git restore --staged c.txt
$ git status --short
 M c.txt
$ git diff --staged --stat
$ echo "(no output above means index == HEAD)"
```

The file is not deleted, not reverted, not touched: only the index entry was replaced with the version
from `HEAD`. LG describes that precisely with its vA/vB notation — the working directory keeps vB while
"the version in the staging area went back to vA" (PDF p. 419). The working tree version is untouched
because `--staged` limits the operation to the index; without `--staged`, `git restore` would overwrite
your edits (L09).

Two qualifications worth having:

- **Older Git.** "If you have a version of Git that is older than version 2.23, then you won't have
  access to the `git restore` command. Your output may suggest you use the `git reset` command" (LG PDF
  p. 416). `git reset HEAD <file>` does the same job — I ran both on the same repository above and got
  identical status output.
- **The general lesson LG draws from it:** "Keep in mind that in Git there are often many different ways
  to achieve the same outcome" (PDF p. 416). Worth remembering before memorising commands: learn the
  three places, and most commands become predictable.

LG then finishes the story the way you would in practice: commit the staged file alone —
`1 file changed, 2 insertions(+), 1 deletion(-)` (PDF p. 420) — then add the other and commit it
separately (PDF p. 423). Two focused commits instead of one mixed one, which is the whole point of the
staging area.

## 6. A page of ignore rules that belongs to L05

PG p. 33 falls inside this lesson's range but finishes L05's topic, so it is recorded here rather than
lost: a second, annotated `.gitignore` example, and the fact that ignore files nest.

```text
# ignore all .a files
*.a
# but do track lib.a, even though you're ignoring .a files above
!lib.a
# only ignore the TODO file in the current directory, not subdir/TODO
/TODO
# ignore all files in any directory named build
build/
# ignore doc/notes.txt, but not doc/server/arch.txt
doc/*.txt
# ignore all .pdf files in the doc/ directory and any of its subdirectories
doc/**/*.pdf
```

Each comment is the rule from L05's list in action — negation, anchoring, directory suffix, single-level
glob, recursive glob — and PG points at GitHub's collection of `.gitignore` templates as a starting
point. The nesting fact: a repository can have "additional .gitignore files in subdirectories", whose
"rules ... apply only to the files under the directory where they are located"; the Linux kernel
repository "has 206 .gitignore files" (p. 33).

## 7. Limits and failure modes

- **`git diff` is not "my changes".** It is working tree versus index. Staged work is invisible to it
  (PG p. 34).
- **Diffs are line-based.** A reformatted line is a change even if the words are the same, and binary
  files produce a "Binary files differ" line rather than a patch (own knowledge; L32 covers why
  attributes matter for binaries).
- **Hunk boundaries are not yours to choose by default.** Context merges nearby edits (§4.3).
- **Partial staging is a snapshot, not a lock.** Stage one hunk, edit the file again, and the index keeps
  the old hunk while the working tree moves on — `MM` again.
- **`git restore --staged` does not discard.** It only rewrites the index; the working tree keeps your
  version (LG PDF p. 419). Discarding is a different command (L09).
- **`git add -i` and `-p` want a terminal.** They work when input is piped (as above), but scripts that
  feed them are fragile; for automation, `git diff` plus `git apply --cached` is more predictable (own
  knowledge).

## 8. Check yourself

1. Which two places does `git diff` compare, and which two does `git diff --staged` compare?
2. `git diff` prints nothing. Name two different situations that could explain it.
3. Read the header `@@ -22,7 +22,7 @@` — what are the four numbers?
4. What is a hunk, and why does it matter for `git add -p`?
5. You staged a whole file, then edited it. Which command shows the staged part, which shows the rest,
   and what does `git status --short` say?
6. How do you unstage a file on Git ≥ 2.23, and on an older Git?
7. Give two ways to stage only the first of two hunks in a file when `git add -p` presents them as one.

### Answers

1. Working tree versus index; index versus `HEAD` (PG p. 34).
2. Nothing is unstaged — everything may be staged (PG p. 34) — or there is genuinely no difference
   between the working tree and the index.
3. Left side: start line 22, seven lines. Right side: start line 22, seven lines (own knowledge for the
   exact reading of the syntax; the format is the one shown on PG p. 34).
4. A contiguous run of changed lines with context around it. `git add -p` asks per hunk, so hunk
   boundaries decide what can be staged separately (PG p. 229).
5. `git diff --staged` shows the staged version; `git diff` shows the later edit; status shows `MM`
   (the state is L05 §6; the two diffs are PG p. 34 and p. 35).
6. `git restore --staged <file>` (LG PDF p. 415); `git reset HEAD <file>` on older Git (LG PDF p. 416).
7. Press `s` to split the hunk, or `e` to edit the hunk by hand (PG p. 229), or move one change into a
   separate commit.

## 9. Exercises

1. **Read three diffs.** Change one file, stage it, change a second file. Run `git diff`,
   `git diff --staged` and `git diff HEAD`. Label, for each, which two places it compared and how you can
   tell from the output.
2. **Annotate a patch.** Take any `git diff` output and write the meaning of every line type next to it:
   `diff --git`, `index`, `---`/`+++`, `@@`, context, `-`, `+`.
3. **Split a commit by hunks.** Make two unrelated changes in one file, far apart. Use `git add -p` with
   `y` then `n`, commit, then stage and commit the rest. Confirm with `git log -p` that the two commits
   are clean.
4. **Unstage, both ways.** With a staged file, run `git restore --staged <file>`, check `git status
   --short`, then re-stage and try `git reset HEAD <file>`. Confirm the two produce the same status and
   that the working tree was never touched.

## 10. Connections

- **L07** turns the index into a commit and shows `--amend`, which is this lesson's `MM` problem solved
  after the fact.
- **L08** scales diff reading up: log formats, ranges, and `--stat`.
- **L09** owns the destructive side of `restore` — dropping working-tree changes — which is deliberately
  not taught here.
- **L14** is where diff output stops being readable and becomes conflict markers.
- **L20** revisits these same three places with `reset`'s three modes.

## 11. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| diff answers 'what is unstaged' and 'what is staged' | PG p. 33 | "What have you changed but not yet staged? And what have you staged that you are about to commit?" |
| diff shows the exact lines, not just file names | PG p. 33 | "the exact lines added and removed — the patch, as it were" |
| Negation with ! re-includes an ignored file | PG p. 33 | "but do track lib.a, even though you're ignoring .a files above" |
| Ignore files can nest, scoped to their directory | PG p. 33 | "The rules in these nested .gitignore files apply only to the files under the directory where they are located" |
| Large projects have many ignore files | PG p. 33 | "The Linux kernel source repository has 206 .gitignore files" |
| git diff compares the working directory with the staging area | PG p. 34 | "That command compares what is in your working directory with what is in your staging area" |
| git diff --staged compares the index with the last commit | PG p. 34 | "This command compares your staged changes to your last commit" |
| git diff shows nothing when everything is staged | PG p. 34 | "If you've staged all of your changes, git diff will give you no output" |
| --staged and --cached are synonyms | PG p. 35 | "--staged and --cached are synonyms" |
| Interactive mode exists to split work into focused commits | PG p. 226 | "you want those changes to be partitioned into several focused commits rather than one big messy commit" |
| git add -i enters an interactive shell | PG p. 226 | "Git enters an interactive shell mode" |
| The two columns are staged and unstaged changes | PG p. 226 | "It lists the changes you've staged on the left and unstaged changes on the right" |
| An asterisk marks a selected file | PG p. 227 | "The * next to each file means the file is selected to be staged" |
| Revert (r) unstages a file | PG p. 227 | "If you want to unstage the TODO file at this point, you use the r or 3 (for revert) option" |
| Diff (d) shows the staged diff | PG p. 228 | "To see the diff of what you've staged, you can use the d or 6 (for diff) command" |
| Parts of files can be staged | PG p. 228 | "It's also possible for Git to stage certain parts of files and not the rest" |
| The hunk prompt's y stages and n skips | PG p. 229 | "y - stage this hunk" |
| A hunk can be split into smaller hunks | PG p. 229 | "s - split the current hunk into smaller hunks" |
| A partially staged file has staged and unstaged lines | PG p. 229 | "It shows you that a couple of lines are staged and a couple are unstaged" |
| Unstaging exists because work must be split into commits | LG PDF p. 407 | "they want to make two separate commits for the different pieces of work. Therefore, they will have to unstage a file" |
| The staging area is a rough draft space you add to and remove from | LG PDF p. 408 | "the staging area is a rough draft space where I can add and remove modified files" |
| Staged and working versions differ after an edit | LG PDF p. 413 | "The versions of the othercolors.txt and rainbowcolors.txt files in the staging area (vA) are different from the versions in the working directory (vB)" |
| git status prints the command to unstage | LG PDF p. 415 | "Git provides the instructions for how to unstage a file" |
| git restore --staged unstages, taking filenames | LG PDF p. 415 | "to remove files from the staging area you can use the git restore command with the --staged option" |
| Git older than 2.23 lacks git restore | LG PDF p. 416 | "If you have a version of Git that is older than version 2.23, then you won't have access to the git restore command" |
| Many commands reach the same outcome | LG PDF p. 416 | "Keep in mind that in Git there are often many different ways to achieve the same outcome" |
| After unstaging, the file is out of the staging area | LG PDF p. 417 | "has been unstaged and is no longer in the staging area" |
| Unstaging restores the index version to the committed one | LG PDF p. 419 | "the version in the staging area went back to vA" |
| The commit after unstaging contains only the staged file | LG PDF p. 420 | "1 file changed, 2 insertions(+), 1 deletion(-)" |
| The second change is then staged and committed separately | LG PDF p. 423 | "friend-rainbow $ git add rainbowcolors.txt" |
