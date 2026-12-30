# Regular expressions and grep

Lesson 9 ended with a warning: an unquoted `*` reaches the command only if the shell failed to expand it, and then "it's up to the command to decide what it wants to do" (HLW PDF p. 30). This lesson is what `grep` decides — and the pattern language it decides with is not the shell's.

"Simply put, regular expressions are symbolic notations used to identify patterns in text. In some ways, they resemble the shell's wildcard method of matching file and pathnames but on a much grander scale." (TLC p. 226). The resemblance is the trap: `*` means "any number of characters" in both, and almost nothing else lines up.

## grep

"The name grep is actually derived from the phrase "global regular expression print," so we can see that grep has something to do with regular expressions. In essence, grep searches text files for text matching a specified regular expression and outputs any line containing a match to standard output." (TLC p. 226).

The shape is `grep [options] regex [file...]`. The options that pay for themselves immediately (TLC Table 19-1, pp. 226–227):

| option | long form | what it does |
| --- | --- | --- |
| `-i` | `--ignore-case` | ignore case |
| `-v` | `--invert-match` | print lines that do **not** match |
| `-c` | `--count` | count matching lines instead of printing them |
| `-l` | `--files-with-matches` | print only names of files that contain a match |
| `-L` | `--files-without-match` | print only names of files that do not |
| `-n` | `--line-number` | prefix each line with its line number |
| `-h` | `--no-filename` | suppress filenames in multi-file output |

Ward gives the reason multi-file search matters: "The grep command is extraordinarily handy when operating on multiple files at once because it prints the filename in addition to the matching line." (HLW PDF p. 31).

Set up the book's fixtures and check that for real — with this machine's two genuinely different binary directories:

```console
$ ls /usr/bin > dirlist-usr-bin.txt
$ ls /usr/sbin > dirlist-sbin.txt
$ ls /usr/share > dirlist-share.txt
$ wc -l dirlist*.txt
 216 dirlist-sbin.txt
  62 dirlist-share.txt
 635 dirlist-usr-bin.txt
 913 total
$ grep bzip dirlist*.txt
dirlist-usr-bin.txt:bzip2
dirlist-usr-bin.txt:bzip2recover
$ grep -l zip dirlist*.txt
dirlist-usr-bin.txt
$ grep -L bzip dirlist*.txt
dirlist-sbin.txt
dirlist-share.txt
$ grep -c zip dirlist-usr-bin.txt
16
$ grep -n '^zip' dirlist-usr-bin.txt | head -2
626:zip
627:zipcloak
```

`-l` and `-L` are complements: which files matched, and which did not. `-c` counted 16 lines, which agrees with lesson 8's `grep -c zip` on the same directory — two independent routes to the same fact.

A word on the book's own fixtures: Shotts builds `dirlist-bin.txt` and `dirlist-usr-bin.txt` as separate files. On this machine `/bin` is a symlink to `/usr/bin`, so those two files would be identical and every match would be printed twice. The machine's layout is not the book's, and a lesson that hid that would be teaching a fiction.

## Literals, metacharacters, and why quoting is not optional

"While it might not seem apparent, our grep searches have been using regular expressions all along, albeit very simple ones." (TLC p. 227). In `bzip`, all four characters are *literals* — a match happens "only if the line in the file contains at least four characters and that somewhere in the line the characters b, z, i, and p are found in that order, with no other characters in between" (TLC p. 227).

Everything else in this list is a metacharacter (TLC p. 228):

```
^ $ . [ ] { } - ? * + ( ) | \
```

Nearly every one of those also means something to the shell — `*`, `?`, `[`, `]`, `{`, `}`, `|`, `(`, `)` are all expansion syntax from lesson 9. So:

> "When we pass regular expressions containing metacharacters on the command line, it is vital that they be enclosed in quotes to prevent the shell from attempting to expand them." (TLC p. 228)

Here is what happens when you forget. With a file named `zzz.txt` in the directory:

```console
$ echo zz*
zzz.txt
$ grep zz* names.txt; echo "status=$?"
status=1
$ grep 'zz*' names.txt
zip
bzip2
gzip
foo.zip
zipcloak
status=0
```

The unquoted version became `grep zzz.txt names.txt` — grep searched for the *text* "zzz.txt" inside `names.txt` and found nothing. No error, exit status 1, silence. That is the worst kind of bug: a quiet wrong answer. Single quotes are the habit; double quotes work too and let `$` through, which matters the day you build a pattern from a variable (lesson 25).

## The dot: any single character

"The first metacharacter we will look at is the dot (.) or period character, which is used to match any character. If we include it in a regular expression, it will match any character in that character position." (TLC p. 228).

```console
$ cat names.txt
zip
bzip2
gzip
foo.zip
zipcloak
Zip
$ grep '.zip' names.txt
bzip2
gzip
foo.zip
```

Three matches and two instructive absences. `zip` did not match "because the inclusion of the dot metacharacter in our regular expression increased the length of the required match to four characters, and because the name zip contains only three, it does not match" (TLC p. 228). And `zipcloak` did not match because the dot must match *something* — `.zip` needs a character before `zip`, and in `zipcloak` the `zip` starts the line.

Ward's two-line summary is worth keeping next to it: ".* matches any number of characters (like the * in wildcards)" and ". matches one arbitrary character" (HLW PDF p. 31). `.*` is greedy in effect, but the POSIX rule is *leftmost-longest* — the match starts as early as possible and then extends as far as possible:

```console
$ echo 'a1b2c' | grep -Eo '[0-9].*[0-9]'
1b2
```

`-o` prints only the matched part (a GNU extension). The match is `1b2`, not `1` or `1b2c` — leftmost start, longest end.

## Anchors

"The caret (^) and dollar sign ($) are treated as anchors in regular expressions. This means they cause the match to occur only if the regular expression is found at the beginning of the line (^) or at the end of the line ($)." (TLC p. 228).

```console
$ grep -h '^zip' dirlist-usr-bin.txt
zip
zipcloak
zipdetails
zipgrep
zipinfo
zipnote
zipsplit
$ grep -h 'zip$' dirlist-usr-bin.txt
funzip
gunzip
gzip
streamzip
unzip
zip
$ grep -h '^zip$' dirlist-usr-bin.txt
zip
```

Three different questions from one string: starts with, ends with, is. `grep` is unanchored by default — it prints the line if the pattern matches *anywhere* — which is the single biggest difference from `find -regex` (below). And the empty pattern is not an error: "the regular expression ^$ (a beginning and an end with nothing in between) will match blank lines" (TLC p. 229).

```console
$ printf 'a\n\nb\n' > blank.txt
$ grep -c '^$' blank.txt
1
```

## The crossword helper

Shotts uses `/usr/share/dict/words` — "your Linux system contains a dictionary" (TLC p. 229) — to answer "a five-letter word whose third letter is `j` and last letter is `r`".

On this machine the directory exists but is **empty**: there is no words file, so the book's transcript cannot be reproduced. The regular expression can, against a list typed for the purpose:

```console
$ cat words.txt
major
Major
majer
majr
majors
majar
$ grep -i '^..j.r$' words.txt
major
Major
majer
majar
```

Read the expression as a length contract: `^` start, `..` exactly two characters, `j` a literal, `.` one character, `r` a literal, `$` end — five characters, third is `j`, fifth is `r`. `majr` fails (four characters), `majors` fails (six). This is the moment regular expressions stop looking like line noise and start looking like a specification.

If you want the real thing, install `words`/`wamerican` from your distribution — the lesson does not pretend to have run it here.

## Bracket expressions

"With bracket expressions, we can specify a set of characters (including characters that would otherwise be interpreted as metacharacters) to be matched." (TLC p. 230).

```console
$ grep '[bg]zip' names.txt
bzip2
gzip
$ grep '[^bg]zip' names.txt
foo.zip
```

"A set may contain any number of characters, and metacharacters lose their special meaning when placed within brackets." (TLC p. 230) — with two exceptions: `^` negates *only when first*, and `-` builds ranges.

