# Attributes, filters and configuration in depth

Configuration and attributes are the same idea at two different scopes: settings that change what Git *does*,
either for you (config) or for a path (attributes). PG opens the chapter with the reason both exist:

> In this chapter, we'll see how you can make Git operate in a more customized fashion, by introducing several
> important configuration settings and the hooks system. With these tools, it's easy to get Git to work exactly the way
> you, your company, or your group needs it to. (p. 336)

Hooks are L34. This lesson is the other half: where settings live, which ones repay the effort, and the
`.gitattributes` file that makes behaviour depend on *which file* rather than *which command*.

## 1. Where configuration lives

> Git uses a series of configuration files to determine non-default behavior that you may want. The first place Git
> looks for these values is in the system-wide `[path]/etc/gitconfig` file, which contains settings that are applied to
> every user on the system and all of their repositories. If you pass the option `--system` to `git config`, it reads
> and writes from this file specifically. The next place Git looks is the `~/.gitconfig` (or `~/.config/git/config`)
> file, which is specific to each user. You can make Git read and write to this file by passing the `--global` option.
> (p. 336)

Three levels, and the local one wins for any key set in more than one:

```bash
$ git config --list --show-origin
file:/tmp/vc/home/.gitconfig	user.name=Ann
file:/tmp/vc/home/.gitconfig	init.defaultbranch=main
file:/tmp/vc/home/.gitconfig	core.excludesfile=/tmp/vc/attr/gitignore_global
file:.git/config	core.repositoryformatversion=0
file:.git/config	user.name=Ann
```

`--show-origin` is the diagnostic worth memorising: when a setting "does not apply", it usually means you set it in
the wrong file. `git config --list --show-origin --show-scope` adds `system`/`global`/`local` labels.

> This command lists all the available options in quite a bit of detail. You can also find this reference material at
> https://git-scm.com/docs/git-config. (p. 337)

> For advanced use cases you may want to look up "Conditional includes" in the documentation mentioned above. (p. 337)

Conditional includes deserve the pointer: `includeIf "gitdir:~/work/"` lets one machine have work identity in work
repositories and personal identity elsewhere, which is the compliant way to solve "I keep committing as the wrong
person".

## 2. The everyday settings

**Editor.**

> By default, Git uses whatever you've set as your default text editor via one of the shell environment variables
> `VISUAL` or `EDITOR`, or else falls back to the `vi` editor to create and edit your commit and tag messages. To change
> that default to something else, you can use the `core.editor` setting (p. 337)

**Message template.** This one pays off in teams with a commit-message policy:

> If you set this to the path of a file on your system, Git will use that file as the default initial message when you
> commit. The value in creating a custom commit template is that you can use it to remind yourself (or others) of the
> proper format and style when creating a commit message. (p. 337)

PG's example template:

```
Subject line (try to keep under 50 characters)

Multi-line description of commit,
feel free to be detailed.

[Ticket: X]
```

and it arrives in the editor pre-filled:

```bash
$ git config commit.template ~/gitmessage.txt
$ git commit
[main 95fda6d] Subject line (try to keep under 50 characters)
$ git log -1 --pretty=%B
Subject line (try to keep under 50 characters)

Multi-line description of commit,
feel free to be detailed.

[Ticket: X]

extra detail added by the editor
```

Note what Git took as the subject: the template's first line, unedited. A template is only a reminder — it does not
enforce anything, so pair it with a hook (L34) if you actually need compliance. And a practical gotcha from running
this: with `GIT_EDITOR=true` (a common CI trick) Git aborts with `Aborting commit; you did not edit the message.`,
because an unedited message is indistinguishable from no message.

**Pager.**

