# Variables, quoting and the special parameters

This is where a script stops being a list of commands and starts being a program: values get names, names get expanded, and the shell's quoting rules decide whether `$100` is a dollar amount or an empty variable followed by `00`.

TLC's running project — a script that prints an HTML system report — is the vehicle, because it shows each new idea as a fix to a real limitation of the previous version.

## Stage one: the simplest thing that works

"The first stage of our program will be able to output this HTML file to standard output." (TLC p. 330):

```bash
#!/bin/bash
# Program to output a system information page
echo "<html>"
echo "     <head>"
echo "          <title>Page Title</title>"
echo "     </head>"
echo "     <body>"
echo "          Page body."
echo "     </body>"
echo "</html>"
```

"Our first attempt at this problem contains a shebang, a comment (always a good idea), and a sequence of echo commands, one for each line of output." (TLC p. 330). It works, so the next step is making it maintainable: "Maintenance is easier when a program is easy to read and understand" (TLC p. 331), and eight `echo` calls are eight places to edit.

One `echo` with a multi-line string does the same job: "A quoted string may include newlines and, therefore, contain multiple lines of text." (TLC p. 331), and "The shell will keep reading the text until it encounters the closing quotation mark." (TLC p. 331). At the prompt you can see the mechanism: "The leading > character is the shell prompt contained in the PS2 shell variable." (TLC p. 331) — "It appears whenever we type a multiline statement into the shell." (TLC p. 331).

## Variables

The title appears twice in the report, so it becomes a variable:

```bash
title="System Information Report"
echo "<title>$title</title>"
echo "<h1>$title</h1>"
```

"By creating a variable named title and assigning it the value" (TLC p. 332) the string, "we can take advantage of parameter expansion and place the string in multiple locations." (TLC p. 332). There is no declaration step: "When the shell encounters a variable, it automatically creates it." (TLC p. 332) — "This differs from many programming languages in which variables must be explicitly declared or defined before" (TLC p. 332) use.

That convenience has a sharp edge, and it is one of the best demonstrations in either book:

```console
$ foo=yes; echo "[$foo] [$fool]"
[yes] []
$ foo=foo.txt; foo1=foo1.txt
$ cp $foo $fool
cp: missing destination file operand after 'foo.txt'
```

"the shell happily created the variable fool when it encountered it and gave it the default value of nothing, or empty" (TLC p. 333). "The empty variable expands into nothing! This can play havoc with commands that require arguments." (TLC p. 333) — the shell removed the second argument entirely, so `cp` saw one operand. Note what did *not* happen: no warning, no error about the variable, just a command that received fewer arguments than it needs. A typo in a script is not a syntax error; it is a silent, empty substitution.

Naming rules are the usual C-ish ones: "Variable names may consist of alphanumeric characters (letters and numbers) and underscore characters." (TLC p. 333), and the first character may not be a digit.

### What a value can be

"the shell does not care about the type of data assigned to a variable" (TLC p. 334) — everything is a string. The assignment forms are worth seeing side by side (TLC p. 335), each run here:

```console
$ a=5
$ b="a string"
$ c="a string and $a"
$ d="$(ls -l foo.txt | cut -c1-10)"
$ e=$((5 * 7))
$ f="\t\ta string\n"
$ printf 'a=[%s] b=[%s] c=[%s] d=[%s] e=[%s]\n' "$a" "$b" "$c" "$d" "$e"
a=[5] b=[a string] c=[a string and 5] d=[-rw-r--r--] e=[35]
$ printf "$f" | od -c | head -2
0000000   \   t   \   t   a       s   t   r   i   n   g   \   n
```

Two lessons in that output. `c` shows that "Other expansions such as variables can be expanded into the assignment" (TLC p. 335); `d` and `e` show command substitution and arithmetic expansion happening at assignment time, not at use time. And `f` is the trap: **backslash escapes do not work inside double quotes**. `"\t"` is a backslash and a `t`, as `od -c` proves. Only `printf`'s format string and bash's `$'…'` syntax interpret them.

"Multiple variable assignments may be done on a single line." (TLC p. 335) — `a2=5 b2="a string"` — useful for keeping a script's header compact.

### Braces, and the missing destination

"During expansion, variable names may be surrounded by optional braces, {}." (TLC p. 335), and here is why you need them:

