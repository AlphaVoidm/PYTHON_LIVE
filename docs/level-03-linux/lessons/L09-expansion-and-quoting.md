# Expansion and quoting: what the shell does before the command runs

Everything in this level so far has assumed a quiet fiction: that you type a command and the shell runs it. It does not. Between the enter key and the program there is a pipeline of rewrites, and almost every confusing shell behaviour you will ever hit is one of them firing when you did not expect it.

"Each time we type a command and press the enter key, bash performs several substitutions upon the text before it carries out our command." (TLC p. 61). "With expansion, we enter something, and it is expanded into something else before the shell acts upon it." (TLC p. 61).

The proof is one command. `echo` "is a shell builtin that performs a very simple task. It prints its text arguments on standard output." (TLC p. 62) — so it should print a `*` when you give it one. It does not:

```console
$ ls
Desktop Documents Music Pictures Public Templates Videos ls-output.txt
$ echo *
Desktop Documents Music Pictures Public Templates Videos ls-output.txt
```

"the shell automatically expands any qualifying characters on the command line before the command is carried out, so the echo command never saw the *, only its expanded result." (TLC p. 62). `echo` is not a globbing program. It never saw a glob.

This lesson is that rewrite pipeline, in the order bash applies it, and then the quoting you use to switch parts of it off.

## The order

bash applies expansions in a fixed sequence, and the sequence is the source of most of the surprises. Brace expansion first, then tilde, then parameter/arithmetic/command substitution (all left to right), then word splitting, then pathname expansion, and finally quote removal. Every "why did it do that" below is a consequence of the position of one step relative to another.

Two demonstrations prove the ordering before we go any further. **Brace expansion runs before parameter expansion**, so a range cannot come from a variable:

```console
$ n=5; echo {1..$n}
{1..5}
```

The `$n` became `5`; the braces stayed literal, because bash had already tried and failed to brace-expand when the text still read `{1..$n}`. **Pathname expansion runs after parameter expansion**, so a glob does come out of a variable:

```console
$ x='*'
$ echo $x
Desktop Documents Music Photos Pictures Public Templates Videos alpha1.txt good_filename ls-output.txt two words.txt two_words.txt
$ echo "$x"
*
```

That second pair is worth remembering beyond this lesson: `$x` can turn into a filename list, and quoting stops it. It is the mechanism behind a whole class of shell-scripting security bugs.

## Brace expansion: text, not files

"With it, you can create multiple text strings from a pattern containing braces." (TLC p. 65). Note the wording — brace expansion generates *strings*; it does not look at the filesystem at all. "The brace expression itself may contain either a comma-separated list of strings or a range of integers or single characters." (TLC p. 65), and "The pattern may not contain unquoted whitespace."

```console
$ echo Front-{A,B,C}-Back
Front-A-Back Front-B-Back Front-C-Back
$ echo Number_{1..5}
Number_1 Number_2 Number_3 Number_4 Number_5
$ echo {Z..A}
Z Y X W V U T S R Q P O N M L K J I H G F E D C B A
$ echo a{A{1,2},B{3,4}}b
aA1b aA2b aB3b aB4b
```

"Brace expansions may be nested." (TLC p. 65). "In bash version 4.0 and newer, integers may also be zero-padded like so:" (TLC p. 65) — which matters:

```console
$ echo {01..15}
01 02 03 04 05 06 07 08 09 10 11 12 13 14 15
$ echo {001..15}
001 002 003 004 005 006 007 008 009 010 011 012 013 014 015
```

Both produce the same sequence, but only the second sorts lexically in the same order as numerically — the same fact lesson 8 needed for globs to concatenate split files correctly.

The practical use Shotts gives is directory creation at scale, and the reason is sorting: "This way, the directory names would sort in chronological order." (TLC p. 66). Thirty-six directories in one command:

```console
$ mkdir Photos && cd Photos && mkdir {2007..2009}-{01..12} && ls | wc -l
36
```

## Tilde expansion

"When used at the beginning of a word, it expands into the name of the home directory of the named user or, if no user is named, the home directory of the current user." (TLC p. 63).

```console
$ echo ~
/home/user
$ echo ~root
/root
```

"At the beginning of a word" is the whole rule: `~` in the middle of a path is an ordinary character, and `~` inside quotes is not expanded at all (next section).

## Arithmetic expansion

