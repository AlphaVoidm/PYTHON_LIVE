# Conditionals: exit status, test, and case

Every `if` in the shell is a question about an exit status. Once that is clear, the syntax stops looking arbitrary: `if` runs a command, looks at `$?`, and branches. This lesson covers that mechanism, the two test commands that produce statuses, the arithmetic form, and the string-matching `case` that replaces a ladder of `elif`s.

## If, then, fi

TLC's opening example is the smallest possible branch:

```console
$ x=5
$ if [ "$x" -eq 5 ]; then echo "equals 5"; else echo "does not equal 5"; fi
equals 5
$ x=0
$ if [ "$x" -eq 5 ]; then echo "equals 5"; else echo "does not equal 5"; fi
does not equal 5
```

The syntax, brackets and all:

```bash
if commands; then
      commands
[elif commands; then
      commands...]
[else
      commands]
fi
```

"where commands is a list of commands. This is a little confusing at first glance. But before we can clear this up, we have to look at how the shell evaluates the success or failure of a command." (TLC p. 350). That is the key sentence in the chapter: the thing between `if` and `then` is not an expression, it is a **command list**, and what the shell cares about is its exit status.

## Exit status

"By convention, a value of zero indicates success and any other value indicates failure." (TLC p. 351):

```console
$ ls -d /usr/bin > /dev/null; echo $?
0
$ ls -d /bin/usr 2>/dev/null; echo $?
2
$ true;  echo $?
0
$ false; echo $?
1
```

"Some commands use different exit status values to provide diagnostics for errors, while many commands simply exit with a value of 1 when they fail." (TLC p. 351) — and "However, a zero always indicates success." (TLC p. 351). Here `ls` used 2, the same divergence from the book's examples that lesson 25 found.

`true` and `false` are the degenerate cases: "The shell provides two extremely simple builtin commands that do nothing except terminate with either a 0 or 1 exit status." (TLC p. 351). They exist to be *statuses* — `while true; do` is a loop that only `break` can end.

HLW states the whole mechanism as four steps, and it is worth memorising verbatim because every shell script depends on it:

1. "The shell runs the command after the if keyword and collects the exit code of that command." (HLW PDF p. 333)
2. "If the exit code is 0, the shell executes the commands that follow the then keyword, stopping when it reaches an else or fi keyword." (HLW PDF p. 333)
3. "If the exit code is not 0 and there is an else clause, the shell runs the commands after the else keyword." (HLW PDF p. 333)
4. "The conditional ends at fi." (HLW PDF p. 333)

And the sentence that explains the strange punctuation: "The words if, then, else, and fi in the preceding script are shell keywords; everything else is a command." (HLW PDF p. 333). Because `then` must be a separate *word*, "if you want to put the then keyword on the same line, you need a semicolon (;) after the test command. If you skip the semicolon, the shell passes then as a parameter to the test command." (HLW PDF p. 334). Demonstrated:

```console
$ cat nosemi
if [ -f /etc/passwd ] then echo yes fi
$ bash nosemi
nosemi: line 2: syntax error: unexpected end of file
```

The shell consumed `then` as an argument to `[`, then went looking for a `then` keyword that never came, hit end of file, and reported the only thing it could.

## test and [

"By far, the command used most frequently with if is test." (TLC p. 352). It has two spellings:

```console
$ test -f /etc/passwd; echo "test:$?"
test:0
$ [ -f /etc/passwd ];  echo "[:$?"
[:0
$ [ -d /etc/passwd ];  echo "dirname:$?"
dirname:1
```

"It is interesting to note that both test and [ are actually commands. In bash they are builtins, but they also exist as programs in /usr/bin for use with other shells." (TLC p. 352) — "The expression is actually just its arguments with the [ command requiring that the ] character be provided as its final argument." (TLC p. 352). Check:

```console
$ type -a '['
[ is a shell builtin
[ is /usr/bin/[
[ is /bin/[
$ ls -i /usr/bin/[ /usr/bin/test
 989 /usr/bin/[
1198 /usr/bin/test
```

