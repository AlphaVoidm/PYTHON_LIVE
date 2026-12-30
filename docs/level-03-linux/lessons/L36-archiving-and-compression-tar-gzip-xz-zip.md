# Archiving and compression: tar, gzip, xz, zip

Two operations that everyone conflates and no Unix tool should: **compression** shrinks one file, **archiving** packs many files into one. TLC's whole chapter is a consequence of that split — and the first surprise is that `gzip` will not do the second half.

"Unlike the zip programs for other operating systems, gzip does not create archives of files; that is, it doesn't pack multiple files and directories into one file. To create an archive, use tar instead" (HLW PDF p. 56).

## Why compress at all

"Throughout the history of computing, there has been a struggle to get the most data into the smallest available space, whether that space be memory, storage devices, or network bandwidth." (TLC p. 210), and the mechanism is one sentence: "Data compression is the process of removing redundancy from data." (TLC p. 210).

TLC's example — a 100×100 image of a single colour, 30,000 bytes of the same value — is the point: the information content is "one colour, 10,000 pixels", and a compressor that notices this can encode it in almost nothing. Text compresses well because language is redundant; already-compressed data does not, which is the subject of a later sidebar.

## gzip

```console
$ ls -l /etc > foo.txt
$ ls -l foo.txt | awk '{print $5, $9}'
6821 foo.txt
$ gzip foo.txt
$ ls -l foo.txt.gz | awk '{print $5, $9}'
1439 foo.txt.gz
$ gzip -tv foo.txt.gz
foo.txt.gz:	 OK
$ gzip -d foo.txt.gz
$ ls foo.*
foo.txt
```

"Next, we run gzip, which replaces the original file with a compressed version named foo.txt.gz. In the directory listing of foo.*, we see that the original file has been replaced with the compressed version and that the compressed version is about one-fifth the size of the original. We can also see that the compressed file has the same permissions and timestamp as the original." (TLC p. 211). 6821 → 1439 bytes is a fifth, and `699` stays `699` — lesson 19's metadata, preserved by the compressor.

`-t` tests integrity without producing output; `-d` decompresses (and `gunzip` is the same thing); `-v` reports. "The gunzip program, which uncompresses gzip files, assumes that filenames end in the extension .gz, so it's not necessary to specify it, as long as the specified name is not in conflict with an existing uncompressed file." (TLC p. 212).

Compression level is a real trade-off, not a knob to max out. On a 955 KB corpus of these lessons:

| Command | Bytes | Ratio |
| --- | --- | --- |
| `gzip -1` | 358,700 | 37% |
| `gzip -9` | 291,400 | 30% |
| `bzip2` | 242,976 | 25% |
| `xz -9` | 245,312 | 26% |

`-1` is fast and loose, `-9` slow and tight, and the difference between them here is 23% of the output for many times the CPU. For a file you compress once and decompress a thousand times (a log archive, a release tarball), `-9` is right. For something on a hot path, `-1` may be.

### Filters: stdin and stdout

```console
$ ls -l /etc | gzip > files.gz
$ zcat files.gz | head -2
total 380
drwxr-xr-x 2 root root    4096 Jun 15  2026 ImageMagick-6
$ gzip -l files.gz
         compressed        uncompressed  ratio uncompressed_name
               1431                6821  78.3% files
```

"Alternately, there is a program supplied with gzip, called zcat, that is equivalent to gunzip with the -c option. It can be used like the cat command on gzip-compressed files." (TLC p. 212). The `-c` behaviour — write to stdout, leave the file alone — is what makes every compressor usable inside a pipeline, and `zcat`/`bzcat`/`xzcat` are the reading end.

`gzip -r` recurses into a directory and compresses each file separately, producing `a.txt.gz` and `sub/b.txt.gz` — **still separate files**, which is exactly the distinction from `tar`. It does not bundle them.

### Don't compress what is already compressed

"If you apply compression to a file that is already compressed, you will usually end up with a larger file. This is because all compression techniques involve some overhead that is added to the file to describe the compression. If you try to compress a file that already contains no redundant information, the compression will most often not result in any savings to offset the additional overhead." (TLC p. 213).

