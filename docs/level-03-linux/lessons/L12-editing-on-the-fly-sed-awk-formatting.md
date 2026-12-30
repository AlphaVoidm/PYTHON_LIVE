# Editing on the fly: sed, awk and formatted output

Everything so far has read text. This chapter changes it, and it does so without an editor, without a cursor and without a screen: "there are non-interactive ways to edit text as well. It's possible, for example, to apply a set of changes to multiple files with a single command." (TLC p. 266).

That property — editing as a *filter* — is what makes text manipulation scriptable, and it is why the rest of this level can automate anything at all.

## tr: characters in, characters out

"The tr program is used to transliterate characters. We can think of this as a sort of character-based search-and-replace operation." (TLC p. 266). Two arguments: the set to convert from and the set to convert to.

```console
$ echo "lowercase letters" | tr a-z A-Z
LOWERCASE LETTERS
$ echo "lowercase letters" | tr '[:lower:]' A
AAAAAAAAA AAAAAAA
```

The second command is Shotts' demonstration that the sets need not be the same length: "In most cases, both character sets should be of equal length" (TLC p. 267), but a longer first set maps many characters onto one. And ranges have the locale caveat you already met in lesson 10: "this method is sometimes subject to the same issues as other commands because of the locale collation order and thus should be used with caution" (TLC p. 267). `[:lower:]` avoids that; `a-z` usually works and occasionally does not.

`-d` deletes instead of translating — this is lesson 11's DOS conversion:

```console
$ tr -d '\r' < dos.txt | cat -A
a$
b$
```

`-s` squeezes repeats, and — the detail worth remembering — only *adjoining* ones: "Note that the repeating characters must be adjoining. If they are not, the squeezing will have no effect." (TLC p. 267).

```console
$ echo "aaabbbccc" | tr -s ab
abccc
$ echo "abcabcabc" | tr -s ab
abcabcabc
```

The book's amusement is ROT13, which is also the cleanest proof that `tr` maps position-by-position: apply it twice and you are back where you started.

```console
$ echo "secret text" | tr a-zA-Z n-za-mN-ZA-M
frperg grkg
$ echo "frperg grkg" | tr a-zA-Z n-za-mN-ZA-M
secret text
```

## sed: the stream editor

"The name sed is short for stream editor." (TLC p. 268) — and its execution model is the whole point: "it is given either a single editing command (on the command line) or the name of a script file containing multiple commands, and it then performs these commands upon each line in the stream of text."

The most used command is `s` for substitute: "The s command is by far the most commonly used editing command." (TLC p. 271).

```console
$ echo "front" | sed 's/front/back/'
back
```

"The choice of the delimiter character is arbitrary." (TLC p. 268) — any character right after the `s` works, which is how you avoid escaping slashes when the text contains them:

```console
$ echo "front" | sed 's_front_back_'
back
```

### Addresses

"Most commands in sed may be preceded by an address, which specifies which line(s) of the input stream will be edited. If the address is omitted, then the editing command is carried out on every line in the input stream." (TLC p. 269).

```console
$ echo "front" | sed '1s/front/back/'
back
$ echo "front" | sed '2s/front/back/'
front
```

Line `1` exists, line `2` does not, so the second command changes nothing — and prints the line unchanged, because sed auto-prints by default.

Addresses come in several shapes (TLC Table 20-7, p. 269): a line number, `$` for the last line, `/regexp/` for matching lines, `addr1,addr2` for a range, `first~step`, `addr1,+n`, and `addr!` for "everything except". Here are three of them on `distros.txt`:

```console
$ sed -n '1,3p' distros.txt
SUSE	10.2	12/07/2006
Fedora	10	11/25/2008
SUSE	11.0	06/19/2008
$ sed -n '/SUSE/p' distros.txt
SUSE	10.2	12/07/2006
SUSE	11.0	06/19/2008
SUSE	10.3	10/04/2007
SUSE	10.1	05/11/2006
$ sed -n '/SUSE/!p' distros.txt | head -3
Fedora	10	11/25/2008
Ubuntu	8.04	04/24/2008
Fedora	8	11/08/2007
```

"we use the p command, which simply causes a matched line to be printed. For this to be effective, however, we must include the option -n (the "no auto-print" option) to cause sed not to print every line by default." (TLC p. 270). Without `-n`, `p` prints each matching line twice — once by the command, once by the auto-print. That is the single most common sed surprise.