HLW says "careful examination of [ and test should reveal that they share an inode, or that one is a symbolic link to the other." (HLW PDF p. 333) — on this Debian they are **two separate binaries** with different inodes, which is a reminder that "same behaviour" and "same file" are different claims. The *builtin* is what actually runs in bash regardless.

Because `[` is a command, its arguments are subject to lesson 25's expansion rules, and that produces the classic error:

```console
$ [ $1 = hi ]
/bin/bash: line 6: [: =: unary operator expected
$ [ = hi ]
/bin/bash: line 6: [: =: unary operator expected
```

"$1 could be empty, because the user might not enter a parameter. Without a parameter, the test reads [ = hi ], and the [ command aborts with an error." (HLW PDF p. 333) — the fix is quoting: `[ "$1" = hi ]`. This is HLW's §11.5.1 "getting around empty parameter lists", and it is the single most common bug in hand-written shell tests. Quoting makes the empty string an empty *argument* rather than no argument at all.

## The three families of test

### Files

The most useful tests in shell scripting, because "shell scripts are well suited to operations on entire files" (HLW PDF p. 335). TLC's script, run here:

```console
$ ./test-file
/home/user/.bashrc is a regular file.
/home/user/.bashrc is readable.
/home/user/.bashrc is writable.
```

Note what is *absent*: not a directory, not executable — both true statements the script silently declined to print. The operators that matter:

| Test | True when | Note |
| --- | --- | --- |
| `-e` | exists | any type |
| `-f` | regular file | follows symlinks |
| `-d` | directory | |
| `-h` | symlink | the one that does **not** follow |
| `-s` | size > 0 | |
| `-r` `-w` `-x` | permission for the effective user | |
| `-u` `-g` `-k` | setuid / setgid / sticky | HLW's Table 11-2 |
| `-b` `-c` `-p` `-S` | device, pipe, socket types | |
| `f1 -nt f2` / `-ot` | newer / older | mtime comparison |
| `f1 -ef f2` | same inode and device | hard links |

The symlink behaviour is worth seeing, because it is the classic surprise:

```console
$ ln -sf /etc/passwd link
$ [ -f link ] && echo "-f follows symlink"
-f follows symlink
$ [ -h link ] && echo "-h sees the link"
-h sees the link
```

"The test command follows symbolic links (except for the -h test)." (HLW PDF p. 337). Here `-f` and `-h` are both true for the same path, which is not a contradiction — one asks about the target, the other about the link.

And the binary tests, on real files:

```console
$ touch a.f; sleep 0.05; touch b.f
$ [ b.f -nt a.f ] && echo "b newer than a"
b newer than a
$ ln -f a.f hard.f; [ a.f -ef hard.f ] && echo "hardlink -ef"
hardlink -ef
```

`-nt` compares mtimes (which is why the `sleep` is there — files created in the same clock tick do not reliably order), and `-ef` is lesson 19's inode-plus-device identity test.

### Strings

| Test | True when |
| --- | --- |
| `-z s` | length is zero |
| `-n s` | length is greater than zero |
| `s1 = s2` / `==` | equal |
| `s1 != s2` | not equal |
| `s1 < s2` | sorts before |
| `s1 > s2` | sorts after |

```console
$ [ -z "" ]; echo "z:$?"
z:0
$ [ -n "" ]; echo "n:$?"
n:1
```

The warning attached to `<` and `>` is not decorative: "The > and < expression operators must be quoted (or escaped with a backslash) when used with test. If they are not, they will be interpreted by the shell as redirection operators, with potentially destructive results." (TLC p. 355). `[ "$a" > "$b" ]` inside a script **creates a file named `$b`** instead of comparing. That is a data-loss bug, and it is why nobody uses `<` with `test`; they use `[[ ]]` or `case`.

### Integers, and the = vs -eq trap

