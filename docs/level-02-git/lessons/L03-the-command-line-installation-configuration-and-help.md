# The command line, installation, configuration and help

L01 and L02 were about ideas. This lesson is about the machinery you need before the first repository:
a terminal you can type in, a Git that is installed and recent enough, three configuration values set,
a text editor, and a way to ask for help when a command does what it says rather than what you meant.

It is the least glamorous lesson in the course and the one that quietly decides whether the rest
works. Every later lesson assumes the five things above.

## 1. Why the command line at all

Two interfaces exist for Git, and PG is direct about which one this course — and the book — uses:

> the command line is the only place you can run all Git commands — most of the GUIs implement only a
> partial subset of Git functionality for simplicity. — PG p. 18

The argument has three parts on that page, and each is worth keeping:

1. **Completeness.** A GUI that "implements only a partial subset" cannot teach you a command it does
   not expose (PG p. 18).
2. **Transfer.** "If you know how to run the command-line version, you can probably also figure out how
   to run the GUI version, while the opposite is not necessarily true" (PG p. 18).
3. **Availability.** Whatever graphical client you prefer, "all users will have the command-line tools
   installed and available" (PG p. 18).

LG frames the same choice as a definition rather than an argument, which is useful if the vocabulary is
new. The **graphical user interface** (GUI) is "the set of graphical representations of objects (icons,
buttons, etc.)" — the point-and-click layer. The command line, "also known as the command line
interface (CLI), terminal, or shell", is "a place where you can type text-based commands to interact
with your computer" (LG PDF p. 24). LG's reason for teaching the CLI is the same as PG's, stated from
the learner's side: it "allows you to build a solid mental model of how it works and gives you access
to all of its functionality" (LG PDF p. 24).

None of that makes GUIs wrong. They are excellent for viewing history and for routine staging, and
Git integration in an editor is genuinely convenient. The claim is narrower and stronger: the CLI is
where the model lives, so it is where the model is learned.

## 2. The terminal, and the thing it is always telling you

Open a terminal and the first thing on screen is a **command prompt** — a short piece of text whose
contents depend on your operating system and settings. Its one important job is stated by LG: at any
moment "you are in one particular directory, which we refer to as the current directory" (LG PDF
p. 25), and the prompt shows it. A new window starts in the **home folder**, "represented by the tilde
sign (~)" (LG PDF p. 25).

Two pieces of vocabulary worth fixing now, because later lessons rely on both:

- **Directory** means the same thing as **folder** (LG PDF p. 25).
- **Hidden files and directories** are the ones the filesystem does not show by default; their names
  "often start with a dot (.)" (LG PDF p. 37). `.git` is one, which is why you will spend the whole
  course working next to a folder you cannot see until you ask for it (L04).

The application differs by system, and PG names the same set (p. 18) that LG names concretely: on macOS
the application is **Terminal**; on Windows it is **Git Bash**, which "will only be available if you
have Git installed on your computer" (LG PDF p. 26). The prompt's last character is not standard — LG's
examples end with `$`, and it says explicitly that this "is just one example" (LG PDF p. 25). Throughout
this course, a line beginning `$` is a command to type, and the lines under it are what came back.

Then the mechanical detail that trips up the first five minutes: after typing, nothing happens until
you press Enter. LG states it plainly — "After you type a command, to execute it you have to press the
Enter (Return) key" (LG PDF p. 28).

## 3. How to read a command

Every Git command in the rest of this course has the same anatomy: a program, a subcommand, options,
and arguments. LG defines the last two precisely (PDF p. 32):

- **Options** are "settings that change the behavior of a command"; an option "follows a single dash
  (-) or a double dash (--)".
- **Arguments** are "values that provide information to the command", written in documentation as
  `<something>`, where "these items should be replaced with user-supplied values".

LG's worked example is `git commit -m "<message>"`, where "`-m` is the option and `<message>` is the
argument" (LG PDF p. 33). So the anatomy of that line is:

| Part | In `git commit -m "first draft"` | Meaning |
| --- | --- | --- |
| program | `git` | the executable |
| subcommand | `commit` | what to do |
| option | `-m` | how to do it (short for `--message`) |
| argument | `"first draft"` | the value the option takes |

Square brackets in the usage line mean *optional*, a trailing `...` means *you may repeat this*, and
`--` means *end of options; everything after this is a path* (own knowledge, and visible in the output
below). PG's example of a usage line, printed from his own machine, is `git add`'s (PG p. 24):

```text
usage: git add [<options>] [--] <pathspec>...
```