The other commands you will use (TLC Table 20-8, p. 271): `d` delete, `a`/`i` append/insert, `q` quit, `=` print line number, `y` transliterate.

```console
$ sed '/Fedora/d' distros.txt | head -3
SUSE	10.2	12/07/2006
SUSE	11.0	06/19/2008
Ubuntu	8.04	04/24/2008
$ sed '3q' distros.txt
SUSE	10.2	12/07/2006
Fedora	10	11/25/2008
SUSE	11.0	06/19/2008
$ sed -n '2=' distros.txt
2
$ echo abc | sed 'y/abc/xyz/'
xyz
```

`y` is `tr` inside sed, with one difference: "Note that unlike tr, sed requires that both sets be of the same length." (TLC p. 271).

### Back references, and the date problem

This is the chapter's centrepiece. `distros.txt` has dates in `MM/DD/YYYY`, which sorts badly (lesson 11). Converting them is a three-part idea:

1. Match the date at end of line: `[0-9]{2}/[0-9]{2}/[0-9]{4}$`.
2. Group it into subexpressions by adding parentheses: `([0-9]{2})/([0-9]{2})/([0-9]{4})$`.
3. Reassemble: "This gives us the year, a dash, the month, a dash, and the day" — `\3-\1-\2` (TLC p. 272).

Two problems remain, and both are historical: "because sed, by default, accepts only basic regular expressions, several of the characters in our regular expression will be taken as literals, rather than as metacharacters", and the slashes in the pattern collide with the delimiter. "We can solve both these problems with a liberal application of backslashes to escape the offending characters." (TLC p. 273).

```console
$ sed 's/\([0-9]\{2\}\)\/\([0-9]\{2\}\)\/\([0-9]\{4\}\)$/\3-\1-\2/' distros.txt | head -3
SUSE	10.2	2006-12-07
Fedora	10	2008-11-25
SUSE	11.0	2008-06-19
```

It works, and it looks like line noise — Shotts' own joke is that "regular expressions are sometimes jokingly referred to as a write-only medium" (TLC p. 272). Read it as the three parts above and it is merely ugly. Two shortcuts exist: change the delimiter to `/`-free (say `#`), and use `sed -E` for extended syntax, which removes the brace-and-paren backslashes entirely. Both are modern conveniences the book predates; the BRE form above is what `sed` still accepts by default.

"back references" — "if the sequence \n appears in replacement where n is a number from 1 to 9, the sequence will refer to the corresponding subexpression" (TLC p. 272) — are the one feature `grep` did not get in lesson 10, and this is where they earn their keep. `&` is the whole-match shorthand:

```console
$ echo abc | sed 's/b/[&]/'
a[b]c
```

### Global, in-place, and multiple commands

"The most important of these is the g flag, which instructs sed to apply the search-and-replace globally to a line, not just to the first instance, which is the default." (TLC p. 273).

```console
$ echo "aaabbbccc" | sed 's/b/B/'
aaaBbbccc
$ echo "aaabbbccc" | sed 's/b/B/g'
aaaBBBccc
```

"The sed option -i tells sed to edit the file "in-place," meaning that rather than sending the edited output to standard output, it will rewrite the file with the changes applied." (TLC p. 276) — and `-i` also shows "the ability to place more than one editing command on the line by separating them with a semicolon."

```console
$ cp distros.txt c.txt && sed -i 's/Fedora/F/' c.txt && head -2 c.txt
SUSE	10.2	12/07/2006
F	10	11/25/2008
$ cp distros.txt b.txt && sed -i.bak 's/Fedora/F/' b.txt && ls b.txt*
b.txt  b.txt.bak
```

`-i.bak` keeps a backup — the same convention `aspell` uses. Without it, `-i` has no undo, so on anything that matters write to a new file (`sed '...' f > f.new`) or accept the `.bak` suffix.

Multiple commands also compose with `-e` or inside one quoted string:

```console
$ echo 'aaa bbb' | sed -e 's/a/x/' -e 's/b/y/'
xaa ybb
$ echo 'aaa bbb' | sed 's/a/x/; s/b/y/'
xaa ybb
```

For anything longer than a line or two, put the commands in a file and use `-f`, which is how the book's `distros.sed` report is built (TLC pp. 273–275).

## sed vs tr: which one