"It's important to recognize that the equal sign (=) looks for string equality, not numeric equality." (HLW PDF p. 338):

```console
$ [ 1 = 1 ];   echo "1=1:$?"
1=1:0
$ [ 01 = 1 ];  echo "01=1:$?"
01=1:1
$ [ 01 -eq 1 ]; echo "01 -eq 1:$?"
01 -eq 1:0
```

"Therefore, [ 1 = 1 ] returns 0 (true), but [ 01 = 1 ] returns false. When working with numbers, use -eq instead of the equal sign: [ 01 -eq 1 ] returns true." (HLW PDF p. 338). The numeric operators are `-eq`, `-ne`, `-lt`, `-gt`, `-le`, `-ge`.

## `[[ ]]`: the better test

"Modern versions of bash include a compound command that acts as an enhanced replacement for test." (TLC p. 357): `[[ expression ]]`. "The [[ ]] command is similar to test (it supports all of its expressions) but adds an important new string expression" (TLC p. 357) — `string1 =~ regex`, extended regular expressions:

```console
$ INT=-5;  [[ "$INT" =~ ^-?[0-9]+$ ]] && echo "matches int"
matches int
$ INT=abc; [[ "$INT" =~ ^-?[0-9]+$ ]] || echo "not int"
not int
$ INT=12x; [[ "$INT" =~ ^-?[0-9]+$ ]] || echo "12x rejected"
12x rejected
```

"That opens up a lot of possibilities for performing such tasks as data validation." (TLC p. 357) — indeed: `12x` is rejected by the full-string anchor, which a `[ ]` test could not do at all.

`==` also does glob matching inside `[[ ]]`: "Another added feature of [[ ]] is that the == operator supports pattern matching the same way pathname expansion does." (TLC p. 358):

```console
$ FILE=foo.bar; if [[ $FILE == foo.* ]]; then echo "$FILE matches pattern 'foo.*'"; fi
foo.bar matches pattern 'foo.*'
```

The rest of the case for `[[ ]]`: no word splitting or globbing inside it (so `"$var"` quoting is unnecessary, though harmless), and `<`/`>` are comparison operators rather than redirections. "test is traditional (and part of the POSIX specification for standard shells, which are often used for system startup scripts), whereas [[ ]] is specific to bash" (TLC p. 361) — and TLC's verdict: "[[ ]] is clearly more useful and is easier to code, so it is preferred for modern scripts." (TLC p. 361).

## `(( ))`: arithmetic truth

"bash also provides the (( )) compound command, which is useful for operating on integers." (TLC p. 358). "An arithmetic truth test results in true if the result of the arithmetic evaluation is non-zero." (TLC p. 358):

```console
$ if ((1)); then echo "It is true."; fi
It is true.
$ if ((0)); then echo "It is true."; fi
$
$ INT=7; ((INT == 0)) && echo zero || { ((INT < 0)) && echo negative || echo positive; }
positive
$ ((INT % 2 == 0)) && echo even || echo odd
odd
```

"Notice that we use less-than and greater-than signs and that == is used to test for equivalence." (TLC p. 359) — and "because the compound command (( )) is part of the shell syntax rather than an ordinary command and it deals only with integers, it is able to recognize variables by name and does not require expansion to be performed." (TLC p. 359). That is why `((INT < 0))` works without a `$` and cannot be mangled by an empty variable.

## Combining and negating

| Operation | `test` | `[[ ]]` and `(( ))` |
| --- | --- | --- |
| AND | `-a` | `&&` |
| OR | `-o` | `\|\|` |
| NOT | `!` | `!` |

(TLC p. 359.) Both spellings, verified:

```console
$ [ 50 -ge 1 -a 50 -le 100 ] && echo "in range (-a)"
in range (-a)
$ [[ 50 -ge 1 && 50 -le 100 ]] && echo "in range (&&)"
in range (&&)
$ [[ ! (50 -ge 1 && 50 -le 100) ]] && echo outside || echo "inside (negation with parens)"
inside (negation with parens)
```

