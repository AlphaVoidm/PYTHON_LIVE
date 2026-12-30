# vi, the prompt, and the interactive shell, in depth

An optional appendix, for two things this level kept assuming: that you can edit a file on a server with no GUI, and that the thing in front of you that says `user@host:~$` is worth understanding.

Both are about the *interface* to the system rather than the system itself, which is why they are optional — but both are also where a beginner loses the most time, and where an experienced person's speed comes from.

## Why vi

"In this modern age of graphical editors and easy-to-use text-based editors such as nano, why should we learn vi? There are three good reasons." (TLC p. 128):

1. "vi is almost always available. If we have a system with no graphical interface, such as a remote server or a local system with a broken X configuration, this can be a lifesaver. nano, while increasingly popular, is still not universal. POSIX, a standard for program compatibility on Unix systems, requires that vi be present." (TLC p. 128)
2. "vi is lightweight and fast. For many tasks, it's easier to bring up vi than it is to find the graphical text editor in the menus and wait for its multiple megabytes to load. In addition, vi is designed for typing speed. As we will see, a skilled vi user never has to lift their fingers from the keyboard while editing." (TLC p. 128)
3. "We don't want other Linux and Unix users to think we are cowards. Okay, maybe two good reasons." (TLC p. 128)

The history is one sentence: "The first version of vi was written in 1976 by Bill Joy, a University of California at Berkeley student who later went on to cofound Sun Microsystems. vi derives its name from the word "visual," because it was intended to allow editing on a video terminal with a moving cursor." (TLC p. 128). Every Unix has inherited it, which is why the muscle memory transfers between a 1976 PDP-11 and your cloud VM.

### The honest problem with this lesson

**No vi-family editor is installed in this environment:**

```console
$ for c in vi vim vimtutor emacs nano view ex ed; do printf '%-10s %s\n' "$c" "$(command -v $c || echo MISSING)"; done
vi         MISSING
vim        MISSING
vimtutor   MISSING
emacs      MISSING
nano       MISSING
view       MISSING
ex         MISSING
ed         MISSING
```

So there is no vi transcript in this lesson — the vi half is reference material read from TLC, and every keystroke below is the book's, described rather than typed. What *is* demonstrated is the prompt and the interactive shell, which need no editor. For editing files, the substitutes used throughout this level are the heredoc (`cat > file <<'EOF' … EOF`), `printf`, and `sed -i`:

```console
$ printf 'alpha\nbeta\n' > f.txt
$ sed -i 's/beta/BETA/' f.txt
$ cat f.txt
alpha
BETA
```

That is not vi, and lesson 08's warning stands: `sed -i` rewrites in place with no undo. Back up first (`cp f.txt f.txt.bak`) when the edit is not obviously safe.

## vi in one page of keystrokes

Everything you need is here; the rest is practice.

### Start, stop, and the two modes

```console
[me@linuxbox ~]$ vi foo.txt
```

"The second most important thing to learn about vi (after learning how to exit) is that vi is a modal editor. When vi starts, it begins in command mode. In this mode, almost every key is a command, so if we were to start typing, vi would basically go crazy and make a big mess." (TLC p. 130).

| Goal | Keys |
| --- | --- |
| Enter insert mode at cursor | `i` |
| Append after cursor / at end of line | `a` / `A` |
| Open a line below / above | `o` / `O` |
| Back to command mode | `esc` (twice if lost) |
| Save | `:w` |
| Save and quit | `:wq`, `ZZ`, `:x` |
| Quit without saving | `:q!` |
| Save under a new name | `:w foo1.txt` |

"If, for some reason, vi will not quit (usually because we made a change to a file that has not yet been saved), we can tell vi that we really mean it by adding an exclamation point to the command. `:q!`" (TLC p. 130). And the safety net for the first hour: "If you get "lost" in vi, try pressing the esc key twice to find your way again." (TLC p. 130).

Note the naming trap: "If you read the vim documentation, you will notice that (confusingly) command mode is called normal mode and ex commands are called command mode. Beware." (TLC p. 131).

### Moving

"Why are the h, j, k, and l keys used for cursor movement? When vi was originally written, not all video terminals had arrow keys, and skilled typists could use regular keyboard keys to move the cursor without ever having to lift their fingers from the keyboard." (TLC p. 132).