```console
$ filename=myfile; touch "$filename"
$ mv "$filename" "$filename1"
mv: cannot move 'myfile' to '': No such file or directory
$ mv "$filename" "${filename}1"
$ ls
myfile1
```

The shell read `$filename1` as a variable called `filename1`, which does not exist and therefore expands to nothing. "By adding the surrounding braces, the shell no longer interprets the trailing 1 as part of the variable name." (TLC p. 335). Rule of thumb: brace anything followed immediately by a letter, digit or underscore.

### Constants are a convention

"The shell makes no distinction between variables and constants" (TLC p. 334), but "A common convention is to use uppercase letters to designate constants and lowercase letters for true variables." (TLC p. 334). TLC's second version of the script does exactly that, and improves the title at the same time:

```bash
TITLE="System Information Report For $HOSTNAME"
```

"This is the network name of the machine." (TLC p. 334) — in this sandbox, `e2b.local`, which produces `System Information Report For e2b.local`.

If you want immutability rather than a naming convention, the shell has it: "the shell would prevent any subsequent assignment to TITLE" (TLC p. 334) via `declare -r`:

```console
$ declare -r RO="Page Title"
$ RO="other"
/bin/bash: line 4: RO: readonly variable
```

The error kills the current command, not the shell — the same "return from here" behaviour lesson 23 showed with `return`.

## Quoting, or why `echo $100` prints `00`

This is the part of shell programming that most reliably confuses people, and HLW opens with the canonical example:

```console
$ echo "$100"
00
$ echo '$100'
$100
```

"Because the shell saw $1, which is a shell variable" (HLW PDF p. 326) — the tenth positional parameter is not a thing, so `$1` is empty and `00` is what remains. Single quotes work because "The easiest way to create a literal and make the shell leave a string alone is to enclose the entire string in single quotes" (HLW PDF p. 327); the goal is "a string that you want the shell to pass to the command line untouched" (HLW PDF p. 326).

The underlying order of operations is stated plainly: "the shell looks for variables, globs, and other substitutions" (HLW PDF p. 326) *before* the command runs. Quoting is how you opt out of that pass, selectively.

### The glob trap, reproduced

HLW's second example is subtler because it depends on the directory you are standing in. Searching `/etc/passwd` for `r.*t` works — until the current directory contains files that match the pattern. Here is that failure, staged deliberately:

```console
$ ls
passwd  r.input  r.output
$ grep r.*t passwd
$ echo $?
1
$ grep 'r.*t' passwd
root:x:0:0:root:/root:/bin/bash
$ echo $?
0
```

"The answer is probably in your current directory." (HLW PDF p. 327): the shell expanded `r.*t` to `r.input r.output`, so the command that ran was `grep r.input r.output passwd` — pattern `r.input`, files `r.output` and `passwd`. It ran, found nothing, and exited 1. "The key to avoiding problems like this is to first recognize the characters that can get you in trouble and then apply the correct kind of quotes to protect the characters." (HLW PDF p. 327).

And the inverse trap, from the same page: quoting too much. `grep 'r.*t /etc/passwd'` passes *one* argument, so grep searches standard input for a pattern containing a space — a command that sits there waiting for input. "all characters between the two single quotes, including spaces, make up a single parameter" (HLW PDF p. 327).

### Single versus double

"Double quotes (") work just like single quotes, except that the shell expands any variables that appear within double quotes." (HLW PDF p. 328):

```console
$ echo "There is no * in my path: $PATH"
There is no * in my path: /usr/local/bin:/usr/bin:/bin:/usr/local/games:/usr/games
```

