# Strings, numbers and arrays: the full expansion toolkit

Lesson 25 gave you `$var`, `${var}1` and `$( )`. This lesson is the rest of bash's expansion machinery: defaults for empty variables, string surgery without `sed`, integer arithmetic with bases and bit operations, and arrays — the one data structure the shell does have.

"Computer programs are all about working with data. In past chapters, we have focused on processing data at the file level. However, many programming problems need to be solved using smaller units of data such as strings and numbers." (TLC p. 419).

One rule first, and it applies to every form below: "It's always good practice to enclose parameter expansions in double quotes to prevent unwanted word splitting, unless there is a specific reason not to. This is especially true when dealing with filenames since they can often include embedded spaces and other assorted nastiness." (TLC p. 420).

## Defaults for empty variables

TLC's four forms differ in one character and in what they do to your variable:

| Form | If unset or empty | Effect on the variable |
| --- | --- | --- |
| `${p:-word}` | yields `word` | unchanged |
| `${p:=word}` | yields `word` **and assigns it** | set to `word` |
| `${p:?word}` | prints `word` to stderr and **exits** | unchanged |
| `${p:+word}` | yields `word` only if p is **set** | unchanged |

Measured:

```console
$ foo=; echo "dash:[${foo:-sub}]"
dash:[sub]
$ echo "after-dash foo=[$foo]"
after-dash foo=[]
$ echo "eq:[${foo:=def}]"
eq:[def]
$ echo "after-eq foo=[$foo]"
after-eq foo=[def]
$ bar=set; echo "plus:[${bar:+yes}]"
plus:[yes]
$ echo "plus-empty:[${foo2:+yes}]"
plus-empty:[]
```

"If parameter is unset (i.e., does not exist) or is empty, this expansion results in the value of word. If parameter is not empty, the expansion results in the value of parameter." (TLC p. 421) — that is `:-`, and it leaves `foo` alone. `:=` differs in exactly one respect: "In addition, the value of word is assigned to parameter." (TLC p. 421). Note the book's warning that "Positional and other special parameters cannot be assigned this way." (TLC p. 421) — `${1:=x}` is an error.

`${p:?word}` is the one to reach for in scripts. "If parameter is unset or empty, this expansion causes the script to exit with an error, and the contents of word are sent to standard error." (TLC p. 421):

```console
$ cat q
#!/bin/bash
echo before
echo ${UNSET:?parameter is empty}
echo after
$ ./q
before
./q: line 3: UNSET: parameter is empty
$ echo $?
1
```

`after` never printed. That single expansion replaces this:

```bash
if [[ -z "$UNSET" ]]; then echo "$0: UNSET is not set" >&2; exit 1; fi
```

with one token that also names the variable in the message. For required inputs (`${1:?usage: $0 filename}`) it is the cheapest defensive code in the language.

## Names as data: `${!prefix*}`

"The shell has the ability to return the names of variables. This is used in some rather exotic situations." (TLC p. 422):

```console
$ echo ${!BASH*}
BASH BASHOPTS BASHPID BASH_ALIASES BASH_ARGC BASH_ARGV BASH_ARGV0 BASH_CMDS BASH_COMMAND BASH_EXECUTION_STRING BASH_LINENO BASH_LOADABLES_PATH BASH_SOURCE BASH_SUBSHELL BASH_VERSINFO BASH_VERSION
```

"both forms of the expansion perform identically" (TLC p. 422). It is the introspection primitive: useful for debugging, for enumerating configuration variables with a common prefix (`${!APP_*}`), and for the "did the caller export it?" question.

## String operations

### Length and slicing

```console
$ f="This string is long."
$ echo "'$f' is ${#f} characters long."
'This string is long.' is 20 characters long.
$ echo "${f:5}"
string is long.
$ echo "${f:5:6}"
string
$ echo "${f: -5}"
long.
$ echo "${f: -5:2}"
lo
```

"The extraction begins at offset characters from the beginning of the string and continues until the end of the string, unless length is specified." (TLC p. 423). Offsets are zero-based, which is why `${f:5}` starts at `s` of "string".

The negative-offset rule is a genuine gotcha: "If the value of offset is negative, it is taken to mean it starts from the end of the string rather than the beginning. Note that negative values must be preceded by a space to prevent confusion with the ${parameter:-word} expansion." (TLC p. 423). `${f:-5}` means "f, or 5 if empty"; `${f: -5}` means "the last five characters". One space, entirely different program.

