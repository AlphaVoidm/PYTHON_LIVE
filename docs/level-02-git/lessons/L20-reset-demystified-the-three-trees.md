# Reset demystified: the three trees

`git reset` has a reputation problem. It is the command people copy from Stack Overflow without knowing which
of its three behaviours they asked for, and the one that silently deletes an afternoon's work when the answer
was `--hard`. The cure is not memorising flags; it is holding one picture: **three trees, and reset walks down
them in a fixed order, stopping where you tell it to.**

PG opens by conceding the problem:

> These commands are two of the most confusing parts of Git when you first encounter them. They do so many
> things that it seems hopeless to actually understand them and employ them properly. For this, we recommend a
> simple metaphor. — PG p. 251

## 1. The three trees, named

> An easier way to think about reset and checkout is through the mental frame of Git being a content manager of
> three different trees. By "tree" here, we really mean "collection of files", not specifically the data
> structure. — PG p. 251

| Tree | What it is | How to see it |
| --- | --- | --- |
| `HEAD` | the snapshot of your last commit | `git ls-tree -r HEAD` |
| The index | "your proposed next commit" (p. 252) | `git ls-files -s` |
| The working directory | the files as they actually are | `ls`, your editor |

```bash
$ git ls-tree -r HEAD
100644 blob 78981922613b2afb6025042ff6bd878ac1994e85	file-a.txt
100644 blob 47daadb580bd3d4c6902bf890e2d22757c01d350	file.txt
$ git ls-files -s
100644 78981922613b2afb6025042ff6bd878ac1994e85 0	file-a.txt
100644 47daadb580bd3d4c6902bf890e2d22757c01d350 0	file.txt
```

Two commands, two views of the same content, with identical blob hashes — this is L02's object model and L11's
`HEAD` made directly inspectable. PG calls these "plumbing" commands that "help us see what's going on here"
(p. 252), and that is exactly their use in this lesson.

The index's definition is the one worth memorising: "Git populates this index with a list of all the file
contents that were last checked out into your working directory and what they looked like when they were
originally checked out" (p. 252). It is a *list of contents*, not a diff — which is why the same file can
appear at two versions, one in the index and one on disk.

## 2. `git status` is a comparison of the trees

PG's walkthrough of the ordinary workflow (pp. 253–259) is four pictures of the same three trees, and every
status message is one of two comparisons:

- **Index vs working directory** → `Changes not staged for commit` — "that entry differs between the index and
  the working directory" (p. 257).
- **`HEAD` vs index** → `Changes to be committed` — "because the index and `HEAD` differ — that is, our proposed
  next commit is now different from our last commit" (p. 258).
- **All three equal** → no output at all, "because all three trees are the same" (p. 256).

That is the whole of `git status`, and it is why the short format has two columns (`M ` staged, ` M` unstaged,
`MM` both). Once you read status as two diffs, reset stops being mysterious: **each of its steps moves one of
those comparisons to "equal".**

## 3. Reset's three steps

> Let's now walk through exactly what `reset` does when you call it. It directly manipulates these three trees in
> a simple and predictable way. It does up to three basic operations. — PG p. 260

> 1. Move the branch `HEAD` points to (stop here if `--soft`).
> 2. Make the index look like `HEAD` (stop here unless `--hard`).
> 3. Make the working directory look like the index. — PG p. 263

### Step 1, `--soft`: move the branch, un-commit

> The first thing `reset` will do is move what `HEAD` points to. This isn't the same as changing `HEAD` itself
> (which is what `checkout` does); `reset` moves the branch that `HEAD` is pointing to. — PG p. 260

```bash
$ git log --oneline -1
545d4ba WIP
$ git reset --soft HEAD~1
$ git log --oneline -1
314f7e4 oops
$ git status --short
M  file.txt
```

One commit vanished from history and its content is now **staged**. Nothing was lost: "it essentially undid the
last `git commit` command ... you are moving the branch back to where it was, without changing the index or
working directory" (p. 261). This is `--amend`'s ingredient (L18 §1) and the squash in §5.

### Step 2, `--mixed`: also rebuild the index

```bash
$ git reset HEAD~1
Unstaged changes after reset:
M	file.txt
$ git status --short
 M file.txt
```

> If you specify the `--mixed` option, `reset` will stop at this point. This is also the default, so if you
> specify no option at all (just `git reset HEAD~` in this case), this is where the command will stop. ... it
> still undid your last commit, but also unstaged everything. You rolled back to before you ran all your `git
> add` and `git commit` commands. — PG p. 262

**The default is `--mixed`.** That single fact explains most of the surprise: `git reset` with no flag is not
"undo", it is "un-commit and unstage", leaving your files alone.