> This setting determines which pager is used when Git pages output such as `log` and `diff`. You can set it to `more`
> or to your favorite pager (by default, it's `less`), or you can turn it off by setting it to a blank string (p. 338)

**A global ignore file.**

> But sometimes you want to ignore certain files for all repositories that you work with. If your computer is running
> macOS, you're probably familiar with `.DS_Store` files. If your preferred editor is Emacs or Vim, you know about
> filenames that end with a `~` or `.swp`. This setting lets you write a kind of global `.gitignore` file. (p. 339)

```bash
$ printf '*~\n.*.swp\n.DS_Store\nbuild/\n' > ~/.gitignore_global
$ git config --global core.excludesfile ~/.gitignore_global
$ touch 'notes~' .DS_Store && mkdir -p build && touch build/out.o
$ git status --short
$
```

Nothing to report — all four patterns are ignored in every repository on the machine. This is the correct place for
editor and OS droppings; `.gitignore` is for things the *project* wants ignored (L09).

**Autocorrection.**

> If you mistype a command, it shows you something like this … Git helpfully tries to figure out what you meant, but it
> still refuses to do it. (p. 339)

```bash
$ git chekcout feature
git: 'chekcout' is not a git command. See 'git --help'.

The most similar command is
	checkout
```

> If you set `help.autocorrect` to 1, Git will actually run this command for you (p. 339)

```bash
$ git config --global help.autocorrect 1
$ git chekcout feature
WARNING: You called a Git command named 'chekcout', which does not exist.
Continuing in 0.1 seconds, assuming that you meant 'checkout'.
Switched to branch 'feature'
```

It really did switch branches. The units are the important detail:

> `help.autocorrect` is actually an integer which represents tenths of a second. So if you set it to 50, Git will give
> you 5 seconds to change your mind before executing the autocorrected command. (p. 339)

A tenth of a second is not enough time to read the warning, let alone react. If you enable this at all, use a value
like 30–50, or you have built a machine that runs the command you did not type.

## 3. Colour

> Git fully supports colored terminal output, which greatly aids in visually parsing command output quickly and easily (p. 339)

```bash
$ git config --global color.ui false
```

> The default setting is `auto`, which colors output when it's going straight to a terminal, but omits the color-control
> codes when the output is redirected to a pipe or a file. (p. 340)

Visible directly:

```bash
$ git diff | cat -v
diff --git a/a.txt b/a.txt
$ git -c color.ui=always diff | cat -v
^[[1mdiff --git a/a.txt b/a.txt^[[m
^[[1mindex 7898192..c1827f0 100644^[[m
```

`auto` saw a pipe and left the codes out; `always` (or `--color`) forced them. That is why `git diff | less -R` looks
right and `git config color.ui always` breaks scripts that parse diff output.

Per-command and per-part colour, PG's example reproduced:

```bash
$ git config --global color.diff.meta "blue black bold"
$ git -c color.ui=always diff | cat -v
^[[1;34;40mdiff --git a/a.txt b/a.txt^[[m
```

`1;34;40` is bold, blue foreground, black background — exactly the three words given.

> You can set the color to any of the following values: `normal`, `black`, `red`, `green`, `yellow`, `blue`, `magenta`,
> `cyan`, or `white`. If you want an attribute like `bold` in the previous example, you can choose from `bold`, `dim`,
> `ul` (underline), `blink`, and `reverse` (swap foreground and background). (p. 340)

## 4. External diff and merge tools

Git's own diff is fine in a terminal and hopeless for images, Word documents and big refactors. PG's approach is a pair
of wrapper scripts, and the first thing to understand is the argument contract:

> By default, Git passes the following arguments to the diff program: `path old-file old-hex old-mode new-file new-hex
> new-mode` (p. 341)

Verified with a script that prints what it received:

```bash
$ cat extDiff
#!/bin/sh
printf 'args: %s\n' "$#"
printf 'path=%s\nold-file=%s\nnew-file=%s\n' "$1" "$2" "$5"
$ git config diff.external /tmp/vc/attr/extDiff
$ git diff
args: 7
path=a.txt
old-file=/tmp/git-blob-wwMaHO/a.txt
new-file=a.txt
```

Seven arguments, and the old version arrives as a **temporary file** containing the blob — which is why the wrapper
scripts PG writes pass `$2` and `$5` and nothing else:

> Because you only want the old-file and new-file arguments, you use the wrapper script to pass the ones you need. (p. 341)

For merge resolution the settings are richer:

> This takes a number of custom settings: `merge.tool` to tell Git what strategy to use, `mergetool.<tool>.cmd` to
> specify how to run the command, `mergetool.<tool>.trustExitCode` to tell Git if the exit code of that program indicates
> a successful merge resolution or not, and `diff.external` to tell Git what command to run for diffs. (p. 341)

> If you try to merge two branches and subsequently have merge conflicts, you can run the command `git mergetool`; it
> starts P4Merge to let you resolve the conflicts through that GUI tool. (p. 342)

And Git ships presets for the common tools:

```bash
$ git mergetool --tool-help
'git mergetool --tool=<tool>' may be set to one of the following:
		araxis           Use Araxis Merge (requires a graphical session)

The following tools are valid, but not currently available:
		bc               Use Beyond Compare (requires a graphical session)
		bc3              Use Beyond Compare (requires a graphical session)
```

> Some of the tools listed above only work in a windowed environment. If run in a terminal-only session, they will fail.
> (p. 343)

That split ("set to one of the following" versus "valid, but not currently available") is the useful part: the second
list means Git knows the tool but cannot find it on `PATH` or cannot see a display. In a headless environment like the
one these transcripts come from, everything lands in the second list.

## 5. Line endings and whitespace

> Formatting and whitespace issues are some of the more frustrating and subtle problems that many developers encounter
> when collaborating, especially cross-platform. (p. 343)

**Line endings.** `core.autocrlf` has three meaningful values (pp. 343–344):

```bash
$ git config --global core.autocrlf true     # Windows: LF in the repository, CRLF in the checkout
$ git config --global core.autocrlf input    # Linux/macOS: convert CRLF to LF on commit, never on checkout
$ git config --global core.autocrlf false    # record whatever you have; do nothing
```

> This setup should leave you with CRLF endings in Windows checkouts, but LF endings on macOS and Linux systems and in
> the repository. (p. 344)

`input` doing its job, on a file with CRLF endings:

```bash
$ git config --global core.autocrlf input
$ printf 'windows line\r\n' > crlf.txt
$ git add crlf.txt
$ git cat-file -p :crlf.txt | cat -A
windows line$
```

The `^M` is gone from the blob while the file on disk still has it. Note that the modern alternative is the `text`
attribute in `.gitattributes` (which can be committed, unlike a global config), and `core.autocrlf` is best left off on
Linux — L09 covers `.gitignore`, and this is its sibling: choose repository-wide policy in the repository.

**Whitespace.**

> Git comes preset to detect and fix some whitespace issues. It can look for six primary whitespace issues — three are
> enabled by default and can be turned off, and three are disabled by default but can be activated. (p. 344)

The three on by default are `blank-at-eol`, `blank-at-eof` and `space-before-tab`; the three off are
`indent-with-non-tab`, `tab-in-indent` and `cr-at-eol`, enabled through `core.whitespace` (p. 345):

```bash
$ git config --global core.whitespace \
  -space-before-tab,indent-with-non-tab,tab-in-indent,cr-at-eol
```

> Git will detect these issues when you run a `git diff` command and try to color them so you can possibly fix them
> before you commit. (p. 345)

```bash
$ printf 'line with trailing spaces   \n' > ws.txt
$ git add ws.txt
$ git diff --cached --check
ws.txt:1: trailing whitespace.
+line with trailing spaces   
```

`--check` turns the colouring into an exit status (2 here), which is what a pre-commit hook would branch on (L34).

> It will also use these values to help you when you apply patches with `git apply`. When you're applying patches, you
> can ask Git to warn you if it's applying patches with the specified whitespace issues (p. 345)

```bash
$ git apply --whitespace=warn ws.patch
ws.patch:7: trailing whitespace.
line with trailing spaces   
warning: 1 line adds whitespace errors.
$ git apply --whitespace=fix ws.patch
warning: 1 line applied after fixing whitespace errors.
$ cat -A ws.txt
line with trailing spaces$
```

> These options apply to the `git rebase` command as well. If you've committed whitespace issues but haven't yet pushed
> upstream, you can run `git rebase --whitespace=fix` to have Git automatically fix whitespace issues as it's rewriting
> the patches. (p. 345)

That is the emergency exit for "I already committed 40 lines of trailing whitespace": rewrite locally before pushing
(L17), never after.

## 6. Server-side policy

> Not nearly as many configuration options are available for the server side of Git, but there are a few interesting
> ones you may want to take note of. (p. 345)

**`receive.fsckObjects`** — verify every object on every push:

> Git is capable of making sure every object received during a push still matches its SHA-1 checksum and points to valid
> objects. However, it doesn't do this by default; it's a fairly expensive operation, and might slow down the operation,
> especially on large repositories or pushes. (p. 345)

**`receive.denyNonFastForwards`** — no history rewriting by push:

```bash
$ git -C srv.git config receive.denyNonFastForwards true
$ git commit --amend -m "second commit (rewritten)"
$ git push --force origin main
remote: error: denying non-fast-forward refs/heads/main (you should pull first)
To /tmp/vc/attr/srv.git
 ! [remote rejected] main -> main (non-fast-forward)
error: failed to push some refs to '/tmp/vc/attr/srv.git'
```

The same `--force` push to an identical bare repository without the setting succeeded. That is the whole policy: a
server-side switch that turns `--force` into a conversation.

**`receive.denyDeletes`** — closing the obvious loophole:

> One of the workarounds to the denyNonFastForwards policy is for the user to delete the branch and then push it back up
> with the new reference. To avoid this, set `receive.denyDeletes` to `true` (p. 346)

```bash
$ git -C srv.git config receive.denyDeletes true
$ git push origin --delete main
 ! [remote rejected] main (deletion prohibited)
error: failed to push some refs to '/tmp/vc/attr/srv.git'
```

> To remove remote branches, you must remove the ref files from the server manually. There are also more interesting ways
> to do this on a per-user basis via ACLs (p. 346)

Both settings live on the server, in its config — not in yours. A policy you can turn off from your laptop is not a
policy.

## 7. Attributes: settings that apply to paths

> Some of these settings can also be specified for a path, so that Git applies those settings only for a subdirectory or
> subset of files. These path-specific settings are called Git attributes and are set either in a `.gitattributes` file
> in one of your directories (normally the root of your project) or in the `.git/info/attributes` file if you don't want
> the attributes file committed with your project. (p. 346)

> Using attributes, you can do things like specify separate merge strategies for individual files or directories in your
> project, tell Git how to diff non-text files, or have Git filter content before you check it into or out of Git. (p. 346)

The `.gitattributes` versus `.git/info/attributes` distinction is the same policy-versus-personal choice as
`.gitignore` versus `core.excludesfile`: commit the former when the whole project needs it.

**Mark something binary.**

```
*.pbxproj binary
```

> Now, Git won't try to convert or fix CRLF issues; nor will it try to compute or print a diff for changes in this file
> when you run `git show` or `git diff` on your project. (p. 347)

```bash
$ printf 'BIN\x00\x01version 2\n' > data.bin
$ git diff
Binary files a/data.bin and b/data.bin differ
$ git diff --text -- data.bin | cat -v
@@ -1 +1 @@
-BIN^@^Aversion 1
+BIN^@^Aversion 2
```

`binary` is a macro for `-diff -merge -text`; `--text` is how you override it to see what actually changed.

## 8. Diff drivers: making binary files diffable

> You can also use the Git attributes functionality to effectively diff binary files. You do this by telling Git how to
> convert your binary data to a text format that can be compared via the normal diff. (p. 347)

PG's motivating example is Microsoft Word documents, which by default give you:

> `Binary files a/chapter1.docx and b/chapter1.docx differ` (p. 347)

The mechanism is two lines: an attribute naming a driver, and a config entry naming the program that turns the file into
text.

```
*.docx diff=word
$ git config diff.word.textconv docx2txt
```

> This tells Git that any file that matches this pattern (.docx) should use the "word" filter when you try to view a diff
> that contains changes. What is the "word" filter? You have to set it up. (p. 347)

`docx2txt` is not installed here, so the transcript below uses the same mechanism with a driver of my own — the shape is
what matters:

```bash
$ cat bintxt
#!/bin/sh
tr -d '\000' < "$1" | sed 's/^BIN//'
$ printf '*.bin diff=bintxt -text\n' > .gitattributes
$ git config diff.bintxt.textconv /tmp/vc/attr/bintxt
$ git diff -- data.bin
@@ -1 +1 @@
-version 1
+version 3
```

`textconv` is genuinely one of the best-kept secrets in Git: point it at `pdftotext`, `exiftool`, `xmlstarlet`,
`jq -S .` or `sqlite3 .dump`, and reviewable diffs appear where you previously had `Binary files differ`. PG's second
example does exactly that with image metadata (p. 349): `git config diff.exif.textconv exiftool`, which turns a
screenshots-changed commit into `Image Width : 1058` → `1056`.

## 9. Keyword expansion: `ident` and filters

> SVN- or CVS-style keyword expansion is often requested by developers used to those systems. The main problem with this
> in Git is that you can't modify a file with information about the commit after you've committed, because Git checksums
> the file first. However, you can inject text into a file when it's checked out and remove it again before it's added to
> a commit. (p. 349)

**`ident`** — the built-in, limited version:

> If you set this attribute on a file or set of files, then the next time you check out that branch, Git will replace
> that field with the SHA-1 of the blob. It's important to notice that it isn't the SHA-1 of the commit, but of the blob
> itself. (p. 349)

```
ident.txt ident
```

```bash
$ printf '$Id$\n' > ident.txt && git add ident.txt && git commit -m "enable ident"
$ rm ident.txt && git checkout -- ident.txt && cat ident.txt
$Id: 055c8729cdcc372500a08db659c045e16c4409fb $
$ git rev-parse :ident.txt
055c8729cdcc372500a08db659c045e16c4409fb
$ git cat-file -p :ident.txt
$Id$
```

> However, that result is of limited use. If you've used keyword substitution in CVS or Subversion, you can include a
> datestamp — the SHA-1 isn't all that helpful, because it's fairly random and you can't tell if one SHA-1 is older or
> newer than another just by looking at them. (p. 350)

**Clean and smudge filters.** The general mechanism:

> In the `.gitattributes` file, you can set a filter for particular paths and then set up scripts that will process files
> just before they're checked out ("smudge", see Figure 169) and just before they're staged ("clean", see Figure 170).
> (p. 350)

```
*.c filter=indent
$ git config --global filter.indent.clean indent
$ git config --global filter.indent.smudge cat
```

> In this case, when you commit files that match `*.c`, Git will run them through the `indent` program before it stages
> them and then run them through the `cat` program before it checks them back out onto disk. The `cat` program does
> essentially nothing: it spits out the same data that it comes in. This combination effectively filters all C source
> code files through `indent` before committing. (p. 351)

A working version of that pattern — a clean filter that removes trailing whitespace, with `cat` as the smudge:

```bash
$ printf '*.txt filter=strip\n' >> .gitattributes
$ git config filter.strip.clean 'sed -e "s/[[:space:]]*$//"'
$ git config filter.strip.smudge cat
$ printf 'trailing spaces here   \n' > messy.txt
$ cat -A messy.txt
trailing spaces here   $
$ git add messy.txt
$ git cat-file -p :messy.txt | cat -A
trailing spaces here$
$ cat -A messy.txt
trailing spaces here   $
```

The staged blob is clean; the working tree is untouched until you re-checkout the file. That asymmetry surprises people
— `git status` will show the file as modified *after* you stage it, which is Git telling you the clean filter changed
it.

**Date expansion.** PG's Ruby script is replaced here by three lines of shell, with PG's Perl clean filter kept verbatim:

```bash
$ cat expand_date
#!/bin/sh
last=$(git log --pretty=format:"%ad" -1 2>/dev/null)
sed "s|[$]Date[$]|\$Date: $last\$|"
$ git config filter.dater.smudge expand_date
$ git config filter.dater.clean 'perl -pe "s/\$Date[^\$]*\$/\$Date\$/"'
$ printf 'date*.txt filter=dater\n' >> .gitattributes
$ printf '# $Date$\n' > date_test.txt && git add date_test.txt && git commit -m "Test date expansion in Git"
$ git cat-file -p :date_test.txt
# $Date$
$ rm date_test.txt && git checkout -- date_test.txt && cat date_test.txt
# $Date: Wed Dec 30 13:59:50 2026 +0000$
```

Stored collapsed, expanded on checkout — the round trip works because clean and smudge are inverses. If they are not,
your repository fills with spurious modifications, which is exactly the failure mode to watch for.

> You have to be careful, though, because the `.gitattributes` file is committed and passed around with the project, but
> the driver (in this case, `dater`) isn't, so it won't work everywhere. When you design these filters, they should be
> able to fail gracefully and have the project still work properly. (p. 352)

That warning is the most important sentence in this section. `.gitattributes` travels; `filter.*` config and the
programs do not. A filter that fails leaves files unexpanded — fine — but a filter that *errors* can block checkouts
for everyone who lacks it. Keep them optional and silent.

## 10. Exporting: `export-ignore` and `export-subst`

```bash
$ printf 'docs/ export-ignore\n' >> .gitattributes
$ git archive HEAD | tar -tf -
.gitattributes
LAST_COMMIT
NOTES.txt
data.bin
```

> Now, when you run `git archive` to create a tarball of your project, that directory won't be included in the archive.
> (p. 353)

`docs/` is in the repository and absent from the archive; zero matches for `docs` in the tarball listing.

```bash
$ printf 'LAST_COMMIT export-subst\n' >> .gitattributes
$ printf '%s\n' 'Last commit date: $Format:%cd by %aN$' > LAST_COMMIT
$ git add -A && git commit -m "adding LAST_COMMIT file for archives"
$ git archive HEAD | tar xOf - LAST_COMMIT
Last commit date: Wed Dec 30 14:00:01 2026 +0000 by Ann
$ cat LAST_COMMIT
Last commit date: $Format:%cd by %aN$
```

> When exporting files for deployment you can apply `git log`'s formatting and keyword-expansion processing to selected
> portions of files marked with the `export-subst` attribute. (p. 353)

> The substitutions can include for example the commit message and any git notes, and `git log` can do simple word
> wrapping (p. 353)

```bash
$ printf '%s\n' 'Last commit: $Format:%h by %aN at %cd$' > LAST_COMMIT
$ git commit -qam "richer formatter"
$ git archive HEAD | tar xOf - LAST_COMMIT
Last commit: 8f5c6e5 by Ann at Wed Dec 30 14:00:01 2026 +0000
```

Stored literal, rendered at archive time. That is the closest Git comes to SVN's `$Revision$`, and it costs nothing in
the repository because the expansion happens outside it. (A small `printf` trap worth knowing, since it cost me a
retry: `printf '… %cd …'` eats the `%c`, so write the placeholder file with `printf '%s\n' '…'`.)

## 11. Per-path merge strategies

> You can also use Git attributes to tell Git to use different merge strategies for specific files in your project. One
> very useful option is to tell Git to not try to merge specific files when they have conflicts, but rather to use your
> side of the merge over someone else's. (p. 354)

```
database.xml merge=ours
$ git config --global merge.ours.driver true
```

> If you merge in the other branch, instead of having merge conflicts with the `database.xml` file, you see something
> like this … In this case, `database.xml` stays at whatever version you originally had. (p. 354)

Both halves of that claim, checked. Two branches both changed `database.xml`:

```bash
$ git merge topic
Auto-merging database.xml
CONFLICT (content): Merge conflict in database.xml
Automatic merge failed; fix conflicts and then commit the result.
```

and with the attribute and driver in place:

```bash
$ git merge topic
Auto-merging database.xml
Merge made by the 'ort' strategy.
 app.txt | 1 +
$ cat database.xml
host=prod
port=5439
$ cat app.txt
code
topic feature
```

The settings file stayed on our side, the rest of the branch merged. `merge.ours.driver true` works because `true` exits
0 without touching the file: a merge "driver" here is any command that says "resolved". Note that PG's transcript says
`Merge made by recursive` — the strategy was renamed `ort` in Git 2.34 (L13).

## 12. Limits and failure modes

- **Config precedence is invisible until you ask** (p. 336): use `--show-origin` before debugging anything.
- **`help.autocorrect` runs what you did not type**, after tenths of a second (p. 339); a low value is not a safety
  feature.
- **`color.ui always` corrupts piped output** (p. 340); prefer `--color` per command.
- **`core.editor` cannot fix a broken `EDITOR`** in a script; set it explicitly there.
- **A commit template is advice, not enforcement** (p. 337), and an unedited message aborts the commit.
- **`core.autocrlf` is machine-local policy** (p. 344); `text` attributes travel with the repository, which is why
  `.gitattributes` is the better home for line-ending rules.
- **Whitespace checking only colours; `--check` or a hook makes it bite** (p. 345).
- **Server policy must live on the server** (pp. 345–346): `receive.*` in your config protects nothing.
- **`binary` hides changes** (p. 347) — that is the point, and the reason `--text` and textconv exist.
- **Attribute names are inert without config** (pp. 347–352): `diff=word` does nothing until `diff.word.textconv` exists,
  and `merge=ours` does nothing until `merge.ours.driver` exists.
- **`.gitattributes` travels; drivers do not** (p. 352). Filters must degrade gracefully.
- **Export attributes affect archives only** (p. 353); `export-ignore` does not shrink a clone.
- **`merge=ours` silently discards the other side of that file** (p. 354). That is exactly what you asked for, and
  exactly what will mystify a colleague who did not read the file.

## 13. Check yourself

1. Which three config files does Git consult, and which flag addresses each?
2. What does `git config --list --show-origin` tell you that `git config --list` does not?
3. What unit does `help.autocorrect` use, and what does it do when it fires?
4. What are the three values of `color.ui`, and which one is right for scripts?
5. How many arguments does Git pass to `diff.external`, and which two do you normally want?
6. What does `core.autocrlf input` do on commit, and what does it not do on checkout?
7. Name the three whitespace errors enabled by default and the three that are off.
8. Which two config settings stop a force-push and a branch deletion on a server?
9. Where can `.gitattributes` live, and which location is shared and which is private?
10. What does the `binary` attribute expand to, and how do you see the change anyway?
11. What two settings are needed to make `*.docx diff=word` actually produce a readable diff?
12. What exactly does `ident` substitute, and why is a datestamp filter often preferred?
13. Why must a clean filter and its smudge filter be inverses?
14. What is the difference between `export-ignore` and `.gitignore`?
15. Why does `merge=ours` need `merge.ours.driver true` to do anything?

### Answers

1. `[path]/etc/gitconfig` (`--system`), `~/.gitconfig` (`--global`), and the repository's `.git/config` (`--local`);
   (p. 336).
2. Which file each value came from — the usual cause of "my setting has no effect" (p. 336 and the transcript).
3. Tenths of a second; it runs the command Git guessed you meant (p. 339).
4. `false`, `auto` (default) and `always`; `auto`, or no setting at all, for anything piped (p. 340).
5. Seven: `path old-file old-hex old-mode new-file new-hex new-mode`; normally `old-file` and `new-file` (p. 341).
6. It converts CRLF to LF when staging; on checkout it leaves the file alone (pp. 343–344).
7. `blank-at-eol`, `blank-at-eof`, `space-before-tab` on; `indent-with-non-tab`, `tab-in-indent`, `cr-at-eol` off
   (p. 344).
8. `receive.denyNonFastForwards` and `receive.denyDeletes` (pp. 345–346).
9. In any directory of the working tree (committed) or in `.git/info/attributes` (private) (p. 346).
10. `-diff -merge -text`; use `git diff --text` or a textconv driver (p. 347).
11. The attribute `*.docx diff=word` and `diff.word.textconv docx2txt` (p. 347).
12. The SHA-1 of the **blob**, not the commit, on checkout, stripped again on staging (pp. 349–350).
13. Otherwise every checkout changes the file relative to the index, so it always looks modified (pp. 351–352).
14. `.gitignore` keeps files out of Git; `export-ignore` keeps tracked files out of `git archive` output (p. 353).
15. Because the attribute only names a driver; the driver is the command that resolves the file (p. 354).

## 14. Exercises

1. **Origin hunt.** Set the same key at all three levels with different values, then use `--show-origin --show-scope` to
   prove which wins.
2. **Template.** Write a commit template with a subject limit and a ticket line, commit through it, and check what Git
   takes as the subject when you leave the template untouched.
3. **Autocorrect timing.** Set `help.autocorrect 1`, mistype a *safe* command, and explain what could have gone wrong
   before you do it with something destructive.
4. **Colour contract.** Show that `color.ui always` leaks escape codes into a file, then fix it for one command with
   `--color=never`.
5. **Tool contract.** Write an `extDiff` that prints all seven arguments, then one that opens only the diff of
   `$2`/`$5`. Explain why the old file is a temporary path.
6. **Whitespace gauntlet.** Commit trailing whitespace, amend it away with `git rebase --whitespace=fix`, and confirm
   with `git diff --check` that nothing is left.
7. **Server policy.** On a bare repository, enable both `receive.*` settings and record the four rejected operations
   (force-push, delete, and the same two against an unprotected clone).
8. **textconv.** Write a textconv filter for a format you actually use (PDF, JPG metadata, SQL dump) and produce a
   reviewable diff of two versions.
9. **Round trip.** Implement a clean/smudge pair for one file, then check out the branch twice and confirm `git status`
   stays clean both times.
10. **Archive audit.** Add `export-ignore` for a directory and `export-subst` for a version file, then diff the tarball
    contents against the repository listing.
11. **Merge policy.** Reproduce the `database.xml` conflict, add `merge=ours` with the driver, and prove with
    `git log -p` that the other branch's version of that file never landed.

## 15. Connections

- **L09** is `.gitignore` and the index, the base this lesson extends to global ignores and per-path behaviour.
- **L13** is merges, where `merge=ours` and `ort` appear.
- **L17** is rebase, where `--whitespace=fix` belongs.
- **L26** is maintenance and releases, where `textconv` and `archive` pay off.
- **L31** is `user.signingkey` and `commit.gpgsign`, the config keys behind signing.
- **L32** is submodules and bundles, whose cloning behaviour `protocol.file.allow` and `submodule.recurse` govern.
- **L34** is hooks, the enforcement layer that makes templates and whitespace checks bite.
- **L36** is the object model, which explains what `ident` substitutes.

## 16. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| This chapter is about customisation | PG p. 336 | "we'll see how you can make Git operate in a more customized fashion" |
| Config lives in several files | PG p. 336 | "Git uses a series of configuration files to determine non-default behavior" |
| The system file applies to every user | PG p. 336 | "settings that are applied to every user on the system and all of their repositories" |
| --system reads that file | PG p. 336 | "If you pass the option --system to git config" |
| The global file is per user | PG p. 336 | "which is specific to each user" |
| --global reads that file | PG p. 336 | "You can make Git read and write to this file by passing the --global option" |
| git-config documents every option | PG p. 337 | "This command lists all the available options in quite a bit of detail" |
| Conditional includes exist | PG p. 337 | "For advanced use cases you may want to look up "Conditional includes"" |
| core.editor overrides the environment | PG p. 337 | "To change that default to something else, you can use the core.editor setting" |
| The default editor comes from VISUAL or EDITOR | PG p. 337 | "whatever you've set as your default text editor via one of the shell environment variables VISUAL or EDITOR" |
| A template seeds the commit message | PG p. 337 | "Git will use that file as the default initial message when you commit" |
| Templates spread a policy | PG p. 338 | "putting a template for that policy on your system and configuring Git to use it by default" |
| core.pager can be turned off | PG p. 338 | "you can turn it off by setting it to a blank string" |
| Some files should be ignored everywhere | PG p. 339 | "sometimes you want to ignore certain files for all repositories that you work with" |
| core.excludesfile is a global ignore | PG p. 339 | "This setting lets you write a kind of global .gitignore file" |
| Mistyped commands are suggested, not run | PG p. 339 | "Git helpfully tries to figure out what you meant, but it still refuses to do it" |
| setting help.autocorrect runs them | PG p. 339 | "If you set help.autocorrect to 1, Git will actually run this command for you" |
| The value is in tenths of a second | PG p. 339 | "help.autocorrect is actually an integer which represents tenths of a second" |
| A larger value gives time to react | PG p. 339 | "So if you set it to 50, Git will give you 5 seconds to change your mind" |
| Colour aids parsing | PG p. 339 | "which greatly aids in visually parsing command output" |
| ui false disables colour | PG p. 340 | "git config --global color.ui false" |
| auto is the default and is pipe-aware | PG p. 340 | "which colors output when it's going straight to a terminal" |
| always ignores the pipe distinction | PG p. 340 | "You can also set it to always to ignore the difference between terminals and pipes" |
| Per-verb colour settings exist | PG p. 340 | "Git provides verb-specific coloring settings" |
| Sub-parts can be coloured | PG p. 340 | "each of these has subsettings you can use to set specific colors for parts of the output" |
| The colour palette is named | PG p. 340 | "normal, black, red, green, yellow, blue, magenta, cyan, or white" |
| Attributes include bold and reverse | PG p. 340 | "you can choose from bold, dim, ul (underline), blink, and reverse" |
| Diff programs get seven arguments | PG p. 341 | "path old-file old-hex old-mode new-file new-hex new-mode" |
| Only two are usually wanted | PG p. 341 | "Because you only want the old-file and new-file arguments" |
| Merge tools are configured by name | PG p. 341 | "merge.tool to tell Git what strategy to use" |
| trustExitCode defines success | PG p. 341 | "mergetool.<tool>.trustExitCode to tell Git if the exit code" |
| diff.external points at the diff program | PG p. 341 | "diff.external to tell Git what command to run for diffs" |
| mergetool launches the GUI | PG p. 342 | "it starts P4Merge to let you resolve the conflicts through that GUI tool" |
| Presets exist per tool | PG p. 342 | "Git comes preset to use a number of other merge-resolution tools" |
| Listing the presets is one command | PG p. 342 | "git mergetool --tool-help" |
| Some tools need a window | PG p. 343 | "Some of the tools listed above only work in a windowed environment" |
| Whitespace problems are subtle | PG p. 343 | "Formatting and whitespace issues are some of the more frustrating and subtle problems" |
| autocrlf true converts on checkout | PG p. 344 | "this converts LF endings into CRLF when you check out code" |
| autocrlf input converts on commit only | PG p. 344 | "convert CRLF to LF on commit but not the other way around" |
| The repository should hold LF | PG p. 344 | "but LF endings on macOS and Linux systems and in the repository" |
| autocrlf false records what you have | PG p. 344 | "recording the carriage returns in the repository by setting the config value to false" |
| Six whitespace issues are recognised | PG p. 344 | "It can look for six primary whitespace issues" |
| Three are on by default | PG p. 344 | "three are enabled by default and can be turned off" |
| The default three are named | PG p. 344 | "blank-at-eol, which looks for spaces at the end of a line" |
| core.whitespace enables the others | PG p. 345 | "git config --global core.whitespace" |
| Diff colours whitespace problems | PG p. 345 | "Git will detect these issues when you run a git diff command" |
| git apply can warn | PG p. 345 | "you can ask Git to warn you if it's applying patches with the specified whitespace issues" |
| git apply can fix | PG p. 345 | "have Git try to automatically fix the issue before applying the patch" |
| Rebase can fix too | PG p. 345 | "you can run git rebase --whitespace=fix" |
| Server options are fewer | PG p. 345 | "Not nearly as many configuration options are available for the server side of Git" |
| fsckObjects is expensive | PG p. 345 | "it's a fairly expensive operation, and might slow down the operation" |
| denyNonFastForwards blocks rewriting | PG p. 345 | "receive.denyNonFastForwards" |
| denyDeletes closes the loophole | PG p. 346 | "One of the workarounds to the denyNonFastForwards policy" |
| Deletion denial covers branches and tags | PG p. 346 | "This denies any deletion of branches or tags" |
| Attributes are path-specific settings | PG p. 346 | "These path-specific settings are called Git attributes" |
| They live in .gitattributes or .git/info/attributes | PG p. 346 | "or in the .git/info/attributes file if you don't want the attributes file committed" |
| They can set merge strategies per file | PG p. 346 | "specify separate merge strategies for individual files or directories" |
| They can teach Git to diff binaries | PG p. 346 | "tell Git how to diff non-text files" |
| They can filter content in and out | PG p. 346 | "have Git filter content before you check it into or out of Git" |
| binary stops text handling | PG p. 347 | "Git won't try to convert or fix CRLF issues" |
| binary suppresses diffs | PG p. 347 | "nor will it try to compute or print a diff for changes" |
| Textconv makes binaries diffable | PG p. 347 | "telling Git how to convert your binary data to a text format" |
| A Word file diffs as two binary files | PG p. 347 | "Binary files a/chapter1.docx and b/chapter1.docx differ" |
| The attribute names a driver | PG p. 347 | "should use the "word" filter when you try to view a diff" |
| The driver must be configured | PG p. 347 | "What is the "word" filter? You have to set it up." |
| textconv names the converter | PG p. 349 | "git config diff.exif.textconv exiftool" |
| Metadata diffs reveal changes | PG p. 349 | "You can easily see that the file size and image dimensions have both changed." |
| Keyword expansion is constrained by hashing | PG p. 349 | "you can't modify a file with information about the commit after you've committed, because Git checksums the file first" |
| Expansion happens on checkout and collapses on add | PG p. 349 | "inject text into a file when it's checked out and remove it again before it's added to a commit" |
| ident substitutes the blob hash | PG p. 349 | "It's important to notice that it isn't the SHA-1 of the commit, but of the blob itself." |
| The ident output shows the blob id | PG p. 350 | "$Id: 42812b7653c7b88933f8a9d6cad0ca16714b9bb3 $" |
| A datestamp is more useful than a hash | PG p. 350 | "you can't tell if one SHA-1 is older or newer than another just by looking at them" |
| Clean and smudge are the general mechanism | PG p. 350 | "you can set a filter for particular paths and then set up scripts" |
| Smudge runs on checkout | PG p. 350 | "just before they're checked out" |
| Clean runs before staging | PG p. 350 | "just before they're staged" |
| A filter is declared per pattern | PG p. 351 | "*.c filter=indent" |
| The filter is defined by two commands | PG p. 351 | "Then, tell Git what the "indent" filter does on smudge and clean" |
| cat is the do-nothing smudge | PG p. 351 | "The cat program does essentially nothing" |
| Filtering on commit is the practical effect | PG p. 351 | "This combination effectively filters all C source code files through indent before committing." |
| A date filter needs both halves | PG p. 352 | "You'll use a Perl expression to clean that up on commit" |
| The round trip restores the keyword | PG p. 352 | "If you commit those changes and check out the file again, you see the keyword properly substituted" |
| Drivers are not distributed | PG p. 352 | "the .gitattributes file is committed and passed around with the project, but the driver" |
| Filters must fail gracefully | PG p. 352 | "they should be able to fail gracefully and have the project still work properly" |
| export-ignore removes paths from archives | PG p. 353 | "that directory won't be included in the archive" |
| export-subst applies git log formatting | PG p. 353 | "you can apply git log's formatting and keyword-expansion processing" |
| The placeholder stays literal in the repository | PG p. 353 | "$Format:%cd by %aN$" |
| The archive renders it | PG p. 353 | "Last commit date: Tue Apr 21 08:38:48 2009 -0700 by Scott Chacon" |
| Attributes can choose merge strategies | PG p. 354 | "tell Git to use different merge strategies for specific files" |
| merge=ours keeps your side | PG p. 354 | "rather to use your side of the merge over someone else's" |
| The driver is a no-op that succeeds | PG p. 354 | "git config --global merge.ours.driver true" |
| The file stays as it was | PG p. 354 | "database.xml stays at whatever version you originally had" |