### Cutting paths: `#`, `##`, `%`, `%%`

```console
$ p=/usr/local/bin/somefile.txt
$ echo "${p#*/}"
usr/local/bin/somefile.txt
$ echo "${p##*/}"
somefile.txt
$ echo "${p%.*}"
/usr/local/bin/somefile
$ echo "${p%%.*}"
/usr/local/bin/somefile
$ f=file.txt.zip
$ echo "${f%.*}"
file.txt
$ echo "${f%%.*}"
file
```

"The following expansions remove a leading portion of the string contained in parameter defined by pattern." (TLC p. 423) — `#` shortest match, `##` longest — and "The following are the same as the previous # and ## expansions, except they remove text from the end of the string" (TLC p. 424) with `%` and `%%`.

Mnemonic: `#` is on the left of `$` on a US keyboard, `%` on the right. Left-anchored cuts use `#`, right-anchored cuts use `%`; doubling makes it greedy. These four replace `basename`, `dirname` and most of `cut` inside scripts, with no fork:

```bash
name=${path##*/}      # basename
dir=${path%/*}        # dirname
stem=${file%.*}       # strip extension
```

The first two of those are exactly lesson 30's `basename`/`dirname` without the subprocess penalty. Note the second example above: with no dot in the directory portion, `${p%.*}` and `${p%%.*}` agree, which is why the two-dot filename `file.txt.zip` is the honest demonstration.

### Search and replace

"The following expansions perform a search-and-replace operation upon the contents of parameter" (TLC p. 424), with four anchoring forms:

```console
$ x=JPG.JPG
$ echo "${x/JPG/jpg}"
jpg.JPG
$ echo "${x//JPG/jpg}"
jpg.jpg
$ echo "${x/#JPG/jpg}"
jpg.JPG
$ echo "${x/%JPG/jpg}"
JPG.jpg
```

"In the normal form, only the first occurrence of pattern is replaced. In the // form, all occurrences are replaced. The /# form requires that the match occur at the beginning of the string, and the /% form requires the match to occur at the end of the string. In every form, /string may be omitted, causing the text matched by pattern to be deleted." (TLC p. 424).

`${x//JPG/}` is `sed 's/JPG//g'` without the process. The pattern is a *glob*, not a regex — `${x//*.JPG/}` behaves unlike the sed equivalent, which surprises people once and then never again.

### Case conversion

bash adds four conversions and two `declare` options: "bash has four parameter expansions and two declare command options to support the uppercase/lowercase conversion of strings." (TLC p. 425).

```console
$ v=aBc; echo "${v,,} ${v,} ${v^^} ${v^}"
abc aBc ABC ABc
$ declare -u up; up=aBc; echo "$up"
ABC
$ declare -l lo; lo=aBc; echo "$lo"
abc
```

"${parameter,,pattern}" lowercases everything; "${parameter,pattern}" only the first character; `^^` and `^` are their uppercase counterparts (TLC Table 34-1, p. 426). The `declare` forms are stronger — "we can force a variable to always contain the desired format no matter what is assigned to it" (TLC p. 426) — because the normalisation happens at assignment, every time.

This matters for lookups, which TLC frames as the motivating case: usernames, hostnames and SQL often compare case-insensitively, and `${input,,}` at the boundary is simpler than case-folding at every use.

### The performance point

TLC rewrites `longest-word` to use `${#j}` instead of `$(echo -n "$i" | wc -c)` and then times both: "The original version of the script takes 3.618 seconds to scan the text file, while the new version, using parameter expansion, takes only 0.06 seconds, which is a significant improvement." (TLC p. 425). Sixty times faster, same output. That is the argument for every conversion in this section: **each `$( )` around a trivial command is a fork, and expansion is free.**

## Arithmetic

```console
$ echo $((0xff))
255
$ echo $((2#11111111))
255
$ echo $(( 5 / 2 ))
2
$ echo $(( 5 % 2 ))
1
$ echo $((2**10))
1024
```

"the shell supports integer constants in any base" (TLC p. 427): `0x` hex, `0` octal, `base#number` for anything (`2#11111111` is binary 255). "Since the shell's arithmetic operates only on integers, the results of division are always whole numbers." (TLC p. 428) — 5/2 is 2, and the remainder comes from `%`.

