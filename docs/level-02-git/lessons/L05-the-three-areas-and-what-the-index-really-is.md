# The three areas and what the index really is

L04 made a commit. This lesson explains the machine underneath it: which of Git's areas holds what,
which comparison `git status` is performing when it prints a line, and — the part most tutorials skip —
what is actually stored in the index, proved with a command rather than a diagram.

By the end you should be able to answer, for any file, what its content is in each of the three places,
and why "staged and modified at the same time" is not a contradiction.

## 1. Two vocabularies for one machine

PG and LG describe the same machinery with different words, and the mismatch is the first thing to fix.

PG's vocabulary (p. 28) is about **lifecycle states**:

> each file in your working directory can be in one of two states: tracked or untracked. Tracked files
> are files that were in the last snapshot, as well as any newly staged files; they can be unmodified,
> modified, or staged. In short, tracked files are files that Git knows about. — PG p. 28

LG's vocabulary (PDF p. 64) is about **areas**: "There are four important areas to be aware of when you
are working with Git: Working directory, Staging area, Commit history, Local repository."

They are not competing descriptions; they are two projections of one design. The mapping:

| LG's area | What it is | PG's equivalent | Where it lives on disk |
| --- | --- | --- | --- |
| Working directory | the files you edit | working tree (L02 §6) | your project folder, `.git` excluded |
| Staging area | what the next commit will contain | the staging area / the index | `.git/index` |
| Commit history | the commits that exist | the object database | `.git/objects` |
| Local repository | the whole thing | the Git directory | `.git` |

The last two rows are the ones that need care. LG says the staging area "is represented by a file in the
`.git` directory called `index`" (PDF p. 67) and that the commit history "is represented by the objects
directory inside the `.git` directory" (PDF p. 69). PG calls the pair "the Git directory". So when LG
says "local repository", it means the container; when it says "commit history", it means the commits
inside it. Both are `.git`, viewed at different granularities.

One caution LG adds, which prevents years of confusion: "when people refer to a project version
controlled with Git, they will typically refer to the project directory as the repository" (PDF p. 66).
So "the rainbow repository" usually means the folder; "the local repository" in a technical sentence
means `.git`. Read the context.

## 2. Tracked, untracked, and the lifecycle

LG's definition of the working directory explains why the lifecycle matters: it "contains the files and
directories in the project directory that represent one version of a project", and "is where you add,
edit, and delete files" (PDF p. 64) — a workbench. LG's conclusion is worth keeping: "the working
directory is where you make all the modifications to the content of a project" (PDF p. 65). Every
change in Git starts as an ordinary file edit.

PG's untracked definition is the complement, and it has two clauses that matter:

> Untracked files are everything else — any files in your working directory that were not in your last
> snapshot and are not in your staging area. — PG p. 28

Not in the last snapshot **and** not in the staging area. A file you have just staged is therefore no
longer untracked, even though it has not been committed: it is "newly staged", which PG's tracked
definition includes explicitly (p. 28). And a fresh clone has no untracked files at all — "all of your
files will be tracked and unmodified because Git just checked them out and you haven't edited anything"
(p. 28).

PG draws the whole system as one diagram, Figure 8 (p. 28), whose four boxes are **Untracked**,
**Unmodified**, **Modified** and **Staged**, with five arrows:

- **Add the file** — from Untracked straight across to Staged, passing underneath Unmodified and
  Modified. Staging a new file does not make it "modified first"; it jumps to Staged.
- **Edit the file** — Unmodified → Modified.
- **Stage the file** — Modified → Staged.
- **Commit** — Staged → Unmodified, all the way back: after a commit, the file is tracked and matches
  what you committed.
- **Remove the file** — Unmodified → Untracked: a tracked file that no longer exists is out of the
  system.

*(Read from the page image.)* The cycle is: edit, stage, commit, and you are back to Unmodified — which
is exactly the loop a working day is made of.

LG adds a state distinction that PG folds into "unmodified": "Unmodified files are files in the working
directory that have not been edited since the last commit. Once a file in the working directory has
been edited (and saved in the text editor), it becomes a modified file" (PDF p. 102). The parenthetical
is the practical bit — and LG spells it out: "For Git to know that a file has been edited, the file must
have been saved in the text editor" (PDF p. 102). An unsaved buffer is invisible to Git, because Git
reads files, not editor state.

## 3. The staging area, exactly

LG's description is the best short one in either book:

> The staging area is similar to a rough draft space. It is where you can add and remove files, when you
> are preparing what you want to include in the next saved version of your project (your next commit).
> — LG PDF p. 67

PG's is the operational one, and it corrects the most common misreading of the command name:

> It may be helpful to think of it more as "add precisely this content to the next commit" rather than
> "add this file to the project". — PG p. 30

"Precisely this content" is the phrase to hold on to. `git add` does not register a filename; it records
a *version of the content* (L04 §4: add copies, it does not move). Which is why PG, a page later, can
produce the surprising situation where one file is both staged and modified (§6), and why the index can
be inspected as a list of content, not a list of names (§4).

LG also records when the index file comes into existence: "The index file is created only if you have
added at least one file to the staging area in your project" (PDF p. 67). An empty repository has no
index; that is why `ls .git` in L04 showed one only after the first `git add`.

## 4. What the index really is

Everything above is a description. Here is the thing itself.

`git ls-files -s` prints the index, one line per path:

```bash
$ printf 'My Project\n' > README
$ git add README
$ git ls-files -s
100644 56266d360f3da9f922766101055bd78ffa3724bf 0	README
```

Four fields, and now all of them are names you know:

| Field | Value here | Meaning |
| --- | --- | --- |
| mode | `100644` | an ordinary, non-executable file (L33 covers modes) |
| object name | `56266d36…` | the **blob** holding the staged content — a hash, as in L02 §4 |
| stage number | `0` | the normal, conflict-free entry; non-zero appears only during a merge (L14) |
| path | `README` | the name in the working tree |

So the index is a table: *for each path, which content (by hash) will be in the next commit*. It is not
a copy of your folder, and it is not a pointer to your files — it is a list of content addresses.
The whole index for this repository is 104 bytes on disk (`ls -l .git/index`), because the content lives
in `.git/objects` and the index only names it.

That claim — *the index holds content, not a reference to your file* — is testable, and this is the
experiment that settles it. Edit the file **after** staging it:

```bash
$ printf 'second line\n' >> README
$ git status --short
AM README
$ git ls-files -s
100644 56266d360f3da9f922766101055bd78ffa3724bf 0	README
$ git hash-object README
b086298b6a5508238978604fe390bad9dfb00a33
```

The index still names `56266d36…` — the content as it was at the moment of `git add`. The working tree
now has different content, whose hash is `b086298b…`. Two versions of one path, in two places, with two
hashes. `AM` is the two-column status saying exactly that: **A**dded to the index, **M**odified in the
working tree.

Now commit and look at what went in:

```bash
$ git commit -m "first"
$ git status --short
 M README
$ git show HEAD:README
My Project
$ cat README
My Project
second line
```

The commit holds the staged version (`My Project`), not the file as it now reads — and the unstaged
second line is still sitting in the working tree, waiting. PG states the rule in prose:

> If you commit now, the version of CONTRIBUTING.md as it was when you last ran the git add command is
> how it will go into the commit, not the version of the file as it looks in your working directory when
> you run git commit. — PG p. 31

This is the single most useful fact in the lesson, and it is why "I committed and my change is not
there" is almost never a Git bug: the change was made after the staging step, so it was never in the
index.

## 5. Reading `git status` as a comparison

`git status` is not reading a state field on each file. It is comparing three things (L02 §6) and
reporting the differences. PG gives the compact form, which is the fastest way to see the comparisons:

> Git also has a short status flag ... If you run git status -s or git status --short you get a far more
> simplified output from the command — PG p. 31

with the two-column rule stated on the next page:

> There are two columns to the output — the left-hand column indicates the status of the staging area and
> the right-hand column indicates the status of the working tree. — PG p. 32

PG's own example (p. 32) is worth reading as a table of cases, because it covers the whole vocabulary in
five lines:

```text
 M README
MM Rakefile
A  lib/git.rb
M  lib/simplegit.rb
?? LICENSE.txt
```

His decoding: "New files that aren't tracked have a `??` next to them, new files that have been added to
the staging area have an `A`, modified files have an `M`" (p. 32). And the two interesting rows: README
is "modified in the working directory but not yet staged", `lib/simplegit.rb` is "modified and staged",
and Rakefile "was modified, staged and then modified again, so there are changes to it that are both
staged and unstaged" (p. 32).

The same cases from this machine, in the order a beginner meets them:

| Output | State | Which place differs from which |
| --- | --- | --- |
| `?? README` | untracked | present in the working tree, absent from the index |
| `A  README` | newly staged | in the index, not in `HEAD` |
| `AM README` | staged, then edited again | index differs from `HEAD`; working tree differs from the index |
| ` M README` | modified, unstaged | working tree differs from the index |
| `MM README` | both | as `AM`, for a file that already existed |

The left column always answers "does the index differ from `HEAD`?"; the right column answers "does the
working tree differ from the index?". That is why neither column alone tells you whether a commit will
include the change.

One more thing `git status` does, which LG notes: it shows the modified files and whether they are
staged, but "It does not, however, list unmodified files" (PDF p. 103). A clean `git status` therefore
means "no differences", not "no files" — and a file you have not touched since the last commit is
invisible precisely because it is unmodified (LG PDF p. 104). Silence is agreement.

## 6. "What the heck?" — the file that is both staged and modified

PG gives this case its own paragraph, opening with the reaction it usually gets:

> What the heck? Now CONTRIBUTING.md is listed as both staged and unstaged. How is that possible? It
> turns out that Git stages a file exactly as it is when you run the git add command. — PG p. 31

It is possible because "staged" and "modified" are not states of a file; they are statements about
pairs of places. The file exists in three versions at once:

1. the version in `HEAD` (the last commit),
2. the version in the index (what `git add` recorded),
3. the version in the working tree (what you are editing).

"Staged" means (2) ≠ (1). "Modified" means (3) ≠ (2). Both can be true, and `MM` says so. PG's fix is
the obvious one, and it is the habit to build: "If you modify a file after you run `git add`, you have to
run `git add` again to stage the latest version of the file" (p. 31).

`git add` being "a multipurpose command" (PG p. 30) is the reason this is not surprising in practice: it
is used "to begin tracking new files, to stage files, and to do other things like marking merge-conflicted
files as resolved" (p. 30). All three are the same operation — put *this content* in the index for *this
path*.

## 7. Files you never want to stage

The last piece of the status machinery is the ability to say "not this one, ever". PG:

> Often, you'll have a class of files that you don't want Git to automatically add or even show you as
> being untracked. These are generally automatically generated files such as log files or files produced
> by your build system. In such cases, you can create a file listing patterns to match them named
> `.gitignore`. — PG p. 32

His example file, verbatim:

```text
*.[oa]
*~
```

Line one ignores files ending in `.o` or `.a` — "object and archive files that may be the product of
building your code"; line two ignores "all files whose names end with a tilde (~)", which many editors
use for temporary files (p. 32). And his rules (p. 32):

- blank lines and lines starting with `#` are ignored;
- standard glob patterns work, "applied recursively throughout the entire working tree";
- a leading `/` avoids that recursivity (anchors the pattern);
- a trailing `/` specifies a directory;
- a leading `!` negates a pattern.

Glob syntax, also from p. 32: `*` matches zero or more characters, `[abc]` matches one character from the
set, `?` matches a single character, `[0-9]` matches a range, and `**` matches nested directories, so
`a/**/z` matches `a/z`, `a/b/z`, `a/b/c/z` and so on.

Here is the effect, including the two status codes that only appear once you name `--ignored`:

```bash
$ printf '*.log\nbuild/\n' > .gitignore
$ printf 'noise\n' > app.log
$ mkdir build && printf 'x\n' > build/out.bin
$ git status --short
MM README
?? .gitignore
$ git status --short --ignored
MM README
?? .gitignore
!! app.log
!! build/
$ git check-ignore -v app.log
.gitignore:1:*.log	app.log
```

Read it in order. `git status` does not mention `app.log` or `build/` at all — that is what "don't even
show you as being untracked" means. `--ignored` reveals them with `!!`, and `git check-ignore -v` names
the file, the line number and the pattern responsible: `.gitignore:1:*.log`. That last command is the
answer to "why is this file being ignored?", and it is faster than reading the pattern file and guessing.
(`--ignored` and `check-ignore` are Git features that PG does not use on these pages; they are standard,
and the version check from L03 applies.)

Two limits of `.gitignore` that PG's pages do not need but your fingers will:

- It applies to **untracked** files. A file already tracked stays tracked, and ignoring it changes
  nothing until it is removed from the index (L10's `git rm --cached`).
- It is itself a file in the repository, so it is versioned, shared, and should be committed — notice
  `?? .gitignore` in the output above, asking to be added.

## 8. Limits and failure modes

- **Staging is a snapshot of content, and it does not update itself.** Edit after `git add` and the
  index still holds the old version (§4, PG p. 31). The `AM`/`MM` codes are the warning.
- **`git status` is a comparison, not a log.** It knows nothing about what you intended; it compares
  three places, and silent files are unmodified (LG PDF p. 103).
- **Unsaved editor buffers are invisible.** Git reads the filesystem (LG PDF p. 102).
- **`.gitignore` is not a delete button** and cannot un-track anything (§7).
- **A conflict puts non-zero stage numbers in the index.** `git ls-files -s` showing `1`, `2`, `3`
  means a merge is in progress and the index holds multiple versions of one path (L14).
- **The index is a file, but not a file to edit.** Its format is binary (LG PDF p. 67 calls it "a file";
  L04 §4 quotes the "gibberish" warning). Read it with `git ls-files`, never with an editor.

## 9. Check yourself

1. Name LG's four areas and map each to its PG equivalent and to the thing on disk.
2. What are the four fields of a `git ls-files -s` line, and what does the third one mean?
3. You stage a file, then edit it again, then commit. What is in the commit, and what does
   `git status --short` show before and after the commit?
4. What exactly does each column of `git status -s` compare?
5. Why can a file be both staged and modified? Answer in terms of the three versions.
6. Give the five rules of `.gitignore` patterns from PG p. 32, and say what `!!` means in status output.

### Answers

1. Working directory → the working tree → your project folder minus `.git`; staging area → the index →
   `.git/index`; commit history → the object database → `.git/objects`; local repository → the Git
   directory → `.git` (LG PDF pp. 64, 67, 69; PG p. 28).
2. Mode, object name (the blob hash), stage number, path. Stage number 0 means normal; non-zero means a
   merge conflict is in progress (own knowledge for the number's meaning; L14 uses it).
3. The commit contains the content as staged (PG p. 31). Before: `AM`; after: ` M`, because the later
   edit is still only in the working tree.
4. Left column: index versus `HEAD`. Right column: working tree versus index (PG p. 32).
5. Because there are three versions: in `HEAD`, in the index, in the working tree. Staged means index ≠
   `HEAD`; modified means working tree ≠ index; both can hold (PG p. 31).
6. Blank/`#` ignored; globs recursive; leading `/` anchors; trailing `/` means directory; leading `!`
   negates (PG p. 32). `!!` marks an ignored path, shown only with `--ignored` (Git behaviour, §7).

## 10. Exercises

1. **Inspect the index.** In a repository with at least one staged file, run `git ls-files -s` and label
   the four fields. Then `git hash-object <file>` and compare with the object name in the index.
2. **Reproduce the three-version case.** Stage a file, edit it, commit, and record `git status --short`
   before and after. Then run `git show HEAD:<file>` and `cat <file>` and explain the difference in one
   sentence.
3. **Produce all five codes.** Make a repository show `??`, `A `, `AM`, ` M` and `MM` using one or two
   files, and write down which two places differ in each case.
4. **Ignore something and prove which rule did it.** Add a pattern to `.gitignore`, create a matching
   file, confirm it is invisible to `git status`, then run `git status --short --ignored` and
   `git check-ignore -v <file>` and read the pattern's origin aloud.

## 11. Connections

- **L06** is the diff side of the same three places: `git diff` (working tree vs index) and
  `git diff --staged` (index vs `HEAD`), and interactive staging of hunks.
- **L07** is the commit side: what the index becomes when written, and how to amend it.
- **L10** finishes the file lifecycle: `rm`, `mv`, and removing a file from tracking without deleting it.
- **L14** is where the index's stage numbers stop being `0`.
- **L36** opens `.git/objects` and shows what the blob hashes in the index point at.

## 12. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Files are tracked or untracked; tracked files are ones Git knows about | PG p. 28 | "tracked files are files that Git knows about" |
| Tracked files can be unmodified, modified or staged | PG p. 28 | "they can be unmodified, modified, or staged" |
| Untracked means not in the last snapshot and not staged | PG p. 28 | "any files in your working directory that were not in your last snapshot and are not in your staging area" |
| A fresh clone has only tracked, unmodified files | PG p. 28 | "all of your files will be tracked and unmodified because Git just checked them out" |
| Figure 8 is the lifecycle of file status | PG p. 28 | "Figure 8. The lifecycle of the status of your files" |
| add on a new file puts it straight into the staged state | PG p. 29 | "If you run your status command again, you can see that your README file is now tracked and staged to be committed" |
| Git does not auto-add new files, to prevent accidental inclusion | PG p. 29 | "Git won't start including it in your commit snapshots until you explicitly tell it to do so" |
| git add takes a file or a directory, recursively for a directory | PG p. 30 | "if it's a directory, the command adds all the files in that directory recursively" |
| add means 'add precisely this content to the next commit' | PG p. 30 | "It may be helpful to think of it more as "add precisely this content to the next commit" rather than "add this file to the project"" |
| add is multipurpose: track, stage, mark conflicts resolved | PG p. 30 | "you use it to begin tracking new files, to stage files, and to do other things like marking merge-conflicted files as resolved" |
| git stages the file exactly as it is at the time of add | PG p. 31 | "Git stages a file exactly as it is when you run the git add command" |
| The commit takes the staged version, not the current file | PG p. 31 | "the version of CONTRIBUTING.md as it was when you last ran the git add command is how it will go into the commit" |
| Editing after add requires another add | PG p. 31 | "If you modify a file after you run git add, you have to run git add again to stage the latest version of the file" |
| -s or --short gives a compact status | PG p. 31 | "If you run git status -s or git status --short you get a far more simplified output from the command" |
| ?? marks untracked files, A newly staged, M modified | PG p. 32 | "New files that aren't tracked have a ?? next to them, new files that have been added to the staging area have an A, modified files have an M" |
| Left column is the staging area, right column the working tree | PG p. 32 | "the left-hand column indicates the status of the staging area and the right-hand column indicates the status of the working tree" |
| A file can be modified, staged and modified again | PG p. 32 | "was modified, staged and then modified again, so there are changes to it that are both staged and unstaged" |
| .gitignore hides generated files from being added or shown | PG p. 32 | "you don't want Git to automatically add or even show you as being untracked" |
| The example ignores object, archive and editor temporary files | PG p. 32 | "The first line tells Git to ignore any files ending in ".o" or ".a"" |
| Blank and comment lines are ignored; globs apply recursively | PG p. 32 | "Blank lines or lines starting with # are ignored" |
| Leading and trailing slashes change a pattern's scope | PG p. 32 | "You can end patterns with a forward slash (/) to specify a directory" |
| A leading exclamation mark negates a pattern | PG p. 32 | "You can negate a pattern by starting it with an exclamation point (!)" |
| Two asterisks match nested directories | PG p. 32 | "You can also use two asterisks to match nested directories" |
| Git has four areas: working directory, staging area, commit history, local repository | LG PDF p. 64 | "There are four important areas to be aware of when you are working with Git" |
| The working directory is where files are added, edited and deleted | LG PDF p. 64 | "It is where you add, edit, and delete files and directories" |
| All modifications happen in the working directory | LG PDF p. 65 | "the working directory is where you make all the modifications to the content of a project" |
| People call the project directory the repository | LG PDF p. 66 | "they will typically refer to the project directory as the repository" |
| The staging area is a rough draft space for the next commit | LG PDF p. 67 | "The staging area is similar to a rough draft space" |
| The staging area is represented by the index file | LG PDF p. 67 | "The staging area is represented by a file in the .git directory called index" |
| The index exists only after the first add | LG PDF p. 67 | "The index file is created only if you have added at least one file to the staging area in your project" |
| A commit hash is 40 characters and seven are enough to refer to it | LG PDF p. 69 | "you only need the first seven characters of a commit hash to refer to a commit" |
| The commit history is represented by the objects directory | LG PDF p. 69 | "It is represented by the objects directory inside the .git directory" |
| The objects directory is where the history is found on disk | LG PDF p. 70 | "find the objects directory" |
| Unmodified means not edited since the last commit | LG PDF p. 102 | "Unmodified files are files in the working directory that have not been edited since the last commit" |
| Git only notices edits that were saved in the editor | LG PDF p. 102 | "For Git to know that a file has been edited, the file must have been saved in the text editor" |
| status lists modified files and whether they are staged | LG PDF p. 103 | "The git status command actually shows a list of all modified files" |
| status does not list unmodified files | LG PDF p. 103 | "It does not, however, list unmodified files" |
| An unmodified file is absent from status output | LG PDF p. 104 | "It is not yet listed in the git status output" |