Measured, on a real PNG:

```console
$ cp /usr/share/pixmaps/debian-logo.png img.png
$ ls -l img.png | awk '{print "orig:",$5}'
orig: 1678
$ gzip -c img.png | wc -c
1709
$ xz -c img.png | wc -c
1740
```

Both compressors made it bigger, by 31 and 62 bytes. That is the overhead TLC describes, and the reason `gzip picture.jpg` is a mistake rather than a habit.

### When a file is damaged

```console
$ printf 'x' | dd of=corrupt.gz bs=1 seek=5000 conv=notrunc status=none
$ gzip -t corrupt.gz; echo "rc=$?"
gzip: corrupt.gz: invalid compressed data--crc error
gzip: corrupt.gz: invalid compressed data--length error
rc=1
```

gzip stores a CRC and the original length, so a flipped byte is *detected*, not silently returned as corrupt data. That is why `-t` is worth running on archives you downloaded rather than created: an exit status of 1 is a scriptable "this file is not what it claims".

## bzip2 and xz

"As we can see, bzip2 can be used the same way as gzip. All the options (except for -r) that we discussed for gzip are also supported in bzip2." (TLC p. 213). HLW adds the trade-off: "While marginally slower than gzip, bzip2 often compacts text files a little more, and it is therefore increasingly popular in the distribution of source code." (HLW PDF p. 59).

`xz` is the modern default for tarballs: "A new compression program named xz is also gaining popularity. The corresponding decompression program is unxz, and the arguments are similar to those of gzip." (HLW PDF p. 59). In the table above `xz -9` beat `bzip2` slightly on size but is the slowest of the three to compress; in practice `xz` wins because decompression is fast and the ratio is good.

Their integrity options work the same way:

```console
$ bzip2 -t big.tar.j && echo 'bzip2 -t OK'
bzip2 -t OK
$ xz -t big.tar.J && echo 'xz -t OK'
xz -t OK
$ bzip2 -kc big.txt | bzcat | wc -c
955116
$ xz -kc big.txt | xzcat | wc -c
955116
```

And one relic worth recognising: "if you encounter a file that ends in .Z, you have found a relic created by the compress program, which was once the Unix standard. The gunzip program can unpack these files, but gzip won't create them." (HLW PDF p. 59). `bzip2recover` exists for damaged `.bz2` files (TLC p. 213); nothing recovers a damaged `.xz`.

## tar: one file from many

`tar` modes are single letters, and they matter more than the flags around them (TLC Table 18-2, p. 214): `c` create, `x` extract, `r` append, `t` list. "Note, however, that the mode must always be specified first, before any other option." (TLC p. 214) — `tar cf archive.tar dir`, not `tar fc`.

```console
$ mkdir -p playground/dir-{001..003}; touch playground/dir-{001..003}/file-{A..C}
$ tar cf playground.tar playground
$ tar tf playground.tar | head -4
playground/
playground/dir-001/
playground/dir-001/file-A
playground/dir-001/file-B
$ tar tf playground.tar | wc -l
13
$ tar tvf playground.tar | head -2
drwxr-xr-x user/user         0 2026-12-30 20:47 playground/
drwxr-xr-x user/user         0 2026-12-30 20:47 playground/dir-001/
```

Thirteen entries: one directory, three subdirectories, nine files. `v` adds the `ls -l`-style detail, which is how you check ownership and modes before extracting — the same fields lesson 19 taught you to read.

`c`/`f`/`v` are explained by HLW as the three you will type forever: "The c flag activates create mode. … The v flag activates verbose diagnostic output, causing tar to print the names of the files and directories in the archive when it encounters them. … The f flag denotes the file option. The next argument on the command line after the f flag must be the archive file for tar to create" (HLW PDF p. 56). Because `f` takes the *next argument*, the order `cf` matters: `tar cf archive …`.

### List before you extract