"Calculating the remainder is useful in loops. It allows an operation to be performed at specified intervals during the loop's execution." (TLC p. 429) — TLC's `modulo` script highlights every fifth number with `if (( remainder == 0 ))`.

### Assignment inside arithmetic

"arithmetic expressions may perform assignment" (TLC p. 429):

```console
$ foo=; if (( foo = 5 )); then echo "It is true."; fi
It is true.
$ echo "foo=$foo"
foo=5
$ n=10; ((n+=5)); echo "n=$n"
n=15
$ echo "post: $((n++)) then $n"
post: 14 then 15
$ echo "pre: $((++n)) then $n"
pre: 16 then 16
```

Careful with that first one: `(( foo = 5 ))` is an *assignment* whose value is 5, so it is true — not a comparison. `(( foo == 5 ))` is the test. This is the single most common arithmetic bug in shell scripts, and it is silent.

`++` and `--` behave as in C: post-increment yields the old value, pre-increment the new. "For most shell applications, prefixing the operator will be the most useful." (TLC p. 431) — precisely because `((i++))` evaluates to 0 when `i` was 0, and a zero exit status is *failure*, so `set -e` plus `((i++))` kills the loop on its first iteration.

### Bits

```console
$ echo $((1<<4)); echo $((255>>4)); echo $((12 & 10)); echo $((12 | 10)); echo $((12 ^ 10)); echo $((~0))
16
15
8
14
6
-1
```

"These operators work at the bit level. They are used for certain kinds of low-level tasks, often involving setting or reading bit flags" (TLC p. 431) — exactly lesson 12's permission masks: `((mode & 8))` is "is the execute bit for the owner set?", and lesson 17's `umask` arithmetic is `&` with `~`.

### Ternary, and its parsing trap

```console
$ a=0; ((a<1?++a:--a)); echo "a=$a"
a=1
$ ((a<1?++a:--a)); echo "a=$a"
a=0
$ echo "$((1<2?10:20))"
$ 10
```

A toggle in one line. But "performing assignment within the expressions is not straightforward. When attempted, bash will declare an error." (TLC p. 433):

```console
$ ((a<1?a+=1:a-=1))
bash: ((: a<1?a+=1:a-=1: attempted assignment to non-variable (error token is "-=1")
$ ((a<1?(a+=1):(a-=1))); echo "a=$a"
a=1
```

"This problem can be mitigated by surrounding the assignment expression with parentheses." (TLC p. 433). Bash's arithmetic parser is not quite C; when it complains about "attempted assignment to non-variable", add parentheses.

## `bc`: when integers are not enough

"There is a well-known command line program called bc, which performs higher-level math." (TLC p. 419). TLC's use of it: floating point, arbitrary precision, and a script that computes compound interest.

**`bc` is not installed in this image**, so no transcript is possible here. The interface, from the book, is a filter:

```console
$ echo "3.14159 * 2" | bc
6.28318
$ echo "scale=4; 10/3" | bc
3.3333
$ echo "2^64" | bc
18446744073709551616
```

`scale` sets decimal places; `bc -l` loads the maths library (sine, logs). The idiom worth remembering is `$(echo "scale=2; $a / $b" | bc)` for percentages, and `awk` as the alternative when `bc` is missing (it usually is on minimal images): `awk -v a=$a -v b=$b 'BEGIN{printf "%.2f\n", a/b}'`.

## Arrays

"Arrays are variables that hold more than one value at a time." (TLC p. 437) — and the limit is stated up front: "Arrays in bash are limited to a single dimension. We can think of them as a spreadsheet with a single column." (TLC p. 438). "Array support first appeared in bash version 2. The original Unix shell program, sh, did not support arrays at all." (TLC p. 438) — which is why a `#!/bin/sh` script cannot use them (lesson 24).

### Creating and accessing

"Array variables are named just like other bash variables and are created automatically when they are accessed." (TLC p. 438):

```console
$ a[1]=foo; echo "${a[1]}"
foo
$ days=(Sun Mon Tue Wed Thu Fri Sat); echo "${days[3]}"
Wed
$ echo "${#days[@]}"
7
$ declare -a nums=(10 20 30); echo "${nums[@]}"; echo "${nums[1]}"
10 20 30
20
```

