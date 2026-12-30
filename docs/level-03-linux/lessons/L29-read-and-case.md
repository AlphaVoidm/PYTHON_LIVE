# Reading input: `read` and `case`

Two commands that turn a script from something you configure by editing into something you talk to: `read`, which fills variables from a line of input, and `case`, which dispatches on the result. Both are small. Both have a trap that costs people an afternoon.

## `read`

"The read builtin command is used to read a single line of standard input. This command can be used to read keyboard input or, when redirection is employed, a line of data from a file." (TLC p. 364):

```
read [-options] [variable...]
```

"where options is one or more of the available options listed later in Table 28-1 and variable is the name of one or more variables used to hold the input value. If no variable name is supplied, the shell variable REPLY contains the line of data." (TLC p. 364).

### Splitting the line

The behaviour with several variables and the wrong number of words is the part worth memorising, and it is testable in one line each:

```console
$ printf 'a b c\n' | { read var1 var2 var3 var4 var5; echo "v1=[$var1] v5=[$var5]"; }
v1=[a] v5=[]
$ printf 'a b c d e f g\n' | { read var1 var2 var3 var4 var5; echo "v4=[$var4] v5=[$var5]"; }
v4=[d] v5=[e f g]
$ printf 'a b c d\n' | { read; echo "REPLY='$REPLY'"; }
REPLY='a b c d'
```

"If read receives fewer than the expected number, the extra variables are empty, while an excessive amount of input results in the final variable containing all of the extra input." (TLC p. 366). The last variable is greedy — that is what makes `read cmd rest` a legitimate way to split "the first word" from "everything else", which is the skeleton of every argument parser in this course.

With no variable names, "a shell variable, REPLY, will be assigned all the input" (TLC p. 366) — the same `REPLY` that lesson 25's `read -p` examples used.

### The options that matter

| Option | Effect (TLC Table 28-1, pp. 366–367) | Verified |
| --- | --- | --- |
| `-p string` | prompt | `read -p "Enter > " x` → prompt on stderr |
| `-n nchars` | read exactly n characters | `read -n 1 c` on `xyz` → `x` |
| `-t seconds` | timeout, nonzero status | `read -t 1 x < /dev/null` → `rc=1` |
| `-s` | silent (passwords) | not shown — needs a terminal |
| `-r` | raw: backslashes are not escapes | see below |
| `-a array` | split into an array | `read -a arr` on `one two three` → 3 elements |
| `-d delim` | stop at delim instead of newline | `read -d : x` on `a:b:c` → `a` |
| `-e` | use readline editing | not shown — needs a terminal |
| `-i string` | default reply | not shown — needs `-e` and a terminal |
| `-u fd` | read from a file descriptor | not shown here |

`-n 1` and `-a` are the two that get used most:

```console
$ printf 'xyz\n' | { read -n 1 c; echo "first char=[$c]"; }
first char=[x]
$ printf 'one two three\n' | { read -a arr; echo "arr[0]=${arr[0]} arr[2]=${arr[2]} count=${#arr[@]}"; }
arr[0]=one arr[2]=three count=3
```

"Raw mode. Do not interpret backslash characters as escapes." (TLC p. 367) is not a curiosity — it is the difference between reading a Windows path and mangling it:

```console
$ printf 'a\\tb\n' | { read x; echo "no -r: [$x]"; }
no -r: [atb]
$ printf 'a\\tb\n' | { read -r x; echo "with -r: [$x]"; }
with -r: [a\tb]
```

Without `-r`, the backslash was consumed as an escape and `\t` became a literal `t`. **Always use `read -r` in loops** unless you specifically want that behaviour; every "my file paths come out wrong" bug is this line.

### `IFS`: what splits the line

"Normally, the shell performs word-splitting on the input provided to read." (TLC p. 368): "The default value of IFS contains a space, a tab, and a newline character, each of which will separate items from one another." (TLC p. 368).

To read a colon-separated line — `/etc/passwd`, inevitably — change `IFS` for the duration of the command. TLC's approach is a temporary assignment prefix:

```console
$ line=$(grep '^user:' /etc/passwd); echo "$line"
user:x:1001:1001:,,,:/home/user:/bin/bash
$ IFS=":" read user pw uid gid name home shell <<< "$line"
$ echo "user=$user uid=$uid home=$home shell=$shell"
user=user uid=1001 home=/home/user shell=/bin/bash
```

Three ideas in one line, and TLC names all three: "The line consists of three parts: a variable assignment, a read command with a list of variable names as arguments, and a strange new redirection operator." (TLC p. 369). "These assignments alter the environment for the command that follows. The effect of the assignment is temporary, changing the environment only for the duration of the command." (TLC p. 369) — so `IFS` is back to normal afterwards:

```console
$ IFS=":" read a b <<< "one:two"; echo "a=$a"; echo "IFS after=[$IFS]"
a=one
IFS after=[ 	
]
```

`<<<` is a **here string**: it feeds the value of a variable (or a literal) to a command's standard input without a pipe, and therefore without a subshell — which is precisely the point of TLC's sidebar.

### "You can't pipe read"

```console
$ echo "foo" | read; echo "REPLY after pipe=[$REPLY]"
REPLY after pipe=[]
```

"We would expect this to work, but it does not. The command will appear to succeed, but the REPLY variable will always be empty." (TLC p. 370). The reason is lesson 26's subshell again: "Read assigns variables, which then become part of the environment. In the previous example, read assigns the value foo to the variable REPLY in its subshell's environment, but when the command exits, the subshell and its environment are destroyed, and the effect of the assignment is lost." (TLC p. 370).

"Using here strings is one way to work around this behavior." (TLC p. 370):

```console
$ read x <<< "foo"; echo "x=$x"
x=foo
```

Compare with lesson 28: the same trap, three different-looking symptoms (`n=0` in a pipeline loop, empty `REPLY` after `| read`, variables vanishing after `| while read`), all one cause.

### Validating input

TLC's `read-validate` script combines `read` with lesson 27's `[[ =~ ]]` and a function that exits on bad input:

```bash
invalid_input () {
      echo "Invalid input '$REPLY'" >&2
      exit 1
}
read -p "Enter a single item > "
[[ -z "$REPLY" ]] && invalid_input
(( "$(echo "$REPLY" | wc -w)" > 1 )) && invalid_input
if [[ "$REPLY" =~ ^[-[:alnum:]\._]+$ ]]; then
      echo "'$REPLY' is a valid filename."
...
```

"This script prompts the user to enter an item. The item is subsequently analyzed to determine its contents." (TLC p. 371). Its later regexes — `^-?[[:digit:]]*\.[[:digit:]]+$` for a float, `^-?[[:digit:]]+$` for an integer — are the ones to steal. Note the pattern `[-[:alnum:]\._]`: the `-` first, so it is a literal rather than a range, and `\.` because a bare `.` matches anything.

A caveat the book does not spell out: `(( "$(echo "$REPLY" | wc -w)" > 1 ))` spawns two subshells to count words, when `[[ $REPLY == *" "* ]]` would do it in one test. Both are correct; only one is cheap.

## `case`

Lesson 27 introduced `case` from HLW. TLC's chapter 31 is the fuller treatment, and the extra material is worth having.

"The case command looks at the value of word, which in our example is the value of the REPLY variable, and then attempts to match it against one of the specified patterns. When a match is found, the commands associated with the specified pattern are executed. After a match is found, no further matches are attempted." (TLC p. 397).

### Patterns

| Pattern | Matches (TLC Table 31-1, p. 398) |
| --- | --- |
| `a)` | exactly `a` |
| `[[:alpha:]])` | a single alphabetic character |
| `???)` | exactly three characters |
| `*.txt)` | anything ending in `.txt` |
| `*)` | anything — the default |

"It is good practice to include this as the last pattern in a case command to catch any values of word that did not match a previous pattern, that is, to catch any possible invalid values." (TLC p. 398). Verified with TLC's own test script:

```console
$ ./pat q            → is a single alphabetic character.
$ ./pat B7           → is A, B, or C followed by a digit.
$ ./pat xyz          → is three characters long.
$ ./pat notes.txt    → is a word ending in '.txt'
$ ./pat "hello world"→ is something else.
```

`???` matching `xyz` and not `notes.txt` is glob semantics, not regular expressions — `?` is one character, `*` is any run, `[ABC]` is a set. That distinction bites people who arrive from `grep`: `case` patterns are the same language as `ls *.txt`, not the same as `grep '.*\.txt'`.

Alternation is a vertical bar: "It is also possible to combine multiple patterns using the vertical bar character as a separator. This creates an 'or' conditional pattern." (TLC p. 398) — `b|B)` for case-insensitive menus.

### Matching more than once: `;;&`

"In versions of bash prior to 4.0, case allowed only one action to be performed on a successful match. After a successful match, the command would terminate." (TLC p. 399). Modern bash adds `;;&`: "Modern versions of bash add the ;;& notation to terminate each action, so now we can do this" (TLC p. 400) — after the block runs, matching *continues*:

```console
$ ./multi a
'a' is lower case.
'a' is alphabetic.
'a' is a hexadecimal digit.
$ ./multi 7
'7' is a digit.
'7' is a hexadecimal digit.
```

