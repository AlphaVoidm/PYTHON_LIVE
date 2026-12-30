# First repository: init, the first commit, reading the log

You have a terminal, an installed Git and a name attached to it (L03). This lesson turns an ordinary
folder into a repository, records the first version, and reads it back. It is the smallest complete
Git workflow — and it is complete: everything later is a variation on what happens here.

It also settles the configuration question L03 deferred: there are three configuration files, they
override each other in a fixed order, and Git can tell you which one won.

## 1. Configuration, properly: three files and an order

PG introduces the setup as something you do once per machine and can change at any time "by running
through the commands again" (p. 21), and then names the three places a variable can live:

| File | Selected with | Scope | Who can change it |
| --- | --- | --- | --- |
| `[path]/etc/gitconfig` | `--system` | "every user on the system and all their repositories" | needs admin rights |
| `~/.gitconfig` | `--global` | "all of the repositories you work with on your system" | you |
| `.git/config` inside a repository | `--local` (the default) | "that single repository" | you, in that repository |

(all from PG p. 21). The rule that makes these more than three unrelated files is the same sentence in
PG: "Each level overrides values in the previous level, so values in `.git/config` trump those in
`[path]/etc/gitconfig`" (p. 21).

This is not trivia for system administrators. It is the explanation for the *"why is my name wrong in
this one repository?"* problem, and for the fact that `--local` is the default when you are inside a
repository: run `git config user.name "Someone Else"` with no scope flag and you have changed this
repository only.

Configuration is a stack of layers, each able to override the one beneath. Here is a real demonstration
— global name `Demo Author` set earlier, a repository-level override added, and both layers shown with
their origin:

```bash
$ git config user.name "Local Name"
$ git config --list --show-origin | grep user.name
file:/tmp/vc/home/.gitconfig	user.name=Demo Author
file:.git/config	user.name=Local Name
$ git config user.name
Local Name
```

Two values exist; the effective one is the last. PG tells you to inspect exactly this way — "You can
view all of your settings and where they are coming from" with `git config --list --show-origin`
(p. 22) — and explains the duplicate-key behaviour: "You may see keys more than once, because Git reads
the same key from different files ... In this case, Git uses the last value for each unique key it
sees" (p. 23).

### 1.1 Identity, and why it is not cosmetic

> The first thing you should do when you install Git is to set your user name and email address. This is
> important because every Git commit uses this information, and it's immutably baked into the commits
> you start creating. — PG p. 22

*Immutably* is the precise word: a commit's author is part of the content that the commit's hash is
computed from (L02 §4), so "changing your name" afterwards rewrites history rather than editing a field
(L17). Set it before the first commit. The per-project override is one command without `--global`
(p. 22), which is how you separate a work identity from a personal one.

### 1.2 Editor, and the one warning that matters

Git launches an editor when it needs a message it cannot get from the command line. The variable is
`core.editor`:

```bash
$ git config --global core.editor emacs
```

That is PG's example (p. 22). Two of his qualifications are worth keeping. On Windows "you must specify
the full path to its executable file" (p. 22), which is why the documented Notepad++ value looks like
a quoted path followed by flags. And the reason to get it right before you need it:

> You may find, if you don't setup your editor like this, you get into a really confusing state when Git
> attempts to launch it. — PG p. 23

The editor matters more than it looks: `git commit` without `-m`, an interactive rebase (L18) and
`git commit --amend` (L07) all open it, and a misconfigured editor looks like a hung command.

### 1.3 The initial branch name

> By default Git will create a branch called master when you create a new repository with git init. From
> Git version 2.28 onwards, you can set a different name for the initial branch. — PG p. 23

Two ways to change it, and they are not equivalent:

- **Per repository:** `git init -b main` names the branch as the repository is created. LG uses exactly
  this in its walk-through (PDF p. 60).