You will meet one more convention in this course: a command shown on two lines because a book page is
narrow is still one command. LG says to "enter the entire command on one line, with a single space
before the wrapped part" (LG PDF p. 29).

## 4. First command: is Git installed, and how old is it

The first command in LG's book is the one that answers the question, and it works whether or not Git is
installed:

```bash
$ git version
git version 2.39.5
```

`git --version` produces the same output (PG uses that form on p. 19). If Git is missing you get an
error instead, which is the signal to install it (LG PDF p. 31).

There is a version floor, and it is not arbitrary. LG recommends "a version of Git greater than 2.28"
because the exercises "use commands" that older versions lack (LG PDF p. 31); PG, writing earlier,
settles for "Git version 2" and notes that "any recent version should work just fine" (PG p. 18). A
practical rule: check `git version` first, and if a command in a later lesson does not exist, suspect
the version before suspecting the command (own knowledge).

## 5. Installing, if needed

PG covers installation per platform (pp. 18–20) and the shapes are worth knowing even if you install
once:

- **Linux.** Use the distribution's package manager. Fedora and RHEL-likes: `sudo dnf install git-all`;
  Debian and Ubuntu: `sudo apt install git-all` (PG p. 18).
- **macOS.** The easiest route is the Xcode Command Line Tools, and the trick is that trying to run
  `git --version` "will prompt you to install it" if it is missing (PG p. 19). A newer binary
  installer is available from the Git website.
- **Windows.** The official build is the project "called Git for Windows, which is separate from Git
  itself"; there is also a Chocolatey package, which PG notes is "community maintained" (PG p. 19).
  That separation matters: Git Bash (the terminal LG names on PDF p. 26) comes from Git for Windows,
  not from Git.
- **From source.** Only if you need the newest version. PG lists the dependencies — "autotools, curl,
  zlib, openssl, expat, and libiconv" — plus, for building documentation, asciidoc and friends (PG
  p. 20). This is the option that makes sense for a package maintainer, not for a first install.

## 6. Directories: the five commands that make a terminal usable

Before Git, the terminal itself. LG spends pages 35–47 on this and it is the right amount: every Git
command is relative to a directory. Here is a real session, on this machine, in an empty directory
containing one file and one hidden file:

```bash
$ pwd
/tmp/vc/term
$ ls
notes.txt
$ ls -a
.
..
.hidden_draft
notes.txt
$ mkdir rainbow
$ cd rainbow
$ pwd
/tmp/vc/term/rainbow
$ cd ..
$ pwd
/tmp/vc/term
```

Line by line, with LG's definitions:

| Command | What it does | From |
| --- | --- | --- |
| `pwd` | "print working directory" — prints the path to the current directory | LG PDF p. 35 |
| `ls` | lists "the visible files and directories in the current directory" | LG PDF p. 38 |
| `ls -a` | lists hidden and visible entries, which is how you see dotfiles | LG PDF p. 38 |
| `cd <path>` | changes directory; it prints nothing when it succeeds | LG PDF p. 42 |
| `cd ..` | goes to the parent, because "two dots represents the parent directory" | LG PDF p. 43 |
| `mkdir <name>` | creates a directory inside the current one | LG PDF p. 44 |

Three observations from that transcript, each of which saves a beginner an hour:

1. **`.` and `..` are entries in every directory** — "this directory" and "the parent" — which is why
   `ls -a` always shows at least two lines beyond your files.
2. **`cd` is silent on success.** LG makes this explicit ("the `cd` command does not produce any
   output", PDF p. 42), which is why the prompt matters: it is the only feedback you get that the
   directory changed.
3. **Creating is not entering.** `mkdir rainbow` does not move you into `rainbow`; you need `cd
   rainbow` next (LG PDF p. 44).

LG adds two pieces of hygiene that later lessons depend on. Avoid spaces in names — "if a directory
name contains spaces, then you have to make modifications to how you use certain commands" (PDF p. 44).
And leave hidden files alone unless you understand them: "I do not recommend modifying or deleting
hidden files or directories, unless you really know what you're doing" (PDF p. 37) — advice aimed at
system configuration, with `.git` the deliberate exception you will learn to read in L36.

Two smaller conveniences from the same chapter: `clear` empties the window when it gets cluttered
(LG PDF p. 33), and **closing the window resets you to the home directory** — "if you close the command
line window and then open it up again, the directory location will reset to the current user directory"
(LG PDF p. 47). That second one is the reason a beginner's first `git status` sometimes reports "not a
git repository": the terminal is in the wrong place.

## 7. Configuration: three values, one file

Configuration is the bridge between "Git is installed" and "Git can make a commit". LG defines the
object precisely: "Git configurations are settings that allow you to customize how Git works. They
consist of variables and their values, and they are stored in a couple of different files" (PDF p. 48).

The relevant file here is the **global** one: a hidden file "called `.gitconfig` that is usually created
in the current user directory" (LG PDF p. 49). LG's first move is to look before writing:

```bash
$ git config --global --list
fatal: unable to read config file '/tmp/vc/home/.gitconfig': No such file or directory
```

That error is the expected output on a machine that has never been configured — LG prints the same
failure for the same reason (PDF p. 49). It is worth noticing what it is *not*: it is not a broken
install. There is simply no file yet.

The two variables that must be set are `user.name` and `user.email`, and the reason is the model from
L02. LG explains that "every time someone saves a version of a project (or in other words, makes a
commit), Git will note the name and email address of the individual and associate it with that saved
version" (PDF p. 50). This is how a commit becomes attributable — the mechanism behind `git blame` in
L22. Which produces the privacy warning that is easy to skip: "anyone who is able to see a list of your
commits in any project will be able to view your email address, so make sure to use an address you don't
mind other people viewing" (LG PDF p. 50).