Values assigned in a list start at index 0; explicit subscripts are allowed (`days=([0]=Sun …)`, TLC p. 439). `declare -a` documents the intent and is worth using in scripts.

### `*` versus `@`, again

"The subscripts * and @ can be used to access every element in an array. As with positional parameters, the @ notation is the more useful of the two." (TLC p. 441):

```console
$ animals=("a dog" "a cat" "a fish")
$ for i in "${animals[*]}"; do echo "star:[$i]"; done
star:[a dog a cat a fish]
$ for i in "${animals[@]}"; do echo "at:[$i]"; done
at:[a dog]
at:[a cat]
at:[a fish]
$ for i in ${animals[@]}; do echo "unq:[$i]"; done
unq:[a]
unq:[dog]
...
```

"The behavior of notations ${animals[*]} and ${animals[@]} is identical until they are quoted. The * notation results in a single word containing the array's contents, while the @ notation results in three two-word strings, which matches the array's 'real' contents." (TLC p. 441). Unquoted, both are identical *and both are wrong*: six words instead of three.

**Rule: `"${arr[@]}"` is the only way to iterate an array. Every other spelling is either one long string or a word-split mess.**

### Sparse arrays and counting

```console
$ big=([100]=foo); echo "count=${#big[@]}"; echo "len0=${#big[100]}"; echo "indices=${!big[@]}"
count=1
len0=3
indices=100
```

"while we assigned our string to element 100, bash reports only one element in the array. This differs from the behavior of some other languages in which the unused elements of the array (elements 0–99) would be initialized with empty values and counted. In bash, array elements exist only if they have been assigned a value regardless of their subscript." (TLC p. 442).

`${#big[@]}` is the number of elements; `${#big[100]}` is the length of one string. The `!` form lists the subscripts that actually exist:

```console
$ foo=([2]=a [4]=b [6]=c); echo "values=${foo[@]}"; echo "indices=${!foo[@]}"
values=a b c
indices=2 4 6
```

"Like the other expansions that use * and @, the @ form enclosed in quotes is the most useful, as it expands into separate words." (TLC p. 442). For sparse arrays this is not a nicety — it is the only way to iterate the assigned elements without hitting empty ones.

### Sorting, deleting, appending

"The shell has no direct way of doing this, but it's not hard to do with a little coding." (TLC p. 443):

```console
$ arr=(f e d c b a); sorted=($(for i in "${arr[@]}"; do echo $i; done | sort)); echo "sorted=${sorted[@]}"
sorted=a b c d e f
```

"The script operates by copying the contents of the original array (a) into a second array (a_sorted) with a tricky piece of command substitution. This basic technique can be used to perform many kinds of operations on the array by changing the design of the pipeline." (TLC p. 443). Note the `( … )` around `$( … )`: that is an array assignment from a word list, so the newlines become separators.

```console
$ foo=(a b c d e f); unset 'foo[2]'; echo "${foo[@]}"; echo "indices=${!foo[@]}"
a b d e f
indices=0 1 3 4 5
$ unset foo; echo "[${foo[@]}] count=${#foo[@]}"
[] count=0
```

"unset may also be used to delete single array elements." (TLC p. 443) — and you can see the sparseness it creates: the indices jump from 1 to 3. `unset 'foo[2]'` needs the quotes, or the shell tries to glob the brackets.

Appending is `+=`, which is how you build a list in a loop without index arithmetic:

```console
$ list=(); list+=("one"); list+=("two"); echo "${list[@]} count=${#list[@]}"
one two count=2
```

### The `hours` script

TLC's worked example builds a 24-element histogram of file modification hours, and its structure is worth copying even if the report is not:

```bash
for i in {0..23}; do hours[i]=0; done          # initialise
for i in $(stat -c %y "$1"/* | cut -c 12-13); do
      j="${i#0}"; ((++hours[j])); ((++count))
done
```

"There is no special requirement to prepare arrays prior to use, but our script needs to ensure that no element is empty." (TLC p. 440) — the initialisation loop exists so that `hours[j]` is numerically 0 rather than unset when averaged or printed. And `${i#0}` is lesson 31's `#` operator turning `08` into `8`; without it, `hours[08]` is an *octal* subscript, and `hours[09]` is a syntax error. That is the octal trap from `echo $((010))` (which is 8) showing up in an array index.