- **For every repository you create in future:** `git config --global init.defaultBranch main` (PG p. 23;
  LG's note on PDF p. 60 says the same).

LG also explains the choice it makes, which is worth recording because you will meet both names in real
repositories: it uses `main` rather than `master` because "'master' is not considered inclusive
terminology" (PDF p. 60). Nothing about the commands changes; only the label on the first branch does
(L11 introduces branches properly).

### 1.4 Checking what Git thinks

`git config --list` prints "all the settings Git can find at that point" (PG p. 23) — that phrase means
all *layers*, which is why keys repeat. To ask about one key, pass it alone:

```bash
$ git config user.name
Local Name
```

PG then gives the debugging move that everyone eventually needs: "you can query Git as to the origin
for that value, and it will tell you which configuration file had the final say" (p. 23) — that is
`--show-origin` again, and it is the fastest end to "I set it, why is it not taking effect?".

## 2. Two ways to get a repository

> You typically obtain a Git repository in one of two ways: ... take a local directory that is currently
> not under version control, and turn it into a Git repository, or ... clone an existing Git repository
> from elsewhere. In either case, you end up with a Git repository on your local machine, ready for
> work. — PG p. 26

This lesson does the first. The second is `git clone`, and PG's short version is enough for now:

> instead of getting just a working copy, Git receives a full copy of nearly all data that the server
> has. — PG p. 27

Note the word choice: the command is `clone`, "not `checkout`", and the difference is exactly L01's
distributed model — you get the whole history, not a snapshot of the latest files (PG p. 27). L28
covers cloning in depth, including what `--depth` and partial clones give up.

Before either, LG fixes the vocabulary, because "repository" is used loosely by everyone:

- A **repository** ("repo") is "a project version controlled by Git" (LG PDF p. 56).
- A **local repository** is stored on your computer; a **remote repository** is "hosted on a hosting
  service", and LG names GitHub, GitLab and Bitbucket as the main ones (PDF p. 56).
- In the local case, the repository is "a hidden directory called `.git` that exists within a project
  directory", containing "all the data on the changes that have been made to the files in a project"
  (LG PDF pp. 56–57).

That last definition is the one to internalise: the repository is `.git`, not the folder around it.
The folder is the working tree (L02 §6).

## 3. `git init`: turning a folder into a repository

Two preconditions, one explicit and one implied. Your current directory must be the project directory
you want to convert (LG PDF p. 59), and the directory should be the one you mean — `pwd` first, as L03
insisted, because `git init` in the wrong place creates a repository there without complaint.

```bash
$ git init
Initialized empty Git repository in /tmp/vc/first/rainbow/.git/
$ ls -a
.
..
.git
```

What PG says that happened: "This creates a new subdirectory named `.git` that contains all of your
necessary repository files — a Git repository skeleton. At this point, nothing in your project is
tracked yet" (p. 26). Look at that `.git` and you can see the skeleton, and the names are the ones the
rest of the course uses:

```bash
$ ls .git
COMMIT_EDITMSG
HEAD
branches
config
description
hooks
index
info
logs
objects
refs
```

`objects` is the object database from L02; `index` is the staging area from L02 §6 (it appears only
once something is staged — LG PDF p. 82); `refs` and `HEAD` are how branches and "where you are" are
stored (L11); `config` is the per-repository layer from §1; `hooks` is L34. LG shows a screenshot of the
same directory right after `init` (PDF p. 63, Figure 2-1) and makes the point that more of these files
appear as you work.

LG adds a warning that deserves to be quoted rather than paraphrased, because beginners do violate it:

> You should never touch any files or directories inside your `.git` directory. Doing this could have
> undesirable consequences for your repository. You should never delete this directory unless you want
> to delete your repository. — LG PDF p. 57

Deleting `.git` does not delete your files; it deletes your history, and the folder becomes ordinary
files again. That is occasionally what you want (a throwaway experiment) and never what you want by
accident.

Note what `git init` did *not* do: no commit exists, nothing is tracked, and `git status` will say so.
An empty repository is a legal state.

## 4. The first file: untracked, then staged

Create a file and ask Git about it. This is LG's Rainbow project with the real output from this machine:

```bash
$ printf 'Red is the first color of the rainbow.\n' > rainbowcolors.txt
$ git status
On branch master

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	rainbowcolors.txt

nothing added to commit but untracked files present (use "git add" to track)
```

Three facts are in that output, and each has a name:

1. **`No commits yet`** — the history is empty (LG PDF p. 80 reads the same line the same way).
2. **`Untracked files`** — the file "is a file in the working directory that Git is not version
   controlling. It has never been added to the staging area and it has never been included in a
   commit" (LG PDF p. 73). Being in the folder is not the same as being in the repository; §3's "nothing
   is tracked yet" was describing exactly this state.
3. **The hint.** Git prints the command that would fix it. Reading the hints is not laziness; it is the
   fastest available documentation, as L03 §9 argued.

`git status` is worth using constantly, for the reason LG gives: it "tells you the state of the working
directory and the staging area", and "only provides information; it never actually changes anything in
your repository" (PDF pp. 78–79). It is the safe command — press it whenever you are unsure.

Now stage it:

```bash
$ git add rainbowcolors.txt
$ git status
On branch master

No commits yet

Changes to be committed:
  (use "git rm --cached <file>..." to unstage)
	new file:   rainbowcolors.txt
```

The file has moved from "Untracked files" to "Changes to be committed", which is Figure 6's **Stage
Fixes** arrow (L02 §6). Two details from LG explain the transition precisely:

- **`add` copies, it does not move.** "The `git add` command does not move a file from the working
  directory to the staging area. It copies the file from the working directory into the staging area"
  (PDF p. 84). The file is now in two places, which is why editing it again after staging produces a
  *different* kind of "modified" — one that L06's `git diff` and `git diff --staged` distinguish.
- **The index file now exists.** Adding the first file causes the `index` file to be created in `.git`
  (LG PDF p. 82), and LG warns that it "is a binary file, which means the actual contents look like
  gibberish to a human" (PDF p. 82) — which is why you inspect the staging area with `git status` and
  `git diff --staged`, never by opening the index.

`git add` has two forms you will use immediately: list the files (`git add <filename>`) when you want
precision, or `git add -A` to stage "all the files in the working directory that have been edited or
changed" (LG PDF p. 81). Precision is the default habit; `-A` is the convenience that occasionally
stages something you meant to leave out.

## 5. The first commit

LG settles the word first: "commit is both a verb and a noun. In Git, the verb to commit means to save
something, and the noun (a commit) means a version of our project" (PDF p. 85). The verb takes the
staged content and writes it:

```bash
$ git commit -m "red"
[master (root-commit) 7ff1fda] red
 1 file changed, 1 insertion(+)
 create mode 100644 rainbowcolors.txt
```

Read the output line by line, because every part is meaningful:

| Part | Meaning |
| --- | --- |
| `master` | the branch the commit was made on (LG's example says `main`, PDF p. 86 — the name is whatever your initial branch is called) |
| `(root-commit)` | this commit has no parent: the first version (own knowledge; the label is Git's) |
| `7ff1fda` | the first seven characters of the commit's hash — "the first seven characters of your commit hash will be different, since ... commit hashes are unique" (LG PDF p. 86) |
| `"red"` | your message, echoed back |
| `1 file changed, 1 insertion(+)` | what the commit contains relative to its parent (here, relative to nothing) |
| `create mode 100644 ...` | the file was created, with mode 100644 — an ordinary non-executable file (own knowledge; L33 explains modes) |

LG is honest that the tail of this output is not essential: it "simply gives more information about
what changed in this commit" (PDF p. 88). The parts to care about are the branch, the hash and the file
count.

One state change deserves naming: the file is now **tracked**. LG: "when a new file that was untracked
is added to the staging area and included in a commit, it becomes a tracked file, because Git now knows
about it" (PDF p. 87). Tracked files show up in `git status` as modifications when they change, and
`git add -A` includes them; untracked files are simply outside the system until added.

## 6. Reading the log

```bash
$ git log
commit 7ff1fdaed8ea677e84a08d09f42be9173a780a7a
Author: Demo Author <author@example.com>
Date:   Wed Dec 30 12:12:55 2026 +0000

    red
```

LG says `git log` "lists the commits in a local repository in reverse chronological order" and
"displays four pieces of information about each commit" (PDF p. 88):

1. the commit hash,
2. the author name and email address,
3. the date and time the commit was made,
4. the commit message.

All four are visible above, and the author line is the payoff of §1.1: "The author of the red commit
should match the name and email address you provided" (LG PDF p. 90). If it does not, the configuration
was read from a layer you did not expect — use `--show-origin`.

Two practical notes on the pager. First, when the output is longer than the window, "to view the rest of
the commits you must press Enter (Return) or use the down arrow. To exit the command, you must enter Q"
(LG PDF p. 89) — the "Git is stuck" that is really a pager waiting for `q`. Second, the decoration:

```bash
$ git log --oneline --decorate
7ff1fda (HEAD -> master) red
```

`HEAD -> master` is the piece LG mentions and defers (PDF p. 90): `master` is a branch, and `HEAD` is
"where you are". L11 explains both; for now, read it as "this commit is the latest on the branch I am
on", which is why the same decoration appears in every log you will take from other repositories.

## 7. Why commit, and when

LG's justification is worth keeping because it is blunt about the value and honest about the rule:

> Committing is important because it allows you to back up your work and avoid the frustration of losing
> unsaved work. — LG PDF p. 77

Note "back up" in the limited sense L01 §8 warned about: a commit protects against your own mistakes,
not against your disk dying. As for cadence, LG says there is "no strict rule", that it depends on the
team and the project, and then gives the advice it would give a beginner: the adage is "'commit early,
commit often'", and "at this stage, it is preferable to have too many commits than too few", because
"once you have a good grasp of Git basics, you can learn about additional tools that Git provides for
cleaning up commits" (PDF p. 77). Those tools are L18's interactive rebase — but only for unpublished
history.

And the two steps, which this lesson has just performed end to end:

1. "Add all the files you want to include in the next commit to the staging area."
2. "Make a commit with a commit message." (LG PDF p. 77)

## 8. Failure modes worth knowing before L05

- **`git init` in the wrong directory.** No error, a repository in the wrong place. `pwd` first, always.
- **The commit is empty or has the wrong files.** You staged something else, or staged before the last
  edit (`add` copies — LG PDF p. 84). `git status` then `git diff --staged` (L06) shows what is actually
  in the commit before you make it.
- **The author is wrong.** Configuration layers (§1.1) — fix with `git config --show-origin --list`,
  and for an unpublished commit, `--amend` (L07).
- **`git log` looks frozen.** It is a pager: press `q` (LG PDF p. 89).
- **`fatal: not a git repository`.** You are not inside a project with `.git`; `pwd` and `ls -a`
  (L03 §§6–7), or you are in the parent of the project rather than the project itself.
- **The default branch is `master` when you wanted `main`.** Either `git init -b main` at creation, or
  `git config --global init.defaultBranch main` before creating the next repository (PG p. 23).

## 9. Check yourself

1. Name the three configuration files, the flag that selects each, and the overriding rule.
2. What does `git config --list --show-origin` show that `git config --list` does not, and when is that
   the difference that solves a problem?
3. Why does PG call the author of a commit "immutably baked in"?
4. What exactly does `git init` create, and what is *not* true after it runs?
5. An untracked file is in the folder. Has Git stored it? What makes it tracked?
6. `git log` prints four pieces of information per commit. Name them, and say where the author line
   comes from.
7. `git log` seems to have frozen the terminal. What happened, and what do you press?

### Answers

1. `[path]/etc/gitconfig` (`--system`), `~/.gitconfig` (`--global`), and `.git/config` (`--local`, the
   default). Each level overrides the one before, so `.git/config` beats the system file (PG p. 21).
2. The file each value came from. It solves "I set this and it is not taking effect", because PG's
   answer to that is to ask which file "had the final say" (PG p. 23).
3. Because the author is part of the commit's content, and content is addressed by its hash (PG p. 22;
   L02 §4). Changing it changes the commit's name, so in practice it means rewriting history.
4. It creates the `.git` subdirectory — the repository skeleton (PG p. 26). It does not track, stage or
   commit anything; the repository is empty until you `git add` and `git commit` (LG PDF p. 80's
   "No commits yet").
5. No. It is untracked (LG PDF p. 73). Adding it to the staging area and including it in a commit makes
   it tracked (LG PDF p. 87).
6. Hash, author name and email, date and time, commit message (LG PDF p. 88). The author line comes from
   `user.name`/`user.email` in whichever configuration layer won (LG PDF p. 90; PG p. 21).
7. The pager is showing the log; press Enter for more and `q` to quit (LG PDF p. 89).

## 10. Exercises

1. **Look before you leap.** Create `~/git-course/first`, run `git init`, then `ls -a` and `ls .git`.
   Name three entries you recognise from this lesson and one you have not seen yet.
2. **Prove the precedence.** Set a global `user.name`, then set a different one inside the new
   repository without `--global`. Run `git config --list --show-origin | grep user.name` and then
   `git config user.name`. Explain which value is effective and why.
3. **The whole cycle.** Create a file, run `git status`, `git add` it, run `git status` again, commit
   with `-m`, and run `git log`. Copy the status output into your notes and label each line with the
   state it describes.
4. **Break it deliberately.** Run `git log` and, when the pager appears, press `q`. Then run `git init`
   in a parent directory by mistake, observe that Git did not complain, and delete that accidental
   repository by removing its `.git` (LG PDF p. 57) — a safe way to feel what that directory is.

## 11. Connections

- **L05** takes the three places apart properly: the index, `git status` in all its forms, and what
  "staged" really contains.
- **L06–L08** are the reading skills this lesson only introduces: `diff` between the three places, log
  formats, and ranges.
- **L11** explains `HEAD -> main` and makes branches the subject rather than a label.
- **L17–L18** explain why "immutably baked in" is not an inconvenience but the mechanism that makes
  history verifiable, and what it costs to rewrite.
- **L28** turns `git clone` from a paragraph into a lesson.

## 12. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Setup is done once per machine and can be redone at any time | PG p. 21 | "You should have to do these things only once on any given computer" |
| Configuration lives in three places, selected by --system, --global and --local | PG p. 21 | "These variables can be stored in three different places" |
| The system file is read and written with --system and needs admin rights | PG p. 21 | "If you pass the option --system to git config, it reads and writes from this file specifically" |
| The global file applies to all of your repositories | PG p. 21 | "this affects all of the repositories you work with on your system" |
| The repository file applies to that single repository and --local is the default | PG p. 21 | "Specific to that single repository" |
| Deeper levels override shallower ones | PG p. 21 | "Each level overrides values in the previous level, so values in .git/config trump those in [path]/etc/gitconfig" |
| --list --show-origin reports values with their origin | PG p. 22 | "You can view all of your settings and where they are coming from using" |
| Identity is the first thing to set, and it is baked into commits | PG p. 22 | "This is important because every Git commit uses this information, and it's immutably baked into the commits you start creating" |
| A per-project identity is set by omitting --global inside the project | PG p. 22 | "you can run the command without the --global option when you're in that project" |
| core.editor chooses the editor Git launches | PG p. 22 | "you can configure the default text editor that will be used when Git needs you to type in a message" |
| On Windows the editor needs its full path | PG p. 22 | "On a Windows system, if you want to use a different text editor, you must specify the full path to its executable file" |
| A misconfigured editor produces a confusing state | PG p. 23 | "You may find, if you don't setup your editor like this, you get into a really confusing state when Git attempts to launch it" |
| git init creates a branch called master by default | PG p. 23 | "By default Git will create a branch called master when you create a new repository with git init" |
| From 2.28 the initial branch name is configurable | PG p. 23 | "From Git version 2.28 onwards, you can set a different name for the initial branch" |
| The global initial branch name is set with init.defaultBranch | PG p. 23 | "$ git config --global init.defaultBranch main" |
| --list prints every setting Git can find, and duplicates are possible | PG p. 23 | "You may see keys more than once, because Git reads the same key from different files" |
| With duplicates the last value wins | PG p. 23 | "Git uses the last value for each unique key it sees" |
| One key's value can be queried directly | PG p. 23 | "$ git config user.name" |
| Git can be asked which file had the final say | PG p. 23 | "you can query Git as to the origin for that value, and it will tell you which configuration file had the final say" |
| A repository is obtained by initialising or by cloning | PG p. 26 | "You typically obtain a Git repository in one of two ways" |
| git init creates the .git skeleton and tracks nothing | PG p. 26 | "This creates a new subdirectory named .git that contains all of your necessary repository files — a Git repository skeleton" |
| Existing files are tracked by adding them and committing | PG p. 27 | "$ git add *.c" |
| Cloning copies all data rather than a working copy | PG p. 27 | "instead of getting just a working copy, Git receives a full copy of nearly all data that the server has" |
| The command is clone, and every version is pulled by default | PG p. 27 | "Every version of every file for the history of the project is pulled down by default when you run git clone" |
| A repository is a project version controlled by Git | LG PDF p. 56 | "A repository (also known as a repo) is how we refer to a project version controlled by Git" |
| Repositories are local or remote, and hosting services host remotes | LG PDF p. 56 | "A remote repository is a repository that is hosted on a hosting service" |
| The local repository is the hidden .git directory inside the project | LG PDF p. 56 | "A local repository is represented by a hidden directory called .git that exists within a project directory" |
| Nothing inside .git should be touched, and deleting it deletes the repository | LG PDF p. 57 | "You should never touch any files or directories inside your .git directory" |
| Your current directory must be the project being initialised | LG PDF p. 59 | "Your current directory must be the project directory you want to turn into a repository when you execute this command" |
| git init -b names the initial branch | LG PDF p. 60 | "initialize the repository by using the git init command with the -b option" |
| main is preferred over master as inclusive terminology | LG PDF p. 60 | "because "master" is not considered inclusive terminology" |
| init.defaultBranch sets the default for new repositories | LG PDF p. 60 | "you may set a variable called init.defaultBranch in your global configuration file" |
| git init reports the path of the repository it created | LG PDF p. 61 | "Initialized empty Git repository in" |
| A figure shows the contents of .git right after init | LG PDF p. 63 | "The contents of a .git directory right after executing the git init command" |
| An untracked file is one Git is not version controlling | LG PDF p. 73 | "An untracked file is a file in the working directory that Git is not version controlling" |
| A commit represents one version of the project | LG PDF p. 76 | "a commit basically represents one version of a project" |
| Committing protects saved work | LG PDF p. 77 | "Committing is important because it allows you to back up your work and avoid the frustration of losing unsaved work" |
| Commit early and often is good advice for beginners | LG PDF p. 77 | "it is preferable to have too many commits than too few" |
| Making a commit is two steps | LG PDF p. 77 | "Making a commit is a two-step process" |
| git status reports the state of the working directory and staging area | LG PDF p. 78 | "it tells you the state of the working directory and the staging area" |
| git status never changes anything | LG PDF p. 79 | "The git status command only provides information; it never actually changes anything in your repository" |
| The status output names the branch and says no commits exist yet | LG PDF p. 80 | "No commits yet" |
| git add stages one file, several files, or everything with -A | LG PDF p. 81 | "you can use the git add command with the -A option (which stands for "all")" |
| Adding the first file creates the binary index file | LG PDF p. 82 | "The index file is a binary file, which means the actual contents look like gibberish to a human" |
| add copies the file into the staging area rather than moving it | LG PDF p. 84 | "It copies the file from the working directory into the staging area" |
| Commit is both a verb and a noun | LG PDF p. 85 | "commit is both a verb and a noun" |
| The commit output shows the short hash, which differs per commit | LG PDF p. 86 | "The first seven characters of your commit hash will be different" |
| A committed new file becomes tracked | LG PDF p. 87 | "when a new file that was untracked is added to the staging area and included in a commit, it becomes a tracked file" |
| The rest of the commit output is informational | LG PDF p. 88 | "The rest of the output following the git commit command is not really important for our purposes" |
| git log lists commits in reverse chronological order with four details | LG PDF p. 88 | "lists the commits in a local repository in reverse chronological order" |
| Long log output is paged: Enter for more, Q to quit | LG PDF p. 89 | "To exit the command, you must enter Q" |
| The log's author line reflects the configured identity | LG PDF p. 90 | "The author of the red commit should match the name and email address you provided in Chapter 1" |
| The log shows HEAD and a branch name, explained later | LG PDF p. 90 | "you can see the text HEAD -> main" |