"The shell allows arithmetic to be performed by expansion. This allows us to use the shell prompt as a calculator." (TLC p. 64) — the form is `$((expression))`.

```console
$ echo $((2 + 2))
4
$ echo $(($((5**2)) * 3))
75
$ echo $(((5**2) * 3))
75
```

"Spaces are not significant in arithmetic expressions, and expressions may be nested." (TLC p. 64) — the two middle commands are the nested and the grouped form of the same expression.

"Arithmetic expansion supports only integers (whole numbers, no decimals) but can perform quite a number of different operations." (TLC p. 64), and "Notice the effect of integer division." (TLC p. 65):

```console
$ echo Five divided by two equals $((5/2))
Five divided by two equals 2
$ echo with $((5%2)) left over.
with 1 left over.
```

The arithmetic is 64-bit and wraps silently, which is a limit worth seeing once:

```console
$ echo $((2**64))
0
$ echo $((10#08))
8
```

`2**64` overflows to zero; `10#08` is how you write a literal with a leading zero without bash reading it as octal. Arithmetic expansion gets its own treatment in lesson 25, where variables and `let`/`((...))` join it.

## Parameter expansion

"Many such chunks, more properly called variables, are available for your examination." (TLC p. 66) — the shell's environment. "To invoke parameter expansion and reveal the contents of USER, you would do this:" (TLC p. 66):

```console
$ echo $USER
user
$ printenv | head -3
SHELL=/bin/bash
PWD=/tmp/ex/w
LOGNAME=user
```

And then the asymmetry that catches everybody the first time: "With parameter expansion, if you misspell the name of a variable, the expansion will still take place but will result in an empty string." (TLC p. 66).

```console
$ echo $SUER
$ printf '[%s]\n' "$SUER"
[]
```

An empty line, exit status 0, no warning. Every other expansion announces a mistake by leaving the text alone; parameter expansion does not. That is why `set -u` exists (lesson 31), and why every script you write should consider it.

The braces are not decoration — they delimit the name:

```console
$ echo ${USER}name
username
$ echo $USERname

```

`$USERname` is a different variable that happens to be unset, so the line is empty. `${USER}name` is the username followed by the literal text.

## Command substitution

"Command substitution allows us to use the output of a command as an expansion." (TLC p. 67) — `$(command)`, and the older backtick form.

```console
$ echo $(ls)
Desktop Documents Music Photos Pictures Public Templates Videos alpha1.txt good_filename ls-output.txt two words.txt two_words.txt
$ ls -l $(command -v cp)
-rwxr-xr-x 1 root root 151152 Sep 20  2022 /usr/bin/cp
$ ls -l `command -v cp`
-rwxr-xr-x 1 root root 151152 Sep 20  2022 /usr/bin/cp
```

"Here we passed the results of which cp as an argument to the ls command, thereby getting the listing of the cp program without having to know its full pathname." (TLC p. 67) — Shotts uses `which cp`; this machine has `which`, and `command -v` is the portable form lesson 6 recommended. Either way the point is the same: the output of one command became *part of the command line*.

It is not limited to simple commands — "In this example, the results of the pipeline became the argument list of the file command." (TLC p. 67) — whole pipelines work:

```console
$ echo $(ls -d /usr/bin/*zip | head -3)
/usr/bin/funzip /usr/bin/gunzip /usr/bin/gzip
```

"[T]here is an alternate syntax for command substitution in older shell programs that is also supported in bash." (TLC p. 67) — the backticks above. Use `$(...)` anyway: it nests, and backticks do not.

One trap. Command substitution strips trailing newlines, and the result is then subject to word splitting, so the *number of arguments* changes depending on whether you quote it — see the next section, where the same `set --` trick measures it.

## Word splitting

"In the first example, word splitting by the shell removed extra whitespace from the echo command's list of arguments." (TLC p. 68). "By default, word splitting looks for the presence of spaces, tabs, and newlines (line feed characters) and treats them as delimiters between words." (TLC p. 69).

```console
$ echo this is a     test
this is a test
$ echo "this is a     test"
this is a     test
```

To see the argument count rather than the output, `set --` puts the words in the positional parameters and `$#` counts them:

```console
$ set -- this is a     test; echo "unquoted args=$#"
unquoted args=4
$ set -- "this is a     test"; echo "quoted args=$#"
quoted args=1
```

"Because they separate the words into different arguments, our example command line contains a command followed by four distinct arguments." (TLC p. 69). Four arguments, and the four spaces between them vanished — not compressed, *used as separators* and then lost.