"notice that the shell substitutes for $PATH but does not substitute for the *" (HLW PDF p. 328). So the hierarchy is: single quotes protect everything; double quotes protect everything except `$`, `` ` ``, `\` and `!`; no quotes protect nothing and additionally allow word splitting and globbing. TLC's note is the practical summary: quote variables "to limit the effects of word-splitting by the shell" (TLC p. 335), and "Quoting is especially important when a variable might contain a filename." (TLC p. 335).

Passing a literal apostrophe is the one case where single quotes cannot help, since there is no escape inside them. HLW's two tricks: "One way to do this is to place a backslash before the single quote character" (HLW PDF p. 328), or "you can enclose the single quote inside double quotes" (HLW PDF p. 328):

```console
$ echo "I don't like contractions inside shell scripts."
I don't like contractions inside shell scripts.
```

## The special parameters

"These special variables are like any other shell variable as described in 2.8 Environment and Shell Variables, except that you cannot change the values of certain ones." (HLW PDF p. 329). They are what turn a script into something you can pass arguments to.

`$1`, `$2`, … hold the arguments ("$1, $2, and all variables named as positive nonzero integers contain the values of the script parameters, or arguments." — HLW PDF p. 329):

```console
$ ./pshow one two three
First argument: one
Third argument: three
```

`shift` consumes them from the front, so a loop can walk the list:

```console
$ ./shiftex one two three
Argument: one
Argument: two
Argument: three
```

It does this by "printing the first, shifting the remaining arguments, and repeating" (HLW PDF p. 330).

Everything else, in one script:

```bash
#!/bin/bash
echo "count=$#"
echo "all=[$@]"
echo "name=$0"
echo "pid=$$"
echo "bad option $1" 1>&2
exit 3
```

```console
$ ./specials a b c
count=3
all=[a b c]
name=/tmp/s25/specials
pid=171991
bad option a
$ echo $?
3
```

- `$#` — "holds the number of arguments passed to a script" (HLW PDF p. 330), and "When $# is 0, no arguments remain, so $1 is empty." (HLW PDF p. 330).
- `$@` — "represents all of a script's arguments" (HLW PDF p. 330), "and it is very useful for passing them to a command inside the script".
- `$0` — "holds the name of the script, and it is useful for generating diagnostic messages" (HLW PDF p. 331). Note it is the path as invoked, not a basename.
- `$$` — "The $$ variable holds the process ID of the shell." (HLW PDF p. 331). Useful for unique temp names, and for correlating a line in a log with a process.
- `$?` — "holds the exit code of the last command that the shell executed" (HLW PDF p. 331).
- `1>&2` — "For writing to the standard error, you can reverse the process with 1>&2." (HLW PDF p. 331), because "All diagnostic error messages should go to the standard error." (HLW PDF p. 331).

That last one is worth keeping: the diagnostic in the transcript above went to stderr and vanished when I redirected `2>/dev/null`, while the exit code stayed 2. Diagnostics on stdout corrupt pipes; diagnostics on stderr do not.

## Exit codes

"When the exit code is zero (0), it typically means that the program ran without a problem." (HLW PDF p. 331), and "it usually exits with a number other than 0" (HLW PDF p. 331) when it fails. "The shell holds the exit code of the last command in the $? special variable" (HLW PDF p. 332):

```console
$ ls / > /dev/null; echo $?
0
$ ls /asdfasdf > /dev/null; echo $?
2
$ echo $?
0
```

Two things to notice. The failure returned **2**, not the 1 that HLW's example shows — `ls` uses 2 for "serious trouble" (a missing operand) and 1 for minor problems, and its manual page lists both. The book's 1/0 pair is illustrative, not a guarantee; **always read the EXIT STATUS section of the manual for the data**. And the second `echo $?` printed 0, because the successful `echo` had already overwritten the status: "if you run echo $? twice in a row, the output of the second command is always 0 because the first echo command completes successfully." (HLW PDF p. 332). If you need the value, store it immediately.

Two more rules with long careers ahead:

- "use something like exit 1 to pass an exit code of 1 back to whatever parent process ran the script." (HLW PDF p. 332) — a script that falls off its end returns the status of its last command, which is rarely what you mean.
- "some programs like diff and grep use nonzero exit codes to indicate normal conditions." (HLW PDF p. 332) — "grep returns 0 if it finds something matching a pattern and 1 if it doesn't" [i.e. no match], and "For these programs, an exit code of 1 is not an error; grep and diff use the exit code 2 for real problems." (HLW PDF p. 332). This is why `if grep -q pattern file; then` is idiomatic and `set -e` around grep is dangerous.

## Command substitution

"or you can store the command output in a shell variable by enclosing a command in $()" (HLW PDF p. 341):

```console
$ NOW=$(date +%Y); echo "year=$NOW"
year=2026
$ echo "uptime: $(cut -d. -f1 /proc/uptime)s"
uptime: 33359s
```

