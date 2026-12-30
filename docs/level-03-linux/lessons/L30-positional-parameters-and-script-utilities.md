# Positional parameters, options, and the script utilities

A script that cannot take arguments is a macro. This lesson is the command line itself — `$0` through `${10}`, `$#`, `shift`, `"$@"` — plus the half-dozen utilities that shell scripts exist to glue together: `basename`, `awk`, `sed`, `xargs`, `expr` and `exec`.

## The positional parameters

"The shell provides a set of variables called positional parameters that contain the individual words on the command line. The variables are named 0 through 9." (TLC p. 401).

```console
$ ./posit-param a b c d
Number of arguments: 4
$0 = ./posit-param
$1 = a
$2 = b
$10 = a0
${10} = 
```

"Even when no arguments are provided, $0 will always contain the first item appearing on the command line, which is the pathname of the program being executed." (TLC p. 402). And the ninth-parameter trap is visible in the transcript: `$10` is `$1` followed by a literal `0` (hence `a0`). "You can actually access more than nine parameters using parameter expansion. To specify a number greater than nine, surround the number in braces, as in ${10}, ${55}, ${211}, and so on." (TLC p. 402) — with ten arguments, `${10}` is `ten`:

```console
$ ./posit-param 1 2 3 4 5 6 7 8 9 ten
$10 = 10
${10} = ten
```

That is lesson 25's brace rule (`${filename}1`) with a much higher cost for getting it wrong.

`$#` counts: "The shell also provides a variable, $#, that contains the number of arguments on the command line." (TLC p. 402). Note that `$#` excludes `$0`, which is why `$#` is 0 when a script is run with no arguments even though `$0` exists.

## shift

```console
$ ./posit-param2 a b c d
Argument 1 = a
Argument 2 = b
Argument 3 = c
Argument 4 = d
```

"the shift command causes all the parameters to 'move down one' each time it is executed. In fact, by using shift, it is possible to get by with only one parameter (in addition to $0, which never changes)." (TLC p. 404). "Each time shift is executed, the value of $2 is moved to $1, the value of $3 is moved to $2, and so on. The value of $# is also reduced by one." (TLC p. 404).

TLC's context for the example is worth keeping: with `posit-param *` in a home directory, "the wildcard * expands into 82 arguments" (TLC p. 404), and ten hard-coded variables cannot reach them. `while [[ $# -gt 0 ]]; do … shift; done` can process any number — and is the standard shape of every option parser in this course.

`shift n` moves n positions at once, which the option parser below uses.

## `"$@"`, `"$*"`, `$@` and `$*`

Four spellings, three different results. "They both expand into the complete list of positional parameters but differ in rather subtle ways." (TLC p. 406):

| Form | Result |
| --- | --- |
| `$*` | list, then word-split again by the caller |
| `$@` | list, then word-split again by the caller |
| `"$*"` | **one** word, joined by the first character of `IFS` |
| `"$@"` | **each** parameter as its own word, no re-splitting |

Measured with a function that prints each argument it receives:

```console
$ ./stars word "words with spaces"
raw $*:
  <word>
  <words>
  <with>
  <spaces>
raw $@:
  <word>
  <words>
  <with>
  <spaces>
quoted "$*": one word ->
  <word words with spaces>
quoted "$@": separate  ->
  <word>
  <words with spaces>
```

Both unquoted forms shatter `words with spaces` into three arguments; `"$*"` glues everything into one; only `"$@"` passes through exactly what was given. TLC's conclusion is the rule to follow without thinking: "'$@' is by far the most useful for most situations because it preserves the integrity of each positional parameter. To ensure safety, it should always be used, unless we have a compelling reason not to use it." (TLC p. 407).

This is the mechanism behind wrapper scripts: "we create a script or shell function that simplifies the invocation of another program. The wrapper, in this case, supplies a list of arcane command line options and then passes a list of arguments to the lower-level program." (TLC p. 406) — `exec gs -q -dBATCH … $@` is HLW's version (HLW PDF p. 330), which passes all arguments on — "and it is very useful for passing them to a command inside the script" — though `"$@"` is the safe spelling.

## Parsing options

TLC's final `sys_info_page` takes `-f file`, `-i` and `-h`:

```bash
usage () {
      echo "$PROGNAME: usage: $PROGNAME [-f file | -i]"
      return
}

interactive=
filename=
while [[ -n "$1" ]]; do
      case "$1" in
            -f | --file)            shift
                                    filename="$1"
                                    ;;
            -i | --interactive)     interactive=1
                                    ;;
            -h | --help)            usage
                                    exit
                                    ;;
            *)                      usage >&2
                                    exit 1
                                    ;;
      esac
      shift
done
```