```console
$ printf 'a-b\nAX\n9\n' > dash.txt
$ grep '[-AZ]' dash.txt
a-b
AX
```

`[-AZ]` means "a dash, an A, or a Z" because the dash is first. Anywhere else it is a range, and it is how you say "any uppercase letter":

```console
$ grep '^[A-Z]' dirlist-share.txt
ImageMagick-6
X11
$ grep '^[[:upper:]]' dirlist-share.txt
ImageMagick-6
X11
```

Two forms, same answer on this machine. But the book spends three pages on a case where they do **not** agree, and it is worth understanding rather than skipping.

### Why `[A-Z]` can be wrong

Shotts shows `ls /usr/sbin/[A-Z]*` matching lowercase names, and explains: a range in *dictionary* collation order includes all letters except lowercase `a`, because the order is `aAbBcC…` rather than ASCII's `ABC…abc…` (TLC pp. 231–232). The cause is the locale, visible in the environment:

```console
$ echo "[$LANG]"
[]
$ locale | head -3
LANG=
LANGUAGE=
LC_CTYPE="POSIX"
$ locale -a
C
C.utf8
POSIX
```

This sandbox has **no locale set and only the C/POSIX locales installed**, so `[A-Z]` here means exactly the 26 ASCII uppercase letters and the book's surprise does not reproduce. On a desktop with `LANG=en_US.UTF-8` it does — and `LC_ALL=en_US.UTF-8` cannot even be set here, because that locale is not installed. The honest form of this lesson is: the behaviour is real, it is locale-dependent, and the portable fix is POSIX character classes, which is exactly what Shotts recommends:

| class | meaning | class | meaning |
| --- | --- | --- | --- |
| `[:alnum:]` | letters and digits | `[:lower:]` | lowercase letters |
| `[:alpha:]` | letters | `[:print:]` | printable characters |
| `[:blank:]` | space and tab | `[:punct:]` | punctuation |
| `[:cntrl:]` | control codes | `[:space:]` | all whitespace |
| `[:digit:]` | 0–9 | `[:upper:]` | uppercase letters |
| `[:graph:]` | visible characters | `[:xdigit:]` | hex digits |
| `[:word:]` | alnum plus `_` | | |

(TLC Table 19-2, p. 233.) They work inside brackets — `[[:upper:]]` — and, as lesson 5 showed, in shell globs too, where the collation problem is identical.

## BRE and ERE: two dialects, one program

"POSIX also splits regular expression implementations into two kinds: basic regular expressions (BRE) and extended regular expressions (ERE)." (TLC p. 234). With BRE the metacharacters are `^ $ . [ ] *`; with ERE you also get `( ) { } ? + |` (TLC pp. 234–235). And the twist: "the (, ), {, and } characters are treated as metacharacters in BRE if they are escaped with a backslash, whereas with ERE, preceding any metacharacter with a backslash causes it to be treated as a literal" (TLC p. 235).

You can watch the dialect change the meaning of the same pattern:

```console
$ echo 'a+b' | grep -c 'a+b'
1
$ echo 'a+b' | grep -Ec 'a+b'
0
$ echo 'aaa' | grep -c 'a\{3\}'
1
$ echo 'aaa' | grep -cE 'a{3}'
1
```

In BRE, `+` is an ordinary character, so `a+b` matched the literal text. In ERE it is a quantifier, so `a+b` means "one or more a's followed by b", which `a+b` does not satisfy. Braces are the other way round: escaped in BRE, bare in ERE.

GNU `grep` gives you ERE with `-E`, and `egrep` is the traditional synonym — "There is also a more powerful variant called egrep (which is just a synonym for grep -E)" (HLW PDF p. 31). Everything below uses `-E`.

## Alternation and grouping

"Alternation … is the facility that allows a match to occur from among a set of expressions. Just as a bracket expression allows a single character to match from a set of specified characters, alternation allows matches from a set of strings or other regular expressions." (TLC p. 235).