### Associative arrays

"Associative arrays" (TLC p. 443 onwards) use strings as subscripts:

```console
$ declare -A map; map[host]=e2b.local; map[port]=3000
$ echo "host=${map[host]} port=${map[port]}"
host=e2b.local port=3000
$ for k in "${!map[@]}"; do echo "  $k -> ${map[$k]}"; done
  port -> 3000
  host -> e2b.local
```

`declare -A` is mandatory — without it, `map[host]` is an arithmetic subscript that evaluates `host` as a variable (usually to 0), which is a bug that produces plausible-looking output. Iteration order is unspecified; if you need order, sort the keys.

## Why it works

Every expansion in this lesson is performed by the shell **in the same process**, on strings it already holds. That is why they are microseconds and why they compose: `${path##*/}` cuts, `${name%.*}` strips, `${x//a/b}` replaces, `${v,,}` folds case — no subprocess, no quoting hazards, no pipeline to debug.

Arithmetic is a separate little evaluator inside bash with C-like operators and *integer* semantics, and arrays are hash tables with integer keys (or string keys under `declare -A`) that expose the same `[@]`/`[*]` quoting rules as the positional parameters — because both are the same mechanism underneath.

## When to use what

| Need | Use |
| --- | --- |
| Default value | `${v:-default}` |
| Required value | `${v:?message}` |
| Set-if-empty | `${v:=default}` |
| Substitute only if set | `${v:+alt}` |
| Length | `${#v}` |
| Substring | `${v:offset:length}` |
| Basename / dirname | `${p##*/}` / `${p%/*}` |
| Strip extension | `${f%.*}` |
| Replace text | `${v//old/new}` |
| Upper/lower | `${v^^}` / `${v,,}` |
| Integer maths | `$(( ))` |
| Compare integers | `(( ))` |
| Bit flags | `$(( x & mask ))` |
| Floating point | `bc -l`, or `awk` |
| A list of values | array + `"${a[@]}"` |
| A lookup table | `declare -A` + `"${!m[@]}"` |

## Limits and failure modes

- **Unquoted expansions split and glob** — the perpetual bug.
- **`${v:-5}` is not `${v: -5}`**; the space changes the meaning.
- **`(( x = 5 ))` assigns; `(( x == 5 ))` compares**, and both return a usable status.
- **`((i++))` fails when `i` was 0**, so it interacts badly with `set -e`.
- **Division is integer only**; `5/2` is 2 and there is no warning.
- **Leading zeros are octal**: `$((010))` is 8 and `$((08))` is an error. `${i#0}` is the fix.
- **Arithmetic assignment inside a ternary needs parentheses** (bash's parser is not C's).
- **`${v//pat/new}` uses globs**, not regexes.
- **`${#arr[@]}` counts assigned elements**, not the highest index; sparse arrays lie about "size".
- **Unquoted `"${arr[*]}"` versus `"${arr[@]}"`**: only the latter preserves element boundaries.
- **Associative arrays need `declare -A`**, and iterating them is unordered.
- **`unset 'a[2]'`** must be quoted, or the brackets are globbed.

## Connections

- **Lesson 25** introduced `$var`, braces, `$( )` and `$(( ))`; this is the complete set.
- **Lesson 30**'s `basename`, `expr` and `cut` are all replaceable by the expansions here.
- **Lesson 27**'s `(( ))` truth tests share this arithmetic evaluator.
- **Lesson 29**'s `read -a` fills arrays; `IFS` decides the elements.
- **Lesson 12**'s permission bits are a bit-mask exercise for `&`, `|`, `~`.
- **Lesson 08**'s `sed` and **lesson 10**'s text tools do the same jobs at higher cost when the data is large.
- **Lesson 38**'s deploy script keeps its host list in an array and its options in an associative one.

## Check yourself

1. `${v:-x}` versus `${v:=x}` — what is the difference after the expansion?
2. What does `${1:?usage: $0 file}` do that an `if` would have to spell out?
3. Why does `${p##*/}` produce a basename while `${p#*/}` does not?
4. `((n = 0))` in an `if` — true or false, and why?
5. Why is `$((08))` an error while `$((8))` is not?
6. `${#a[@]}` is 1 but you assigned `a[100]`. Why?
7. What does `"${arr[@]}"` preserve that `"${arr[*]}"` does not?
8. Why does `declare -A` matter for `map[key]=value`?