"The traditional syntax for command substitution is to enclose the command in back-ticks" (HLW PDF p. 342), and "The $() syntax is a newer form, but it is a POSIX standard and is generally easier to read and write." (HLW PDF p. 342) — notably because `` `…` `` does not nest sensibly while `$( $( ) )` does.

The discipline: "don't use $(ls) in a script because using the shell to expand * is faster" (HLW PDF p. 342), and "consider using a pipeline to xargs rather than command substitution" (HLW PDF p. 342) for `find` results. Command substitution is for *values you need in the program*, not for feeding commands.

## Here documents

"There is a third way called a here document or here script." (TLC p. 336): "A here document is an additional form of I/O redirection in which we embed a body of text into our script and feed it into the standard input of a command." (TLC p. 336).

```bash
cat << _EOF_
<html>
        <head>
                <title>$TITLE</title>
        </head>
</html>
_EOF_
```

"Note that the token must appear alone and that there must not be trailing spaces on the line." (TLC p. 336). The token can be anything; `_EOF_` and `EOF` are conventions.

The point of the construct is its quoting rules, which are the *inverse* of the rest of the shell: "the shell pays no attention to the quotation marks. It treats them as ordinary characters." (TLC p. 337). Demonstrated with `foo="some text"`:

```console
$ cat << _EOF_
> $foo
> "$foo"
> '$foo'
> \$foo
> _EOF_
some text
"some text"
'some text'
$foo
```

"some text" — the variable still expanded. `"some text"` — the double quotes were kept literally but the variable inside them still expanded, which is the difference from double-quoting. `'some text'` — the single quotes were kept *and* the expansion still happened, which is the difference from single-quoting. `$foo` — the backslash suppressed expansion and disappeared, exactly like a double-quoted string. So a here document behaves like double quotes for expansion, but keeps quote characters as data. "This allows us to embed quotes freely within a here document." (TLC p. 337).

"Here documents can be used with any command that accepts standard input." (TLC p. 337), which is why they are the standard way to script interactive-ish tools: TLC's example feeds a sequence of `ftp` commands, and the modern equivalents are `psql <<SQL`, `mysql <<SQL`, `ssh host <<'EOF'`.

`<<-` is the indentation fix: "If we change the redirection operator from << to <<-, the shell will ignore leading tab characters (but not spaces) in the here document." (TLC p. 337). Verified with `cat -A`, which shows tabs as `^I`:

```console
$ cat <<- _EOF_ | cat -A
	tab-indented line
		second
_EOF_
tab-indented line$
second$
```

No `^I` remains — the tabs were stripped. And the caveat, which bites everyone: "This feature can be somewhat problematic because many text editors (and programmers themselves) will prefer to use spaces instead of tabs" (TLC p. 338). An indented `<<-` block that uses spaces fails with a "here-document delimited by end-of-file" warning, always at the wrong place.

## Why it works

The shell performs a fixed pipeline of transformations on each command line before anything runs: quote removal and parameter expansion, then command substitution, then arithmetic expansion, then word splitting, then pathname expansion. Every rule in this lesson is a consequence of that order.

Single quotes stop the pass entirely. Double quotes let expansion happen but block word splitting and globbing. Unquoted text subjects the result to both — which is why `grep r.*t` could become two filenames, and why an empty variable simply disappears from the argument list rather than becoming an empty argument. Braces only affect *how the name is delimited*, not what expansion means. Here documents reuse the double-quote rules for the body, with the delimiter chosen by the token.

And the special parameters are simply values the shell maintains for you: the argument vector, its length, its own pid, the last status. Nothing reads them from disk; they exist in the process that is your shell.

## When to use what

| Need | Use |
| --- | --- |
| A value that must not change | `declare -r NAME=value` |
| A value containing spaces or globs, used as one word | `"$var"` |
| A pattern passed to grep/awk/sed | `'pattern'` |
| Text containing `$` or `!` literally | `'…'` |
| Capture a command's output | `$(command)` |
| Multi-line text with expansions | here document |
| Multi-line text with **no** expansions | `<< 'EOF'` |
| Argument access | `"$@"` (quoted!), `$#`, `$1` |
| A diagnostic | `echo "$0: message" 1>&2` |
| The previous status | `$?`, captured immediately |