The same applies to newlines coming out of command substitution, which is why quoting it matters:

```console
$ echo $(printf 'a\nb\nc\n')
a b c
$ echo "$(printf 'a\nb\nc\n')"
a
b
c
$ set -- $(printf 'a\nb\n'); echo "unquoted=$#"
unquoted=2
$ set -- "$(printf 'a\nb\n')"; echo "quoted=$#"
quoted=1
```

Two lines became two arguments. Shotts' version of this with `cal` is the prettiest in the book: "In the first instance, the unquoted command substitution resulted in a command line containing 38 arguments." (TLC p. 69) — and the quoted one, one argument that still contains its spaces and newlines.

And the classic own-goal, from the book: "In the second example, parameter expansion substituted an empty string for the value of $1 because it was an undefined variable." (TLC p. 68)

```console
$ echo The total is $100.00
The total is 00.00
$ echo "The total is \$100.00"
The total is $100.00
```

`$1` is a *positional parameter* here, not "one hundred" — so the shell substituted the empty `$1` and left `00.00`. Prices, and strings like `$PATH` inside prose, need escaping or single quotes.

## Pathname expansion

"The mechanism by which wildcards work is called pathname expansion." (TLC p. 62). This is the glob table from lesson 5, now understood as the second-to-last step rather than a property of `ls`:

```console
$ echo D*
Desktop Documents
$ echo *s
Documents Pictures Templates Videos
$ echo [[:upper:]]*
Desktop Documents Music Pictures Public Templates Videos
$ echo /usr/*/share
/usr/local/share
```

Shotts' last example shows `/usr/kerberos/share /usr/local/share`; this machine has only `local`. The rule is identical, and it is worth noticing how it is identical — the pattern expanded over the real filesystem, and the answer is a fact about this machine, not about the book.

Pathname expansion "also respects this behavior" — hidden files stay hidden from `*` (TLC p. 63) — and the obvious fix is subtly wrong:

```console
$ touch .hidden .config && mkdir .git
$ echo *
Desktop Documents Music Pictures Public Templates Videos ls-output.txt
$ echo .*
.config .git .hidden
$ echo .[!.]*
.config .git .hidden
$ ls -A
.config .git .hidden Desktop Documents Music Pictures Public Templates Videos ls-output.txt
```

"It almost works. However, if we examine the results closely, we will see that the names . and .. will also appear in the results." (TLC p. 63) — on this bash, `.*` did *not* include `.` and `..`, because modern bash excludes them from pathname expansion. The book's warning describes older behaviour; `.[!.]*` is still the pattern that generalises, and "This pattern expands into every filename that begins with only one period followed by any other characters." (TLC p. 63). `ls -A` remains the simple answer.

One more real fact. When nothing matches, bash leaves the pattern alone:

```console
$ echo *.none
*.none
```

That is how you tell "no matches" from "matched a file called literally `*.none`" — and why loops over globs need a guard (lesson 28).

## Quoting, in three levels

"The shell provides a mechanism called quoting to selectively suppress unwanted expansions." (TLC p. 68). Shotts' single demonstration compares all three levels on one line; run here, it behaves as advertised:

```console
$ export HOME=/tmp/ex/home && touch /tmp/ex/home/a.txt   # HOME set only so `~` is visible here
$ echo text ~/*.txt {a,b} $(echo foo) $((2+2)) $USER
text /tmp/ex/home/a.txt a b foo 4 user
$ echo "text ~/*.txt {a,b} $(echo foo) $((2+2)) $USER"
text ~/*.txt {a,b} foo 4 user
$ echo 'text ~/*.txt {a,b} $(echo foo) $((2+2)) $USER'
text ~/*.txt {a,b} $(echo foo) $((2+2)) $USER
```

"As we can see, with each succeeding level of quoting, more and more of the expansions are suppressed." (TLC p. 70).