```console
$ echo AAA | grep -E 'AAA|BBB'
AAA
$ echo CCC | grep -E 'AAA|BBB'; echo "status=$?"
status=1
```

And the precedence lesson, which is the best small demonstration in the chapter. Grouped:

```console
$ grep -Eh '^(bz|gz|zip)' dirlist-usr-bin.txt
bzcat
bzcmp
bzdiff
bzegrep
bzexe
bzfgrep
bzgrep
bzip2
bzip2recover
bzless
bzmore
gzexe
gzip
zip
zipcloak
zipdetails
zipgrep
zipinfo
zipnote
zipsplit
```

Nineteen lines, all *starting* with one of the three. Ungrouped, the anchor binds only to `bz`: "Had we left off the parentheses, the meaning of this regular expression changes to match any filename that begins with bz or contains gz or contains zip" (TLC p. 236):

```console
$ grep -Eh '^bz|gz|zip' dirlist-usr-bin.txt
bunzip2
bzcat
...
funzip
gunzip
...
streamzip
unzip
unzipsfx
zip
...
```

Twenty-eight lines. `|` binds loosest, so the anchor applies to the first branch alone. Group when you mean "all of these".

## Quantifiers

**`?` — zero or one.** "This quantifier means, in effect, "make the preceding element optional."" (TLC p. 236).

```console
$ echo color | grep -E 'colou?r'
color
$ echo colour | grep -E 'colou?r'
colour
```

Shotts' phone-number exercise uses it to make the parentheses optional, escaping them because in ERE they are metacharacters:

```console
$ P='^\(?[0-9]{3}\)? [0-9]{3}-[0-9]{4}$'
$ for n in '(555) 123-4567' '555 123-4567' '5555 123-4567' 'AAA 123-4567'; do
>   printf '%-18s %s\n' "$n" "$(echo "$n" | grep -Ec "$P")"; done
(555) 123-4567     1
555 123-4567       1
5555 123-4567      0
AAA 123-4567       0
```

One matching line, one matching line, none, none — validation, not just search. He notes it "is not perfect as it still allows mismatched parentheses around the area code, but it will perform the first stage of a verification" (TLC p. 237).

**`*` — zero or more.** A sentence: "it starts with an uppercase letter, then contains any number of uppercase and lowercase letters and spaces, and ends with a period" (TLC p. 237):

```console
$ echo 'This works.' | grep -E '[[:upper:]][[:upper:][:lower:] ]*\.'
This works.
$ echo 'this does not' | grep -E '[[:upper:]][[:upper:][:lower:] ]*\.'; echo "status=$?"
status=1
```

The escaped `\.` is a literal period — the second use of the backslash from lesson 9.

**`+` — one or more.** "The + metacharacter works much like the *, except it requires at least one instance of the preceding element to cause a match." (TLC p. 238).

```console
$ echo 'This that' | grep -E '^([[:alpha:]]+ ?)+$'
This that
$ echo 'abc  d' | grep -E '^([[:alpha:]]+ ?)+$'; echo "status=$?"
status=1
```

`abc  d` fails because two spaces are not allowed by ` ?`. This pattern — "one or more words separated by single spaces" — is the standard way to validate that a line has no double spaces.

**`{n,m}` — counted.** Four forms: `{n}`, `{n,m}`, `{n,}`, `{,m}` (TLC Table 19-3, p. 238).

```console
$ printf 'ab\nabb\nabbb\nabbbb\n' > bs.txt
$ grep -E '^ab{2,3}$' bs.txt
abb
abbb
```

And the compression Shotts demonstrates on the phone pattern — `[0-9][0-9][0-9]` becomes `[0-9]{3}` — plus a rejection test:

```console
$ echo '5555 123-4567' | grep -Ec '^\(?[0-9]{3}\)? [0-9]{3}-[0-9]{4}$'
0
```

## Putting it to work

The book's validation exercise generates a phone list and finds the malformed entries. `RANDOM` gives 0–32767, so slicing produces occasional short numbers — the same bug on any machine:

```console
$ for i in {1..10}; do echo "(${RANDOM:0:3}) ${RANDOM:0:3}-${RANDOM:0:4}" >> phonelist.txt; done
$ cat phonelist.txt
(111) 210-883
(154) 255-2358
(136) 912-2717
(225) 172-1926
(179) 236-5184
(102) 179-2081
(108) 567-2360
(914) 425-2504
(892) 176-3228
(675) 197-2140
$ grep -Ev '^\([0-9]{3}\) [0-9]{3}-[0-9]{4}$' phonelist.txt
(111) 210-883
```

"Here we use the -v option to produce an inverse match so that we will output only the lines in the list that do not match the specified expression. The expression itself includes the anchor metacharacters at each end to ensure that the number has no extra characters at either end." (TLC p. 240). Anchors plus `-v` is the whole of input validation in one line.

Shotts then points three other tools at the same language:

- **`find -regex`** — but with a crucial difference: "Whereas grep will print a line when the line contains a string that matches an expression, find requires that the pathname exactly match the regular expression." (TLC p. 240). Hence `.*` at both ends in `find . -regex '.*[^-_./0-9a-zA-Z].*'`, which he uses to find filenames with spaces. Lesson 13 covers `find`.
- **`locate --regex`** — a filesystem-wide index search (TLC p. 241). `locate` is **not installed** in this sandbox, so that section stays book-derived.
- **`less` and `vim`** — `/pattern` searches forward in both, using the same POSIX syntax, with the BRE/ERE split visible in vim's escaped braces (TLC pp. 241–242).

`zgrep` — grep that reads compressed files — is present, and the book's closing trick uses it to find which man pages discuss regular expressions:

```console
$ zgrep --version | head -1
zgrep (grep) 3.8
```

The full command in the book is `zgrep -El 'regex|regular expression' *.gz` in `/usr/share/man/man1` (TLC p. 243) — impossible here for the reason lesson 6 documented: this machine has an empty `man1` directory.

## Why it works

`grep` is a streaming line matcher. It reads a line, asks whether the pattern matches *somewhere* in it, prints the line if so, and moves on. That single sentence explains the whole chapter's behaviour: unanchored by default, one line at a time (so `.` never crosses a newline), longest match wins, and the exit status is a three-way answer — 0 for a match, 1 for no match, 2 for a real error such as a missing file:

```console
$ grep foo nope.txt; echo "status=$?"
grep: nope.txt: No such file or directory
status=2
```

That `1`-vs-`2` distinction is what makes `if grep -q pattern file; then` safe in a script (lesson 29): "no match" is not a failure to report, "cannot open the file" is.

The regular expression engine behind it — POSIX leftmost-longest matching — is why `[0-9].*[0-9]` on `a1b2c` yields `1b2` and not `1`: the engine takes the earliest possible start, then the longest possible match from there.

## When to use grep, and when not to

Use it for line-oriented questions: does this file contain the string, which lines, how many, which files. That covers most log triage and most of the rest of this level.

Do not use it when the data is structured (a JSON or CSV field, which wants a parser), when the pattern has to span lines (grep is line-oriented by design — `-z` and `pcre2` tricks aside), or when you actually want to *change* text (that is `sed`, lesson 12). And do not reach for a clever regex before trying `-F` for fixed strings — grep is dramatically faster when it does not have to run the engine.

## Limits and failure modes

- **Unquoted patterns are expanded by the shell first** — the `zz*` example above silently searched for the wrong text.
- **`[A-Z]` depends on the locale**; `[[:upper:]]` does not. This machine cannot even demonstrate the difference, which is itself the lesson: check `locale` before trusting a range.
- **`-E` is not optional** for `+ ? { } | ( )`; in BRE they are literal or need backslashes, and the failure is a silent non-match, not an error.
- **`grep pattern *` searches files, not names** — for filenames use `find`/globs, or `ls | grep`.
- **`.` does not match a newline**, so a pattern cannot span lines.
- **Exit status is 0/1/2**, and `-q` silences the output while keeping the status: `if grep -q x f; then`.
- **Back references** — the one BRE feature this chapter defers — arrive with `sed` in lesson 12, where they are actually useful.
- **`egrep` is deprecated** (GNU prints no warning only because it symlinks `grep -E`); prefer `grep -E`.