Run, with each branch exercised:

```console
$ ./optparse -f out.html
filename=[out.html] interactive=[]
$ ./optparse -i
filename=[] interactive=[1]
$ ./optparse -h
optparse: usage: optparse [-f file | -i]        (exit 0)
$ ./optparse -x
optparse: usage: optparse [-f file | -i]        (exit 1)
$ ./optparse --file=x.html
optparse: usage: optparse [-f file | -i]        (rejected — see below)
```

Five design decisions are packed into twenty lines:

1. **`while [[ -n "$1" ]]`** — loop while there is a first argument. Equivalent to `$# -gt 0`, and it fails safely if `$1` is unset.
2. **`case "$1"`** — dispatch on the option (lesson 29), with alternation for short and long forms.
3. **`shift` inside the arm** for the option that takes a value, so `filename="$1"` reads the *next* word; the outer `shift` then moves past it.
4. **`usage >&2; exit 1`** for an unknown option — message on stderr, nonzero status, and no half-executed work.
5. **`usage` for `-h` with exit 0** — help requested is success, not failure.

The `--file=x.html` rejection is a limitation worth knowing: this style of parser does not handle `--long=value`, only `--long value`. Supporting both needs either `case` patterns like `--file=*` with `${1#*=}` (lesson 25's expansion) or `getopts` for the short-option subset. It is a real gap in the book's parser and the first thing a user of your script will try.

TLC also shows the interactive loop that goes with `-i`: ask for a filename, check `[[ -e "$filename" ]]`, and ask for confirmation with a nested `case` on `Y|y`, `Q|q`, `*` — lessons 29 and 28 combined.

## `basename`

"If you need to strip the extension from a filename or get rid of the directories in a full pathname, use the basename command." (HLW PDF p. 344):

```console
$ basename /usr/local/bin/somefile.txt
somefile.txt
$ basename /usr/local/bin/somefile.txt .txt
somefile
$ basename /etc/passwd
passwd
```

The script's own use is the one to copy: `PROGNAME=$(basename "$0")` gives a name that survives being called through a full path, a symlink, or `PATH`. "This value is useful when constructing messages such as the usage message at the end of the program. By coding it this way, the script can be renamed, and the message automatically adjusts to contain the name of the program." (TLC p. 405). That is why the usage lines above say `optparse:` and not `./optparse`.

`basename "$0"` spawns a process per script run; `${0##*/}` does it in the shell. Both are fine; knowing the second is knowing lesson 25 better.

## `awk`: pick a field

"The awk command is not a simple single-purpose command; it's actually a powerful programming language." (HLW PDF p. 345) — but most uses are one line: "many, many people use awk to do one thing—to pick a single field out of an input stream like this: $ ls -l | awk '{print $5}'" (HLW PDF p. 345).

```console
$ ls -l | awk '{print $5}' | head -4

131
123
189
```

(The blank first line is the `total` line of `ls -l`, which has only two fields.) The conditioning is equally cheap, and this is where awk beats any shell loop:

```console
$ awk -F: '$3>999 {print $1, $3}' /etc/passwd
nobody 65534
node 1000
user 1001
```

`-F:` sets the field separator (lesson 29's `IFS`, for awk), `$3>999` filters, and the block prints two fields. Doing that in pure shell means a `while read` loop with `IFS=:` and a numeric test — more lines, slower, and harder to read.

## `sed`: stream editing

"sed stands for stream editor … an automatic text editor that takes an input stream (a file or the standard input), alters it according to some expression, and prints the results to standard output." (HLW PDF p. 345). "A very common task for sed is to substitute some text for a regular expression" (HLW PDF p. 346):

```console
$ sed 's/:/%/' /etc/passwd | head -1
root%x:0:0:root:/root:/bin/bash
$ sed 's/:/%/g' /etc/passwd | head -1
root%x%0%0%root%/root%/bin/bash
```

"To substitute all colons in /etc/passwd, add a g modifier to the end of the operation" (HLW PDF p. 346) — without `g`, only the first occurrence per line changes.

Addresses and operations:

```console
$ sed 3,6d /etc/passwd | head -3
root:x:0:0:root:/root:/bin/bash
daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin
man:x:6:12:man:/var/cache/man:/usr/sbin/nologin
$ sed '/nologin/d' /etc/passwd | wc -l
4
```

"In this example, 3,6 is the address (a range of lines), and d is the operation (delete). If you omit the address, sed operates on all lines in its input stream. The two most common sed operations are probably s (search and replace) and d." (HLW PDF p. 346). A regex can be the address too: `sed '/exp/d'` deletes matching lines (HLW PDF p. 346).

One habit: `sed -i` for in-place edits is a **destructive** operation with no undo, and it is the single most common way to mangle a config file. Write to a temp file and `mv` (lesson 28's `mktemp`) if the file matters.

## `xargs` and `find`

"When you have to run one command on a huge number of files, the command or shell may respond that it can't fit all of the arguments in its buffer. Use xargs to get around this problem by running a command on each filename in its standard input stream." (HLW PDF p. 346).

```console
$ find . -maxdepth 1 -name '*.txt' -print0 | xargs -0 wc -c
0 ./a.txt
0 ./b.txt
0 total
```

The `-print0`/`-0` pairing is not optional. "because filenames can include spaces and newlines. When writing a script, use the following form instead, which changes the find output separator and the xargs argument delimiter from a newline to a NULL character" (HLW PDF p. 347). With a file called `has space.txt` in the directory, the difference is visible:

```console
$ find . -name '*.txt' -print0 | xargs -0 wc -c
0 ./a.txt
0 ./b.txt
0 ./has space.txt
0 total
$ find . -name '*.txt' | xargs wc -c
wc: space.txt: No such file or directory
0 total
```

The second version asked `wc` about `./has` and `space.txt` — two nonexistent files — and silently lost the real one. "xargs starts a lot of processes, so don't expect great performance if you have a large list of files." (HLW PDF p. 347).

`find -exec` is the alternative, with its own syntax: "the syntax is somewhat tricky because you need to supply a {} to substitute the filename and a literal ; to indicate the end of the command." (HLW PDF p. 347):

```console
$ find . -maxdepth 1 -name '*.txt' -exec wc -c {} \;
0 ./a.txt
0 ./b.txt
```

`\;` runs the command once per file; `+` batches them (fewer processes, faster). HLW's `-print0 | xargs -0` advice also applies to `-exec` silently — it does not, because `-exec` passes the filename as an argument, not through a shell, so spaces are safe by construction.

(HLW's example uses the `file` command, which is not installed here — a reminder that the *pattern* is what you carry away, not the specific utility.)

## `expr`, and why you rarely need it

"If you need to use arithmetic operations in your shell scripts, the expr command can help (and even do some string operations)." (HLW PDF p. 347):

```console
$ expr 1 + 2
3
$ expr 7 % 2
1
$ n=$(expr 3 \* 3); echo "n=$n"
n=9
$ expr length "hello"
5
```

"The expr command is a clumsy, sl" (HLW PDF p. 347) — and the sentence breaks off at the page boundary, but the verdict is clear from use: `expr` is a process per arithmetic operation, needs escaping for `*` and `(`, and every one of its jobs is done by `$(( ))` (lesson 25) or `(( ))` (lesson 27). Use it when reading a script written in 1985; write `$(( ))` yourself.

## `exec`

"exec in a shell script, the script and shell running the script are gone, replaced by the new command." (HLW PDF p. 348):

```console
$ bash -c 'echo before; exec echo replaced; echo never'
before
replaced
```

`never` was not printed because the shell process had become `echo`. "To test this in a shell window, try running exec cat. After you press CTRL-D or CTRL-C to terminate the cat program, your window should disappear because its child process no longer exists." (HLW PDF p. 348).

Two uses worth remembering: `exec 3< file` opens a file descriptor for later reads (`read -u 3`), and `exec "$@"` at the end of a wrapper script hands the process over without leaving a shell resident. Lesson 21's systemd `ExecStart=` is a different thing despite the name — it spawns, it does not `exec`.

## Why it works

Positional parameters are an array the kernel hands to every process at `execve` time; the shell exposes it as `$0`, `$1`, … and `$#`, and `shift` simply moves the shell's own pointers forward. `"$@"` is special-cased in the shell to re-quote each element — the only spelling that survives a round trip.

The utilities are the other half of the Unix model: each reads a stream, writes a stream, and exits with a status. `sed` and `awk` are text filters; `xargs` turns a stream of *names* into argument lists; `basename` is a pure string function with a process attached. A shell script is glue for these, which is exactly why HLW says scripts "manipulate simple files and commands" (HLW PDF p. 349).

## When to use what

| Need | Use |
| --- | --- |
| Read one argument | `$1` |
| Read the tenth | `${10}` |
| Count arguments | `$#` |
| Walk all arguments | `for arg in "$@"` or `while [[ $# -gt 0 ]]; do … shift` |
| Pass arguments through intact | `"$@"` |
| Parse options | `case` + `shift` loop (or `getopts` for short-only) |
| Script name in messages | `PROGNAME=$(basename "$0")` or `${0##*/}` |
| Strip a path or extension | `basename` / `${var##*/}` / `${var%.txt}` |
| Pick a field | `awk '{print $N}'`, or `cut -f` for fixed delimiters |
| Replace text | `sed 's/a/b/g'` |
| Run a command per file | `find … -exec … +` or `find -print0 \| xargs -0` |
| Arithmetic | `$(( ))`, not `expr` |
| Replace the shell process | `exec` |

## Limits and failure modes

- **`$10` is `$1` + `0`** — always `${10}`.
- **Unquoted `$@`/`$*` re-split and glob** — arguments containing spaces or `*` are mangled.
- **`shift` on an empty argument list** returns nonzero and, under `set -e`, kills the script.
- **Options that take values must `shift` twice** (once inside the arm, once at the bottom).
- **`--long=value` is not handled** by the book's `case` parser.
- **`xargs` without `-0` breaks on spaces and newlines** in filenames.
- **`sed -i`** has no undo and follows symlinks.
- **`expr` arithmetic**: `*` and parentheses must be escaped, and `1+2` without spaces is a string.
- **`exec` never returns** — any cleanup after it is dead code.
- **`basename`/`dirname` fork**; parameter expansion does not.

## Connections

- **Lesson 25**'s `$1`…`$?`, `$#` and `$@` are introduced there; this lesson is the full treatment and the quoting rule that matters.
- **Lesson 27**'s `case` and **lesson 29**'s `read` build the option parser and the interactive prompt.
- **Lesson 28**'s `while`/`shift` loop is the parser's skeleton.
- **Lesson 08**'s `sed`/`grep` heritage and **lesson 10**'s text processing are the same tools in different roles.
- **Lesson 21**'s `ExecStart=` looks like `exec` but is not.
- **Lesson 38**'s deploy script is one long `case`/`shift` parser with `exec` at the end.

## Check yourself

1. Why does `$10` print the first argument followed by a zero?
2. `$#` is 0 but `$0` is set. Why is that consistent?
3. What is the difference between `"$*"` and `"$@"` for `word "words with spaces"`?
4. In the option parser, why does `-f` need a `shift` inside its arm?
5. What breaks if `xargs` is used without `-0`?
6. Why is `PROGNAME=$(basename "$0")` better than hard-coding the script name?
7. What is the last thing an `exec` line does to the script?

### Answers

1. `$10` is parsed as `$1` followed by the literal character `0`. Braces are needed: `${10}`.
2. `$0` is the program name, which is not an argument; `$#` counts only arguments. A script run with no arguments has `$0` and `$#=0`.
3. `"$*"` produces one word, `word words with spaces` (joined by the first `IFS` character); `"$@"` produces two words, `word` and `words with spaces`.
4. Because the value for `-f` is the *next* word: after `shift`, `$1` is that value. The loop's trailing `shift` then advances past it.
5. Filenames containing spaces, tabs or newlines are split into multiple arguments, so the command receives names that do not exist and the real files are skipped — silently, with a nonzero status you may not check.
6. The message adapts to how the script was invoked (full path, relative path, renamed copy), so it never lies about what the user should type.
7. It replaces the shell process, so nothing after it runs and the script's exit status becomes the new program's status.

## Exercises

1. Write `posit-param` and run it with 0, 4 and 10 arguments. Explain `$10` versus `${10}` from the output.
2. Rewrite your argument loop with `for arg in "$@"` and compare behaviour with a filename containing spaces.
3. Extend `optparse` to support `--file=x.html` using `case` on `--file=*` and `${1#*=}`.
4. Add `-v/--verbose` that prints each parsed option as it is consumed. Check that `-f x -v` works in either order.
5. Use `find -print0 | xargs -0` on a directory with a file called `has space.txt`, then remove `-0` and describe exactly what the second run did.
6. Replace an `expr` call in an existing script with `$(( ))` and confirm identical output. Which is more readable?
7. Add `exec "$@"` to the end of a wrapper script that sets two environment variables first, and verify with `ps` that no shell is left running.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Positional parameters defined | TLC p. 401 | "The shell provides a set of variables called positional parameters that contain the individual words on the command line. The variables are named 0 through 9." |
| $0 is always set | TLC p. 402 | "Even when no arguments are provided, $0 will always contain the first item appearing on the command line, which is the pathname of the program being executed." |
| Braces for parameters above nine | TLC p. 402 | "You can actually access more than nine parameters using parameter expansion. To specify a number greater than nine, surround the number in braces, as in ${10}, ${55}, ${211}, and so on." |
| $# counts arguments | TLC p. 402 | "The shell also provides a variable, $#, that contains the number of arguments on the command line." |
| shift moves everything down | TLC p. 404 | "the shift command causes all the parameters to “move down one” each time it is executed. In fact, by using shift, it is possible to get by with only one parameter (in addition to $0, which never changes)." |
| shift mechanics | TLC p. 404 | "Each time shift is executed, the value of $2 is moved to $1, the value of $3 is moved to $2, and so on. The value of $# is also reduced by one." |
| A glob can exceed ten arguments | TLC p. 404 | "the wildcard * expands into 82 arguments" |
| PROGNAME from basename | TLC p. 405 | "This value is useful when constructing messages such as the usage message at the end of the program. By coding it this way, the script can be renamed, and the message automatically adjusts to contain the name of the program." |
| Wrappers pass arguments through | TLC p. 406 | "we create a script or shell function that simplifies the invocation of another program. The wrapper, in this case, supplies a list of arcane command line options and then passes a list of arguments to the lower-level program." |
| $* and $@ differ subtly | TLC p. 406 | "They both expand into the complete list of positional parameters but differ in rather subtle ways." |
| Why "$@" | TLC p. 407 | "“$@” is by far the most useful for most situations because it preserves the integrity of each positional parameter. To ensure safety, it should always be used, unless we have a compelling reason not to use it." |
| Basename's job | HLW PDF p. 344 | "If you need to strip the extension from a filename or get rid of the directories in a full pathname, use the basename command." |
| awk is a language | HLW PDF p. 345 | "The awk command is not a simple single-purpose command; it’s actually a powerful programming language." |
| The one common awk use | HLW PDF p. 345 | "many, many people use awk to do one thing—to pick a single field out of an input stream like this: $ ls -l | awk '{print $5}'" |
| sed is a stream editor | HLW PDF p. 345 | "sed stands for stream editor" |
| sed substitution | HLW PDF p. 346 | "A very common task for sed is to substitute some text for a regular expression" |
| g modifies all occurrences | HLW PDF p. 346 | "To substitute all colons in /etc/passwd, add a g modifier to the end of the operation" |
| Addresses and operations | HLW PDF p. 346 | "In this example, 3,6 is the address (a range of lines), and d is the operation (delete). If you omit the address, sed operates on all lines in its input stream. The two most common sed operations are probably s (search and replace) and d." |
| Regex addresses | HLW PDF p. 346 | "You can also use a regular expression as the address. This command deletes any line that matches the regular expression exp" |
| Why xargs exists | HLW PDF p. 346 | "When you have to run one command on a huge number of files, the command or shell may respond that it can’t fit all of the arguments in its buffer. Use xargs to get around this problem by running a command on each filename in its standard input stream." |
| NUL separators | HLW PDF p. 347 | "because filenames can include spaces and newlines. When writing a script, use the following form instead, which changes the find output separator and the xargs argument delimiter from a newline to a NULL character" |
| xargs spawns processes | HLW PDF p. 347 | "xargs starts a lot of processes, so don’t expect great performance if you have a large list of files." |
| -exec syntax | HLW PDF p. 347 | "the syntax is somewhat tricky because you need to supply a {} to substitute the filename and a literal ; to indicate the end of the command." |
| expr is clumsy | HLW PDF p. 347 | "The expr command is a clumsy, sl" |
| exec replaces the script | HLW PDF p. 348 | "exec in a shell script, the script and shell running the script are gone, replaced by the new command." |
| $@ passes arguments on | HLW PDF p. 330 | "and it is very useful for passing them to a command inside the script" |
| exec cat kills the window | HLW PDF p. 348 | "To test this in a shell window, try running exec cat. After you press CTRL-D or CTRL-C to terminate the cat program, your window should disappear because its child process no longer exists." |
| Scripts glue simple files and commands | HLW PDF p. 349 | "Remember what shell scripts do best: manipulate simple files and" |