**Double quotes** suppress some and not others, and the exact list is the thing to memorise: "If we place text inside double quotes, all the special characters used by the shell lose their special meaning and are treated as ordinary characters." — with three exceptions, and the consequence — "This means that word splitting, pathname expansion, tilde expansion, and brace expansion are suppressed; however, parameter expansion, arithmetic expansion, and command substitution are still carried out." (TLC p. 68). The exceptions that survive are `$`, `` ` `` and `\`.

**Single quotes** suppress everything, including `$`, which is why they are the right choice for literal text and for scripts you paste: "If we need to suppress all expansions, we use single quotes." (TLC p. 69).

The practical case is filenames with spaces — "Using double quotes, we can cope with filenames containing embedded spaces." (TLC p. 68):

```console
$ touch "two words.txt"
$ ls -l two words.txt
ls: cannot access 'two': No such file or directory
ls: cannot access 'words.txt': No such file or directory
$ ls -l "two words.txt"
-rw-r--r-- 1 user user 0 Dec 30 15:08 two words.txt
```

Two arguments, two errors, status 2; one argument, one file, status 0. That is word splitting in two lines, and it is why `"$file"` is worth typing every single time.

## Escaping and escape sequences

"To do this, we can precede a character with a backslash, which in this context is called the escape character." (TLC p. 70). It is the tool for escaping exactly one character, inside double quotes or out:

```console
$ echo "The balance for user $USER is: \$5.00"
The balance for user user is: $5.00
$ touch 'bad&filename'; mv bad\&filename good_filename && ls good_filename
good_filename
```

"Note that within single quotes, the backslash loses its special meaning and is treated as an ordinary character." (TLC p. 70) — which is why the `'\''` dance is how you put a single quote inside a single-quoted string:

```console
$ echo 'it'\''s here'
it's here
```

The backslash has a second job: "In addition to its role as the escape character, the backslash is used as part of a notation to represent certain special characters called control codes." (TLC p. 70) — `\t`, `\n`, `\a` and friends, inherited from C. "Adding the -e option to echo will enable interpretation of escape sequences." (TLC p. 71). Since a bell is inaudible in a transcript, here are the bytes:

```console
$ echo -e "Time's up\a" | od -An -c
   T   i   m   e   '   s       u   p  \a  \n
$ printf '%s' $'\a' | od -An -tx1
 07
