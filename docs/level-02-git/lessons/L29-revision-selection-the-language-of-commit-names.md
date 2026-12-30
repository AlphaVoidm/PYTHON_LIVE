# Revision selection: the language of commit names

Every command so far accepted `HEAD`, a branch name, or a range like `main..topic`. That was a fragment of a
grammar, and this lesson is the whole of it.

> Git allows you to refer to a single commit, set of commits, or range of commits in a number of ways. They aren't
> necessarily obvious but are helpful to know. (PG p. 218)

The reason it matters is not elegance. It is that most real questions are *queries* — "what is on this branch and
not on that one?", "where was `master` yesterday?", "what will this push send?" — and the syntax is how you ask
them precisely instead of scrolling a log.

## 1. One commit, four notations

### Full and short SHA-1

> You can obviously refer to any single commit by its full, 40-character SHA-1 hash, but there are more
> human-friendly ways to refer to commits as well. (p. 218)

> Git is smart enough to figure out what commit you're referring to if you provide the first few characters of the
> SHA-1 hash, as long as that partial hash is at least four characters long and unambiguous; that is, no other
> object in the object database can have a hash that begins with the same prefix. (p. 218)

```bash
$ git rev-parse HEAD
e137143474eef98bc514ccc9176f2056a45b92f2
$ git show --no-patch --format='%h %s' e137143474eef98bc514ccc9176f2056a45b92f2
e137143 Merge branch 'topic'
$ git show --no-patch --format='%h %s' e137143
e137143 Merge branch 'topic'
$ git show --no-patch --format='%h %s' e1371
e137143 Merge branch 'topic'
```

Two details worth pinning down. The minimum is **four** characters — `e137` works, `e13` does not. And the length
is not fixed: PG notes that `--abbrev-commit` "defaults to using seven characters but makes them longer if
necessary to keep the SHA-1 unambiguous" (p. 219), and argues the practical length is generous:

> Generally, eight to ten characters are more than enough to be unique within a project. For example, as of
> February 2019, the Linux kernel (which is a fairly sizable project) has over 875,000 commits and almost seven
> million objects in its object database, with no two objects whose SHA-1s are identical in the first 12
> characters. (p. 219)

```bash
$ git log --abbrev-commit --pretty=oneline -4
e137143 Merge branch 'topic'
fc987f7 main work
1028ccb topic work
706d46d F
```

PG also includes a long aside on collision probability — "the number of randomly hashed objects needed to ensure a
50% probability of a single collision is about 2^80" (p. 219) — which is worth reading once, because it explains
why nobody validates the full hash by hand. He also records the end of that innocence: "If you dedicate several
thousands of dollars' worth of computing power to it, it is possible to synthesize two files with the same hash, as
proven on https://shattered.io/ in February 2017" (p. 220), and that "Git is moving towards using SHA256 as the
default hashing algorithm" (p. 220). A collision is not a theoretical worry about accidents; it is an attack
against a named weakness, and that is why object-format migration (L36) exists at all.

### Branch names are commits

> if it's the commit at the tip of a branch; in that case, you can simply use the branch name in any Git command
> that expects a reference to a commit. (p. 220)

```bash
$ git show ca82a6dff817ec66f44342007202690a93763949   # by hash
$ git show topic1                                      # by name — equivalent
```

And when you need to know what a name *means*, `rev-parse` says it in hash form:

> If you want to see which specific SHA-1 a branch points to, or if you want to see what any of these examples
> boils down to in terms of SHA-1s, you can use a Git plumbing tool called `rev-parse`. (p. 220)

```bash
$ git rev-parse master
e137143474eef98bc514ccc9176f2056a45b92f2
$ git rev-parse topic
1028ccb34c2fcfabdf445c531dfb0fcb1e06706a
```

`rev-parse` is the debugging tool for this entire lesson: whenever a range or reference surprises you, feed it to
`rev-parse` and see the commits it actually resolved to.

### Reflog names

> One of the things Git does in the background while you're working away is keep a "reflog" — a log of where your
> `HEAD` and branch references have been for the last few months. (p. 220)

```bash
$ git reflog
e137143 HEAD@{0}: merge topic: Merge made by the 'ort' strategy.
fc987f7 HEAD@{1}: commit: main work
706d46d HEAD@{2}: checkout: moving from topic to master
1028ccb HEAD@{3}: commit: topic work
```

The `HEAD@{n}` column is itself a revision syntax — "if you want to see the fifth prior value of the HEAD of your
repository, you can use the `@{5}` reference that you see in the reflog output" (p. 221):