"Before unpacking, it's usually a good idea to check the contents of a .tar file with the table-of-contents mode by using the t flag instead of the x flag. This mode verifies the archive's basic integrity and prints the names of all files inside. If you don't test an archive before unpacking it, you can end up dumping a huge mess of files into the current directory, which can be really difficult to clean up." (HLW PDF p. 57).

### Paths are relative, even when you gave an absolute one

"Another interesting behavior of tar is the way it handles pathnames in archives. The default for pathnames is relative, rather than absolute. tar does this by simply removing any leading slash from the pathname when creating the archive." (TLC p. 215).

```console
$ tar cf abs.tar /tmp/s36/playground
$ mkdir -p extract && cd extract && tar xf ../abs.tar && find . -maxdepth 3 | sort | head -4
.
./tmp
./tmp/s36
./tmp/s36/playground
```

The absolute path became `tmp/s36/playground` inside the archive, so extracting into a fresh directory recreated the whole chain *below* it. TLC's verdict: "This might seem like an odd way for it to work, but it's actually more useful this way because it allows us to extract archiv…" (TLC p. 215) — you can unpack someone else's tarball without it spray-painting `/`.

### Extracting part of an archive

"By adding the trailing pathname to the command, tar will restore only the specified file. Multiple pathnames may be specified. Note that the pathname must be the full, exact relative pathname as stored in the archive." (TLC p. 216):

```console
$ mkdir -p one && tar xf playground.tar -C one playground/dir-002/file-B && find one -type f
one/playground/dir-002/file-B
```

"When specifying pathnames, wildcards are not normally supported; however, the GNU version of tar (which is the version most often found in Linux distributions) supports them with the --wildcards option." (TLC p. 216):

```console
$ mkdir -p wc && tar xf playground.tar -C wc --wildcards 'playground/dir-00*/file-A' && find wc -type f
wc/playground/dir-001/file-A
wc/playground/dir-002/file-A
wc/playground/dir-003/file-A
```

`-C dir` changes directory before acting, which is how you extract into a scratch directory instead of the current one. HLW's advice is the same instinct: "If you're unsure, create a temporary directory, change to it, and then extract." (HLW PDF p. 57).

Preserving modes: "When unpacking, consider using the p option to preserve permissions. Use this in extract mode to override your umask and get the exact permissions specified in the archive. The p option is the default when working as the superuser." (HLW PDF p. 57). Without `-p`, your umask from lesson 17 rewrites the modes on the way out — a trap when restoring a backup into a fresh home directory.

### Compression inside tar

"While we used the gzip program externally to produce our compressed archive, modern versions of GNU tar support both gzip and bzip2 compression directly with the use of the z and j options, respectively." (TLC p. 217). GNU tar also has `-J` for xz:

```console
$ for opt in z j J; do tar c${opt}f big.tar.${opt} big.txt; done
$ ls -l big.tar.* | awk '{print $5, $9}'
245460 big.tar.J
242699 big.tar.j
292523 big.tar.z
```

Three spellings, one archive, and the extension should match: `.tar.gz`/`.tgz`, `.tar.bz2`/`.tbz`, `.tar.xz`/`.txz`. HLW's naming advice is mechanical and worth following: "work from the right side to the left; get rid of the .gz first and then worry about the .tar" (HLW PDF p. 58) — that is why `tar xzf` exists and why `gunzip file.tar.gz` then `tar xvf file.tar` also works.

### Building an archive from a list

```console
$ find playground -name 'file-A' | tar czf onlyA.tgz -T -
$ tar tzf onlyA.tgz
playground/dir-001/file-A
playground/dir-002/file-A
playground/dir-003/file-A
```

`-T -` reads the file list from standard input, which is how `find`'s output (with all its predicates) becomes an archive's contents. TLC's version pipes the same list in for `-exec tar rf`; the `-T -` form is cleaner. Watch out for filenames with newlines — `find -print0` and `--null` exist for that reason.

### tar over the network

The pipeline is the reason `tar` writes to stdout at all:

```console
$ ( cd playground && tar czf - . ) | ssh -o BatchMode=yes 127.0.0.1 'mkdir -p /tmp/s36/via_ssh && tar xzf - -C /tmp/s36/via_ssh'
$ find via_ssh -type f | sort
via_ssh/dir-001/file-A
...
```

TLC does it the other direction, from the remote machine, and uses the same trick to copy a tree with no archiver on the far side beyond `tar`. HLW's compressed-archive pipeline is the purest form: "A better way is to combine archival and compression functions with a pipeline. … `$ zcat file.tar.gz | tar xvf -`" (HLW PDF p. 58), "The zcat command is the same as gunzip -dc." (HLW PDF p. 58).

## zip and unzip: the interoperability tax

"Most Linux distributions come with zip and unzip programs that are compatible with the zip archives on Windows systems." (HLW PDF p. 59). That compatibility is the entire reason to use them, because in every other respect they are worse.

```console
$ zip -qr playground.zip playground
$ unzip -l playground.zip | tail -3
        0  2026-12-30 20:47   playground/dir-003/file-C
---------                     -------
        0                     13 files
```

"Unless we include the -r option for recursion, only the playground directory (but none of its contents) is stored." (TLC p. 218) — the same trap as `cp` without `-r`, and the reason `zip -r` is muscle memory.

Creating an archive from a list works via `-@`:

```console
$ find playground -name 'file-A' | zip -q -@ fileA.zip
$ unzip -l fileA.zip | tail -3
---------                     -------
        0                     3 files
```

Reading from standard input works too, but only into the archive:

```console
$ ls -l /etc/ | zip -q ls-etc.zip -
$ unzip -l ls-etc.zip | tail -2
     6821  2026-12-30 20:47   -
```

The output side of that symmetry is missing, which is exactly TLC's complaint: "Unfortunately, the unzip program does not accept standard input. This prevents zip and unzip from being used together to perform network file copying like tar." (TLC p. 219). No `zip - | ssh unzip -`; that is a reason `tar` wins on Unix.

Two more behaviours to know: `zip` stores files either "stored" or "deflated" and reports the saving per file (TLC p. 218), and extraction is guarded — "Note that when the archive extraction conflicts with an existing file, the user is prompted before the file is replaced." (TLC p. 219), which is either a safety feature or a hang in a script, depending on `unzip -o`.

## rsync: the tool that belongs with these

TLC puts `rsync` at the end of the same chapter, and lesson 35 covered it in operational detail. What belongs here is the *reason* it sits next to `tar`: "rsync remote-update protocol, which allows rsync to quickly detect the differences between two directories and perform the minimum amount of copying required to bring them into sync. This makes rsync very fast and economical to use, compared to other kinds of copy programs." (TLC p. 220).

The invocation shape is `rsync options source destination`, "Note that either the source or the destination must be a local file. Remote-to-remote copying is not supported." (TLC p. 220). And the trailing slash — the same one from lesson 35 — is stated here too: "However, if we append a trailing / to the source directory name, rsync will copy only the contents of the source directory and not the directory itself." (TLC p. 221).

The proof that it is a differ: touch one file and re-run, and "we see that rsync detected the change and copied only the updated file." (TLC p. 221). The backup idiom is the same page's next step: "We included the --delete option to remove files that may have existed on the backup device that no longer existed on the source device" (TLC p. 222), glued into an alias so a backup is one word.

And when the destination is another machine, "One of the real beauties of rsync is that it can be used to copy files over a network." (TLC p. 222) — over SSH, or to an rsync daemon via the `rsync://` URI shown at the end of the chapter.

**`rsync` is not installed here** (lesson 35 records the full omission); `tar`, `gzip`, `bzip2`, `xz`, `zip` all are, so everything above was measured except this paragraph's tool.

## What to use when