### Step 3, `--hard`: also overwrite the working directory

```bash
$ git reset --hard
HEAD is now at 74a6cf1 first
$ cat file.txt
file v1
$ git status --short
```

> You undid your last commit, the `git add` and `git commit` commands, and all the work you did in your working
> directory. — PG p. 263

and the warning that makes this the command to type slowly:

> It's important to note that this flag (`--hard`) is the only way to make the `reset` command dangerous, and
> one of the very few cases where Git will actually destroy data. Any other invocation of `reset` can be pretty
> easily undone, but the `--hard` option cannot, since it forcibly overwrites files in the working directory. —
> PG p. 263

PG's qualification is precise and worth keeping: if the work was committed, "we still have the `v3` version of
our file in a commit in our Git DB, and we could get it back by looking at our reflog, but if we had not
committed it, Git still would have overwritten the file and it would be unrecoverable" (p. 263). L09 §7's
three-tier recoverability table is the same fact from the other direction.

## 4. Reset with a path: step 1 is skipped

> If you specify a path, `reset` will skip step 1, and limit the remainder of its actions to a specific file or
> set of files. This actually sort of makes sense — `HEAD` is just a pointer, and you can't point to part of one
> commit and part of another. But the index and working directory can be partially updated — PG p. 264

So `git reset file.txt` "is shorthand for `git reset --mixed HEAD file.txt`" and it "essentially just copies
`file.txt` from `HEAD` to the index" (p. 264):

```bash
$ printf 'file v9\n' > file.txt
$ git add file.txt
$ git status --short
M  file.txt
$ git reset file.txt
Unstaged changes after reset:
M	file.txt
$ git status --short
 M file.txt
```

> This has the practical effect of unstaging the file. If we look at the diagram for that command and think about
> what `git add` does, they are exact opposites. — PG p. 264

That is precisely the `git restore --staged` of L09 §4 and the hint in `git status` — three names, one
operation, and now the mechanism is visible.

With a *commit* instead of `HEAD`, you get something subtler and genuinely useful:

> We could just as easily not let Git assume we meant "pull the data from `HEAD`" by specifying a specific commit
> to pull that file version from. We would just run something like `git reset eb43bf file.txt`. — PG p. 265

```bash
$ git reset $(git rev-parse HEAD~2) file.txt
$ git status --short
MM file.txt
$ cat file.txt
file v3
$ git diff --cached
-file v3
+file v1
```

Now the index holds an *old* version while the working tree holds the current one (`MM`), so the next commit
"will record a change that reverts that file back to `v1`, even though we never actually had it in our working
directory again" (p. 266). That is how you stage a partial revert without touching your files — and it is the
mechanism behind L21's `revert` at file granularity.

PG also notes `git reset --patch`, which "will accept a `--patch` option to unstage content on a hunk-by-hunk
basis" (p. 266) — L06's interactive staging run in reverse.

## 5. Squashing with `--soft`

> Say you have a series of commits with messages like "oops.", "WIP" and "forgot this file". You can use `reset`
> to quickly and easily squash them into a single commit that makes you look really smart. — PG p. 266

```bash
$ git log --oneline
bf08166 forgot this file
f11f925 oops
0f2c7ec first
$ git reset --soft HEAD~2
$ git status --short
M  file-a.txt
A  file-b.txt
$ git commit -m "a v2 and file b"
$ git log --oneline
cef8170 a v2 and file b
0f2c7ec first
```

> Now you can see that your reachable history, the history you would push, now looks like you had one commit
> with `file-a.txt` v1, then a second that both modified `file-a.txt` to v3 and added `file-b.txt`. — PG p. 269

"Reachable history ... the history you would push" is the accurate phrasing: the `oops` and `forgot this file`
commits are still objects, unreachable except by hash or reflog (L38). L18's `squash` instruction does the same
job with an editor and a todo list; `--soft` does it with two commands and no editor, which is why PG calls this
"simpler" for the case where the messages deserve to be thrown away.

## 6. Checkout versus reset: what moves

> Running `git checkout [branch]` is pretty similar to running `git reset --hard [branch]` in that it updates all
> three trees for you to look like `[branch]`, but there are two important differences. — PG p. 270

```bash
$ git branch -v
* develop fa87d13 two
  main    ee94946 one
$ git reset main
$ git branch -v
* develop ee94946 one
  main    ee94946 one
```

`reset` moved **`develop`**; `HEAD` still points at `develop`. Checkout moves `HEAD` instead:

```bash
$ git switch main
$ git branch -v
  develop 3acc058 three
* main    ee94946 one
$ cat .git/HEAD
ref: refs/heads/main
```