"The addition of the ;;& syntax allows case to continue to the next test rather than simply terminating." (TLC p. 400). For a character classifier this is exactly right: `a` is several things at once. Note that `;;&` re-tests the *remaining* patterns rather than falling through unconditionally — that is the difference from C's `switch`, and the reason the order of the arms matters.

(`;&` is the third form, which falls through *without* re-testing. It is rarer and easier to misuse; if you need it, you probably want `;;&` or a function.)

### case versus if/elif

| | `case` | `if`/`elif` |
| --- | --- | --- |
| Matching | glob patterns on one value | any command's exit status |
| Cost | no subprocesses, no statuses | one command per test |
| `;;&` | multiple matches | n/a |
| Reads well when | 3+ arms on one string | 2 branches, or arbitrary conditions |
| Numbers | string comparison only | `(( ))` for arithmetic |

CPython's own `sh` scripts and systemd's unit-name dispatch both look like `case`; so do the `start|stop|restart)` arms of every init script in lesson 21's SysV section.

## Why it works

`read` reads from file descriptor 0 and assigns to *shell* variables, which is why it must run in the shell whose variables you want to keep — and why every pipeline around it is a scope bug. Its splitting is `IFS`, its line terminator is `\n` unless `-d` says otherwise, and its exit status is "did I read something", which is what makes `while read` terminate at EOF (lesson 28).

`case` is pure shell syntax: no command runs, no exit status is consulted, and the subject is expanded once. The patterns are pathname-style globs evaluated by the shell itself — which is why `case` is fast, portable all the way back to the Bourne shell, and limited to string matching.

## When to use what

| Need | Use |
| --- | --- |
| One line of input into named variables | `read -r a b c` |
| Everything the user typed | `read -r line` (or `$REPLY`) |
| A password | `read -rs` |
| A single keystroke | `read -rn1` |
| A timeout | `read -rt 5` |
| Fields from a delimited line | `IFS=: read …<<< "$line"` |
| Dispatch on one string | `case` |
| Several simultaneous classifications | `case` with `;;&` |
| Numeric ranges | `(( ))`, not `case` |
| Menu selection | `read -rp` then `case` |

## Limits and failure modes

- **`echo … | read x`** silently discards `x` (subshell).
- **`read` without `-r`** eats backslashes.
- **A missing final newline** makes the last `read` fail; use `while read -r x || [[ -n $x ]]`.
- **`IFS` is global unless prefixed to the command** — setting it in a script leaks into everything after.
- **`read -p` writes the prompt to stderr**, so it still appears when stdout is redirected — usually what you want, occasionally surprising in logs.
- **`read -t` returns nonzero on timeout**, and with `set -e` that kills the script.
- **`case` patterns are globs**, so `.` is literal and `*` is not "any regex".
- **`;;` ends an arm; `;;&` continues; `;&` falls through without re-testing.** Mixing them up produces arms that never run.
- **`case` without a `*)` default** silently does nothing on an unexpected value — a missing error message, not a bug you will notice.

## Connections

- **Lesson 28**'s loops consume `read`'s exit status; its process-substitution fix is the same fix for `| read`.
- **Lesson 27**'s `[[ =~ ]]` validates what `read` collected, and `case` is its string-dispatch sibling.
- **Lesson 26**'s subshells explain the pipeline trap exactly.
- **Lesson 15**'s `/etc/passwd` fields are what `IFS=:` parsing produces, and lesson 23's `SHELL` is one of those fields.
- **Lesson 30** combines `read`-style loops with `shift` to parse real options.
- **Lesson 38**'s deploy script asks its questions with `read -rp` and dispatches with `case`.

## Check yourself

1. `read a b c` with input `x y`, then with `x y z w`. What are the three variables each time?
2. Why is `echo foo | read` useless, and what are two working alternatives?
3. What does `IFS=: read a b <<< "$line"` change, and for how long?
4. Why `read -r` almost always?
5. Which of `q`, `B7`, `xyz`, `notes.txt` match `???)`, and why?
6. What does `;;&` do that `;;` does not?
7. Why is a `*)` default arm good practice even when you think you have covered every case?

### Answers

1. `x y` gives `a=x, b=y, c=` (missing variables are empty); `x y z w` gives `a=x, b=y, c=z w` (the last variable takes the rest).
2. The `read` runs in a subshell that exits immediately, so `REPLY` disappears. Alternatives: `read x <<< "foo"` (here string) or `while read …; done < file` / `done < <(cmd)`.
3. `IFS` becomes a colon for the duration of the `read` command only; afterwards it reverts to space, tab, newline.
4. Without it, backslashes in the input are treated as escapes and silently removed — fatal for Windows paths, `\t`-containing data, and anything a user pasted.
5. `xyz` and `B7` — `???` is exactly three characters. `notes.txt` is nine; `q` is one.
6. It runs the arm's commands and then keeps testing the *following* patterns, so one value can match several arms (the character classifier).
7. Because `case` with no match does nothing at all: no output, no error, no hint. The default arm turns a silent no-op into a message and a nonzero exit.

