# Advanced merging: strategies, conflict tools, and reverting merges

L14 taught the conflict you resolve by hand and L13 the merge that succeeds. This lesson is the toolkit for the
conflicts in between: the ones where you need to see *why* it conflicts, choose a policy instead of a marker, or
undo a merge you should not have made. It is the last lesson of the branching unit and the most practical one.

PG opens with the habit that makes all of it recoverable:

> First of all, if at all possible, try to make sure your working directory is clean before doing a merge that may
> have conflicts. If you have work in progress, either commit it to a temporary branch or stash it. This makes it
> so that you can undo anything you try here. — PG p. 272

## 1. Two ways out before you resolve anything

```bash
$ git merge whitespace
Auto-merging hello.rb
CONFLICT (content): Merge conflict in hello.rb
Automatic merge failed; fix conflicts and then commit the result.
$ git status -sb
UU hello.rb
$ git merge --abort
$ git status -sb
## master
```

> The `git merge --abort` option tries to revert back to your state before you ran the merge. The only cases
> where it may not be able to do this perfectly would be if you had unstashed, uncommitted changes in your
> working directory when you ran it — PG p. 274

and the cruder exit, which is L20 §3's `--hard` with all its consequences:

> If for some reason you just want to start over, you can also run `git reset --hard HEAD`, and your repository
> will be back to the last committed state. Remember that any uncommitted work will be lost — PG p. 274

`--abort` is the one to reach for: it is scoped to the merge and it refuses to pretend about uncommitted work.
`reset --hard HEAD` is the "I meant to throw that away" version.

## 2. Whitespace: a conflict about nothing

The classic false conflict is a line-ending change — every line "removed on one side and added again on the
other", so "By default, Git sees all of these lines as being changed, so it can't merge the files" (PG p. 274).
The fix is a strategy *option*, not an edit:

> If you see that you have a lot of whitespace issues in a merge, you can simply abort it and do it again, this
> time with `-Xignore-all-space` or `-Xignore-space-change`. The first option ignores whitespace completely when
> comparing lines, the second treats sequences of one or more whitespace characters as equivalent. — PG p. 274