## Connections

- **Lesson 5** was globbing; **lesson 9** explained why an unquoted pattern gets mangled first, and this lesson shows the consequence.
- **Lesson 8** used `grep` as a filter; this lesson is the language underneath it.
- **Lesson 11** (`sort`, `uniq`, `cut`, `paste`) and **lesson 12** (`sed`, `awk`) all speak the same language.
- **Lesson 13** is `find`, including the `-regex` exact-match difference.
- **Lessons 29–31** turn `grep -q`'s exit status into control flow.

## Check yourself

1. Why did `grep '.zip' names.txt` not match the line `zip`?
2. What does the pattern `^$` match, and why is that useful?
3. `grep -Eh '^(bz|gz|zip)'` returns 19 lines and `grep -Eh '^bz|gz|zip'` returns 28. Explain the difference.
4. In BRE, `echo 'a+b' | grep 'a+b'` matches; with `-E` it does not. Why?
5. What are the three exit statuses of `grep`, and which one must a script not treat as an error?

### Answers

1. `.` matches exactly one character, so `.zip` needs four characters; `zip` has three. (And `zipcloak` misses for the same length reason at the other end.)
2. A blank line — start anchor immediately followed by end anchor. It counts empty lines, and finds them in files that should not have any.
3. Without parentheses, `|` splits the whole expression, so the anchor applies only to the first branch: "starts with bz" OR "contains gz" OR "contains zip". With parentheses the anchor applies to the group.
4. In BRE `+` is an ordinary character, so the pattern is the literal text `a+b`. In ERE `+` is a quantifier meaning "one or more", so `a+b` requires at least one `a` then a `b`.
5. 0 = matched, 1 = no match, 2 = error (missing file, bad pattern). `1` is a normal answer, not a failure.

## Exercises