| Goal | Tool | Output |
| --- | --- | --- |
| Shrink one file | `gzip`, `bzip2`, `xz` | `file.gz`, `file.bz2`, `file.xz` |
| Pack many into one | `tar cf` | `archive.tar` |
| Both at once | `tar czf`/`cjf`/`cJf` | `.tgz`, `.tbz`, `.txz` |
| Read a compressed file | `zcat`, `bzcat`, `xzcat` | to stdout |
| Verify a download | `gzip -t`, `bzip2 -t`, `xz -t`, `unzip -t` | exit status |
| Interoperate with Windows | `zip -r` / `unzip` | `.zip` |
| Keep two trees in sync | `rsync -a --delete` | — |
| Copy a tree across hosts | `tar czf - . \| ssh host 'tar xzf -'` | — |

The summary line worth memorising: "For archiving files, the tar/gzip combination is the preferred method on Unix-like systems, while zip/unzip is used for interoperability with Windows systems." (TLC p. 223).

## Why it works

Compression removes redundancy from a single byte stream; it does not know or care about file boundaries (although `gzip` records the original filename and timestamp in its header, which is why `-N` and `gzip -l` have anything to report). Archiving is the opposite kind of operation: it concatenates files with a header per member recording name, mode, owner, size and mtime — lesson 19's metadata, serialised. Combining them is just a pipe: archive into a compressor, or compress an archive.

That separation is why the tools compose, and why `tar czf - . | ssh host 'tar xzf -'` needs no special network support from either end.

## Limits and failure modes

- **`gzip` replaces the file** (`gzip file` deletes `file`), which surprises people once. Use `-k` or `-c`.
- **`gzip` cannot archive**; `gzip -r` produces one `.gz` per file.
- **Already-compressed data grows** when compressed again (PNG, JPEG, MP4, `.gz`).
- **Higher levels are not always better**: `-9` costs much more time for a few percent.
- **`tar` modes come first**, and `f` consumes the next argument.
- **`tar` strips leading `/`**, so absolute paths extract relative to where you stand.
- **`tar` extracts into the current directory by default** — `tar tvf` first, or `-C` somewhere harmless.
- **`-p` versus umask**: without it, extraction applies your umask.
- **`tar xf` on an untrusted archive** can write outside the target through `../` entries; GNU tar refuses those now, older ones did not.
- **`zip` needs `-r`**, and `unzip` needs `-o` in scripts or it will prompt.
- **`unzip` cannot read from a pipe**, so `zip` cannot be used like `tar` in a network pipeline.
- **A damaged archive needs `-t` to detect**; a CRC error is the good outcome, silence is not.
- **`.tar.gz` is two layers**; peel from the right.

## Connections

- **Lesson 19**'s permissions and timestamps are what `gzip` preserves, `tar` records and `-p` restores.
- **Lesson 20**'s `find` feeds `tar -T -` and `zip -@`.
- **Lesson 17**'s umask is what `-p` overrides.
- **Lesson 34**'s `ssh` and **lesson 35**'s `rsync` are the network ends of these pipelines.
- **Lesson 37**'s package manager deals in exactly these archives: `.deb` is an `ar` archive of a `tar.gz`.
- **Lesson 38**'s deploy script ships a `tar.gz` and keeps a copy of the previous one for rollback.

## Check yourself

1. What is the difference between `gzip` and `tar`?
2. `gzip file.txt` — where did `file.txt` go?
3. Why does `xz` on a JPEG produce a bigger file?
4. What do `zcat`, `bzcat` and `xzcat` have in common?
5. `tar cf archive.tar dir` — why must `c` come before `f`?
6. You tarred `/home/me/playground` and extracted into a new directory; why is it now `newdir/home/me/playground`?
7. What does `tar tvf` protect you from?
8. Why can't `zip` be used the way `tar` is in `tar czf - . | ssh …`?

### Answers