| Key | Moves |
| --- | --- |
| `h` `j` `k` `l` | left, down, up, right |
| `0` / `^` | start of line / first non-blank |
| `$` | end of line |
| `w` / `b` | next / previous word |
| `W` / `B` | same, ignoring punctuation |
| `ctrl-F` / `ctrl-B` | page down / up |
| `nG` / `G` | line n / last line |

"Many commands in vi can be prefixed with a number, as with the G command listed in Table 12-1. By prefixing a command with a number, we may specify the number of times a command is to be carried out. For example, the command 5j causes vi to move the cursor down five lines." (TLC p. 132). That prefix rule is the whole grammar: **operator + count + motion**.

### Editing

`x` deletes a character, `dd` deletes a line, and `d` is an operator that takes a motion: "the d command is more general purpose. Like x, it may be preceded by a number specifying the number of times the deletion is to be performed. In addition, d is always followed by a movement command that controls the size of the deletion." (TLC p. 134). So `dw`, `d$`, `d0`, `dG`, `5dd` all work, and every one of them can be undone with `u`.

"The d command not only deletes text, it also "cuts" text. Each time we use the d command, the deletion is copied into a paste buffer (think clipboard) that we can later recall with the p command to paste the contents of the buffer either before or after the cursor. The y command is used to "yank" (copy) text in much the same way the d command is used to cut text." (TLC p. 135). `yy`/`5yy`/`y$`/`y0` copy; `p` pastes after, `P` before; `u` undoes; `J` joins lines.

### Searching

`/pattern` searches forward, `?pattern` backward, `n` repeats, `N` reverses. `f<character>` jumps to the next instance of a character *on the current line*, and "After performing a character search within a line, the search may be repeated by typing a semicolon." (TLC p. 137).

### Search and replace

The ex command is the one people memorise first, and it is worth understanding field by field. ":%s/Line/line/g" (TLC p. 138):

| Piece | Meaning |
| --- | --- |
| `:` | start an ex command |
| `%` | range: whole file (`1,$`, or `1,5` for a few lines; omitted = current line) |
| `s` | substitute |
| `/Line/line/` | pattern and replacement |
| `g` | every occurrence on each line, not just the first |

And the interactive form, which is one flag away: `:%s/Line/line/gc` asks per match, with `y`, `n`, `a` (all), and `l` (this one, then quit) among the answers (TLC p. 139).

### Multiple files

`vi file1 file2` opens both; `:n` and `:N` move between them; `:buffers` lists what is open; `:buffer 2` jumps to buffer 2; `:r file` inserts another file's contents below the cursor. "While we can move from one file to another, vi enforces a policy that prevents us from switching files if the current file has unsaved changes. To force vi to switch files and abandon your changes, add an exclamation point (!) to the command." (TLC p. 140).

The book's verdict on learning it: "With this basic set of skills, we can now perform most of the text editing needed to maintain a typical Linux system. Learning to use vim on a regular basis will pay off in the long run. Since vi-style editors are so deeply embedded in Unix culture, we will see many other programs that have been influenced by its design. less is a good example of this influence." (TLC p. 143).

That last sentence is the real argument: `less` uses the same `/` search and the same `h j k l`, `less`'s pager keys are vi's, and `set -o vi` (below) makes the shell's own command line behave like vi. Learn one set of keystrokes, get four tools.

## The prompt, from the inside

"Like so many things in Linux, the shell prompt is highly configurable, and while we have pretty much taken it for granted, the prompt is a really useful device once we learn how to control it." (TLC p. 145).

"Notice that it contains our username, our hostname, and our current working directory, but how did it get that way? Very simply, it turns out. The prompt is defined by an environment variable named PS1 (short for "prompt string 1"). We can view the contents of PS1 with the echo command." (TLC p. 145).

```console
$ echo "PS1=[$PS1] PS2=[$PS2] PS4=[$PS4]"
PS1=[\w $ ] PS2=[] PS4=[+ ]
$ bash -i -c 'echo "interactive PS1=[$PS1]"' 2>/dev/null
interactive PS1=[${debian_chroot:+($debian_chroot)}\u@\h:\w\$ ]
```