## Exercises

1. Write a script that reads five variables and test it with 3, 5 and 7 words. Predict the output first.
2. Split a `/etc/passwd` line with `IFS=:` and print the shell field. Then try the same with `echo … | IFS=: read …` and explain the empty result.
3. Use `read -t 2` to build a "press a key in 2 seconds" prompt and report a timeout with a nonzero exit.
4. Read a file with `read -r` and count the lines. Then remove the final newline with `truncate` and see whether your count changes.
5. Write a `case` classifier for file extensions (`.txt`, `.md`, `.sh`, everything else) and test with five names, including one with no dot.
6. Using `;;&`, classify a single character as upper/lower, alphabetic, digit, and hex digit — and verify `a`, `7`, `G`, `!`.
7. Rewrite a five-arm `if`/`elif` chain as `case` and compare line counts. Then rewrite it back and say which you would rather debug at 3 a.m.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| What read does | TLC p. 364 | "The read builtin command is used to read a single line of standard input. This command can be used to read keyboard input or, when redirection is employed, a line of data from a file." |
| read syntax | TLC p. 364 | "where options is one or more of the available options listed later in Table 28-1 and variable is the name of one or more variables used to hold the input value. If no variable name is supplied, the shell variable REPLY contains the line of data." |
| Too few, too many | TLC p. 366 | "If read receives fewer than the expected number, the extra variables are empty, while an excessive amount of input results in the final variable containing all of the extra input." |
| REPLY default | TLC p. 366 | "a shell variable, REPLY, will be assigned all the input" |
| -a option | TLC p. 366 | "Assign the input to array, starting with index zero." |
| -d option | TLC p. 366 | "The first character in the string delimiter is used to indicate the end of input, rather than a newline character." |
| -r option | TLC p. 367 | "Raw mode. Do not interpret backslash characters as escapes." |
| -s option | TLC p. 367 | "Silent mode. Do not echo characters to the display as they are typed. This is useful when inputting passwords and other confidential information." |
| -t option | TLC p. 367 | "Timeout. Terminate input after seconds. read returns a non-zero exit status if an input times out." |
| -p prompt | TLC p. 367 | "with the -p option, we can provide a prompt string" |
| read splits on IFS | TLC p. 368 | "Normally, the shell performs word-splitting on the input provided to read." |
| default IFS | TLC p. 368 | "The default value of IFS contains a space, a tab, and a newline character, each of which will separate items from one another." |
| three parts of the line | TLC p. 369 | "The line consists of three parts: a variable assignment, a read command with a list of variable names as arguments, and a strange new redirection operator." |
| prefix assignment is temporary | TLC p. 369 | "These assignments alter the environment for the command that follows. The effect of the assignment is temporary, changing the environment only for the duration of the command." |
| you cannot pipe read | TLC p. 370 | "We would expect this to work, but it does not. The command will appear to succeed, but the REPLY variable will always be empty." |
| why the variable vanishes | TLC p. 370 | "Read assigns variables, which then become part of the environment. In the previous example, read assigns the value foo to the variable REPLY in its subshell's environment, but when the command exits, the subshell and its environment are destroyed, and the effect of the assignment is lost." |
| here strings work around it | TLC p. 370 | "Using here strings is one way to work around this behavior." |
| validation script purpose | TLC p. 371 | "This script prompts the user to enter an item. The item is subsequently analyzed to determine its contents." |
| case matches one word | TLC p. 397 | "The case command looks at the value of word, which in our example is the value of the REPLY variable, and then attempts to match it against one of the specified patterns. When a match is found, the commands associated with the specified pattern are executed. After a match is found, no further matches are attempted." |
| default arm | TLC p. 398 | "It is good practice to include this as the last pattern in a case command to catch any values of word that did not match a previous pattern, that is, to catch any possible invalid values." |
| alternation | TLC p. 398 | "It is also possible to combine multiple patterns using the vertical bar character as a separator. This creates an “or” conditional pattern." |
| one match only, before 4.0 | TLC p. 399 | "In versions of bash prior to 4.0, case allowed only one action to be performed on a successful match. After a successful match, the command would terminate." |
| ;;& continues matching | TLC p. 400 | "Modern versions of bash add the ;;& notation to terminate each action, so now we can do this" |
| ;;& semantics | TLC p. 400 | "The addition of the ;;& syntax allows case to continue to the next test rather than simply terminating." |