1. Build the three `dirlist*.txt` files and answer: which directories contain a program whose name starts with a digit? With a dash? With an uppercase letter?
2. Write a validation pattern for a date in `YYYY-MM-DD` form, test it against five good and five bad strings, and check that `2023-13-45` is rejected by a stricter version.
3. Reproduce the unquoted-glob bug deliberately: create a file whose name matches your pattern prefix, run both forms, and compare exit statuses.
4. Use `grep -c` and `wc -l` to show that `grep -v` and `grep` partition a file's lines — the counts must add up exactly.
5. Take the crossword pattern and generalise it: find every five-letter word with a `j` in the third position, whatever its last letter. Which character class replaces the trailing `r`?

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Regular expressions identify patterns in text | TLC p. 226 | "Simply put, regular expressions are symbolic notations used to identify patterns in text." |
| grep means "global regular expression print" | TLC p. 226 | "The name grep is actually derived from the phrase "global regular expression print," so we can see that grep has something to do with regular expressions." |
| grep prints every line containing a match | TLC p. 226 | "In essence, grep searches text files for text matching a specified regular expression and outputs any line containing a match to standard output." |
| Simple searches are already regexes | TLC p. 227 | "While it might not seem apparent, our grep searches have been using regular expressions all along, albeit very simple ones." |
| Bracket-adjacent literals must appear in order | TLC p. 227 | "a match will occur only if the line in the file contains at least four characters and that somewhere in the line the characters b, z, i, and p are found in that order, with no other characters in between" |
| Regexes must be quoted | TLC p. 228 | "When we pass regular expressions containing metacharacters on the command line, it is vital that they be enclosed in quotes to prevent the shell from attempting to expand them." |
| Dot matches any one character | TLC p. 228 | "The first metacharacter we will look at is the dot (.) or period character, which is used to match any character." |
| Dot raises the length requirement | TLC p. 228 | "This is because the inclusion of the dot metacharacter in our regular expression increased the length of the required match to four characters" |
| `^` and `$` anchor to line ends | TLC p. 228 | "The caret (^) and dollar sign ($) are treated as anchors in regular expressions." |
| `^$` matches blank lines | TLC p. 229 | "Note that the regular expression ^$ (a beginning and an end with nothing in between) will match blank lines." |
| Brackets match one character from a set | TLC p. 230 | "With bracket expressions, we can specify a set of characters (including characters that would otherwise be interpreted as metacharacters) to be matched." |
| Metacharacters are ordinary inside brackets | TLC p. 230 | "A set may contain any number of characters, and metacharacters lose their special meaning when placed within brackets." |
| Ranges abbreviate letter sets | TLC p. 231 | "By using a three-character range, we can abbreviate the 26 letters." |
| Dictionary collation changes `[A-Z]` | TLC p. 232 | "A character range of [A-Z] when interpreted in dictionary order includes all of the alphabetic characters except the lowercase a, hence our results." |
| Character classes exist for portability | TLC p. 233 | "the POSIX standard includes a number of character classes that provide useful ranges of characters" |
| Classes work in both globs and regexes | TLC p. 233 | "We show it here because POSIX character classes can be used for both." |
| BRE and ERE differ by metacharacters | TLC p. 234 | "POSIX also splits regular expression implementations into two kinds: basic regular expressions (BRE) and extended regular expressions (ERE)." |
| Braces are metacharacters in BRE only when escaped | TLC p. 235 | "the (, ), {, and } characters are treated as metacharacters in BRE if they are escaped with a backslash" |
| Alternation matches from a set of expressions | TLC p. 235 | "alternation allows matches from a set of strings or other regular expressions" |
| Grouping changes what the anchor applies to | TLC p. 236 | "Had we left off the parentheses, the meaning of this regular expression changes to match any filename that begins with bz or contains gz or contains zip" |
| `?` makes an element optional | TLC p. 236 | "This quantifier means, in effect, "make the preceding element optional."" |
| Phone validation is not perfect | TLC p. 237 | "This expression is not perfect as it still allows mismatched parentheses around the area code, but it will perform the first stage of a verification." |
| `*` allows any number of repetitions | TLC p. 237 | "unlike the ?, the item may occur any number of times, not just once" |
| `+` requires at least one | TLC p. 238 | "The + metacharacter works much like the *, except it requires at least one instance of the preceding element to cause a match." |
| `{}` expresses counts | TLC p. 238 | "The { and } metacharacters are used to express minimum and maximum numbers of required matches." |
| `-v` plus anchors validates input | TLC p. 240 | "Here we use the -v option to produce an inverse match so that we will output only the lines in the list that do not match the specified expression." |
| `find -regex` needs a whole-path match | TLC p. 240 | "Whereas grep will print a line when the line contains a string that matches an expression, find requires that the pathname exactly match the regular expression." |
| `less` and `vim` share the search syntax | TLC p. 241 | "less and vim both share the same method of searching for text." |
| vim uses BRE, so quantifiers need escaping | TLC p. 242 | "vim, on the other hand, supports basic regular expressions" |
| zgrep reads compressed files | TLC p. 243 | "The zgrep program provides a front end for grep, allowing it to read compressed files." |
| grep prints filenames for multi-file searches | HLW PDF p. 31 | "The grep command is extraordinarily handy when operating on multiple files at once because it prints the filename in addition to the matching line." |
| `-i` and `-v` are the two key options | HLW PDF p. 31 | "Two of the most important grep options are -i (for case-insensitive matches) and -v (which inverts the search, that is, prints all lines that don't match)." |
| egrep is grep -E | HLW PDF p. 31 | "There is also a more powerful variant called egrep (which is just a synonym for grep -E)." |
| `.*` and `.` in one line | HLW PDF p. 31 | ".* matches any number of characters (like the * in wildcards)." |
| Regexes differ from shell globs | HLW PDF p. 31 | "Regular expressions are more powerful than wildcard-style patterns, and they have a different syntax." |
| The shell does not re-expand what reached a command | HLW PDF p. 30 | "if a * makes it to a command without expanding, the shell will do nothing more with it; it's up to the command to decide what it wants to do." |