`-X` arguments go to the merge strategy (L13 §3's `ort`/`recursive`), which is why they change how the merge
decides rather than what it writes. The distinction between the two flags is worth keeping: **all-space** means
"whitespace is invisible", **space-change** means "one space and three tabs are the same gap".

PG's own verdict on the technique is the honest one: after a manual merge that fixes the whitespace, "this
actually works better than the ignore-space-change option because this actually fixes the whitespace changes
before merge instead of simply ignoring them. In the ignore-space-change merge, we actually ended up with a few
lines with DOS line endings, making things mixed" (p. 276). Policy options win the merge; fixing the cause wins
the repository.

## 3. The three stages, extracted by hand

L14 §2 showed `git ls-files -u` printing three blobs. PG shows how to get the *contents*:

> Git stores all of these versions in the index under "stages" which each have numbers associated with them.
> Stage 1 is the common ancestor, stage 2 is your version and stage 3 is from the `MERGE_HEAD`, the version
> you're merging in ("theirs"). You can extract a copy of each of these versions of the conflicted file with the
> `git show` command and a special syntax.
> `$ git show :1:hello.rb > hello.common.rb`
> `$ git show :2:hello.rb > hello.ours.rb`
> `$ git show :3:hello.rb > hello.theirs.rb` — PG p. 275

```bash
$ git show :1:hello.rb
#! /usr/bin/env ruby
def hello
  puts "hello world"
end
hello()
$ git show :2:hello.rb
#! /usr/bin/env ruby
def hello
  puts "hola world"
end
hello()
$ git show :3:hello.rb
#! /usr/bin/env ruby
def hello
  puts "hello mundo"
end
hello()
```

Three files, three answers, and now the conflict is a three-way problem you can solve with any tool — a
diff viewer, an editor, or `git merge-file` on those copies. This is the mechanism L14 §2 described abstractly
and L20 §3 relied on when it reset a single path.

PG then gives the comparisons that tell you what you are about to commit:

- `git diff --ours` — "to see what the merge introduced" (p. 276)
- `git diff --theirs` — how the result differs from their side
- `git diff --base -b` — "how the file has changed from both sides" (p. 277)

and the cleanup for the temporary copies:

> At this point we can use the `git clean` command to clear out the extra files we created to do the manual
> merge but no longer need.
> `$ git clean -f`
> `Removing hello.common.rb` ... — PG p. 277

`git clean -f` deletes untracked files — which is exactly why it needs the `-f` and why it should be typed
after reading the list. The three extracted copies are untracked by construction.

## 4. More context in the markers: `diff3`

The default style shows two versions. The `diff3` style shows three, including the ancestor — and this is the
feature that most improves conflict reading:

```bash
$ git checkout --conflict=diff3 hello.rb
Recreated 1 merge conflict
$ cat hello.rb
#! /usr/bin/env ruby
def hello
<<<<<<< ours
  puts "hola world"
||||||| base
  puts "hello world"
=======
  puts "hello mundo"
>>>>>>> theirs
end
hello()
```

> If you like this format, you can set it as the default for future merge conflicts by setting the
> `merge.conflictstyle` setting to `diff3`.
> `$ git config --global merge.conflictstyle diff3` — PG p. 279

The `||||||| base` section is what turns "which of these is right?" into "what did each side change?", and it is
the single highest-value config line in this lesson. (Modern Git also offers `zdiff3`, which trims common lines
from the ends of the two sides; the idea is the same.)

`checkout` also takes sides outright:

> The `git checkout` command can also take `--ours` and `--theirs` options, which can be a really fast way of just
> choosing either one side or the other without merging things at all. This can be particularly useful for
> conflicts of binary files ... or where you only want to merge certain files in from another branch — PG p. 279

## 5. Why did this conflict: `--left-right --merge`

> Another useful tool when resolving merge conflicts is `git log`. This can help you get context on what may have
> contributed to the conflicts. — PG p. 279

```bash
$ git log --oneline --left-right --merge
< 532147c Update phrase to 'hola world'
> 8e65779 Change text to 'hello mundo'
```

`<` and `>` are the two sides, and `--merge` restricts the output to commits touching the conflicted paths. This
is the question L14 §1's status cannot answer: not *what* conflicts but *which change caused it*. Add `-p`
("If you run that with the `-p` option instead, you get just the diffs to the file that ended up in conflict",
p. 280) and you have the two edits side by side.

## 6. The combined diff

While a merge is stopped, `git diff` switches to a format with one column per parent:

```bash
$ git diff
diff --cc hello.rb
index fd899c4,1fdfea1..0000000
--- a/hello.rb
+++ b/hello.rb
@@@ -1,5 -1,5 +1,11 @@@
  #! /usr/bin/env ruby
  def hello
++<<<<<<< ours
 +  puts "hola world"
++||||||| base
++  puts "hello world"
++=======
+   puts "hello mundo"
++>>>>>>> theirs
  end
  hello()
```

> Since Git stages any merge results that are successful, when you run `git diff` while in a conflicted merge
> state, you only get what is currently still in conflict. — PG p. 280

Read the columns as "parent one has this line / parent two has this line / the result has it": two `+`s mean the
line appears in the working copy but in neither parent (that is the resolution you wrote), a single `+` means one
side. PG's example after resolution makes the reading concrete — "`hola world` was in our side but not in the
working copy, that `hello mundo` was in their side but not in the working copy and finally that `hola mundo` was
not in either side but is now in the working copy" (p. 281).

The same format is available after the fact, which is why a merge's resolution is auditable:

> You can also get this from the `git log` for any merge to see how something was resolved after the fact. Git
> will output this format if you run `git show` on a merge commit, or if you add a `--cc` option to a
> `git log -p` — PG p. 281

```bash
$ git show --cc HEAD
commit 7001b5e6267d13b779639d59cfc22ab829a954de
Merge: 532147c 8e65779
...
diff --cc hello.rb
```

## 7. Undoing a merge: two answers for two situations

> Now that you know how to create a merge commit, you'll probably make some by mistake. — PG p. 282

```bash
$ git log --oneline --graph -4
*   159446d Merge branch 'topic'
|\
| * c13c13f C3 topic work
* | 1757324 C2 master work
|/
* 4d599b6 C1
```

**If it is local only**, move the pointer — L20 §3, used deliberately:

```bash
$ git reset --hard HEAD~1
$ git log --oneline
1757324 C2 master work
4d599b6 C1
```

> The downside of this approach is that it's rewriting history, which can be problematic with a shared
> repository. ... This approach also won't work if any other commits have been created since the merge; moving the
> refs would effectively lose those changes. — PG p. 283

**If it is published**, add a commit that undoes it:

> If moving the branch pointers around isn't going to work for you, Git gives you the option of making a new
> commit which undoes all the changes from an existing one. Git calls this operation a "revert" — PG p. 283

```bash
$ git revert -m 1 --no-edit HEAD
1 file changed, 1 deletion(-)
 delete mode 100644 t.txt
```

`-m 1` is the whole subtlety: a merge commit has two parents, so "undo this merge" is ambiguous, and `1` means
"keep the first parent's line and undo what the second parent brought". Getting the number wrong reverts the
wrong side — the most common way to make this mistake.

And then the trap PG documents precisely:

> The new commit `^M` has exactly the same contents as `C6`, so starting from here it's as if the merge never
> happened, except that the now-unmerged commits are still in `HEAD`'s history. Git will get confused if you try
> to merge `topic` into `master` again — PG p. 284

```bash
$ git merge topic
Already up to date.
```

Because `topic` is still an ancestor of `master` — the revert undid the *content*, not the *reachability* — Git
believes there is nothing to merge. "What's worse, if you add work to `topic` and merge again, Git will only
bring in the changes since the reverted merge" (p. 284). The fix is the double negative:

> The best way around this is to un-revert the original merge, since now you want to bring in the changes that
> were reverted out, then create a new merge commit:
> `$ git revert ^M` / `[master 09f0126] Revert "Revert "Merge branch 'topic'"""` — PG p. 284

```bash
$ git revert --no-edit HEAD
1 file changed, 1 insertion(+)
 create mode 100644 t.txt
$ git merge topic
Already up to date.
```

Two reverts cancel (`M` and `^M`, then `^^M`), and the content is back — PG's Figure 159 is the diagram of that
cancellation. The practical rule: **a reverted merge stays reverted in Git's eyes until someone reverts the
revert**, so a "temporarily backed out" feature needs a note in the issue, not just a commit.

## 8. Choosing a side: `-Xours` / `-Xtheirs` versus `-s ours`

Two similar-looking flags with completely different meanings, and PG is careful about the difference:

> If you would prefer for Git to simply choose a specific side and ignore the other side instead of letting you
> manually resolve the conflict, you can pass the merge command either a `-Xours` or `-Xtheirs`. — PG p. 285

```bash
$ git merge -Xours mundo
Merge made by the 'ort' strategy.
$ cat hello.rb
...
  puts "hola world"
```

> it will simply pick "hola world". However, all the other non-conflicting changes on that branch are merged
> successfully in. — PG p. 286

So `-Xours` is a *tie-breaker*: it resolves conflicts in favour of one side while still merging everything else.
`-s ours` replaces the strategy:

> If you want to do something like this but not have Git even try to merge changes from the other side in, there
> is a more draconian option, which is the "ours" merge strategy. This is different from the "ours" recursive
> merge option. This will basically do a fake merge. It will record a new merge commit with both branches as
> parents, but it will not even look at the branch you're merging in. It will simply record as the result of the
> merge the exact code in your current branch. — PG p. 286

```bash
$ git merge -s ours mundo
Merge made by the 'ours' strategy.
$ git diff HEAD HEAD~1
```

An empty diff: the merge commit's tree equals the first parent's tree exactly, while both parents are recorded.
PG's use case is the one that makes this more than a curiosity — "if you want to merge in a branch but not its
contents", e.g. recording that an old development line is superseded. His last section (`--squash
-Xsubtree=rack`, p. 287–288) is the subtree merge, which L26 covers as a topic of its own.

## 9. Limits and failure modes

- **Start clean** (PG p. 272) or `--abort` cannot restore you exactly.
- **`reset --hard HEAD` mid-merge destroys uncommitted work** (p. 274); `--abort` does not.
- **`-X` options change conflict resolution, not file content** (pp. 274, 285–286); the whitespace is still in
  your files if you used `ignore-space-change`.
- **Stage 1/2/3 are cleared when you `git add`** — extract the three versions before marking resolution.
- **`git clean -f` deletes untracked files** (p. 277) and does not ask twice.
- **`diff3` shows the ancestor**; without it you are guessing which side changed what (p. 279).
- **`-Xours` is not `-s ours`** (p. 285–286): one resolves conflicts, the other ignores the branch entirely.
- **A reverted merge stays reverted** (p. 284) — merging again says "Already up to date", and the cure is
  reverting the revert.

## 10. Check yourself

1. Two ways to get out of a conflicted merge, and which is safer?
2. What do `-Xignore-all-space` and `-Xignore-space-change` each treat as equal?
3. Which stage is the ancestor, and what command extracts each stage's content?
4. What does `--conflict=diff3` add, and how do you make it the default?
5. What do the two columns of `diff --cc` mean, and where can you see them after the merge is committed?
6. `reset --hard HEAD~` versus `revert -m 1`: when is each correct?
7. Why does `git merge topic` say "Already up to date" after you reverted the merge, and what unblocks it?

### Answers

1. `git merge --abort` (PG p. 274) restores the pre-merge state; `reset --hard HEAD` also works but discards
   uncommitted work. `--abort` is safer.
2. All-space ignores whitespace entirely when comparing; space-change treats runs of whitespace as equivalent
   (PG p. 274).
3. Stage 1 is the common ancestor, 2 is ours, 3 is theirs; `git show :1:file` etc. (PG p. 275).
4. A `||||||| base` section with the ancestor's lines; `git config --global merge.conflictstyle diff3`
   (PG p. 279).
5. One column per parent; two `+`s mark a line present in the result but in neither parent (PG pp. 280–281).
   After the fact: `git show --cc` on the merge commit, or `git log --cc -p`.
6. `reset --hard HEAD~` when the merge is local only; `revert -m 1` when it is published (PG p. 283).
7. Because `topic` is still an ancestor of `master`, so Git sees nothing new to merge (PG p. 284); reverting the
   revert restores the content.

## 11. Exercises

1. **False conflict.** Create a whitespace-only divergence, merge, copy the conflict, then re-merge with
   `-Xignore-space-change` and compare the resulting file.
2. **Manual three-way.** At a conflict, extract stages 1–3, resolve with your editor or `git merge-file`, then
   stage the result and confirm with `git diff --cached`.
3. **diff3 forever.** Set `merge.conflictstyle` to `diff3`, produce a conflict, and write down what the base
   section told you that the default style hid.
4. **Audit a resolution.** Resolve a merge, commit, then read the result back with `git show --cc` and explain
   each doubled `+`.
5. **Undo twice.** Undo an accidental merge locally with `reset --hard HEAD~`, then redo the scenario, publish
   it, and undo it with `revert -m 1`; observe the "Already up to date" trap and clear it by reverting the
   revert.

## 12. Connections

- **L13–L14** are the merge and the conflict this lesson deepens; stage 1/2/3 first appeared there.
- **L17** is rebase, where `ours`/`theirs` invert and these tools still apply.
- **L20** is `reset`, which is both the abort (`--hard HEAD`) and the local undo (`HEAD~`).
- **L18** is rewriting the history that a local `reset` undo depends on.
- **L26** is subtrees and submodules; **L27** is the strategy argument in depth.
- **L31** is signed merges and commits, if you need to prove who resolved what.

## 13. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Start a merge with a clean working directory | PG p. 272 | "try to make sure your working directory is clean before doing a merge that may have conflicts" |
| Committing or stashing makes the merge undoable | PG p. 272 | "This makes it so that you can undo anything you try here." |
| A conflicted merge reports and leaves the file unmerged | PG p. 273 | "CONFLICT (content): Merge conflict in hello.rb" |
| --abort returns to the pre-merge state | PG p. 274 | "tries to revert back to your state before you ran the merge" |
| --abort is imperfect with uncommitted work | PG p. 274 | "if you had unstashed, uncommitted changes in your working directory when you ran it" |
| reset --hard HEAD is the blunt restart | PG p. 274 | "your repository will be back to the last committed state" |
| Uncommitted work is lost by reset --hard | PG p. 274 | "Remember that any uncommitted work will be lost" |
| Whitespace changes look like full-line rewrites | PG p. 274 | "every line is removed on one side and added again on the other" |
| ignore-all-space ignores whitespace in comparison | PG p. 274 | "The first option ignores whitespace completely when comparing lines" |
| ignore-space-change equates whitespace runs | PG p. 274 | "the second treats sequences of one or more whitespace characters as equivalent" |
| A manual merge beats ignoring whitespace | PG p. 276 | "this actually works better than the ignore-space-change option" |
| Ignoring can leave mixed line endings | PG p. 276 | "we actually ended up with a few lines with DOS line endings, making things mixed" |
| Stage 1 is the common ancestor | PG p. 275 | "Stage 1 is the common ancestor" |
| Stage 2 is ours and stage 3 is theirs | PG p. 275 | "stage 2 is your version and stage 3 is from the MERGE_HEAD" |
| Each stage can be extracted with git show | PG p. 275 | "git show :1:hello.rb > hello.common.rb" |
| diff --ours shows what the merge introduced | PG p. 276 | "to see what the merge introduced" |
| diff --base compares against both sides | PG p. 277 | "you can see how the file has changed from both sides with git diff --base" |
| clean -f removes the temporary copies | PG p. 277 | "Removing hello.common.rb" |
| checkout --conflict re-creates markers in another style | PG p. 278 | "git checkout with the --conflict option" |
| diff3 adds a base section | PG p. 279 | "||||||| base" |
| conflictstyle can default to diff3 | PG p. 279 | "git config --global merge.conflictstyle diff3" |
| checkout --ours/--theirs takes one side wholesale | PG p. 279 | "choosing either one side or the other without merging things at all" |
| It is useful for binary conflicts | PG p. 279 | "particularly useful for conflicts of binary files" |
| log --left-right --merge shows each side's commits | PG p. 280 | "git log --oneline --left-right --merge" |
| -p narrows it to the conflicting diffs | PG p. 280 | "you get just the diffs to the file that ended up in conflict" |
| Successful merge results are already staged | PG p. 280 | "Git stages any merge results that are successful" |
| The combined diff has one column per parent | PG p. 280 | "diff --cc hello.rb" |
| Two plus signs mean neither parent had the line | PG p. 281 | "that "hola mundo" was not in either side but is now in the working copy" |
| show on a merge commit renders the combined diff | PG p. 281 | "Git will output this format if you run git show on a merge commit" |
| log --cc -p shows how a merge was resolved | PG p. 281 | "git log --cc -p -1" |
| Accidental merges happen | PG p. 282 | "you'll probably make some by mistake" |
| A local accidental merge can be reset away | PG p. 282 | "git reset --hard HEAD~" |
| Reset rewrites history, which is unsafe when shared | PG p. 283 | "The downside of this approach is that it's rewriting history" |
| Reset loses commits made since the merge | PG p. 283 | "moving the refs would effectively lose those changes" |
| Revert adds a commit that undoes another | PG p. 283 | "making a new commit which undoes all the changes from an existing one" |
| A reverted merge keeps its commit reachable | PG p. 284 | "the now-unmerged commits are still in HEAD's history" |
| Re-merging after a revert says already up to date | PG p. 284 | "Already up-to-date." |
| Later work on topic only merges the new part | PG p. 284 | "Git will only bring in the changes since the reverted merge" |
| Reverting the revert restores the content | PG p. 284 | "The best way around this is to un-revert the original merge" |
| The double revert's message nests | PG p. 284 | "Revert "Revert "Merge branch 'topic'""" |
| -Xours resolves conflicts in favour of one side | PG p. 285 | "you can pass the merge command either a -Xours or -Xtheirs" |
| Non-conflicting changes are still merged in | PG p. 286 | "all the other non-conflicting changes on that branch are merged successfully in" |
| -s ours records a merge without merging content | PG p. 286 | "This will basically do a fake merge." |
| -s ours produces no content change | PG p. 286 | "You can see that there is no diff" |