> Whereas `reset` will move the branch that `HEAD` points to, `checkout` will move `HEAD` itself to point to
> another branch. — PG p. 270

The second difference is safety:

> unlike `reset --hard`, `checkout` is working-directory safe; it will check to make sure it's not blowing away
> files that have changes to them. ... `reset --hard`, on the other hand, will simply replace everything across
> the board without checking. — PG p. 270

```bash
$ git status --short
 M file.txt
$ git switch -c other HEAD~1
error: Your local changes to the following files would be overwritten by checkout:
	file.txt
Please commit your changes or stash them before you switch branches.
Aborting
$ git reset --hard
$ cat file.txt
file v1
```

Same modified file, two commands, two outcomes: a refusal and a silent overwrite. That contrast is the practical
reason `git switch` (L11 §4) is the modern spelling for changing branches — and the reason `--hard` should be
reserved for "I have looked at `git status` and I mean it".

## 7. Limits and failure modes

- **`git reset` with no flag is `--mixed`** (PG p. 262): it un-commits and unstages. If you wanted only one of
  those, you wanted a flag.
- **`--hard` is the only destructive form** (PG p. 263), and it destroys *uncommitted* work irrecoverably;
  committed work is recoverable via reflog (L38).
- **Reset moves the branch, not `HEAD`** (PG p. 260, p. 270) — the inverse of checkout, and the single most
  misunderstood part of the command.
- **With a path, step 1 is skipped** (PG p. 264); `git reset <path>` can never move your branch.
- **A path reset stages whatever version you name** — `git reset <commit> <path>` can stage an old version
  (p. 265–266) and commit a revert you never had in your working tree.
- **Reset is local and silent**: no confirmation, no undo prompt, and it will happily discard a merge in progress
  (`reset --hard` aborts a conflicted merge, which is a legitimate use and a common accident).
- **For published history, reset is the wrong tool** — L21's `revert` is.

## 8. Check yourself

1. Name the three trees and the command that prints each.
2. Which two comparisons does `git status` show, and in which direction?
3. What does each of reset's three steps do, and which flag stops at which step?
4. What is the default mode, and what does it do to your files?
5. Why does `git reset <path>` never move a branch?
6. You want to unstage one file. Give three commands that do it.
7. `git reset --hard` and `git switch` both make your working tree match a commit. What differs?

### Answers

1. `HEAD` (`git ls-tree -r HEAD`), the index (`git ls-files -s`), the working directory (`ls`) — PG p. 252.
2. Index vs working directory (not staged) and `HEAD` vs index (staged), p. 257–258.
3. Move the branch (`--soft` stops); make the index match `HEAD` (`--mixed` stops); make the working directory
   match the index (`--hard`), p. 263.
4. `--mixed`, p. 262: it un-commits and unstages but leaves working files alone.
5. Because a path reset skips step 1; `HEAD` cannot point at part of a commit, p. 264.
6. `git restore --staged file` (L09), `git reset file`, `git reset HEAD file` — all the same operation, p. 264.
7. Checkout is working-directory safe and moves `HEAD`; `reset --hard` overwrites without checking and moves the
   branch, p. 270.

## 9. Exercises

1. **See the three trees.** With a clean tree, print `git ls-tree -r HEAD` and `git ls-files -s` and confirm the
   hashes match. Modify a file and print the index entry again — explain why it did not change.
2. **Walk the ladder.** Make a commit, then `--soft`, then `--mixed`, then `--hard`, running `git status --short`
   after each. Draw the three trees for every state.
3. **Unstage three ways.** Stage a file, then unstage with `git restore --staged`, `git reset <path>`, and
   `git reset HEAD <path>`. Confirm the status is identical.
4. **Stage an old version.** `git reset <old-commit> <path>`, inspect `git diff --cached`, and commit a revert
   without ever changing the file on disk.
5. **Feel the difference.** With a modified file, try `git switch` to another branch (copy the refusal), then
   `git reset --hard` (copy the outcome). Write down which one you would want a colleague to use.

## 10. Connections

- **L02** is the object model behind `ls-tree`; **L05–L06** are the index this lesson makes explicit.
- **L09** is `restore` — the safe, narrow spelling of reset's step 2.
- **L11** is `HEAD`, branches and switching, which §6 compares against reset.
- **L18** is `--amend` and interactive squash; §5 is the two-command version.
- **L21** is `revert`, the published-history alternative, and advanced merges/`rerere`.
- **L38** is the reflog, the reason a committed-then-reset commit is not lost.