1. `gzip` compresses a single stream/file; `tar` bundles many files into one archive. Neither does the other's job.
2. It was replaced by `file.txt.gz` — the original is removed unless you use `-k` or `-c`.
3. Because the JPEG is already compressed: there is no redundancy to remove, so only the compressor's framing overhead is added.
4. They decompress to standard output and leave the file alone — `gunzip -c`, `bunzip2 -c`, `unxz -c`.
5. Because the mode letter must be first, and `f` takes the archive name from the *next* argument, so `cf` pairs the flag with its filename.
6. Because tar strips the leading `/` when creating the archive; the stored path is `home/me/playground`, which is relative to wherever you extract.
7. From extracting a tarball that unpacks a hundred files into your current directory (or one with an unexpected top-level layout) — it shows the contents and verifies the archive before you commit.
8. Because `unzip` cannot read from standard input, so there is no `unzip -` to be the other end of the pipe.

## Exercises

1. Compress a text file with `gzip`, `bzip2` and `xz`, record all four sizes (original included), and compute the ratios.
2. Compress a PNG or JPEG you have and show the size increase. Explain it in one sentence.
3. Corrupt a `.gz` file with `dd` and demonstrate that `gzip -t` reports it with a nonzero exit status.
4. Create a directory tree with `mkdir -p d/{1..3}` and `touch d/{1..3}/f-{a..c}`, then archive it three ways (`czf`, `cjf`, `cJf`) and compare sizes.
5. Tar an absolute path, extract it into a scratch directory, and explain the resulting layout.
6. Extract exactly one file from your archive with a pathname, then again with `--wildcards`.
7. Build an archive from `find … -name` output using `-T -`, and list it.
8. Zip the same tree, list it with `unzip -l`, then try to pipe `zip` into `ssh … unzip -` and explain the failure.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| The struggle for small space | TLC p. 210 | "Throughout the history of computing, there has been a struggle to get the most data into the smallest available space, whether that space be memory, storage devices, or network bandwidth." |
| Compression removes redundancy | TLC p. 210 | "Data compression is the process of removing redundancy from data." |
| gzip replaces the file | TLC p. 211 | "Next, we run gzip, which replaces the original file with a compressed version named foo.txt.gz." |
| Metadata is preserved | TLC p. 211 | "We can also see that the compressed file has the same permissions and timestamp as the original." |
| gunzip assumes .gz | TLC p. 212 | "The gunzip program, which uncompresses gzip files, assumes that filenames end in the extension .gz, so it’s not necessary to specify it, as long as the specified name is not in conflict with an existing uncompressed file." |
| zcat is gunzip -c | TLC p. 212 | "Alternately, there is a program supplied with gzip, called zcat, that is equivalent to gunzip with the -c option." |
| bzip2 works like gzip | TLC p. 213 | "As we can see, bzip2 can be used the same way as gzip. All the options (except for -r) that we discussed for gzip are also supported in bzip2." |
| bzip2recover | TLC p. 213 | "bzip2 also comes with the bzip2recover program, which will try to recover damaged .bz2 files." |
| Double compression grows files | TLC p. 213 | "If you apply compression to a file that is already compressed, you will usually end up with a larger file. This is because all compression techniques involve some overhead that is added to the file to describe the compression." |
| No gain without redundancy | TLC p. 213 | "If you try to compress a file that already contains no redundant information, the compression will most often not result in any savings to offset the additional overhead." |
| Mode goes first | TLC p. 214 | "Note, however, that the mode must always be specified first, before any other option." |
| tar strips leading slashes | TLC p. 215 | "Another interesting behavior of tar is the way it handles pathnames in archives. The default for pathnames is relative, rather than absolute. tar does this by simply removing any leading slash from the pathname when creating the archive." |
| Relative extraction is useful | TLC p. 215 | "This might seem like an odd way for it to work, but it’s actually more useful this way because it allows us to extract archiv" |
| Extract one pathname | TLC p. 216 | "By adding the trailing pathname to the command, tar will restore only the specified file. Multiple pathnames may be specified. Note that the pathname must be the full, exact relative pathname as stored in the archive." |
| Wildcards need --wildcards | TLC p. 216 | "When specifying pathnames, wildcards are not normally supported; however, the GNU version of tar (which is the version most often found in Linux distributions) supports them with the --wildcards option." |
| tar does gzip and bzip2 | TLC p. 217 | "While we used the gzip program externally to produce our compressed archive, modern versions of GNU tar support both gzip and bzip2 compression directly with the use of the z and j options, respectively." |
| zip needs -r | TLC p. 218 | "Unless we include the -r option for recursion, only the playground directory (but none of its contents) is stored." |
| zip reports stored or deflated | TLC p. 218 | "zip will add files to the archive using one of two storage methods: either it will “store” a file without compression, as shown here, or it will “deflate” the file that performs compression." |
| unzip prompts on conflict | TLC p. 219 | "Note that when the archive extraction conflicts with an existing file, the user is prompted before the file is replaced." |
| unzip has no stdin | TLC p. 219 | "Unfortunately, the unzip program does not accept standard input. This prevents zip and unzip from being used together to perform network file copying like tar." |
| rsync detects differences | TLC p. 220 | "rsync remote-update protocol, which allows rsync to quickly detect the differences between two directories and perform the minimum amount of copying required to bring them into sync. This makes rsync very fast and economical to use, compared to other kinds of copy programs." |
| One side must be local | TLC p. 220 | "Note that either the source or the destination must be a local file. Remote-to-remote copying is not supported." |
| Trailing slash copies contents | TLC p. 221 | "However, if we append a trailing / to the source directory name, rsync will copy only the contents of the source directory and not the directory itself." |
| Only the change is copied | TLC p. 221 | "we see that rsync detected the change and copied only the updated file." |
| --delete for backups | TLC p. 222 | "We included the --delete option to remove files that may have existed on the backup device that no longer existed on the source device" |
| rsync over a network | TLC p. 222 | "One of the real beauties of rsync is that it can be used to copy files over a network." |
| tar/gzip versus zip | TLC p. 223 | "For archiving files, the tar/gzip combination is the preferred method on Unix-like systems, while zip/unzip is used for interoperability with Windows systems." |
| gzip does not archive | HLW PDF p. 56 | "Unlike the zip programs for other operating systems, gzip does not create archives of files; that is, it doesn’t pack multiple files and directories into one file. To create an archive, use tar instead" |
| f takes the next argument | HLW PDF p. 56 | "The f flag denotes the file option. The next argument on the command line after the f flag must be the archive file for tar to create" |
| List before extracting | HLW PDF p. 57 | "Before unpacking, it’s usually a good idea to check the contents of a .tar file with the table-of-contents mode by using the t flag instead of the x flag. This mode verifies the archive’s basic integrity and prints the names of all files inside. If you don’t test an archive before unpacking it, you can end up dumping a huge mess of files into the current directory, which can be really difficult to clean up." |
| Extract in a scratch directory | HLW PDF p. 57 | "If you’re unsure, create a temporary directory, change to it, and then extract." |
| -p preserves permissions | HLW PDF p. 57 | "When unpacking, consider using the p option to preserve permissions. Use this in extract mode to override your umask and get the exact permissions specified in the archive. The p option is the default when working as the superuser." |
| Read names right to left | HLW PDF p. 58 | "archive, work from the right side to the left; get rid of the .gz first and then worry about the .tar" |
| Pipelines beat temp files | HLW PDF p. 58 | "A better way is to combine archival and compression functions with a pipeline." |
| zcat is gunzip -dc | HLW PDF p. 58 | "The zcat command is the same as gunzip -dc." |
| bzip2 compresses text more | HLW PDF p. 59 | "While marginally slower than gzip, bzip2 often compacts text files a little more, and it is therefore increasingly popular in the distribution of source code." |
| xz is gaining popularity | HLW PDF p. 59 | "A new compression program named xz is also gaining popularity. The corresponding decompression program is unxz, and the arguments are similar to those of gzip." |
| zip for Windows interop | HLW PDF p. 59 | "Most Linux distributions come with zip and unzip programs that are compatible with the zip archives on Windows systems." |
| .Z is a relic | HLW PDF p. 59 | "if you encounter a file that ends in .Z, you have found a relic created by the compress program, which was once the Unix standard. The gunzip program can unpack these files, but gzip won’t create them." |