```bash
$ git show --no-patch --format='%h %s' 'HEAD@{2}'
706d46d F
```

The same syntax with a date asks where a branch was at a time:

> You can also use this syntax to see where a branch was some specific amount of time ago. For instance, to see
> where your `master` branch was yesterday, you can type: `git show master@{yesterday}`. (p. 221)

Run in a repository minutes old, that query tells you the truth about its own limits:

```bash
$ git show --no-patch --format='%h %s' 'master@{yesterday}'
warning: log for 'master' only goes back to Wed, 30 Dec 2026 13:48:50 +0000
1c3006b A
```

PG states the rule without the warning: "This technique only works for data that's still in your reflog, so you
can't use it to look for commits older than a few months" (p. 221). You get the oldest entry, not an error.

`git log -g` prints the reflog as a log, which is the readable form:

```bash
$ git log -g master --oneline
e137143 master@{0}: merge topic: Merge made by the 'ort' strategy.
fc987f7 master@{1}: commit: main work
706d46d master@{2}: commit: F
```

**The reflog is local, and that changes what it is for:**

> It's important to note that reflog information is strictly local — it's a log only of what you've done in your
> repository. The references won't be the same on someone else's copy of the repository; also, right after you
> initially clone a repository, you'll have an empty reflog, as no activity has occurred yet in your repository.
> (p. 221)

> Think of the reflog as Git's version of shell history (p. 221)

One correction from running it: a fresh clone does have one entry, the clone itself — "empty" in PG's sense (no
*activity*), not literally zero lines:

```bash
$ git clone base clone && cd clone && git reflog
e137143 HEAD@{0}: clone: from /tmp/vc/rev/base
```

That single line is the mechanism behind every "I deleted my branch" rescue in L38: the commit is still in the
reflog and still in the object database, so `HEAD@{1}` can name it.

### Escaping, per platform

Two gotchas that cost people an afternoon. PowerShell treats braces specially: "When using PowerShell, braces like
`{` and `}` are special characters and must be escaped. You can escape them with a backtick or put the commit
reference in quotes" (p. 222). Windows `cmd.exe` treats `^` specially: "You can either double it or put the commit
reference in quotes" (p. 222).

## 2. Ancestry: `^` and `~`

> If you place a `^` (caret) at the end of a reference, Git resolves it to mean the parent of that commit. (p. 222)

```bash
$ git log --graph --oneline -5
*   e137143 (HEAD -> master) Merge branch 'topic'
|\
| * 1028ccb (topic) topic work
* | fc987f7 main work
|/
* 706d46d F

$ git show --no-patch --format='%h %s' HEAD^
fc987f7 main work
$ git show --no-patch --format='%h %s' HEAD^2
1028ccb topic work
```

A merge has two parents, and the numbering is not arbitrary:

> You can also specify a number after the `^` to identify which parent you want; for example, `d921970^2` means
> "the second parent of d921970." This syntax is useful only for merge commits, which have more than one parent —
> the first parent of a merge commit is from the branch you were on when you merged (frequently `master`), while
> the second parent of a merge commit is from the branch that was merged (say, `topic`). (p. 223)

That asymmetry is why `git log --first-parent` gives you the mainline view, and why `HEAD^2` is the hook into a
merged branch.

The tilde walks instead of choosing:

> The other main ancestry specification is the `~` (tilde). This also refers to the first parent, so `HEAD~` and
> `HEAD^` are equivalent. The difference becomes apparent when you specify a number. `HEAD~2` means "the first
> parent of the first parent," or "the grandparent" — it traverses the first parents the number of times you
> specify. (p. 223)

```bash
$ git show --no-patch --format='%h %s' HEAD~2
706d46d F
$ git rev-parse HEAD^^^ HEAD~~~       # same commit, twice
48510e0ec1343b0dadd7c69436cd9b1878e0a5f4
48510e0ec1343b0dadd7c69436cd9b1878e0a5f4
```

> This can also be written `HEAD~~~`, which again is the first parent of the first parent of the first parent
> (p. 223)

and they compose: "you can get the second parent of the previous reference (assuming it was a merge commit) by
using `HEAD~3^2`, and so on" (p. 223). Read such expressions right to left: walk back along first parents three
times, then take the second parent.

The practical summary: **`~` is a depth, `^` is a choice.** `~n` is safe on any history; `^n` only makes sense
where a merge actually has n parents, which is why `HEAD^2` on a linear history is an error rather than a surprise.

## 3. Ranges

> if you have a lot of branches, you can use range specifications to answer questions such as, "What work is on this
> branch that I haven't yet merged into my main branch?" (p. 224)