"We also include parentheses around the expression, for grouping. If these were not included, the negation would only apply to the first expression" (TLC p. 360) — the parenthesised form is the difference between "not (in range)" and "(not in range) and in range".

## `&&` and `||` as whole conditionals

Two one-line forms replace many `if`s. "The && construct works like this: command1 && command2" (HLW PDF p. 334) — "the shell runs command1, and if the exit code is 0, the shell also runs command2. The || construct is similar; if the command before a || returns a nonzero exit code, the shell runs the second command." (HLW PDF p. 335).

```console
$ mkdir temp && cd temp && echo "in $(pwd)"
in /tmp/s27/temp
$ [[ -d temp ]] || mkdir temp
```

TLC's version: "mkdir temp && cd temp … This will create a directory named temp, and if it succeeds, the current working directory will be changed to temp. The second command is attempted only if the mkdir command is successful." (TLC p. 362), and "[[ -d temp ]] || mkdir temp" is "a command like this" (TLC p. 362). For guards inside scripts, `[ -d temp ] || exit 1`:

```console
$ ./guard            # temp exists
reached
$ rmdir temp; ./guard
$ echo $?
1
```

"If the script requires the directory temp and it does not exist, then the script will terminate with an exit status of 1." (TLC p. 362). That one line is the difference between a script that fails and a script that keeps going with a missing prerequisite.

A warning with long experience behind it: `&&` and `||` do not group the way `if`/`else` does. `a && b || c` runs `c` when *either* `a` **or** `b` fails, which is not "if a then b else c". Use the keywords when you mean the keywords.

## Other commands as conditions

Anything that returns a status is a legitimate condition — "The stuff following if is always a command." (HLW PDF p. 334), so grep qualifies:

```console
$ if grep -q daemon /etc/passwd; then echo "The daemon user is in the passwd file."; else echo "There is a big problem."; fi
The daemon user is in the passwd file.
```

`grep -q` is the specific idiom: quiet, no output, status only. Combine with lesson 25's caveat that grep's 1 means "no match", not "error" — perfect for `if`, dangerous under `set -e`.

`elif` chains tests without nesting: "There is also an elif keyword that lets you string if conditionals together" (HLW PDF p. 334), with the book's own advice "But don't get too carried away with elif" (HLW PDF p. 334):

```console
$ ./ifelif hi x   → The first argument was "hi"
$ ./ifelif a bye  → The second argument was "bye"
$ ./ifelif a b    → Neither matched-- They were "a" and "b"
```

## `case`

"case keyword forms another conditional construct that is exceptionally useful for matching strings." (HLW PDF p. 339) — and crucially, "The case conditional does not execute any test commands and therefore does not evaluate exit codes." (HLW PDF p. 339).

```sh
case $1 in
    bye)        echo Fine, bye. ;;
    hi|hello)   echo Nice to see you. ;;
    what*)      echo Whatever. ;;
    *)          echo 'Huh?' ;;
esac
```

```console
$ ./case.sh bye        → Fine, bye.
$ ./case.sh hi         → Nice to see you.
$ ./case.sh hello      → Nice to see you.
$ ./case.sh "what now" → Whatever.
$ ./case.sh nope       → Huh?
```

"you can match a single string … or multiple strings with | (hi|hello returns true if $1 equals hi or hello), or you can use the * or ? patterns (what*)" (HLW PDF p. 339), and "To make a default case that catches all possible values other than the case values specified, use a single * as shown by the final case". The one footgun: "Each case must end with a double semicolon (;;) or you risk a syntax error." (HLW PDF p. 340).

`case` is the right tool for option parsing, file-extension dispatch and the systemd-unit-style dispatch tables of lesson 21. When you have three or more `elif` comparisons against the *same* string, `case` is shorter and clearer.

## Why it works