## 11. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| reset and checkout are the most confusing commands when new | PG p. 251 | "two of the most confusing parts of Git when you first encounter them" |
| A tree here means a collection of files | PG p. 251 | "we really mean "collection of files", not specifically the data structure" |
| HEAD can be inspected with ls-tree | PG p. 252 | "git ls-tree -r HEAD" |
| The index is the proposed next commit | PG p. 252 | "The index is your proposed next commit." |
| The index can be inspected with ls-files | PG p. 252 | "git ls-files -s" |
| The index lists contents as last checked out | PG p. 252 | "Git populates this index with a list of all the file contents that were last checked out into your working directory" |
| Plumbing commands are for seeing what is going on | PG p. 252 | "they help us see what's going on here" |
| The workflow records successively better snapshots | PG p. 253 | "record snapshots of your project in successively better states" |
| A fresh repository's HEAD points at an unborn branch | PG p. 253 | "a HEAD reference which points to the unborn master branch" |
| add copies from working directory to index | PG p. 254 | "we use git add to take content in the working directory and copy it to the index" |
| commit turns the index into a snapshot | PG p. 255 | "takes the contents of the index and saves it as a permanent snapshot" |
| No status output means all three trees agree | PG p. 256 | "because all three trees are the same" |
| Not-staged means index differs from working directory | PG p. 257 | "that entry differs between the index and the working directory" |
| To-be-committed means HEAD differs from the index | PG p. 258 | "because the index and HEAD differ" |
| Checkout also populates index and working directory | PG p. 259 | "populates your index with the snapshot of that commit, then copies the contents of the index into your working directory" |
| reset manipulates the three trees predictably | PG p. 260 | "It directly manipulates these three trees in a simple and predictable way." |
| reset's first step moves the branch HEAD points to | PG p. 260 | "reset moves the branch that HEAD is pointing to" |
| reset differs from checkout in what it moves | PG p. 260 | "This isn't the same as changing HEAD itself (which is what checkout does)" |
| --soft stops after moving the branch | PG p. 261 | "With reset --soft, it will simply stop there." |
| A soft reset undoes the last commit | PG p. 261 | "it essentially undid the last git commit command" |
| A soft reset leaves index and working directory alone | PG p. 261 | "without changing the index or working directory" |
| --mixed rebuilds the index from HEAD | PG p. 261 | "to update the index with the contents of whatever snapshot HEAD now points to" |
| --mixed is the default | PG p. 262 | "This is also the default" |
| A mixed reset unstages everything | PG p. 262 | "it still undid your last commit, but also unstaged everything" |
| --hard also rewrites the working directory | PG p. 263 | "make the working directory look like the index" |
| --hard is the only dangerous reset | PG p. 263 | "this flag (--hard) is the only way to make the reset command dangerous" |
| Uncommitted work destroyed by --hard is unrecoverable | PG p. 263 | "if we had not committed it, Git still would have overwritten the file and it would be unrecoverable" |
| The three steps and their stopping points | PG p. 263 | "Move the branch HEAD points to (stop here if --soft)." |
| A path argument skips the first step | PG p. 264 | "If you specify a path, reset will skip step 1" |
| HEAD cannot point at part of a commit | PG p. 264 | "you can't point to part of one commit and part of another" |
| reset <path> is shorthand for a mixed reset of that path | PG p. 264 | "is shorthand for git reset --mixed HEAD file.txt" |
| reset <path> copies the HEAD version into the index | PG p. 264 | "it essentially just copies file.txt from HEAD to the index" |
| Its practical effect is unstaging | PG p. 264 | "This has the practical effect of unstaging the file." |
| add and reset-with-path are opposites | PG p. 264 | "they are exact opposites" |
| status suggests this command to unstage | PG p. 265 | "the output of the git status command suggests that you run this to unstage a file" |
| A commit argument pulls that file version instead | PG p. 265 | "git reset eb43bf file.txt" |
| That can commit a revert never present on disk | PG p. 266 | "record a change that reverts that file back to v1, even though we never actually had it in our working directory again" |
| --patch unstages hunk by hunk | PG p. 266 | "will accept a --patch option to unstage content on a hunk-by-hunk basis" |
| reset can squash a series of messy commits | PG p. 266 | "quickly and easily squash them into a single commit" |
| --soft HEAD~2 moves the branch back | PG p. 267 | "git reset --soft HEAD~2" |
| Recommitting produces the squashed history | PG p. 268 | "And then simply run git commit again" |
| The squashed result is what you would push | PG p. 269 | "your reachable history, the history you would push" |
| Checkout resembles reset --hard but differs twice | PG p. 270 | "there are two important differences" |
| Checkout is working-directory safe | PG p. 270 | "reset --hard, on the other hand, will simply replace everything across the board without checking" |
| Checkout moves HEAD; reset moves the branch | PG p. 270 | "checkout will move HEAD itself to point to another branch" |