### Two dots: reachable from one, not the other

> The most common range specification is the double-dot syntax. This basically asks Git to resolve a range of
> commits that are reachable from one commit but aren't reachable from another. (p. 224)

> `master..experiment` — that means "all commits reachable from `experiment` that aren't reachable from `master`."
> (p. 224)

Built to match PG's example graph (base `A`; `experiment` adds `C`, `D`; `master` adds `E`, `F`):

```bash
$ git log --oneline master..experiment
f765a7b D
9adffa8 C
$ git log --oneline experiment..master
706d46d F
48510e0 E
```

> This is useful if you want to keep the `experiment` branch up to date and preview what you're about to merge.
> Another frequent use of this syntax is to see what you're about to push to a remote. (p. 224)

```bash
$ git log origin/master..HEAD
```

> This command shows you any commits in your current branch that aren't in the `master` branch on your `origin`
> remote. If you run a `git push` and your current branch is tracking `origin/master`, the commits listed by
> `git log origin/master..HEAD` are the commits that will be transferred to the server. (p. 224)

And one omission rule that makes it pleasant to type:

> You can also leave off one side of the syntax to have Git assume `HEAD`. (p. 225)

### Multiple points: `^` and `--not`

> The double-dot syntax is useful as a shorthand, but perhaps you want to specify more than two branches ... Git
> allows you to do this by using either the `^` character or `--not` before any reference from which you don't want
> to see reachable commits. Thus, the following three commands are equivalent (p. 225):

```bash
$ git log refA..refB
$ git log ^refA refB
$ git log refB --not refA
```

That is the same `^` that L26 used as `git log contrib --not master`. Because it is a prefix rather than an infix,
you can stack exclusions:

> if you want to see all commits that are reachable from `refA` or `refB` but not from `refC`, you can use either
> of: (p. 225)

```bash
$ git log refA refB ^refC
$ git log refA refB --not refC
```

### Three dots: the symmetric difference

> The last major range-selection syntax is the triple-dot syntax, which specifies all the commits that are reachable
> by either of two references but not by both of them. (p. 225)

```bash
$ git log --oneline master...experiment
706d46d F
f765a7b D
48510e0 E
9adffa8 C
```

> Again, this gives you normal log output but shows you only the commit information for those four commits,
> appearing in the traditional commit date ordering. (p. 225)

Which is exactly why the next flag is needed — in date order, you cannot tell whose work is whose:

> A common switch to use with the log command in this case is `--left-right`, which shows you which side of the
> range each commit is in. (p. 225)

```bash
$ git log --oneline --left-right master...experiment
< 706d46d F
< 48510e0 E
> f765a7b D
> 9adffa8 C
```

`<` is the left side (`master`), `>` is the right (`experiment`). PG's transcript prints the same shape with his
letters: `< F`, `< E`, `> D`, `> C` (p. 226). L21 used the `--merge` variant of this to see which side of a
conflicted merge each commit came from — same operator, different question.

## 4. Choosing the notation

| Question | Expression |
| --- | --- |
| This commit, briefly | first 7–12 characters of the SHA-1 |
| The tip of a branch | branch name |
| What does that name equal? | `git rev-parse <name>` |
| Where was HEAD three moves ago? | `HEAD@{3}` |
| Where was `main` yesterday? | `main@{yesterday}` |
| The parent | `HEAD^` |
| The merged branch's tip | `HEAD^2` |
| Three commits back along the mainline | `HEAD~3` |
| What is on `topic` and not on `main`? | `main..topic` |
| What did both sides do since they diverged? | `main...topic --left-right` |
| What will this push send? | `origin/main..HEAD` |
| Everything except two branches | `--all --not a b` |

## 5. Limits and failure traps

- **Four characters is a floor, not a target.** Below four Git refuses; at four you are betting on uniqueness in
  the whole object database, which is why `--abbrev-commit` lengthens automatically (p. 219).
- **The reflog expires and is local.** "right after you initially clone a repository, you'll have an empty reflog"
  (p. 221); on someone else's clone, `HEAD@{3}` means their third action, not yours. Never put reflog syntax in a
  script that runs on another machine.
- **`@{yesterday}` is not a date query, it is a reflog query** — it warns and returns the oldest entry when the
  reflog does not reach back that far (p. 221).
- **`^` means four different things** in this course: a parent here, a *boundary* commit in blame (L22), an
  exclusion in ranges (p. 225), and part of `^`-prefixed negations in refspecs (L37). Context decides.