Two different answers, and the difference is the lesson: **PS1 is set in your shell's startup files, so a non-interactive shell may never load it**. The value `\w $ ` above is what the sandbox exported for scripts; the interactive shell reads `.bashrc` and gets Debian's default.

### What the escapes expand to

"the rest are a mystery. The astute among us will recognize these as backslash-escaped special characters like those we saw in Chapter 7." (TLC p. 146). The useful subset of TLC's Table 13-1:

| Sequence | Displays |
| --- | --- |
| `\u` | username |
| `\h` / `\H` | hostname, short / full |
| `\w` / `\W` | working directory, full path / basename |
| `\!` | history number of this command |
| `\$` | `#` for root, `$` for everyone else |
| `\d` / `\t` / `\A` | date / time / 24-hour time |
| `\j` | number of jobs |
| `\l` | terminal device name |
| `\n` | newline |

Because these are expanded by *bash*, not printed literally, you can watch any prompt without a terminal by giving an interactive shell its input on stdin:

```console
$ PS1='\u@\h:\w\$ ' bash --norc -i <<< 'true' 2>&1 | grep -v 'job control\|process group'
user@e2b:/tmp/sa1$ true
user@e2b:/tmp/sa1$ exit
$ PS1='\A \h \! \$ ' bash --norc -i <<< 'true' 2>&1 | grep -v 'job control\|process group'
20:54 e2b 6 $ true
20:54 e2b 7 $ exit
```

`\!` increments between the two prompts — 6 then 7 — which is exactly what a history number is.

### Alternative designs

TLC backs up the prompt before experimenting, and that habit is worth copying:

```console
[me@linuxbox ~]$ ps1_old="$PS1"
[me@linuxbox ~]$ PS1="$ps1_old"
```

Then: "let's see what happens if we have an empty prompt string. `PS1=`" (TLC p. 147) — "If we assign nothing to the prompt string, we get nothing. No prompt string at all! The prompt is still there but displays nothing, just as we asked it to do." (TLC p. 147). Verified (the prompt is gone; the commands are all you see):

```console
$ PS1='' bash --norc -i <<< 'echo hello' 2>&1 | grep -v 'job control\|process group'
echo hello
hello
exit
```

And a date/time prompt, from TLC's example: `PS1="\d \t \j jobs \$ "` renders as `Wed Dec 30 20:54:12 0 jobs $ ` — one line in this sandbox, and the reason `\d` prompts are popular on machines where you are always working in the wrong timezone.

### Colour, and why `\[ \]` matters

"Most terminal emulator programs respond to certain non-printing character sequences to control such things as character attributes (such as color, bold text, and the dreaded blinking text) and cursor position." (TLC p. 148). A red prompt is `\[\033[0;31m\]` … `\[\033[0m\]` around the visible text:

```console
$ PS1='<\[\033[0;31m\]\u@\h \W\[\033[0m\]>\$ ' bash --norc -i <<< 'true' 2>&1 | grep -v 'job control\|process group' | cat -v
<^[[0;31muser@e2b sa1^[[0m>$ true
```

The escape sequences are visible because `cat -v` shows them literally — which is the point of the square brackets. "That works, but notice that all the text that we type after the prompt will also display in red. To fix this, we will add another escape code to the end of the prompt that tells the terminal emulator to return to the previous color." (TLC p. 149).

And the subtlety that bites everyone eventually: the `\[` and `\]` are not for the terminal, they are for **bash**, telling it that the enclosed bytes occupy no columns on screen. Without them, readline miscounts the prompt's width and line editing breaks once the line is longer than the terminal — backspacing over the prompt, wrapping in the wrong place. TLC's cursor-manipulation section (TLC p. 151) explains each code in a clock-drawing prompt, and its table is a good reference for the sequences between those brackets.

### Continuation and debug prompts

`PS2` is the continuation prompt for unfinished input — `>` in an interactive shell, empty here:

```console
$ bash -i -c 'printf "interactive PS2=[%s] PROMPT_COMMAND=[%s]\n" "$PS2" "$PROMPT_COMMAND"' 2>/dev/null
interactive PS2=[> ] PROMPT_COMMAND=[]
```

`PS4` is the trace prefix from lesson 32, and it is the same expansion mechanism:

```console
$ cat t
#!/bin/bash
PS4="+ \$LINENO: "
set -x
x=1
echo $x
$ bash t
+ 4: x=1
+ 5: echo 1
1
```

Line numbers in a trace are worth the two seconds it takes to set `PS4`.

### Saving a prompt

"We can make the prompt permanent by adding it to our .bashrc file." (TLC p. 151) — that is where it belongs — and this image's `.bashrc` shows the whole mechanism in three lines:

```console
$ grep -n 'PS1=' ~/.bashrc
60:    PS1='${debian_chroot:+($debian_chroot)}\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ '
62:    PS1='${debian_chroot:+($debian_chroot)}\u@\h:\w\$ '
69:    PS1="\[\e]0;${debian_chroot:+($debian_chroot)}\u@\h: \w\a\]$PS1"
```

Three lessons in five lines: colour is inside `\[ \]`; a plain fallback is used when colour is unavailable; and line 69 sets the *terminal title* with an OSC escape (`\e]0;…\a`), which is why your window's title bar shows the current directory.

## The interactive shell in depth

### What "interactive" changes

An interactive shell reads `.bashrc` (non-login) or the profile files (login) and enables things a script does not need: prompts, history, aliases, job control, and readline. This image has `.bashrc` and `.profile`, and no `.bash_profile`:

```console
$ ls -la ~/.profile ~/.bash_profile 2>&1 | head -3
ls: cannot access '/home/user/.bash_profile': No such file or directory
-rw-r--r-- 1 user user 807 Jun 15  2026 /home/user/.profile
```

The rule, in one line: **login shells read the profile files; interactive non-login shells read `.bashrc`; scripts read neither** — which is why a script cannot rely on your `PATH` tweaks (lesson 17) and why lesson 24's `#!/bin/bash` scripts must set what they need.

### History

`.bashrc` on this machine sets the parameters:

```console
$ grep -n 'HIST' ~/.bashrc | head -5
13:HISTCONTROL=ignoreboth
16:shopt -s histappend
19:HISTSIZE=1000
20:HISTFILESIZE=2000
$ bash -ic 'echo "HISTSIZE=$HISTSIZE"' 2>/dev/null
HISTSIZE=1000
```

- `HISTSIZE` — how many commands are kept in memory; `HISTFILESIZE` — how many in `~/.bash_history`.
- `histappend` — append to the history file rather than overwriting it, so several shells do not clobber each other.
- `HISTCONTROL=ignoreboth` — do not record duplicated or space-prefixed commands (put a space in front of a command to keep it out of history).

The file itself is real, and its contents are the previous session:

```console
$ head -3 ~/.bash_history
alias ll="ls -l"
type ll
ll /tmp/pg | head -3
$ wc -l < ~/.bash_history
3
```

Two lessons in three lines. History is a *file* — plain text, greppable, and readable by anyone who can read your home directory, which is why lesson 19's permissions on `$HOME` (and never typing a password as an argument) matter. And history is not shared live: each shell keeps its own list and writes it on exit, which is why `histappend` exists.

### Options, aliases, and completion

```console
$ bash -c 'set -o' | head -6
allexport     	off
braceexpand   	on
emacs         	off
errexit       	off
errtrace     	off
functrace     	off
$ bash -c 'shopt' | head -4
autocd        	off
assoc_expand_once	off
cdable_vars   	off
cdspell       	off
```