## Limits and failure modes

- **Typos expand to nothing** and silently delete arguments.
- **`$var_suffix`** swallows the suffix into the variable name; brace it.
- **Unquoted variables split on whitespace and glob** — the single most common script bug.
- **`"\t"` is not a tab**; use `printf`, `$'\t'`, or an actual tab.
- **`$?` is overwritten by the next command**, including `echo`.
- **Exit codes are program-specific** — `ls` returned 2 where the book shows 1; grep's 1 means "no match", not "error".
- **`$@` unquoted** splits arguments apart; `"$@"` preserves them.
- **Here-document tokens must be alone on a line**, with no trailing spaces, and `<<-` only tolerates tabs.
- **`$$` is the shell's pid, not the script's** when the script runs in a subshell — `$BASHPID` is the precise one.
- **Backticks do not nest**; `$()` does.

## Connections

- **Lesson 24**'s shebang and execute bit got the script running; this lesson gives it inputs.
- **Lesson 06**'s globbing is the mechanism behind the `r.*t` trap.
- **Lesson 05**'s redirection and `2>&1` reappear inverted as `1>&2`.
- **Lesson 23**'s environment variables are the same namespace — `$TITLE` and `$PATH` are both just strings.
- **Lesson 26** adds functions, `local`, and safe temp files; **lesson 27** uses `$?` for every conditional; **lesson 38**'s deploy script is mostly quoting discipline and `$@` handling.

## Check yourself

1. `echo $100` prints `00`. Explain the transformation exactly.
2. Why does `grep r.*t passwd` behave differently in a directory containing `r.input`?
3. What does `${filename}1` mean that `$filename1` does not?
4. `$?` gives 0 right after a command that clearly failed. What happened?
5. When would you use `1>&2`, and what breaks if you do not?
6. In a here document, what is the difference between `$foo`, `"$foo"` and `'$foo'`?
7. Why does `<<-` sometimes still fail with spaces?

### Answers

1. `$1` is expanded (empty, since there is no first positional parameter), leaving `00` — the shell substitutes *before* running `echo`.
2. The shell expands `r.*t` to the matching filenames first, so grep receives different arguments (a pattern and files) instead of a pattern and one file. Quoting the pattern prevents the glob.
3. `${filename}1` delimits the variable name, so `filename` expands and `1` stays literal. Unbraced, the shell looks for a variable named `filename1`.
4. The `$?` you read came from a later command — often the `echo` itself. Store the status immediately (`rc=$?`).
5. For diagnostics and errors. Without it they go to stdout, into pipelines and command substitutions, corrupting the data a caller is trying to capture.
6. `$foo` expands; `"$foo"` expands and keeps the quote characters as literal text; `'$foo'` also expands (here-documents ignore quotes as syntax) and keeps the quotes. To suppress expansion you need a backslash or a quoted delimiter on the `<<` line.
7. `<<-` strips *leading tabs only*. If the indentation is spaces, the delimiter line never matches the token exactly, and the shell reports an unterminated here document.

## Exercises