`if` is not a language construct that evaluates truth. It is a keyword that runs a command list and reads `$?`. Everything else follows: `[` is a command because it must produce a status; `[[ ]]` and `(( ))` are *syntax* because bash wanted operators that could not be mangled by word splitting and globbing; `&&`/`||` are just "run the next command conditionally on the previous status", which is why they work anywhere, not only after `if`; and `case` skips statuses entirely because it does pattern matching rather than command execution.

That is also why the portability story is what it is: `[` exists everywhere because it is a program; `[[ ]]` is bash syntax and is not available in `sh` (dash), which is what `/bin/sh` is here (lesson 24).

## When to use what

| Situation | Use |
| --- | --- |
| Test a file | `[[ -f "$f" ]]` |
| Test emptiness of a variable | `[[ -z "$v" ]]` |
| Compare numbers | `((n > 5))` |
| Compare strings | `[[ "$a" == "$b" ]]` |
| Validate input against a pattern | `[[ "$v" =~ regex ]]` |
| Dispatch on one string | `case` |
| Two or three mutually exclusive branches | `if`/`elif` |
| Guard a script's prerequisites | `[ -d dir ] || exit 1` |
| Run B only if A succeeded | `A && B` |
| Portable POSIX test | `[ ... ]` (and even then, careful) |

## Limits and failure modes

- **Unquoted `$var` in `[ ]`** → `unary operator expected` when empty. Quote it, or use `[[ ]]`.
- **`=` compares strings, `-eq` compares numbers**: `[ 01 = 1 ]` is false, `[ 01 -eq 1 ]` is true.
- **`>` and `<` with `[ ]`** redirect instead of comparing — `[ "$a" > "$b" ]` creates a file.
- **`then` needs a `;` or a newline** or it becomes an argument to the test.
- **`case` needs `;;`** on every branch.
- **`&&` before `||` is not if/else**; use keywords for three-way logic.
- **`[[ ]]` regexes are unquoted on the right-hand side**: quoting `"^-?[0-9]+$"` makes it a literal string match.
- **`(( ))` returns nonzero for zero results** — `((count))` fails when `count` is 0, which surprises loop writers.
- **`test` follows symlinks** except `-h`; `-e` on a dangling link is false.
- **`set -e` plus a grep in a condition** is safe, but `set -e` plus grep *outside* a condition exits the script on "no match".

## Connections

- **Lesson 25**'s `$?`, quoting and `1>&2` are the raw materials; this lesson is their first real use.
- **Lesson 24**'s shebang decides whether `[[ ]]` exists at all.
- **Lesson 19**'s inodes make `-ef` meaningful; **lesson 12**'s permission bits are what `-r`/`-w`/`-x` ask about.
- **Lesson 21**'s `ConditionCapability=`/`ConditionPathExists=` are systemd's own versions of these tests, evaluated at unit start.
- **Lesson 28** loops these conditionals; **lesson 38**'s deploy script is one long chain of them.

## Check yourself

1. What exactly does `if` evaluate — an expression, or something else?
2. Why is `[` a program and `[[` not?
3. `[ $1 = hi ]` fails when `$1` is empty. Explain both the error and the fix.
4. `[ 01 = 1 ]` is false but `[ 01 -eq 1 ]` is true. What does that tell you about the operators?
5. Why must `;` precede `then` on one line?
6. What does `case` do that `[[ =~ ]]` cannot, and vice versa?
7. What is dangerous about `[ "$a" > "$b" ]`?

### Answers