- **`^n` counts parents, and merges are the only place n > 1 exists** (p. 223).
- **Two dots mean different things to `log` and `diff`.** For `log` it is a set difference; for `diff` it compares
  two snapshots, which is why L26 §4 insists on three dots for reviewing a contribution.
- **`--left-right` reorders nothing.** The commits still come out in date order (p. 225); the arrows only label
  sides, so do not read them as a narrative sequence.
- **Shell quoting.** `HEAD@{2}` and `HEAD^` are mangled by PowerShell and `cmd.exe` respectively unless quoted or
  escaped (p. 222).

## 6. Check yourself

1. What is the shortest unambiguous prefix Git will accept, and what does `--abbrev-commit` do when seven is not
   enough?
2. Which command turns a branch name into a SHA-1?
3. What does `HEAD@{2}` mean, and what is it relative to?
4. Why is `master@{yesterday}` risky in a repository cloned this morning?
5. Give the two meanings of `HEAD^` and `HEAD^2` in words.
6. What is the difference between `HEAD~2` and `HEAD^2`?
7. Write `HEAD~3^2` out in English.
8. What does `master..experiment` select, and what does `origin/master..HEAD` let you predict?
9. Rewrite `refA..refB` two other ways.
10. What does `master...experiment` select, and what does `--left-right` add?
11. Why is the reflog useless for telling a colleague how your branch moved?

### Answers

1. Four characters; it lengthens the abbreviation as needed to stay unique (p. 219).
2. `git rev-parse <branch>` (p. 220), or `git rev-parse --short`.
3. The value `HEAD` had two reflog entries ago, in this clone (p. 221).
4. The reflog probably does not reach back a day; you get a warning and the oldest entry (p. 221).
5. `HEAD^` is the (first) parent; `HEAD^2` is the second parent of a merge — the branch that was merged (p. 223).
6. `HEAD~2` is the grandparent along first parents; `HEAD^2` is the other side of a merge (p. 223).
7. Walk back three first parents, then take the second parent of that commit (p. 223).
8. Commits reachable from `experiment` but not `master`; the commits a push would transfer (p. 224).
9. `git log ^refA refB` and `git log refB --not refA` (p. 225).
10. Commits on either side but not both; `--left-right` labels each commit `<` or `>` by side (pp. 225–226).
11. It records only local actions, and expires — it is "Git's version of shell history" (p. 221).

## 7. Exercises

1. **Abbreviate.** For ten commits in one repository, find the shortest unique prefix for each with
   `git rev-parse --short` and compare with `--abbrev-commit` output. Note any that are longer than seven.
2. **Name grammar.** Build a merge, then print the subjects of `HEAD`, `HEAD^`, `HEAD^2`, `HEAD~2`, `HEAD~3^2`
   and explain each one before you run it.
3. **Reflog archaeology.** Make five commits and two checkouts, then recover the commit you "lost" with `git reset
   --hard HEAD~2` using only `git reflog` and `HEAD@{n}`.
4. **Range drill.** Create two branches from a common base, then answer three questions with three different
   notations: what is only on A, what is only on B, what is on both sides.
5. **Push preview.** Before your next push, run `git log --oneline @{u}..HEAD` and compare the list with the
   commits the push reports.
6. **Escaping.** Try `git show HEAD@{0}` in a shell that mangles braces (or simulate with `set -f`) and fix it with
   quoting.
7. **Diff versus log.** Run `git diff main..topic` and `git log main..topic` on the same diverged pair and explain
   in one sentence why they answer different questions.

## 8. Connections

- **L02** is `HEAD` itself; this lesson is every name that sits around it.
- **L08** introduced log filtering and ranges; this is the complete syntax behind it.
- **L18** is interactive rebase, where the reflog is the undo button.
- **L21** uses `--left-right --merge` for conflict provenance; §3 is the same operator without `--merge`.
- **L22** uses `^` as blame's boundary marker — a different meaning of the same glyph.
- **L26** uses `A...B` for contribution review, where the `log`/`diff` distinction bites.
- **L37** is refspecs, where `^` reappears as a negation prefix.
- **L38** is recovery, which is the reflog used deliberately.