`tr` maps *characters* with no notion of lines or patterns. `sed` matches *regular expressions* on *lines* and can rewrite, delete, insert, print or quit. If your change is "every `a` becomes `b`", `tr` is faster and simpler; if it is "the third field, when it looks like a date", you want `sed`. Everything `sed` can do with `y` you should do with `tr` instead.

## Formatting: nl, fold, fmt, pr

The second half of the chapter is about shaping lines rather than editing their content.

**`nl` numbers lines.** "The nl program is a rather arcane tool used to perform a simple task. It numbers lines." (TLC p. 280).

```console
$ nl distros.txt | head -3
     1	SUSE	10.2	12/07/2006
     2	Fedora	10	11/25/2008
     3	SUSE	11.0	06/19/2008
$ nl -n rz -w 4 distros.txt | head -3
0001	SUSE	10.2	12/07/2006
0002	Fedora	10	11/25/2008
0003	SUSE	11.0	06/19/2008
```

`-n rz` right-justifies with leading zeros, `-w` sets the field width (TLC Table 21-2, p. 281). `nl`'s real trick is *logical pages*: markup lines like `\:\:\:` split the stream into header, body and footer, and by default only the body gets numbered — which is exactly how the book's `sort | sed | nl` report numbers rows but not its title (TLC p. 282).

**`fold` breaks lines at a width.** "Folding is the process of breaking lines of text at a specified width." (TLC p. 282).

```console
$ echo "The quick brown fox jumped over the lazy dog." | fold -w 12
The quick br
own fox jump
ed over the 
lazy dog.
$ echo "The quick brown fox jumped over the lazy dog." | fold -w 12 -s
The quick 
brown fox 
jumped over 
the lazy 
dog.
```

Without `-s` it cuts mid-word; "The addition of the -s option will cause fold to break the line at the last available space before the line width is reached." (TLC p. 283).

**`fmt` refills paragraphs.** "The fmt program also folds text, plus a lot more." (TLC p. 283) — it joins short lines and splits long ones while preserving blank lines and indentation.

```console
$ fmt -w 50 para.txt | head -5
`fmt' reads from the specified FILE arguments
(or standard input if none are given), and
writes to standard output.  By default, blank
lines, spaces between words, and indentation are
preserved in the output; successive input lines
```

Note that two input lines became one paragraph — `fmt` joins. The indentation-preserving default is why the book's first attempt looked wrong; "fmt provides an option to correct this" (TLC p. 284) in `-c` (crown margin mode). The option that makes `fmt` genuinely useful to a programmer is `-p`: "This option can be used to format text in source code comments." (TLC p. 285).

```console
$ cat code.txt
# This line is a comment.
# Followed by another comment line.
# And another.
This, on the other hand, is a line of code.
$ fmt -w 50 -p '# ' code.txt
# This line is a comment.  Followed by another
# comment line.  And another.
This, on the other hand, is a line of code.
```

The comments were reflowed and the code was untouched. `-s` (split only, never join) and `-u` (uniform spacing) are the other two worth knowing (TLC Table 21-3, p. 285).

**`pr` paginates.** "The pr program is used to paginate text." (TLC p. 286).

```console
$ pr -l 15 -w 65 distros.txt | head -6


2026-12-30 17:17                distros.txt                Page 1