Set them, then look again:

```bash
$ git config --global user.name "Demo Author"
$ git config --global user.email "author@example.com"
$ git config --global --list
user.name=Demo Author
user.email=author@example.com
$ git config --global --show-origin --list
file:/tmp/vc/home/.gitconfig	user.name=Demo Author
file:/tmp/vc/home/.gitconfig	user.email=author@example.com
```

`--show-origin` is the option that tells you *which file* a value came from (PG p. 24 shows it being
used); it becomes essential once a project has its own repository-level settings that override the
global ones. That precedence — system, global, local — is L04's subject, because PG teaches it together
with the first repository. What matters now: the value is written into a text file you can open, and it
looks like this:

```text
[user]
	name = Demo Author
	email = author@example.com
```

That is the entire format of a Git configuration file: sections in square brackets, `key = value` under
them (own knowledge; it is visible in any `.gitconfig`). Because it is a plain text file, "I'll just
edit it" is technically possible and a bad habit — `git config` writes it correctly and knows which of
the several files you meant.

## 8. A text editor, and why not a word processor

LG finishes the setup with the tool you will actually write files in, and draws a distinction worth
keeping: "A text editor is a program that allows a user to edit plain text", and it "is different from
a word processor, which is mainly used to edit rich text" (PDF p. 52). Word and Google Docs store
formatting *inside* the file, which makes a `.txt`-style diff meaningless (L06, L08 depend on plain
text being plain).

LG recommends Visual Studio Code if you have no preference (PDF p. 52), and mentions the feature that
makes it convenient here: an "integrated terminal, in which you can execute the commands you would
normally use in your command line window" (PDF p. 53). The course does not require it; any editor that
saves plain text works, and the terminal can stay separate.

## 9. How to ask Git for help

PG gives three forms that are "equivalent" ways to reach the full manual page for any command (p. 24):

```bash
$ git help <verb>
$ git <verb> --help
$ man git-<verb>
```

The advantage he names is availability: "you can access them anywhere, even offline" (PG p. 24). The
caveat, which PG does not mention and which bites on minimal systems, is that all three need a `man`
viewer. Here is what happens without one:

```bash
$ git help config
warning: failed to exec 'man': No such file or directory
fatal: no man viewer handled the request
```

That is not a Git problem, and the fix is not to memorise less: PG provides the fallback himself. When
you need "a quick refresher on the available options", ask for the concise help "with the `-h` option"
(PG p. 24):

```bash
$ git add -h
usage: git add [<options>] [--] <pathspec>...

    -n, --dry-run         dry run
    -v, --verbose         be verbose
    -i, --interactive     interactive picking
    -p, --patch           select hunks interactively
    -e, --edit            edit current diff and apply
    -f, --force           allow adding otherwise ignored files
    -u, --update          update tracked files
```

That is the same information PG prints on p. 24 from his own machine, in his Git version's wording and
ordering — a useful reminder that help output changes between versions while the options do not.

Two extras worth knowing, both from experience rather than these pages: `git help -g` lists Git's
*guides* (topic documents, not command manuals) and works without a man viewer; and `git <verb> -h`
is the habit to build, because it answers "what were the flags again?" in one screen. When the
documentation and a search engine both fail, PG points at the community: the "#git, #github, or #gitlab
channels on the Libera Chat IRC server" (p. 24).

## 10. When output differs from the book

Two honesty notes from LG, because they prevent a lot of self-doubt:

- **Different computers, different contents.** The visible and hidden entries `ls` shows "will be
  different from the ones on your computer" (LG PDF p. 41), and on Windows the `pwd` path looks like
  `/c/Users/...` rather than `/Users/...` (PDF p. 36's note).
- **Different output, different cause.** If the output "looks drastically different than the output in
  this book or you get an unexpected error, then you may have done something different than what the
  instructions indicate" (LG PDF p. 30). Read the message before assuming a bug — that habit is worth
  more than any flag in this lesson.

## 11. Check yourself

1. Give PG's three-part argument for the command line, and LG's reason for teaching it.
2. Decode `git commit -m "first draft"` into program, subcommand, option and argument.
3. What does `ls -a` show that `ls` does not, and which file in a Git project is hidden?
4. You open a new terminal and `git status` says it is not a repository, though you created one
   yesterday. What is the most likely explanation?
5. What are `user.name` and `user.email` for, and what is the privacy consequence of setting them?
6. `git help config` fails with "no man viewer handled the request". Give two ways forward.

### Answers

1. Completeness (GUIs implement "only a partial subset", PG p. 18), transfer (CLI knowledge carries to
   GUIs, not the reverse, PG p. 18), availability (the command-line tools are always installed,
   PG p. 18). LG: the CLI "allows you to build a solid mental model" and gives access to all the
   functionality (PDF p. 24).
2. Program `git`; subcommand `commit`; option `-m`; argument `"first draft"` (LG PDF p. 33).
3. Hidden entries, including `.` and `..` and any name starting with a dot (LG PDF pp. 37–38). In a Git
   project the hidden entry is `.git`, the repository itself (L04, L36).
4. The terminal is in the wrong directory — a new window starts in the home folder (LG PDF pp. 25, 47).
   `pwd`, then `cd` to the project.
5. They are recorded with every commit, so a commit is attributable (LG PDF p. 50). Because of that,
   "anyone who is able to see a list of your commits in any project will be able to view your email
   address" (LG PDF p. 50) — use an address you are willing to publish.
6. Use `git <verb> -h` for the concise option list (PG p. 24), or install a man viewer so the three
   full-help forms work; `git help -g` lists the guides (own knowledge).

## 12. Exercises

1. **Survey your terminal.** Run `pwd`, `ls`, and `ls -a` in your home directory. Name one hidden entry
   you did not know about, and resist the urge to delete it (LG PDF p. 37).
2. **Make a workshop.** Create `~/git-course`, enter it, and confirm with `pwd`; then close the window,
   open a new one, and observe that you are back in the home directory (LG PDF p. 47). Navigate back
   with two commands.
3. **Set your identity and prove it.** Run `git config --global --list`; if it fails, set `user.name`
   and `user.email` and run it again. Then run `git config --global --show-origin --list` and note the
   file path. Open that file in your text editor and read it.
4. **Ask for help three ways.** Try `git help add`, `git add --help`, and `git add -h`. Which worked on
   your machine, and why might the third always work (PG p. 24)?

## 13. Connections

- **L04** takes the configuration further: precedence between system, global and local values, the
  default branch name, and the first repository.
- **L05–L08** assume a terminal you can navigate and a Git that answers `--version`.
- **L22** is where `user.name`/`user.email` earn their keep: attribution is the raw material of
  `blame` and of log filtering.
- **L27** covers the GUI side properly, including hosting platforms and their interfaces, which is the
  honest counterpart to §1.
- **L36** explains why `.git` — the hidden directory from §6 — is the repository itself.

## 14. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| The command line runs all Git commands; GUIs expose a subset | PG p. 18 | "the command line is the only place you can run all Git commands — most of the GUIs implement only a partial subset of Git functionality for simplicity" |
| CLI knowledge transfers to GUIs, not always the reverse | PG p. 18 | "If you know how to run the command-line version, you can probably also figure out how to run the GUI version, while the opposite is not necessarily true" |
| The command-line tools are always installed | PG p. 18 | "all users will have the command-line tools installed and available" |
| The book was written against Git 2 | PG p. 18 | "This book was written using Git version 2" |
| Linux installs come from the distribution's package manager | PG p. 18 | "$ sudo apt install git-all" |
| On macOS, running git can prompt the Xcode tools install | PG p. 19 | "The easiest is probably to install the Xcode Command Line Tools" |
| Windows builds come from Git for Windows, separate from Git | PG p. 19 | "Note that this is a project called Git for Windows, which is separate from Git itself" |
| The Chocolatey package is community maintained | PG p. 19 | "Note that the Chocolatey package is community maintained" |
| Building from source needs a named list of libraries | PG p. 20 | "you need to have the following libraries that Git depends on: autotools, curl, zlib, openssl, expat, and libiconv" |
| Three equivalent forms reach the full manual | PG p. 24 | "there are three equivalent ways to get the comprehensive manual page (manpage) help for any of the Git commands" |
| The concise help is available with -h | PG p. 24 | "you can ask for the more concise "help" output with the -h option" |
| Community help exists on Libera Chat | PG p. 24 | "#git, #github, or #gitlab channels on the Libera Chat IRC server" |
| git config can report which file a value came from | PG p. 24 | "$ git config --show-origin rerere.autoUpdate" |
| The CLI is also called the terminal or shell | LG PDF p. 24 | "also known as the command line interface (CLI), terminal, or shell" |
| The CLI is taught because it builds the mental model | LG PDF p. 24 | "this allows you to build a solid mental model of how it works and gives you access to all of its functionality" |
| A terminal is always in one current directory | LG PDF p. 25 | "you are in one particular directory, which we refer to as the current directory" |
| A new window starts in the home directory, shown as ~ | LG PDF p. 25 | "the directory location starts off at the current user directory (also known as the home folder), which is represented by the tilde sign (~)" |
| On Windows the terminal application is Git Bash | LG PDF p. 26 | "Microsoft Windows—the command line application is called Git Bash" |
| Commands run when Enter is pressed | LG PDF p. 28 | "After you type a command, to execute it you have to press the Enter (Return) key" |
| Wrapped commands are entered on one line | LG PDF p. 29 | "you should enter the entire command on one line, with a single space before the wrapped part" |
| Unexpected output usually means a step went differently | LG PDF p. 30 | "you may have done something different than what the instructions indicate" |
| git version reports the installed version | LG PDF p. 31 | "$ git version" |
| The book wants a version greater than 2.28 | LG PDF p. 31 | "I recommend you have a version of Git greater than 2.28" |
| Options are introduced by one or two dashes | LG PDF p. 32 | "An option follows a single dash (-) or a double dash (--)" |
| Arguments are written in angle brackets | LG PDF p. 32 | "They will be denoted by angle brackets (<>), indicating that these items should be replaced with user-supplied values" |
| An example command splits into option and argument | LG PDF p. 33 | "In this example, -m is the option and <message> is the argument" |
| clear empties the command line window | LG PDF p. 33 | "To clear the contents of the command line window, you can use the clear command" |
| pwd prints the path to the current directory | LG PDF p. 35 | "which stands for "print working directory," to see the path to the current directory" |
| Hidden files often begin with a dot and should be left alone | LG PDF p. 37 | "I do not recommend modifying or deleting hidden files or directories, unless you really know what you're doing" |
| ls lists visible entries; ls -a includes hidden ones | LG PDF p. 38 | "to view a list of the visible files and directories in the current directory you use the ls command (which stands for "list")" |
| cd prints no output when it succeeds | LG PDF p. 42 | "the cd command does not produce any output" |
| Two dots mean the parent directory | LG PDF p. 43 | "Two dots represents the parent directory of the current directory" |
| Spaces in directory names complicate commands | LG PDF p. 44 | "avoid including spaces in your directory names" |
| A new window resets to the home directory | LG PDF p. 47 | "if you close the command line window and then open it up again, the directory location will reset to the current user directory" |
| Configuration is variables and values stored in files | LG PDF p. 48 | "Git configurations are settings that allow you to customize how Git works. They consist of variables and their values, and they are stored in a couple of different files" |
| The global file is the hidden .gitconfig in the home directory | LG PDF p. 49 | "This is a hidden file called .gitconfig that is usually created in the current user directory" |
| Listing with no global file reports an unreadable config | LG PDF p. 49 | "fatal: unable to read config file '/Users/annaskoulikari/.gitconfig': No such file or directory" |
| Commits record the name and email of their author | LG PDF p. 50 | "Git will note the name and email address of the individual and associate it with that saved version" |
| Anyone who can read the commits can read your email | LG PDF p. 50 | "anyone who is able to see a list of your commits in any project will be able to view your email address" |
| Setting the user variables is the last step before the editor | LG PDF p. 51 | "Now that you've installed Git and prepared your user settings, the final tool you need to work on a Git project is a text editor" |
| A text editor edits plain text, unlike a word processor | LG PDF p. 52 | "A text editor is different from a word processor, which is mainly used to edit rich text" |
| ls output differs between computers because contents differ | LG PDF p. 41 | "The visible and hidden files and directories shown in the output in this book will be different from the ones on your computer" |
| An integrated terminal can replace a separate window | LG PDF p. 53 | "usually referred to as an integrated terminal, in which you can execute the commands you would normally use in your command line window" |