`set -o` lists the *shell* options (lesson 28's `errexit`, `pipefail`, `nounset` are here), and `shopt` lists the *bash* options. Three of the latter are worth knowing: `cdspell` fixes typos in `cd`; `checkwinsize` (on in this `.bashrc`) keeps the terminal size current; `histappend` was above.

Aliases are text substitution at the start of a command — `alias ll='ls -l'` — and they are why `type` exists: `type -a ls` shows both `/usr/bin/ls` and `/bin/ls` (a symlink), while `type ll` would say "aliased". Lesson 30 warned that aliases do not exist in scripts; this is why.

`set -o vi` switches the *command line editor* to vi bindings:

```console
$ bash -c 'set -o vi; set -o | grep -w vi'
vi            	on
$ bash -c 'set -o | grep -w emacs'
emacs         	off
```

That is the payoff of the first half of this lesson: with `set -o vi` in `.bashrc`, `esc` puts you in command mode on your own command line, and `k`, `/`, `cw`, `dd` edit commands instead of text.

### Command-line editing without arrow keys

HLW's advice is deliberately old-fashioned and still good: "As you play with the shell, notice that you can edit the command line using the left and right arrow keys, as well as page through previous commands using the up and down arrows. This is standard on most Linux systems. However, it's a good idea to forget about the arrow keys and use control key sequences instead. If you learn the ones listed in Table 2-2, you'll find that you're better able to enter text in the many Unix programs that use these standard keystrokes." (HLW PDF p. 39).

| Keystroke | Action |
| --- | --- |
| `ctrl-B` / `ctrl-F` | move left / right |
| `ctrl-A` / `ctrl-E` | start / end of line |
| `ctrl-P` / `ctrl-N` | previous / next command |
| `ctrl-W` | erase previous word |
| `ctrl-U` / `ctrl-K` | erase to start / end of line |
| `ctrl-Y` | paste what was erased |

These are readline's, so they work in `bash`, `python3`, `psql`, `mysql`, `sftp` — every program that links readline or implements it. "To get serious with Unix, you must be able to edit text files without damaging them. Most parts of the system use plaintext configuration files (like the ones in /etc). It's not difficult to edit files, but you will do it so often that you need a powerful tool for the job." (HLW PDF p. 39).

## Why it works

The shell prompt is not the terminal's; it is a string bash expands and writes **to stderr** before each command, which is why a prompt does not get captured when you pipe a command's output and why `\[ \]` exists to tell readline which bytes take no space. Readline is a library inside bash that owns the line you are typing, and its key bindings are configurable (`set -o vi`, `~/.inputrc`).

vi is modal because 1976 terminals had no arrow keys and no mouse: every letter had to be a command, and the mode switch made the whole keyboard into commands. That constraint produced a grammar — operator, count, motion — which is why `d5w` and `3dd` work without any special cases, and why the editor is still worth learning fifty years later.

## Limits and failure modes

- **vi has no undo history across sessions**, and `u` toggles one change; `U` restores the line. `vim`'s multi-level undo is an extension, not vi.
- **`:q` refuses when there are unsaved changes** — which is a feature, and confusing the first time.
- **Pressing `i` "does nothing"** if you are already in insert mode after `esc` in vim-compatible mode; check the mode indicator.
- **`dd` after a botched `p`** deletes the wrong line; `u` is your friend.
- **`PS1` in single quotes** keeps `\u` for bash to expand; in double quotes your shell expands `$`-parts and backslashes may be eaten first.
- **`\w` can be long.** TLC's alternatives include `\W` (basename only) — the practical fix for deep directory trees.
- **Colour codes without `\[ \]`** break line editing once the command exceeds the terminal width.
- **Prompt escapes do nothing in a non-interactive shell** — PS1 is not expanded there, so a script that "sets the prompt" changes nothing visible.
- **History is not private.** It is a file; `HISTIGNORE`/`HISTCONTROL` reduce accidents, not exposure.
- **Aliases do not exist in scripts**, and `\alias` bypasses one when you need the real command.
- **`set -o vi` surprises people** who expect arrow keys and `ctrl-A`; document it in your `.bashrc` comment.
- **No editor in this image** means this lesson's vi half is untested by us; treat it as the book's reference, and verify keystrokes on a machine that has vi.

## Connections

- **Lesson 24**'s editor discussion is why `vi` mattered enough for an appendix.
- **Lesson 27/28**'s `set -e`, `set -x`, `PS4` share the `set -o` machinery shown here.
- **Lesson 32**'s `bash -x` tracing is `PS4` in action.
- **Lesson 26**'s `.bashrc`-sourced functions are the same startup file the prompt lives in.
- **Lesson 17**'s `PATH` and the "scripts do not read `.bashrc`" rule are the same fact from the other side.
- **Lesson 38**'s deploy script would be edited in vi on a real server, and its log read with `less` — which shares vi's keys.

## Check yourself

1. What are the two modes of vi, and which one do you start in?
2. How do you quit without saving, and why does `:q` sometimes refuse?
3. What does `5dd` do, and why does `dG` work with the same `d`?
4. What does `PS1` stand for, and who expands `\u` — bash or the terminal?
5. Why must colour codes be wrapped in `\[` and `\]`?
6. Why did `echo $PS1` differ between a script and an interactive shell?
7. What is `PS2`, and what is `PS4`?
8. Which file does an interactive non-login shell read, and why do scripts not read it?
9. What does `set -o vi` change?

### Answers

1. Command (normal) mode, where keys are commands, and insert mode, where keys are text. vi starts in command mode.
2. `:q!`. Plain `:q` refuses when the buffer has unsaved changes, as a guard against losing work.
3. It deletes five lines, because `d` is an operator taking a count and a motion; `dd` is the line motion, `G` is "to the end of file", so `dG` deletes to the end.
4. "Prompt string 1". Bash expands the backslash escapes when it draws the prompt; the terminal only renders the result (and any escape sequences bash passes through).
5. They are non-printing: bash must know they occupy no columns, or readline miscalculates the line width and line editing breaks on long lines.
6. The non-interactive shell inherited an exported `PS1` from the environment and never read `.bashrc`; the interactive one sourced `.bashrc` and got Debian's coloured default.
7. `PS2` is the continuation prompt for incomplete input (`>`); `PS4` is the trace prefix used by `set -x`.
8. `~/.bashrc`; scripts do not read it because they are not interactive and would otherwise inherit aliases and prompt settings that break them — which is why they must set their own `PATH` and options.
9. The key bindings of the command-line editor: readline switches from emacs bindings to vi bindings, so `esc`, `k`, `/` and `cw` edit the command line.

## Exercises

1. On a machine that has vi, create a file, write three lines, save with `:wq`, reopen, and delete the middle line with `dd` and undo with `u`.
2. In the same file, replace every occurrence of a word with `:%s/old/new/g`, then repeat with `gc` and answer `y` once and `n` once.
3. Open two files with `vi f1 f2`, copy a line from one with `yy`, switch with `:n`, and paste with `p`. Then use `:r` to insert a third file.
4. Copy your prompt (`ps1_old="$PS1"`), try three designs (minimal, time-of-day, coloured), and restore it each time.
5. Make the prompt show the history number and the number of jobs, and prove both change.
6. Set a red prompt with and without `\[ \]`, then type a command longer than the terminal width and describe the difference in line editing.
7. In an interactive shell, edit a long command with `ctrl-A`, `ctrl-E`, `ctrl-W` and `ctrl-Y` only, then repeat the whole thing with `set -o vi` and `esc`/`k`.
8. Read your `~/.bash_history`, find the five commands you repeat most (`sort | uniq -c | sort -rn | head`), and turn the top one into an alias in `.bashrc`.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Three reasons for vi | TLC p. 128 | "In this modern age of graphical editors and easy-to-use text-based editors such as nano, why should we learn vi? There are three good reasons." |
| vi is always there | TLC p. 128 | "vi is almost always available. If we have a system with no graphical interface, such as a remote server or a local system with a broken X configuration, this can be a lifesaver. nano, while increasingly popular, is still not universal. POSIX, a standard for program compatibility on Unix systems, requires that vi be present." |
| vi is fast | TLC p. 128 | "vi is lightweight and fast. For many tasks, it’s easier to bring up vi than it is to find the graphical text editor in the menus and wait for its multiple megabytes to load. In addition, vi is designed for typing speed. As we will see, a skilled vi user never has to lift their fingers from the keyboard while editing." |
| The third reason | TLC p. 128 | "We don’t want other Linux and Unix users to think we are cowards. Okay, maybe two good reasons." |
| Origins | TLC p. 128 | "The first version of vi was written in 1976 by Bill Joy, a University of California at Berkeley student who later went on to cofound Sun Microsystems. vi derives its name from the word “visual,” because it was intended to allow editing on a video terminal with a moving cursor." |
| Modal editing | TLC p. 130 | "The second most important thing to learn about vi (after learning how to exit) is that vi is a modal editor. When vi starts, it begins in command mode. In this mode, almost every key is a command, so if we were to start typing, vi would basically go crazy and make a big mess." |
| Quitting hard | TLC p. 130 | "If, for some reason, vi will not quit (usually because we made a change to a file that has not yet been saved), we can tell vi that we really mean it by adding an exclamation point to the command." |
| Esc twice | TLC p. 130 | "If you get “lost” in vi, try pressing the esc key twice to find your way again." |
| Naming confusion | TLC p. 131 | "If you read the vim documentation, you will notice that (confusingly) command mode is called normal mode and ex commands are called command mode. Beware." |
| Why hjkl | TLC p. 132 | "When vi was originally written, not all video terminals had arrow keys, and skilled typists could use regular keyboard keys to move the cursor without ever having to lift their fingers from the keyboard." |
| Counts | TLC p. 132 | "Many commands in vi can be prefixed with a number, as with the G command listed in Table 12-1. By prefixing a command with a number, we may specify the number of times a command is to be carried out. For example, the command 5j causes vi to move the cursor down five lines." |
| d takes a motion | TLC p. 134 | "the d command is more general purpose. Like x, it may be preceded by a number specifying the number of times the deletion is to be performed. In addition, d is always followed by a movement command that controls the size of the deletion." |
| Cut and yank | TLC p. 135 | "The d command not only deletes text, it also “cuts” text. Each time we use the d command, the deletion is copied into a paste buffer (think clipboard) that we can later recall with the p command to paste the contents of the buffer either before or after the cursor. The y command is used to “yank” (copy) text in much the same way the d command is used to cut text." |
| Repeating a character search | TLC p. 137 | "After performing a character search within a line, the search may be repeated by typing a semicolon." |
| The substitute command | TLC p. 138 | ":%s/Line/line/g" |
| Confirm mode | TLC p. 139 | "Key Action l Perform this substitution and then quit. This is short for “last.”" |
| Switching files needs ! | TLC p. 140 | "While we can move from one file to another, vi enforces a policy that prevents us from switching files if the current file has unsaved changes. To force vi to switch files and abandon your changes, add an exclamation point (!) to the command." |
| Why vi is worth it | TLC p. 143 | "With this basic set of skills, we can now perform most of the text editing needed to maintain a typical Linux system. Learning to use vim on a regular basis will pay off in the long run. Since vi-style editors are so deeply embedded in Unix culture, we will see many other programs that have been influenced by its design. less is a good example of this influence." |
| Prompts are configurable | TLC p. 145 | "Like so many things in Linux, the shell prompt is highly configurable, and while we have pretty much taken it for granted, the prompt is a really useful device once we learn how to control it." |
| PS1 defines the prompt | TLC p. 145 | "Notice that it contains our username, our hostname, and our current working directory, but how did it get that way? Very simply, it turns out. The prompt is defined by an environment variable named PS1 (short for “prompt string 1”). We can view the contents of PS1 with the echo command." |
| Escapes are like chapter 7 | TLC p. 146 | "the rest are a mystery. The astute among us will recognize these as backslash-escaped special characters like those we saw in Chapter 7." |
| Empty prompt | TLC p. 147 | "If we assign nothing to the prompt string, we get nothing. No prompt string at all! The prompt is still there but displays nothing, just as we asked it to do." |
| Terminal sequences | TLC p. 148 | "Most terminal emulator programs respond to certain non-printing character sequences to control such things as character attributes (such as color, bold text, and the dreaded blinking text) and cursor position." |
| Resetting colour | TLC p. 149 | "That works, but notice that all the text that we type after the prompt will also display in red. To fix this, we will add another escape code to the end of the prompt that tells the terminal emulator to return to the previous color." |
| Saving the prompt | TLC p. 151 | "We can make the prompt permanent by adding it to our .bashrc file." |
| Control keys beat arrows | HLW PDF p. 39 | "As you play with the shell, notice that you can edit the command line using the left and right arrow keys, as well as page through previous commands using the up and down arrows. This is standard on most Linux systems. However, it’s a good idea to forget about the arrow keys and use control key sequences instead. If you learn the ones listed in Table 2-2, you’ll find that you’re better able to enter text in the many Unix programs that use these standard keystrokes." |
| Editing matters | HLW PDF p. 39 | "To get serious with Unix, you must be able to edit text files without damaging them. Most parts of the system use plaintext configuration files (like the ones in /etc). It’s not difficult to edit files, but you will do it so often that you need a powerful tool for the job." |