SUSE	10.2	12/07/2006
```

Pages of 15 lines, 65 columns, with a header carrying the timestamp, filename and page number. `pr` is what you pipe into `lp` when you actually want paper; in a container it is mostly a way to add page breaks.

## printf: the one that formats

"printf (from the phrase print formatted) was originally developed for the C programming language" (TLC p. 287) and it is a bash builtin as well as a program. "The command is given a string containing a format description, which is then applied to a list of arguments."

```console
$ printf "I formatted the string: %s\n" foo
I formatted the string: foo
$ printf "%d, %f, %o, %s, %x, %X\n" 380 380 380 380 380 380
380, 380.000000, 574, 380, 17c, 17C
```

"Because we specified six conversion specifiers, we must also supply six arguments for printf to process." (TLC p. 288) — the specifiers in Table 21-4 are `d` decimal, `f` float, `o` octal, `s` string, `x`/`X` hex, `%%` a literal percent.

The full form is `%[flags][width][.precision]conversion_specification` (TLC p. 288), and the components are what turn a stream into a table:

```console
$ printf "%05d|%#x|%+d|%-d|%5s|%.5s\n" 380 380 380 380 abcdefghijk abcdefghijk
00380|0x17c|+380|380|abcdefghijk|abcde
```

Zero-padding, alternate hex prefix, explicit sign, and — the one to remember — "By applying precision to a string, it is truncated." (TLC p. 289): `%.5s` cut eleven characters to five. Note also that `%5s` did **not** truncate: width is a *minimum*, so a longer string passes through. The book's Table 21-6 shows `abcedfghijk` for that row, which is a typo; the real output is unchanged `abcdefghijk`.

Two realistic uses, both from the book:

```console
$ printf "%s\t%s\t%s\n" str1 str2 str3 | cat -A
str1^Istr2^Istr3$
$ printf "Line: %05d %15.3f Result: %+15d\n" 1071 3.14156295 32589
Line: 01071           3.142 Result:          +32589
```

Column alignment without `column(1)` — which is not installed here — is `printf`'s job. And unlike everything else in this lesson, `printf` "is not used for pipelines (it does not accept standard input)": it generates text, it does not filter it (TLC p. 287).

## Beyond the book: awk

`awk` gets one paragraph in this chapter, and it is a good one: "Its specific strength is its ability to manipulate tabular data. It resembles sed in that awk programs normally process text files line by line, using a scheme similar to the sed concept of an address followed by an action." (TLC p. 275). Shotts then says plainly that awk is outside the book's scope, so what follows is a **machine demonstration, not a sourced claim** — the same convention this level used for `file(1)` and `ls -l /proc/self/fd`.

`awk` splits every line into fields automatically, so it replaces `cut` when the delimiter is irregular, and it has variables, arithmetic and `printf` built in:

```console
$ awk '{print $1, $3}' distros.txt | head -3
SUSE 12/07/2006
Fedora 11/25/2008
SUSE 06/19/2008
$ awk -F: '{print $1, $7}' /etc/passwd | head -3
root /bin/bash
daemon /usr/sbin/nologin
bin /usr/sbin/nologin
$ awk -F: '{n++} END {print "awk counted:", n}' /etc/passwd
awk counted: 25
$ awk -F'\t' '{printf "%-8s %-6s %s\n", $1, $2, $3}' distros.txt | head -3
SUSE     10.2   12/07/2006
Fedora   10     11/25/2008
SUSE     11.0   06/19/2008
```

`$1` is the first field, `$NF` the last, `NR` the line number, `-F` sets the delimiter (default: runs of whitespace, which is exactly what `cut` cannot do), and `END` runs after the last line. The count of 25 matches `wc -l < /etc/passwd` — a cross-check worth doing whenever a tool's field model is new to you.

The `awk` on this machine is `mawk`; `gawk` is not installed. Both accept everything above.

## Document formatting, in one paragraph

The chapter ends with the ancestors: "Two main families of document formatters dominate the field" (TLC p. 290) — the `roff` family (`nroff` for terminals, `troff` for typesetters, plus `eqn` and `tbl`) and Knuth's TeX. "The name roff is derived from the term run off as in, "I'll run off a copy for you."" (TLC p. 290).

This matters because man pages *are* roff source, and that is why `man` output looks the way it does. On this machine none of `groff`, `troff`, `nroff`, `tbl` or `eqn` is installed, and the man tree is empty (lesson 6), so the book's `zcat …/ls.1.gz | head` demonstration cannot be reproduced here. Install `groff` and `man-db` on your own system and the exercise is worthwhile: `.SH NAME`, `.B`, `\fI` are the markup behind the pages you have been reading all level.

`aspell`, the chapter's interactive spellchecker, is also absent here; its `-i` backup convention is the one sed inherited, and that much is visible above.

## Why it works

All of these tools share sed's model: read a line, apply a rule, write a line, repeat. Because the rule is data — a pattern and a replacement on the command line, or a script file — editing becomes something you can version, review, test and run ten thousand times without a typo. That is the entire difference between an editor and a text-processing tool, and it is why the formatting tools compose: `sort | sed | nl` is a report generator in three stages, each one ignorant of the others.

## When to use these, and when not to

Use `tr` for character-level changes, `sed` for line-level substitutions and deletions, `awk` when fields and arithmetic are involved, `printf` for alignment, and `fold`/`fmt`/`nl`/`pr` for presentation.

Do not use `sed -i` on a file you cannot restore; do not build a 300-line sed script (that is a program, write it in awk or Python); do not use `fmt` where content is indentation-sensitive (code) — that is what `-s` and `-p` are for; and do not pipe `printf` into anything expecting a stream from stdin, because it ignores stdin by design.

## Limits and failure modes

- **`sed` is line-oriented.** Patterns never span lines unless you use `N`/`D` (out of scope here); a record that spans lines needs `awk` with `RS` or a real language.
- **Default `sed` is BRE**: `+`, `?`, `{`, `(`, `)` need backslashes, and `-E` changes that. The failure is a silent non-match, not an error.
- **`-i` has no undo.** `-i.bak`, or write to a new file, or you will be re-typing.
- **`p` without `-n` prints twice**, and it is the most common sed mistake.
- **`y` in sed needs equal-length sets** and supports no ranges or classes.
- **`tr` cannot reorder or handle multi-byte properly**; for UTF-8, `tr a-z A-Z` on non-ASCII letters does nothing.
- **`fmt` joins lines**, which is wrong for code and right for prose; `-s` splits only.
- **`printf` misuses are silent**: too few arguments reuses the format, a `%d` on a non-number prints 0, and `printf "%s"` never adds a newline for you.
- **`%5s` does not truncate**; `%.5s` does. Confusing them corrupts data rather than cosmetics.

## Connections

- **Lesson 10** is the regular expression language `sed` and `awk` both use; the `s///` command is where back references finally appear.
- **Lesson 11** shaped records and fields; `cut`'s limits are why `awk -F` exists.
- **Lesson 9** explains why every one of these commands needs single quotes.
- **Lesson 13** finds the files; **lessons 24–31** build scripts on these filters; **lesson 38**'s deploy script uses `sed`/`printf` in its templating.
- **Lesson 6** already established that this machine's man tree is empty; this lesson explains what would be in it.

## Check yourself

1. `echo a a | tr -s a` prints `a a`, not `a`. Why?
2. What does `sed -n '/x/p'` do that `grep x` also does — and what does it do that `grep` cannot?
3. Explain `\([0-9]\{2\}\)` in one sentence, and say what `-E` lets you write instead.
4. Why did `printf "%5s" abcdefghijk` print eleven characters, and which specifier would have cut it to five?
5. `sed -i 's/a/b/' file` on a file with no `a` — what happens to the file?

### Answers

1. `-s` squeezes only *adjoining* repeats; the two `a`s are separated by a space.
2. It prints matching lines — but sed can also edit them, delete them, delete the *non*-matching ones, or quit after them.
3. "A group of exactly two digits, captured as a subexpression so it can be referenced as `\1`"; with `-E` you write `([0-9]{2})` and `\1` still works.
4. Because width is a minimum field width, not a maximum; `%.5s` sets the precision that truncates.
5. Nothing changes in content, but `sed -i` rewrites the file (new inode, new timestamp) — which matters to tools watching mtimes, and is one more reason to use `.bak`.

## Exercises

1. Convert `distros.txt` dates to `YYYY-MM-DD` three ways: the BRE command, `sed -E`, and `sed` with a different delimiter. Confirm all three outputs are identical.
2. Use `tr` to strip every non-alphanumeric character from a line, then use `sed` to collapse repeated spaces. Which of the two could have done both?
3. Build the book's report: `sort -k 1,1 -k 2n distros.txt | sed -f distros-nl.sed | nl`. Write the sed script yourself, then add a footer at the last line with `$ a\`.
4. Format a paragraph of prose to 60 columns with `fmt -w 60`, then again with `fold -w 60`. Compare the two outputs and explain the difference in one sentence each.
5. Use `awk` to print the three largest numbers from `du -s /usr/share/* | sort -nr | head`, formatting them with `printf` so the columns line up.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Editing can be non-interactive and batched | TLC p. 266 | "It's possible, for example, to apply a set of changes to multiple files with a single command." |
| `tr` transliterates | TLC p. 266 | "The tr program is used to transliterate characters. We can think of this as a sort of character-based search-and-replace operation." |
| Sets normally have equal length | TLC p. 267 | "In most cases, both character sets should be of equal length" |
| Ranges inherit the locale problem | TLC p. 267 | "this method is sometimes subject to the same issues as other commands because of the locale collation order and thus should be used with caution" |
| `-s` squeezes repeats | TLC p. 267 | "Using the -s option, tr can "squeeze" (delete) repeated instances of a character." |
| Squeezing needs adjacency | TLC p. 267 | "Note that the repeating characters must be adjoining. If they are not, the squeezing will have no effect." |
| sed is a stream editor | TLC p. 268 | "The name sed is short for stream editor." |
| sed applies commands per line | TLC p. 268 | "it is given either a single editing command (on the command line) or the name of a script file containing multiple commands, and it then performs these commands upon each line in the stream of text" |
| The delimiter is arbitrary | TLC p. 268 | "The choice of the delimiter character is arbitrary." |
| Addresses select lines | TLC p. 269 | "Most commands in sed may be preceded by an address, which specifies which line(s) of the input stream will be edited." |
| No address means every line | TLC p. 269 | "If the address is omitted, then the editing command is carried out on every line in the input stream." |
| `p` needs `-n` to avoid double printing | TLC p. 270 | "we use the p command, which simply causes a matched line to be printed. For this to be effective, however, we must include the option -n (the "no auto-print" option)" |
| `s` is the most used command | TLC p. 271 | "The s command is by far the most commonly used editing command." |
| `&` is the whole match | TLC p. 271 | "replacement may include the special character &, which is equivalent to the text matched by regexp" |
| sed's `y` needs equal-length sets | TLC p. 271 | "Note that unlike tr, sed requires that both sets be of the same length." |
| Regexes are write-only | TLC p. 272 | "It is also a perfect example of why regular expressions are sometimes jokingly referred to as a write-only medium." |
| `\n` refers to subexpressions | TLC p. 272 | "if the sequence \n appears in replacement where n is a number from 1 to 9, the sequence will refer to the corresponding subexpression" |
| sed is BRE by default | TLC p. 273 | "because sed, by default, accepts only basic regular expressions, several of the characters in our regular expression will be taken as literals, rather than as metacharacters" |
| Backslashes are the workaround | TLC p. 273 | "We can solve both these problems with a liberal application of backslashes to escape the offending characters." |
| `g` replaces every instance | TLC p. 273 | "The most important of these is the g flag, which instructs sed to apply the search-and-replace globally to a line, not just to the first instance, which is the default." |
| `-i` edits in place | TLC p. 276 | "The sed option -i tells sed to edit the file "in-place,"" |
| Semicolons chain commands | TLC p. 276 | "We also see the ability to place more than one editing command on the line by separating them with a semicolon." |
| `nl` numbers lines | TLC p. 280 | "The nl program is a rather arcane tool used to perform a simple task. It numbers lines." |
| `nl` numbers only the body of a logical page by default | TLC p. 282 | "nl, which, by default, only numbers the lines of the text stream that belong to the body section of the logical page" |
| Folding breaks at a width | TLC p. 282 | "Folding is the process of breaking lines of text at a specified width." |
| `-s` folds at word boundaries | TLC p. 283 | "The addition of the -s option will cause fold to break the line at the last available space before the line width is reached." |
| `fmt` does more than fold | TLC p. 283 | "The fmt program also folds text, plus a lot more." |
| `-c` fixes indentation | TLC p. 284 | "fmt provides an option to correct this." |
| `-p` formats only prefixed lines | TLC p. 285 | "This option can be used to format text in source code comments." |
| `pr` paginates | TLC p. 286 | "The pr program is used to paginate text." |
| `printf` came from C | TLC p. 287 | "printf (from the phrase print formatted) was originally developed for the C programming language" |
| A format string is applied to arguments | TLC p. 287 | "The command is given a string containing a format description, which is then applied to a list of arguments." |
| Six specifiers need six arguments | TLC p. 288 | "Because we specified six conversion specifiers, we must also supply six arguments for printf to process." |
| The conversion specification grammar | TLC p. 288 | "%[flags][width][.precision]conversion_specification" |
| String precision truncates | TLC p. 289 | "By applying precision to a string, it is truncated." |
| `printf` is not a pipeline filter | TLC p. 287 | "the printf command is not used for pipelines (it does not accept standard input)" |
| Two formatter families | TLC p. 290 | "Two main families of document formatters dominate the field" |
| roff means "run off" | TLC p. 290 | "The name roff is derived from the term run off as in, "I'll run off a copy for you."" |
| awk's strength is tabular data | TLC p. 275 | "Its specific strength is its ability to manipulate tabular data." |
| awk is line-by-line like sed | TLC p. 275 | "It resembles sed in that awk programs normally process text files line by line, using a scheme similar to the sed concept of an address followed by an action." |