### Answers

1. `:-` yields the default and leaves `v` empty; `:=` yields the default *and assigns it*, so `v` is now set.
2. It prints `usage: $0 file` to stderr and exits nonzero if `$1` is unset or empty — both the message and the abort, including the script name, in one token.
3. `#` removes the shortest match of `*/` (up to and including the first slash); `##` removes the longest (up to the last slash), leaving only the last path component.
4. False: the value of the assignment is 0, and arithmetic truth means nonzero. `((n = 1))` would be true.
5. A leading zero means octal, and `8` is not a valid octal digit. Strip the zero (`${i#0}`) or use `10#08`.
6. Bash arrays are sparse: elements exist only where assigned, so the count is the number of assigned elements, not the highest index plus one.
7. Element boundaries. `[@]` expands to one word per element; `[*]` joins them with the first `IFS` character, and unquoted forms re-split everything.
8. Without `-A` the subscript is evaluated arithmetically, so `map[key]` means `map[<value of key>]` — usually index 0 — and the assignment silently goes to the wrong element.

## Exercises

1. Write a script that requires two arguments using `${1:?}` and `${2:?}`, and confirm the exit status is nonzero when one is missing.
2. Use `${v:=default}` and then print `$v` to prove the assignment happened; repeat with `:-` and explain the difference in output.
3. Take a path `/a/b/c/file.tar.gz` and produce `file`, `file.tar.gz`, `a/b/c`, and `.gz` using only expansions.
4. Replace a `sed 's/foo/bar/g'` in an existing script with `${v//foo/bar}` and check the output is identical for a string with three occurrences.
5. Print a countdown from 10 to 1 using `((n--))`, then run it again under `set -e` and explain why it stops early.
6. Create an array from `ls`, iterate it with `"${arr[@]}"`, then with `"${arr[*]}"`, then unquoted. Show the three different word counts.
7. Build a histogram like `hours`: initialise `{0..23}`, fill it from `date +%H` values, and print it. Watch for `08` and `09`.
8. Fill an associative array from `/etc/passwd` (`user` → `shell`) and print it sorted by key.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Programs work on smaller data | TLC p. 419 | "Computer programs are all about working with data. In past chapters, we have focused on processing data at the file level. However, many programming problems need to be solved using smaller units of data such as strings and numbers." |
| bc does higher-level math | TLC p. 419 | "There is a well-known command line program called bc, which performs higher-level math." |
| Quote expansions | TLC p. 420 | "It’s always good practice to enclose parameter expansions in double quotes to prevent unwanted word splitting, unless there is a specific reason not to. This is especially true when dealing with filenames since they can often include embedded spaces and other assorted nastiness." |
| Braces are needed next to text | TLC p. 420 | "This has no effect on the expansion but is required if the variable is adjacent to other text, which may confuse the shell." |
| Braces for positional parameters | TLC p. 420 | "We have also seen that positional parameters greater than nine can be accessed by surrounding the number in braces." |
| :- yields a default | TLC p. 421 | "If parameter is unset (i.e., does not exist) or is empty, this expansion results in the value of word. If parameter is not empty, the expansion results in the value of parameter." |
| := also assigns | TLC p. 421 | "In addition, the value of word is assigned to parameter." |
| Special parameters cannot be assigned | TLC p. 421 | "Positional and other special parameters cannot be assigned this way." |
| :? exits with an error | TLC p. 421 | "If parameter is unset or empty, this expansion causes the script to exit with an error, and the contents of word are sent to standard error." |
| :+ only if set | TLC p. 422 | "If parameter is unset or empty, the expansion results in nothing. If parameter is not empty, the value of word is substituted for parameter; however, the value of parameter is not changed." |
| Name expansion | TLC p. 422 | "This expansion returns the names of existing variables with names beginning with prefix." |
| ${#p} is the length | TLC p. 422 | "expands into the length of the strin" |
| Substring semantics | TLC p. 423 | "The extraction begins at offset characters from the beginning of the string and continues until the end of the string, unless length is specified." |
| Negative offsets | TLC p. 423 | "If the value of offset is negative, it is taken to mean it starts from the end of the string rather than the beginning. Note that negative values must be preceded by a space to prevent confusion with the ${parameter:-word} expansion." |
| # strips from the front | TLC p. 423 | "The following expansions remove a leading portion of the string contained in parameter defined by pattern." |
| % strips from the end | TLC p. 424 | "The following are the same as the previous # and ## expansions, except they remove text from the end of the string contained in parameter rather than from the beginning." |
| Search and replace | TLC p. 424 | "The following expansions perform a search-and-replace operation upon the contents of parameter" |
| Replace anchoring | TLC p. 424 | "In the normal form, only the first occurrence of pattern is replaced. In the // form, all occurrences are replaced. The /# form requires that the match occur at the beginning of the string, and the /% form requires the match to occur at the end of the string. In every form, /string may be omitted, causing the text matched by pattern to be deleted." |
| Case conversion exists twice | TLC p. 425 | "bash has four parameter expansions and two declare command options to support the uppercase/lowercase conversion of strings." |
| 3.618s to 0.060s | TLC p. 425 | "The original version of the script takes 3.618 seconds to scan the text file, while the new version, using parameter expansion, takes only 0.06 seconds, which is a significant improvement." |
| declare forces a format | TLC p. 426 | "we can force a variable to always contain the desired format no matter what is assigned to it" |
| Bases | TLC p. 427 | "the shell supports integer constants in any base" |
| Integer division | TLC p. 428 | "Since the shell’s arithmetic operates only on integers, the results of division are always whole numbers." |
| Modulo in loops | TLC p. 429 | "Calculating the remainder is useful in loops. It allows an operation to be performed at specified intervals during the loop’s execution." |
| Arithmetic assignment | TLC p. 429 | "arithmetic expressions may perform assignment" |
| Prefix increments preferred | TLC p. 431 | "For most shell applications, prefixing the operator will be the most useful." |
| Bit operations | TLC p. 431 | "These operators work at the bit level. They are used for certain kinds of low-level tasks, often involving setting or reading bit flags" |
| Ternary needs parens for assignment | TLC p. 433 | "This problem can be mitigated by surrounding the assignment expression with parentheses." |
| No assignment in ternary | TLC p. 433 | "performing assignment within the expressions is not straightforward. When attempted, bash will declare an error." |
| Arrays hold multiple values | TLC p. 437 | "Arrays are variables that hold more than one value at a time." |
| One dimension only | TLC p. 438 | "Arrays in bash are limited to a single dimension. We can think of them as a spreadsheet with a single column." |
| bash 2 added arrays | TLC p. 438 | "Array support first appeared in bash version 2. The original Unix shell program, sh, did not support arrays at all." |
| Arrays are created on access | TLC p. 438 | "Array variables are named just like other bash variables and are created automatically when they are accessed." |
| List assignment | TLC p. 439 | "we could do this:" |
| @ is more useful | TLC p. 441 | "The subscripts * and @ can be used to access every element in an array. As with positional parameters, the @ notation is the more useful of the two." |
| * differs only when quoted | TLC p. 441 | "The behavior of notations ${animals[*]} and ${animals[@]} is identical until they are quoted. The * notation results in a single word containing the array’s contents, while the @ notation results in three two-word strings, which matches the array’s “real” contents." |
| Sparse arrays | TLC p. 442 | "while we assigned our string to element 100, bash reports only one element in the array. This differs from the behavior of some other languages in which the unused elements of the array (elements 0–99) would be initialized with empty values and counted. In bash, array elements exist only if they have been assigned a value regardless of their subscript." |
| Subscript listing | TLC p. 442 | "Like the other expansions that use * and @, the @ form enclosed in quotes is the most useful, as it expands into separate words." |
| No built-in sort | TLC p. 443 | "The shell has no direct way of doing this, but it’s not hard to do with a little coding." |
| The sort technique | TLC p. 443 | "The script operates by copying the contents of the original array (a) into a second array (a_sorted) with a tricky piece of command substitution. This basic technique can be used to perform many kinds of operations on the array by changing the design of the pipeline." |
| unset deletes elements | TLC p. 443 | "unset may also be used to delete single array elements." |
| Initialise before use | TLC p. 440 | "There is no special requirement to prepare arrays prior to use, but our script needs to ensure that no element is empty." |