1. A command list. The shell runs it, takes the exit status, and branches on zero versus nonzero. `if` never sees "true"; it sees `$?`.
2. `[` must exist for shells that have no such syntax, so it exists as a program (`/usr/bin/[`). `[[` is bash syntax, parsed by the shell itself, which is why it can have operators that survive word splitting and globbing.
3. With `$1` empty and unquoted, the command becomes `[ = hi ]` — three words where the `[` command expects an operator and an operand, hence "unary operator expected". Quoting gives `[ "" = hi ]`, a well-formed comparison.
4. `=` is string comparison (leading zero matters); `-eq` converts to integers and compares numerically.
5. `then` must be recognised as a keyword, i.e. its own word. Without `;` the shell treats it as another argument to the test command, and the `if` never gets its `then`.
6. `case` matches against glob patterns and dispatches to different blocks cheaply (no subprocess, no status), and it reads well for many alternatives. `[[ =~ ]]` does ERE matching on a single condition without branching — the right tool for validation, not for dispatch.
7. The shell performs redirection first: it creates/truncates a file named after the value of `$b` and runs `[ "$a" ]` with no comparison at all. Silent data loss.

## Exercises

1. Write an `if` that tests for a file and prints a message either way. Run it three times: with an existing file, a missing file, and a directory.
2. Reproduce the `[ $1 = hi ]` failure and fix it two ways (quoting, and `[[ ]]`). Which one also fixes the "too many arguments" variant?
3. Build a script that validates an argument as an integer, a float, or neither, using `[[ =~ ]]`. Feed it `-5`, `12x`, `3.14`, and the empty string.
4. Compare `[ 1 < 2 ]` and `[[ 1 < 2 ]]` inside a scratch directory. Check `ls` afterwards and explain the difference.
5. Write a `case` script that acknowledges `start`, `stop`, `restart`, anything starting with `re`, and rejects everything else. Test each branch, including a missing argument.
6. Rewrite a three-branch `elif` chain as `case` and back. Which is clearer, and at what number of branches does it flip?
7. Add a prerequisite guard to a script you already have: `[[ -d "$dir" ]] || { echo "$0: missing $dir" >&2; exit 1; }`. Check the exit status.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| The if syntax | TLC p. 350 | "where commands is a list of commands. This is a little confusing at first glance. But before we can clear this up, we have to look at how the shell evaluates the success or failure of a command." |
| Zero means success | TLC p. 351 | "By convention, a value of zero indicates success and any other value indicates failure." |
| Exit codes vary | TLC p. 351 | "Some commands use different exit status values to provide diagnostics for errors, while many commands simply exit with a value of 1 when they fail." |
| Zero is always success | TLC p. 351 | "However, a zero always indicates success." |
| true and false | TLC p. 351 | "The shell provides two extremely simple builtin commands that do nothing except terminate with either a 0 or 1 exit status." |
| test is the usual partner | TLC p. 352 | "By far, the command used most frequently with if is test." |
| Both are commands | TLC p. 352 | "It is interesting to note that both test and [ are actually commands. In bash they are builtins, but they also exist as programs in /usr/bin for use with other shells." |
| ] is the last argument | TLC p. 352 | "The expression is actually just its arguments with the [ command requiring that the ] character be provided as its final argument." |
| > and < must be quoted | TLC p. 355 | "The > and < expression operators must be quoted (or escaped with a backslash) when used with test. If they are not, they will be interpreted by the shell as redirection operators, with potentially destructive results." |
| [[ ]] is the modern test | TLC p. 357 | "Modern versions of bash include a compound command that acts as an enhanced replacement for test." |
| =~ is the new operator | TLC p. 357 | "The [[ ]] command is similar to test (it supports all of its expressions) but adds an important new string expression." |
| Validation possibilities | TLC p. 357 | "This opens up a lot of possibilities for performing such tasks as data validation." |
| == does glob matching | TLC p. 358 | "Another added feature of [[ ]] is that the == operator supports pattern matching the same way pathname expansion does." |
| (( )) is for integers | TLC p. 358 | "bash also provides the (( )) compound command, which is useful for operating on integers." |
| Arithmetic truth | TLC p. 358 | "An arithmetic truth test results in true if the result of the arithmetic evaluation is non-zero." |
| Natural integer syntax | TLC p. 359 | "Notice that we use less-than and greater-than signs and that == is used to test for equivalence." |
| No expansion needed | TLC p. 359 | "because the compound command (( )) is part of the shell syntax rather than an ordinary command and it deals only with integers, it is able to recognize variables by name and does not require expansion to be performed." |
| Grouping with parens | TLC p. 360 | "We also include parentheses around the expression, for grouping. If these were not included, the negation would only apply to the first expression" |
| test is traditional | TLC p. 361 | "test is traditional (and part of the POSIX specification for standard shells, which are often used for system startup scripts), whereas [[ ]] is specific to bash" |
| [[ ]] is preferred | TLC p. 361 | "[[ ]] is clearly more useful and is easier to code, so it is preferred for modern scripts." |
| && chains directories | TLC p. 362 | "This will create a directory named temp, and if it succeeds, the current working directory will be changed to temp. The second command is attempted only if the mkdir command is successful." |
| || for guards | TLC p. 362 | "If the script requires the directory temp and it does not exist, then the script will terminate with an exit status of 1." |
| Keywords versus commands | HLW PDF p. 333 | "The words if, then, else, and fi in the preceding script are shell keywords; everything else is a command." |
| Step 1 of if | HLW PDF p. 333 | "The shell runs the command after the if keyword and collects the exit code of that command." |
| Step 2 of if | HLW PDF p. 333 | "If the exit code is 0, the shell executes the commands that follow the then keyword, stopping when it reaches an else or fi keyword." |
| Step 3 of if | HLW PDF p. 333 | "If the exit code is not 0 and there is an else clause, the shell runs the commands after the else keyword." |
| Step 4 of if | HLW PDF p. 333 | "The conditional ends at fi." |
| Empty parameter problem | HLW PDF p. 333 | "$1 could be empty, because the user might not enter a parameter. Without a parameter, the test reads [ = hi ], and the [ command aborts with an error." |
| Same inode claim | HLW PDF p. 333 | "careful examination of [ and test should reveal that they share an inode, or that one is a symbolic link to the other." |
| Semicolon before then | HLW PDF p. 334 | "if you want to put the then keyword on the same line, you need a semicolon (;) after the test command. If you skip the semicolon, the shell passes then as a parameter to the test command." |
| Anything is a condition | HLW PDF p. 334 | "The stuff following if is always a command." |
| elif exists | HLW PDF p. 334 | "There is also an elif keyword that lets you string if conditionals together" |
| elif caution | HLW PDF p. 334 | "But don’t get too carried away with elif" |
| && semantics | HLW PDF p. 334 | "The && construct works like this: command1 && command2" |
| && and || run conditionally | HLW PDF p. 335 | "Here, the shell runs command1, and if the exit code is 0, the shell also runs command2. The || construct is similar; if the command before a || returns a nonzero exit code, the shell runs the second command." |
| Files suit scripts | HLW PDF p. 335 | "shell scripts are well suited to operations on entire files" |
| test follows symlinks | HLW PDF p. 337 | "The test command follows symbolic links (except for the -h test)." |
| = is string equality | HLW PDF p. 338 | "It’s important to recognize that the equal sign (=) looks for string equality, not numeric equality." |
| -eq for numbers | HLW PDF p. 338 | "Therefore, [ 1 = 1 ] returns 0 (true), but [ 01 = 1 ] returns false. When working with numbers, use -eq instead of the equal sign: [ 01 -eq 1 ] returns true." |
| case matches strings | HLW PDF p. 339 | "case keyword forms another conditional construct that is exceptionally useful for matching strings." |
| case ignores exit codes | HLW PDF p. 339 | "The case conditional does not execute any test commands and therefore does not evaluate exit codes." |
| case patterns | HLW PDF p. 339 | "you can match a single string" |
| case default | HLW PDF p. 339 | "To make a default case that catches all possible values other than the case values specified, use a single * as shown by the final case" |
| ;; required | HLW PDF p. 340 | "Each case must end with a double semicolon (;;) or you risk a syntax error." |