1. Reproduce the `$100` / `"$100"` / `'$100'` triple and add a fourth form, `\$100`. Explain all four.
2. Create `r.input` and `r.output` in a directory and demonstrate the `grep r.*t` failure and its fix. Check `$?` in both cases.
3. Write a script that prints its own name, argument count and all arguments, and exits 42. Verify with `$?`.
4. Convert the HTML report to a here document, then to `<< 'EOF'` so that `$TITLE` stays literal. Confirm with `diff`.
5. Write a script that takes a filename as `$1` and prints a diagnostic to stderr if the file is missing, exiting nonzero. Check that the diagnostic survives `> /dev/null` and the exit code survives `2>/dev/null`.
6. Use `declare -r` on a variable, then try to reassign it in a function. What exactly happens, and does the shell exit?
7. Take a script with an unquoted variable holding a filename with a space in it, run it, then quote the variable and run it again. Describe the two different failure/success modes.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Stage one writes to stdout | TLC p. 330 | "The first stage of our program will be able to output this HTML file to standard output." |
| What the first version contains | TLC p. 330 | "Our first attempt at this problem contains a shebang, a comment (always a good idea), and a sequence of echo commands, one for each line of output." |
| Readability aids maintenance | TLC p. 331 | "Maintenance is easier when a program is easy to read and understand" |
| Strings can span lines | TLC p. 331 | "A quoted string may include newlines and, therefore, contain multiple lines of text." |
| Until the closing quote | TLC p. 331 | "The shell will keep reading the text until it encounters the closing quotation mark." |
| PS2 is the continuation prompt | TLC p. 331 | "The leading > character is the shell prompt contained in the PS2 shell variable." |
| It appears for multiline statements | TLC p. 331 | "It appears whenever we type a multiline statement into the shell." |
| Expansion puts one string in many places | TLC p. 332 | "we can take advantage of parameter expansion and place the string in multiple locations." |
| Variables are created on use | TLC p. 332 | "When the shell encounters a variable, it automatically creates it." |
| No declaration needed | TLC p. 332 | "This differs from many programming languages in which variables must be explicitly declared or defined before" |
| Typo creates an empty variable | TLC p. 333 | "the shell happily created the variable fool when it encountered it and gave it the default value of nothing, or empty" |
| Empty expands to nothing | TLC p. 333 | "The empty variable expands into nothing! This can play havoc with commands that require arguments." |
| Variable name rules | TLC p. 333 | "Variable names may consist of alphanumeric characters (letters and numbers) and underscore characters." |
| No types | TLC p. 334 | "the shell does not care about the type of data assigned to a variable" |
| Uppercase for constants | TLC p. 334 | "A common convention is to use uppercase letters to designate constants and lowercase letters for true variables." |
| No real constants | TLC p. 334 | "The shell makes no distinction between variables and constants" |
| declare -r | TLC p. 334 | "the shell would prevent any subsequent assignment to TITLE" |
| HOSTNAME | TLC p. 334 | "This is the network name of the machine." |
| Expansions happen in assignments | TLC p. 335 | "Other expansions such as variables can be expanded into the assignment." |
| Arithmetic expansion | TLC p. 335 | "Arithmetic expansion." |
| One line, many assignments | TLC p. 335 | "Multiple variable assignments may be done on a single line." |
| Braces are optional delimiters | TLC p. 335 | "During expansion, variable names may be surrounded by optional braces, {}." |
| Braces fix the trailing digit | TLC p. 335 | "By adding the surrounding braces, the shell no longer interprets the trailing 1 as part of the variable name." |
| Quote to limit splitting | TLC p. 335 | "to limit the effects of word-splitting by the shell" |
| Filenames must be quoted | TLC p. 335 | "Quoting is especially important when a variable might contain a filename." |
| Third output method | TLC p. 336 | "There is a third way called a here document or here script." |
| Here doc definition | TLC p. 336 | "A here document is an additional form of I/O redirection in which we embed a body of text into our script and feed it into the standard input of a command." |
| Token on its own line | TLC p. 336 | "Note that the token must appear alone and that there must not be trailing spaces on the line." |
| Quotes are literal in here docs | TLC p. 337 | "the shell pays no attention to the quotation marks. It treats them as ordinary characters." |
| So quotes can be embedded | TLC p. 337 | "This allows us to embed quotes freely within a here document." |
| Any stdin consumer | TLC p. 337 | "Here documents can be used with any command that accepts standard input." |
| <<- strips tabs | TLC p. 337 | "If we change the redirection operator from << to <<-, the shell will ignore leading tab characters (but not spaces) in the here document." |
| Spaces break <<- | TLC p. 338 | "This feature can be somewhat problematic because many text editors (and programmers themselves) will prefer to use spaces instead of tabs" |
| Variables and constants recap | TLC p. 338 | "We introduced the concept of variables and constants and how they can be employed." |
| $1 is a shell variable | HLW PDF p. 326 | "Because the shell saw $1, which is a shell variable" |
| Literals are passed untouched | HLW PDF p. 326 | "a string that you want the shell to pass to the command line untouched" |
| Expansion happens before the command | HLW PDF p. 326 | "the shell looks for variables, globs, and other substitutions" |
| Blame the directory | HLW PDF p. 327 | "The answer is probably in your current directory." |
| The shell expanded the glob | HLW PDF p. 327 | "then the shell expands r.*t to" |
| Know the dangerous characters | HLW PDF p. 327 | "The key to avoiding problems like this is to first recognize the characters that can get you in trouble and then apply the correct kind of quotes to protect the characters." |
| Single quotes make literals | HLW PDF p. 327 | "The easiest way to create a literal and make the shell leave a string alone is to enclose the entire string in single quotes" |
| One parameter | HLW PDF p. 327 | "all characters between the two single quotes, including spaces, make up a single parameter" |
| Single quotes first | HLW PDF p. 327 | "When you need to use a literal, you should always turn to single quotes first" |
| Double quotes expand | HLW PDF p. 328 | "Double quotes (\") work just like single quotes, except that the shell expands any variables that appear within double quotes." |
| Vars yes, globs no | HLW PDF p. 328 | "notice that the shell substitutes for $PATH but does not substitute for the *" |
| Escaped apostrophe | HLW PDF p. 328 | "One way to do this is to place a backslash before the single quote character" |
| Apostrophe in double quotes | HLW PDF p. 328 | "you can enclose the single quote inside double quotes" |
| Quoting makes one parameter | HLW PDF p. 329 | "when you quote a string, the shell treats everything inside the quotes as a single parameter" |
| Special variables are variables | HLW PDF p. 329 | "These special variables are like any other shell variable as described in 2.8 Environment and Shell Variables, except that you cannot change the values of certain ones." |
| Positional parameters | HLW PDF p. 329 | "$1, $2, and all variables named as positive nonzero integers contain the values of the script parameters, or arguments." |
| Take it apart | HLW PDF p. 329 | "pick it apart piece by piece" |
| shift walks the list | HLW PDF p. 330 | "prints all three arguments by printing the first, shifting the remaining arguments, and repeating." |
| $# counts arguments | HLW PDF p. 330 | "$# variable holds the number of arguments passed to a script" |
| $# of zero | HLW PDF p. 330 | "When $# is 0, no arguments remain, so $1 is empty." |
| $@ is all arguments | HLW PDF p. 330 | "$@ variable represents all of a script" |
| $@ passes arguments on | HLW PDF p. 330 | "and it is very useful for passing them to a command inside the script" |
| $0 is the script name | HLW PDF p. 331 | "$0 variable holds the name of the script, and it is useful for generating diagnostic messages" |
| Diagnostics go to stderr | HLW PDF p. 331 | "All diagnostic error messages should go to the standard error." |
| 1>&2 | HLW PDF p. 331 | "For writing to the standard error, you can reverse the process with 1>&2." |
| $$ is the pid | HLW PDF p. 331 | "The $$ variable holds the process ID of the shell." |
| $? is the exit code | HLW PDF p. 331 | "The $? variable holds the exit code of the last command that the shell executed." |
| Zero means success | HLW PDF p. 331 | "When the exit code is zero (0), it typically means that the program ran without a problem." |
| Nonzero means failure | HLW PDF p. 331 | "it usually exits with a number other than 0" |
| $? is held by the shell | HLW PDF p. 332 | "The shell holds the exit code of the last command in the $? special variable" |
| Second echo is 0 | HLW PDF p. 332 | "if you run echo $? twice in a row, the output of the second command is always 0 because the first echo command completes successfully." |
| exit N from scripts | HLW PDF p. 332 | "use something like exit 1 to pass an exit code of 1 back to whatever parent process ran the script." |
| Some nonzero codes are normal | HLW PDF p. 332 | "some programs like diff and grep use nonzero exit codes to indicate normal conditions." |
| grep's codes | HLW PDF p. 332 | "For these programs, an exit code of 1 is not an error; grep and diff use the exit code 2 for real problems." |
| Read the manual | HLW PDF p. 332 | "read its manual page." |
| Command substitution stores output | HLW PDF p. 341 | "or you can store the command output in a shell variable by enclosing a command in $()" |
| Avoid $(ls) | HLW PDF p. 342 | "don't use $(ls) in a script because using the shell to expand * is faster" |
| Prefer xargs | HLW PDF p. 342 | "consider using a pipeline to xargs rather than command substitution" |
| Backticks are the old form | HLW PDF p. 342 | "The traditional syntax for command substitution is to enclose the command in back-ticks" |
| $() is POSIX and clearer | HLW PDF p. 342 | "The $() syntax is a newer form, but it is a POSIX standard and is generally easier to read and write." |