```

`\a` is byte `07`, the ASCII bell, whether you reach it through `echo -e` or through bash's `$'...'` form. The same check shows `\t` is a real tab, not a backslash and a `t`.

## Why it works

Expansion is a series of passes over the same string, and each pass changes what the next pass sees. The shell is not parsing a language in one go; it is rewriting text, then splitting it, then matching it against the filesystem, then stripping the quotes that protected it. That is why the order matters, why quoting composes the way it does, and why the *same* characters mean different things depending on where they sit in the pipeline of passes.

It is also why the shell's power and the shell's footguns are the same feature. The unquoted `$x` that expands to a list of filenames is a convenience at a prompt and a vulnerability in a script run by root.

Shotts closes the chapter with the strongest claim in the book, and this level's later lessons assume it: "Without a proper understanding of expansion, the shell will always be a source of mystery and confusion, with much of its potential power wasted." (TLC p. 71).

## When to quote, and when not to

Quote by default. `"$var"`, `"$@"`, `"$(cmd)"`, `"$file"`, `"${arr[@]}"` — the habit costs one keystroke and prevents the failure modes above.

Do **not** quote when you *want* splitting or globbing: `for f in *.txt` (Lesson 28), `set -- $list` when the list is genuinely whitespace-separated, or a glob you intend to expand. Do not quote a literal brace range you want expanded: `"{a,b}"` is three characters, `{a,b}` is two words.

And never build a command out of unquoted substitution when the input could contain spaces or `*` — that is where `rm -rf $dir` becomes a story.

## Limits and failure modes

- **Misspelled variables are silently empty** (TLC p. 66). `set -u` turns that into an error.
- **Unquoted expansion re-globs and re-splits.** `$x` containing `*` becomes filenames; containing spaces becomes several arguments. Quote, or use arrays (lesson 26).
- **Arithmetic is integers only, 64-bit, and wraps silently** — `$((2**64))` is `0`.
- **Arithmetic errors abort a non-interactive shell.** `bash -c 'echo $((1/0)); echo after'` prints the division error, never prints `after`, and exits 1 — a footgun in scripts that compute from user input.

  ```console
  $ bash -c 'echo $((1/0)); echo after'; echo "exit=$?"
  bash: line 1: 1/0: division by 0 (error token is "0")
  exit=1
  ```
- **Brace expansion cannot use variables** — the range is fixed before `$n` is substituted.
- **Brace expansion is not pathname expansion.** `{a,b}` needs no matching files and creates nothing; `*` needs the filesystem.
- **Command substitution strips trailing newlines** and loses the command's exit status (capturing it needs a separate assignment).
- **Unmatched globs stay literal** (`*.none`), so a loop over an unmatched glob runs once over the pattern.
- **Quoting is not sanitising.** `"$(cmd)"` is one argument, which is safe, but the *contents* can still be anything — never `eval` them (lesson 31).

## Connections

- **Lesson 5** taught the wildcard table; this lesson explains what is doing the work, and when.
- **Lesson 6** recommended `command -v`; here it appears inside command substitution.
- **Lesson 7** moved descriptors; quoting and expansion change *what the command receives*, before descriptors are even set up.
- **Lesson 10** is `grep`, where quoting decides whether the *shell* or *grep* sees a pattern.
- **Lessons 25–26** build variables and arrays on parameter expansion; **lesson 28** loops over globs; **lesson 31** is `set -u`, `set -e` and why `eval` is dangerous.
- **Lesson 38**'s deploy script quotes every path for exactly the reasons above.

## Check yourself

1. Why did `echo *` print filenames when `echo` only prints its arguments?
2. `n=5; echo {1..$n}` prints `{1..5}`. Which expansion runs first?
3. `x='*'; echo $x` prints filenames; `echo "$x"` prints `*`. Which two expansions does the unquoted version allow that quoting suppresses?
4. `echo The total is $100.00` prints `The total is 00.00`. What is `$1`?
5. What do double quotes suppress, and what do they let through?

### Answers

1. Because pathname expansion ran before `echo` was executed; `echo` received the expanded list of names, never the `*`.
2. Brace expansion — it runs before parameter expansion, so at that point the braces contain `1..$n`, which is not a valid range.
3. Word splitting and pathname expansion (the order is parameter → split → glob). Quoting suppresses both, so the `*` arrives literally.
4. The first positional parameter, unset in an interactive shell, so it expanded to the empty string and left `00.00`.
5. They suppress word splitting, pathname expansion, tilde expansion and brace expansion; they still allow parameter expansion, arithmetic expansion and command substitution (plus `$`, `` ` `` and `\`).

## Exercises

1. Create a directory with two files whose names contain spaces. List it four ways: `ls *`, `ls "*"`, `for f in *`, `for f in "$@"` after `set -- *`. Explain each output in terms of the expansion order.
2. Use brace expansion to create `project/{src,test,doc}/{a,b,c}` in one command. How many directories, and would they exist in the same order without `-p`?
3. Build a pipeline whose output you stored in a variable, then print it quoted and unquoted, and count arguments with `set --`. Which one breaks if a line contains a space?
4. Write a command that prints the current user's home directory and the length of the username using one arithmetic expansion and one parameter expansion.
5. Predict, then verify: `a=1 b='2 3'; echo $((b))`, `echo "$b"`, `echo $((a+1))`. Which of these would you trust in a script that read `b` from a file?

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| The shell substitutes before running | TLC p. 61 | "Each time we type a command and press the enter key, bash performs several substitutions upon the text before it carries out our command." |
| Expansion happens before the shell acts | TLC p. 61 | "With expansion, we enter something, and it is expanded into something else before the shell acts upon it." |
| `echo` prints its arguments | TLC p. 62 | "echo is a shell builtin that performs a very simple task. It prints its text arguments on standard output." |
| `echo` never saw the `*` | TLC p. 62 | "the shell automatically expands any qualifying characters on the command line before the command is carried out, so the echo command never saw the \*, only its expanded result." |
| Wildcards work by pathname expansion | TLC p. 62 | "The mechanism by which wildcards work is called pathname expansion." |
| Pathname expansion respects hidden files | TLC p. 63 | "Pathname expansion also respects this behavior." |
| `.*` can match `.` and `..` | TLC p. 63 | "It almost works. However, if we examine the results closely, we will see that the names . and .. will also appear in the results." |
| `.[!.]*` is the single-dot pattern | TLC p. 63 | "This pattern expands into every filename that begins with only one period followed by any other characters." |
| Tilde expands to a home directory | TLC p. 63 | "When used at the beginning of a word, it expands into the name of the home directory of the named user or, if no user is named, the home directory of the current user." |
| Arithmetic expansion is a calculator | TLC p. 64 | "The shell allows arithmetic to be performed by expansion. This allows us to use the shell prompt as a calculator." |
| Arithmetic is integer-only | TLC p. 64 | "Arithmetic expansion supports only integers (whole numbers, no decimals) but can perform quite a number of different operations." |
| Spaces are insignificant and expressions nest | TLC p. 64 | "Spaces are not significant in arithmetic expressions, and expressions may be nested." |
| Integer division truncates | TLC p. 65 | "Notice the effect of integer division." |
| Brace expansion makes strings | TLC p. 65 | "With it, you can create multiple text strings from a pattern containing braces." |
| Braces hold a list or a range | TLC p. 65 | "The brace expression itself may contain either a comma-separated list of strings or a range of integers or single characters." |
| Braces forbid unquoted whitespace | TLC p. 65 | "The pattern may not contain unquoted whitespace." |
| Ranges can be zero-padded | TLC p. 65 | "In bash version 4.0 and newer, integers may also be zero-padded like so:" |
| Brace expansions nest | TLC p. 65 | "Brace expansions may be nested." |
| Zero-padded names sort chronologically | TLC p. 66 | "This way, the directory names would sort in chronological order." |
| Variables are named chunks of data | TLC p. 66 | "Many such chunks, more properly called variables, are available for your examination." |
| `$USER` reveals the variable | TLC p. 66 | "To invoke parameter expansion and reveal the contents of USER, you would do this:" |
| Misspelled variables expand to empty | TLC p. 66 | "With parameter expansion, if you misspell the name of a variable, the expansion will still take place but will result in an empty string." |
| Command substitution reuses command output | TLC p. 67 | "Command substitution allows us to use the output of a command as an expansion." |
| Substitution can build an argument from another command | TLC p. 67 | "Here we passed the results of which cp as an argument to the ls command, thereby getting the listing of the cp program without having to know its full pathname." |
| A pipeline's output can become an argument list | TLC p. 67 | "In this example, the results of the pipeline became the argument list of the file command." |
| Backticks are the older substitution syntax | TLC p. 67 | "There is an alternate syntax for command substitution in older shell programs that is also supported in bash." |
| Splitting removes extra whitespace | TLC p. 68 | "In the first example, word splitting by the shell removed extra whitespace from the echo command's list of arguments." |
| Quoting suppresses chosen expansions | TLC p. 68 | "The shell provides a mechanism called quoting to selectively suppress unwanted expansions." |
| Double quotes make special characters ordinary | TLC p. 68 | "If we place text inside double quotes, all the special characters used by the shell lose their special meaning and are treated as ordinary characters." |
| Exactly which expansions survive double quotes | TLC p. 68 | "This means that word splitting, pathname expansion, tilde expansion, and brace expansion are suppressed; however, parameter expansion, arithmetic expansion, and command substitution are still carried out." |
| Double quotes handle spaces in filenames | TLC p. 68 | "Using double quotes, we can cope with filenames containing embedded spaces." |
| Splitting treats space, tab and newline as delimiters | TLC p. 69 | "By default, word splitting looks for the presence of spaces, tabs, and newlines (line feed characters) and treats them as delimiters between words." |
| Splitting produces distinct arguments | TLC p. 69 | "Because they separate the words into different arguments, our example command line contains a command followed by four distinct arguments." |
| Unquoted `$1` swallowed the price | TLC p. 68 | "In the second example, parameter expansion substituted an empty string for the value of $1 because it was an undefined variable." |
| Unquoted substitution made 38 arguments | TLC p. 69 | "In the first instance, the unquoted command substitution resulted in a command line containing 38 arguments." |
| Single quotes suppress everything | TLC p. 69 | "If we need to suppress all expansions, we use single quotes." |
| More quoting suppresses more | TLC p. 70 | "As we can see, with each succeeding level of quoting, more and more of the expansions are suppressed." |
| Backslash escapes one character | TLC p. 70 | "To do this, we can precede a character with a backslash, which in this context is called the escape character." |
| Backslash is literal inside single quotes | TLC p. 70 | "Note that within single quotes, the backslash loses its special meaning and is treated as an ordinary character." |
| Backslash also names control codes | TLC p. 70 | "In addition to its role as the escape character, the backslash is used as part of a notation to represent certain special characters called control codes." |
| `echo -e` interprets escapes | TLC p. 71 | "Adding the -e option to echo will enable interpretation of escape sequences." |
| Expansion mastery is not optional | TLC p. 71 | "Without a proper understanding of expansion, the shell will always be a source of mystery and confusion, with much of its potential power wasted." |