## 9. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Revisions can be named in many ways | PG p. 218 | "Git allows you to refer to a single commit, set of commits, or range of commits in a number of ways" |
| A commit can always be named by its full hash | PG p. 218 | "You can obviously refer to any single commit by its full, 40-character SHA-1 hash" |
| Short hashes work if unambiguous | PG p. 218 | "as long as that partial hash is at least four characters long and unambiguous" |
| Unambiguity is about the object database | PG p. 218 | "no other object in the object database can have a hash that begins with the same prefix" |
| Any prefix of a commit can be shown | PG p. 219 | "You can inspect that commit with any of the following variations of git show" |
| Abbreviations stay unique and grow | PG p. 219 | "it defaults to using seven characters but makes them longer if necessary" |
| Eight to ten characters suffice in practice | PG p. 219 | "Generally, eight to ten characters are more than enough to be unique within a project" |
| A large project shows twelve-character uniqueness | PG p. 219 | "no two objects whose SHA-1s are identical in the first 12 characters" |
| Collision probability is astronomically low | PG p. 219 | "the number of randomly hashed objects needed to ensure a 50% probability of a single collision is about 2 80" |
| Collisions can be manufactured | PG p. 220 | "it is possible to synthesize two files with the same hash" |
| Git is moving to SHA-256 | PG p. 220 | "Git is moving towards using SHA256 as the default hashing algorithm" |
| A branch name stands for its tip | PG p. 220 | "you can simply use the branch name in any Git command that expects a reference to a commit" |
| rev-parse prints the resolved hash | PG p. 220 | "you can use a Git plumbing tool called rev-parse" |
| rev-parse is for lower-level inspection | PG p. 220 | "rev-parse exists for lower-level operations and isn't designed to be used in day-to-day operations" |
| The reflog records where refs have been | PG p. 220 | "a "reflog" — a log of where your HEAD and branch references have been" |
| HEAD@{n} names an older position | PG p. 221 | "you can use the @{5} reference that you see in the reflog output" |
| Date syntax asks where a branch was | PG p. 221 | "you can type: git show master@{yesterday}" |
| Reflog queries only reach back as far as the log | PG p. 221 | "This technique only works for data that's still in your reflog" |
| log -g formats the reflog as a log | PG p. 221 | "To see reflog information formatted like the git log output, you can run git log -g" |
| The reflog is strictly local | PG p. 221 | "reflog information is strictly local" |
| A fresh clone has no reflog activity | PG p. 221 | "right after you initially clone a repository, you'll have an empty reflog" |
| The reflog is like shell history | PG p. 221 | "Think of the reflog as Git's version of shell history" |
| PowerShell needs brace escaping | PG p. 222 | "braces like { and } are special characters and must be escaped" |
| cmd.exe needs caret escaping | PG p. 222 | "You can either double it or put the commit reference in quotes" |
| Caret means parent | PG p. 222 | "Git resolves it to mean the parent of that commit" |
| A count after caret picks a parent | PG p. 223 | "you can also specify a number after the ^ to identify which parent you want" |
| Parent numbering is only useful for merges | PG p. 223 | "This syntax is useful only for merge commits" |
| First parent is the branch you were on | PG p. 223 | "the first parent of a merge commit is from the branch you were on when you merged" |
| Second parent is the merged branch | PG p. 223 | "the second parent of a merge commit is from the branch that was merged" |
| Tilde walks first parents | PG p. 223 | "It traverses the first parents the number of times you specify" |
| HEAD~2 is the grandparent | PG p. 223 | "or "the grandparent"" |
| Repeated carets equal the number | PG p. 223 | "This can also be written HEAD~~~" |
| Notations compose | PG p. 223 | "you can get the second parent of the previous reference (assuming it was a merge commit) by using HEAD~3^2" |
| Ranges answer branch questions | PG p. 224 | "you can use range specifications to answer questions such as" |
| Two dots mean reachable one way only | PG p. 224 | "reachable from one commit but aren't reachable from another" |
| master..experiment selects its unique commits | PG p. 224 | "all commits reachable from experiment that aren't reachable from master" |
| Reversing the range reverses the answer | PG p. 224 | "all commits in master that aren't in experiment" |
| Ranges preview merges and pushes | PG p. 224 | "preview what you're about to merge" |
| origin/master..HEAD predicts a push | PG p. 224 | "If you run a git push and your current branch is tracking origin/master" |
| A missing side means HEAD | PG p. 225 | "Git substitutes HEAD if one side is missing" |
| --not and caret exclude references | PG p. 225 | "using either the ^ character or --not before any reference" |
| Three equivalent two-point forms exist | PG p. 225 | "the following three commands are equivalent" |
| More than two references can be combined | PG p. 225 | "you can specify more than two references in your query" |
| Three dots select the symmetric difference | PG p. 225 | "all the commits that are reachable by either of two references but not by both of them" |
| Triple dot keeps date order | PG p. 225 | "appearing in the traditional commit date ordering" |
| --left-right labels the side | PG p. 225 | "shows you which side of the range each commit is in" |
| The left-right output uses arrows | PG p. 226 | "< F" |
