# Packages and building from source

Where does a program on your system come from? Two answers: someone packaged it for your distribution, or someone unpacked a tarball and ran a compiler. This lesson is both paths — the package manager you already use, and the build toolchain underneath it.

TLC sets the scene by pointing at the bad old days: "with the early days of Linux, when one had to download and compile source code to install software. There isn't anything wrong with compiling source code; in fact, having access to source code is the great wonder of Linux. It gives us (and everybody else) the ability to examine and improve the system. It's just that having a precompiled package is faster and easier to deal with." (TLC p. 156).

## Part 1: packages

### Two camps

"Different distributions use different packaging systems, and as a general rule, a package intended for one distribution is not compatible with another distribution. Most distributions fall into one of two camps of packaging technologies: the Debian .deb camp and the Red Hat .rpm camp." (TLC p. 156).

This machine is in the first camp:

```console
$ grep -E '^(NAME|VERSION)=' /etc/os-release
NAME="Debian GNU/Linux"
VERSION="12 (bookworm)"
$ command -v rpm yum dnf || echo "no rpm tools at all"
no rpm tools at all
```

So everything demonstrated below is `dpkg`/`apt`; the Red Hat equivalents are named in the tables and are not installed.

### What a package contains

"includes metadata about the package, such as a text description of the package and its contents. Additionally, many packages contain pre- and post-installation scripts that perform configuration tasks before and after the package installation." (TLC p. 157).

The pre/post-install scripts are the part people forget: installing a package is not just copying files, it is running code as root. That is why TLC adds that "Package files are created by a person known as a package maintainer, often (but not always) an employee of the distribution vendor. The package maintainer gets the software in source code form from the upstream provider (the author of the program), compiles it, and creates the package metadata and any necessary installation scripts." (TLC p. 157). The chain is: upstream source → maintainer's patches → compiled binary → package → your system.

### Repositories

"Packages are made available to the users of a distribution in central repositories that may contain many thousands of packages, each specially built and maintained for the distribution. A distribution may maintain several different repositories for different stages of the software development life cycle." (TLC p. 157). That last sentence explains "stable", "testing" and "unstable" channels, and why a package you can install depends on which channel your `/etc/apt/sources.list` points at.

### Two layers of tooling

"Package management systems usually consist of two types of tools. • Low-level tools that handle tasks such as installing and removing package files • High-level tools that perform metadata searching and dependency resolution" (TLC p. 158).

| System | Low-level | High-level |
| --- | --- | --- |
| Debian | `dpkg` | `apt-get`, `apt`, `aptitude` |
| Red Hat | `rpm` | `yum`, `dnf` |

That division is the single most useful thing to understand about package managers. `dpkg` knows how to unpack a `.deb` and register its files; it knows nothing about where to *find* packages or what they depend on. `apt` adds the repository index and the dependency solver, and calls `dpkg` to do the work.

The practical consequence, straight from the tables: installing from a repository resolves dependencies, installing a `.deb` file you downloaded does not.

### The tasks, with real transcripts

```console
$ dpkg -l | wc -l
288
$ dpkg -l 'bash*' | tail -4
ii  bash            5.2.15-2+b13 amd64        GNU Bourne Again SHell
un  bash-completion <none>       <none>       (no description available)
un  bash-doc        <none>       <none>       (no description available)
un  bash-static     <none>       <none>       (no description available)
```

`ii` means "desired: install, status: installed"; `un` means "unknown, not installed" — the package is known to the database but absent. That two-letter code is the fastest answer to "is it installed?" and "did it install cleanly?".

```console
$ dpkg -s coreutils | head -6
Package: coreutils
Essential: yes
Status: install ok installed
Priority: required
Section: utils
Installed-Size: 18062
$ dpkg -L coreutils | wc -l
454
$ dpkg -L coreutils | head -3
/.
/bin
/bin/cat
$ dpkg -S /bin/ls /usr/bin/python3
coreutils: /bin/ls
python3-minimal: /usr/bin/python3
```

`-s` shows metadata, `-L` lists every file the package installed, and `-S` answers the inverse question — *which package put this file here?*. That last one is how you decide whether a mystery binary is safe to delete, and it is the command to reach for before `rm`.

```console
$ apt-cache show bash | head -4
Package: bash
Essential: yes
Status: install ok installed
Priority: required
$ apt-cache policy bash | head -3
bash:
  Installed: 5.2.15-2+b13
  Candidate: 5.2.15-2+b13
```

`apt-cache policy` prints installed versus candidate — the one-screen answer to "is there an upgrade?".

And the repository side, which needs network access this sandbox does not have:

```console
$ apt-get -s install rsync
Reading package lists...
Building dependency tree...
Reading state information...
E: Unable to locate package rsync
```

`-s` is *simulate* — the option to use before every real `apt-get`, and the reason a dry run is cheap. The failure is itself the lesson: `apt` can only install what its local index knows about, and `apt-get update` is what refreshes that index. With no reachable mirror, the index is empty, so "unable to locate" is the honest answer.

### The command table

The whole of TLC's chapter 14 boils down to this mapping:

| Task | Debian | Red Hat |
| --- | --- | --- |
| Search a repository | `apt-cache search term` | `yum search term` |
| Install from a repository | `apt-get update; apt-get install pkg` | `yum install pkg` |
| Install a package file | `dpkg -i file.deb` | `rpm -i file.rpm` |
| Remove | `apt-get remove pkg` | `yum erase pkg` |
| Update everything | `apt-get update; apt-get upgrade` | `yum update` |
| Upgrade from a file | `dpkg -i file.deb` | `rpm -U file.rpm` |
| List installed | `dpkg -l` | `rpm -qa` |
| Is it installed? | `dpkg -s pkg` | `rpm -q pkg` |
| Describe a package | `apt-cache show pkg` | `yum info pkg` |
| Which package owns a file | `dpkg -S file` | `rpm -qf file` |

Two footnotes from the book that bite in practice: "dpkg does not have a specific option for upgrading a package versus installing one as rpm does" (TLC p. 161), and a low-level install "no dependency resolution is performed" (TLC p. 159) — `dpkg -i` on a package with missing dependencies leaves the system in a half-configured state that `apt-get -f install` has to repair.

### The myth

TLC's sidebar takes on the "software is hard to install on Linux" complaint, and its answer is the repository model: one-stop shopping from a curated set, rather than downloading installers from a dozen websites. The driver part of the sidebar is the more interesting claim: "Device drivers are handled in much the same way, except that instead of being separate items in a distribution's repository, they become part of the Linux kernel. Generally speaking, there is no such thing as a "driver disk" in Linux. Either the kernel supports a device or it doesn't" (TLC p. 163). Lesson 16's modules are the mechanism; a missing driver is a kernel-version problem, not an installation problem.

## Part 2: building from source

### What compiling is

"Simply put, compiling is the process of translating source code (the human-readable description of a program written by a programmer) into the native language of the computer's processor." (TLC p. 310).

Why bother, in TLC's two reasons: "Availability. Despite the number of precompiled programs in distribution repositories, some distributions may not include all the desired applications." and "Timeliness. While some distributions specialize in cutting-edge versions of programs, many do not." (TLC p. 310).

And the second half of the translation, which is where most builds fail: "A process often used in conjunction with compiling is called linking. … It makes more sense to have a single piece of programming that knows how to open files and to allow all programs that need it to share it. Providing support for common tasks is accomplished by what are called libraries." (TLC p. 311). "A program called a linker is used to form the connections between the output of the compiler and the libraries that the compiled p…" (TLC p. 311).

So: **preprocess → compile → assemble → link**. Errors at each stage look different, and telling them apart is half of debugging a build.

### The compiler is not installed by default

"Most distributions do not install gcc by default. We can check to see whether the compiler is present like this" (TLC p. 312):

```console
$ gcc --version | head -1
gcc (Debian 12.2.0-14+deb12u1) 12.2.0
```

It is here, along with `make`, `ldd`, `objdump`, `nm`, `ar` and `patch`. On a stock Debian the metapackage that provides the whole set is `build-essential` — TLC's tip, and the first thing to install on a fresh machine you intend to build on.

### Hello, World, three ways

```console
$ cat hello.c
#include <stdio.h>
int main(void) { printf("Hello, World!\n"); return 0; }
$ gcc -o hello hello.c && ./hello
Hello, World!
$ gcc -Wall -o hello hello.c && echo "no warnings"
no warnings
```

Notice that `-Wall` produced nothing: warnings are not errors, but they are the compiler telling you it suspects a bug. Turning them on is free.

The failure modes, in the order you will meet them:

```console
$ printf 'int main(void) { return 0 }\n' > bad.c; gcc -o bad bad.c
bad.c: In function 'main':
bad.c:1:26: error: expected ';' before '}' token
     1 | int main(void) { return 0 }
       |                          ^~
```

Compile error — a syntax problem in your source, with the caret pointing at the exact column.

```console
$ printf '#include <notfound.h>\nint main(void){return 0;}\n' > badinclude.c; gcc -c badinclude.c
badinclude.c:1:10: fatal error: notfound.h: No such file or directory
```

Header error — the preprocessor could not find the file. HLW explains the two spellings: `<>` searches system include directories, `"` means "not in a system include directory but that the compiler should otherwise search its include path" (HLW PDF p. 402). And it identifies the component that does the looking: "It turns out that the C compiler does not actually do the work of looking for all of these include files. That task falls to the C preprocessor, a program that the compiler runs on your source code before parsing the actual program." (HLW PDF p. 402).

You can watch the preprocessing directly — `gcc -E` expands every `#include`:

```console
$ gcc -E hello.c | wc -l
740
$ gcc -E hello.c | tail -3

# 2 "hello.c"
int main(void) { printf("Hello, World!\n"); return 0; }
```

740 lines from a one-line program: that is `<stdio.h>` and everything it includes. The `#` lines are line markers telling the compiler which file each line really came from.

```console
$ printf 'int missing_function(void);\nint main(void){ return missing_function(); }\n' > undef.c; gcc -o undef undef.c
/usr/bin/ld: /tmp/ccu4QoJa.o: in function `main':
undef.c:(.text+0x5): undefined reference to `missing_function'
collect2: error: ld returned 1 exit status
```

Linker error — the code compiled fine and the symbol does not exist. HLW's diagnosis: "When the linker program examined the badobject.o object file, it couldn't find the function that appears in bold, and as a consequence, it couldn't create the executable." (HLW PDF p. 404), with the fix being `-l` for the library that provides it, and the caveat that "Undefined references do not always mean that you're missing a library. One of the program's object files could be missing in the link command." (HLW PDF p. 404).

### Multiple files, headers, and `make`

"A program with more than one source code file or that requires strange compiler options is too cumbersome to compile by hand. This problem has been around for years, and the traditional Unix compile management utility that eases these pains is called make." (HLW PDF p. 409).

```console
$ cat greet.h
void greet(const char *name);
$ cat Makefile
CC = gcc
CFLAGS = -Wall

app: main.o greet.o
	$(CC) $(CFLAGS) -o app main.o greet.o

main.o: main.c greet.h
	$(CC) $(CFLAGS) -c main.c

greet.o: greet.c greet.h
	$(CC) $(CFLAGS) -c greet.c

clean:
	rm -f app main.o greet.o
$ make
gcc -Wall -c main.c
gcc -Wall -c greet.c
gcc -Wall -o app main.o greet.o
$ ./app
Hello, World!
```

The two commands `make` echoed are exactly what you would have typed by hand — that is all `make` is: a dependency graph plus the commands to satisfy it. HLW's explanation of the pieces: "The first target is always the default, the target that make wants to build when you run make by itself on the command line." and "Note that myprog can be an actual file or the target of another rule." (HLW PDF p. 410).

"Built-in rules" are why `Makefile` above needed no rule to turn `main.c` into `main.o` before I wrote one explicitly: "So how does make know how to go from aux.c to aux.o? After all, aux.c is not in the Makefile. The answer is that make follows its built-in rules." (HLW PDF p. 411).

The tab is not optional: "The whitespace before $(CC) is a tab. You must insert a tab before any real command, on its own line. Watch out for this: Makefile:7: *** missing separator. Stop." (HLW PDF p. 411). This has burned every person who has ever written a Makefile in an editor that expands tabs.

### Incremental builds

```console
$ make
make: 'app' is up to date.
$ touch greet.h
$ make
gcc -Wall -c main.c
gcc -Wall -c greet.c
gcc -Wall -o app main.o greet.o
```

Touching the header rebuilt both objects — because both rules list `greet.h` as a dependency — and then relinked. "One last make fundamental is that targets should be up-to-date with their dependencies." (HLW PDF p. 412), and TLC shows the same experiment with a real package: after `touch getopt.c`, "After make runs, we see that it has restored the target to being newer than the dependency." (TLC p. 318). "The ability of make to intelligently build only what needs building is a great benefit to programmers. While the time savings may not be apparent with our small project, it is very significant with larger projects." (TLC p. 318).

That is also the answer to TLC's rhetorical question about why Makefiles look so complicated: the dependency structure *is* the value. A monolithic "compile everything" script would be simpler and would rebuild a million-line project for a comment change.

### Standard variables and conventions

HLW's list (HLW PDF p. 414) is what makes a Makefile portable and overridable:

| Variable | Meaning |
| --- | --- |
| `CC` | the C compiler (default `cc`) |
| `CFLAGS` | compiler flags |
| `CPPFLAGS` | preprocessor flags |
| `LDFLAGS` | linker flags |
| `LDLIBS` | libraries to link |
| `$@` | the current target |
| `$*` | the target's basename |

Because these are variables, they can be overridden from the command line without editing the file: `make CFLAGS='-O2 -g'`. And the conventional targets after `all` are `clean`, `distclean`, `install`, `test`/`check`, and `depend` (HLW PDF p. 415). `install` is the one to be careful with: "Copies files and compiled programs to what the Makefile thinks is the proper place on the system. This can be dangerous, so always run a make -n install first to see what will happen without actually running any commands." (HLW PDF p. 415).

```console
$ make -n install
mkdir -p /usr/local/bin
cp app /usr/local/bin/app
$ make install PREFIX=/tmp/s37/inst
mkdir -p /tmp/s37/inst/bin
cp app /tmp/s37/inst/bin/app
$ ./inst/bin/app
Hello, World!
```

The dry run showed exactly two commands; overriding `PREFIX` installed into a scratch directory instead of `/usr/local`. TLC uses the real thing — "sudo make install" (TLC p. 318, privileged) — and then checks with `which diction`, which is the habit worth copying: **verify after install**.

### Shared libraries

This is the part HLW calls the most important in its chapter, and it is the part that generates the most confusing runtime errors.

"A shared library has a suffix that contains .so (shared object), as in libc-2.15.so and libc.so.6. To see what shared libraries a program uses, run ldd prog" (HLW PDF p. 406):

```console
$ ldd /bin/bash
	linux-vdso.so.1 (0x00007ffe109ad000)
	libtinfo.so.6 => /lib/x86_64-linux-gnu/libtinfo.so.6 (0x00007f7ed4273000)
	libc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x00007f7ed4091000)
	/lib64/ld-linux-x86-64.so.2 (0x00007f7ed43ec000)
```

"In the interest of optimal performance and flexibility, executables alone don't usually know the locations of their shared libraries; they know only the names of the libraries, and perhaps a little hint about where to find them. A small program named ld.so (the runtime dynamic linker/loader) finds and loads shared libraries for a program at runtime." (HLW PDF p. 406). Left column: what the binary asks for. Right column: where `ld.so` found it. Last line: where `ld.so` itself is.

The static alternative explains the trade: a static binary "does not need the original library file to run, and furthermore, the executable's behavior never changes. However, library sizes are always increasing … it makes static libraries wasteful in terms of disk space and memory. In addition, if a static library is later found to be inadequate or insecure, there's no way to change any executable linked against it, short of recompiling the executable." (HLW PDF p. 405).

```console
$ gcc -static -o hello_static hello.c
$ ls -l hello hello_static | awk '{print $5, $9}'
15960 hello
762424 hello_static
```

Fifteen kilobytes versus three-quarters of a megabyte, for the same program. That is the cost of not depending on `libc.so.6`: forty-seven times the size, and a security fix in libc will never reach it.

Building our own `.so` shows the search problem from inside:

```console
$ gcc -shared -fPIC -o libgreet.so libgreet.c
$ gcc -o uselib uselib.c -L. -lgreet && ./uselib
./uselib: error while loading shared libraries: libgreet.so: cannot open shared object file: No such file or directory
$ LD_LIBRARY_PATH=. ./uselib
from the shared library
$ ldd ./uselib | grep greet
	libgreet.so => not found
```

The link succeeded (`-L.` found `libgreet.so` at link time) and the run failed, because `ld.so` looks in the cache and the standard directories, not in `.`. HLW's four questions are exactly this: "How to list the shared libraries that an executable needs / How an executable looks for shared libraries / How to link a program against a shared library…" (HLW PDF p. 405).

The search order is: `LD_LIBRARY_PATH`, then `/etc/ld.so.cache` (built from `/etc/ld.so.conf`), then the standard `/lib` and `/usr/lib`:

```console
$ cat /etc/ld.so.conf
include /etc/ld.so.conf.d/*.conf
$ ls /etc/ld.so.conf.d/
libc.conf  x86_64-linux-gnu.conf
$ ldconfig -p | head -3
206 libs found in cache `/etc/ld.so.cache'
	libzstd.so.1 (libc6,x86-64) => /lib/x86_64-linux-gnu/libzstd.so.1
	libz.so.1 (libc6,x86-64) => /lib/x86_64-linux-gnu/libz.so.1
```

"If you alter ld.so.conf or make a change to one of the shared library directories, you must rebuild the /etc/ld.so.cache file by hand with the following command: # ldconfig -v" (HLW PDF p. 407, privileged). "The -v option provides detailed information on libraries that ldconfig adds to the cache and any changes that it detects." (HLW PDF p. 407).

And the warning that matters: "The number one cause of all shared library problems is the environment variable named LD_LIBRARY_PATH. … Never set LD_LIBRARY_PATH in shell startup files or when compiling software." (HLW PDF p. 408). The safe alternatives are a proper install location plus `ldconfig`, or a built-in rpath: "The number one cause of all shared library problems" is avoidable with "`-Wl,-rpath` to create a runtime link path" (HLW PDF p. 409).

### The configure → make → make install sequence

"Most programs build with a simple, two-command sequence. ./configure make" (TLC p. 315). And HLW: "For the end user, it's easy; to generate a Makefile from Makefile.in, run configure" (HLW PDF p. 427).

`configure` is generated by autoconf, and it is a shell script — which is why it starts with a shebang and why it can be slow on a big package:

```bash
$ ./configure
... checking for gcc... gcc
... checking for C compiler default output file name... a.out
config.status: creating Makefile
config.status: creating config.h
```

"What's important here is that there are no error messages. If there were, the configuration failed, and the program will not build until the errors are corrected." (TLC p. 316). "The makefile is a configuration file that instructs the make program exactly how to build the program. Without it, make will refuse to run." (TLC p. 316).

The full sequence, then: unpack (`tar xf`), read `README` and `INSTALL`, `./configure`, `make`, `make check`, `make -n install`, `make install`. TLC's summary: "In this chapter, we saw how three simple commands—./configure, make, and make install—can be used to build many source code packages." (TLC p. 319).

`autoconf` and `automake` are **not installed here**, so this lesson cannot run a real `./configure`; `gcc` and `make` are, which is why the transcripts above are hand-written Makefiles instead of generated ones.

### Unpacking safely

"Before you unpack, though, verify the contents of the archive with tar tvf or tar ztvf, because some packages don't create their own subdirectories in the directory where you extract the archive." (HLW PDF p. 425) — lesson 36's advice, with an extra sting here: "beware of packages that contain files with absolute pathnames" (HLW PDF p. 425).

### Applying a patch

"Most changes to software source code are available as branches of the developer's online version of the source code (such as a git repository). However, every now and then, you might get a patch that you need to apply against source code to fix bugs or add features. You may also see the term diff used as a synonym for patch, because the diff program produces the patch." (HLW PDF p. 435).

```console
$ diff -u hello.c hello_new.c > hello.patch
$ cat hello.patch
--- hello.c	2026-12-30 20:49:12.536467260 +0000
+++ hello_new.c	2026-12-30 20:49:15.696484927 +0000
@@ -1,2 +1,2 @@
 #include <stdio.h>
-int main(void) { printf("Hello, World!\n"); return 0; }
+int main(void) { printf("Hello, patched world!\n"); return 0; }
$ cp hello.c target.c && patch -p0 target.c < hello.patch
patching file target.c
$ gcc -o patched target.c && ./patched
Hello, patched world!
```

The header lines name the files, the `@@ -1,2 +1,2 @@` hunk header gives line ranges, and `-`/`+` mark removed and added lines. "Patches usually contain alterations to more than one file. Search the patch for three dashes in a row (---) to see the files that have alterations" (HLW PDF p. 435).

`-p` is the flag you will actually need: "If you have a slightly different version number (or you just renamed the directory), you can tell patch to strip leading path components. … use -p1" (HLW PDF p. 436). `-p0` keeps the whole path, `-p1` strips one component, and the number depends on where you are standing relative to the source tree.

The modern equivalent is `git apply` (or `git am` for mailbox patches), which does the same thing with the repository-aware error messages lesson 01–L20's git level taught. `git` is installed here; `patch` also is, and both understand the same diff format.

### What a debugger adds

HLW's one paragraph on debuggers (HLW PDF p. 416) names `gdb` and the `-g` flag, and that is enough: compile with `-g`, then run under `gdb` to get a stack trace instead of a `Segmentation fault`. Without `-g` you get addresses; with it you get function names and line numbers.

### Other languages

"Scripting Languages" (HLW PDF p. 418) makes the point that the shebang line is the whole build system for an interpreted program — lesson 24's `#!/bin/bash` is the same mechanism as `#!/usr/bin/env python3`. And Java's `.class`/`.jar` distinction (HLW PDF p. 421) is a different compromise: compile to bytecode once, run anywhere with a JVM. Neither `java` nor `javac` is installed here.

## Why it works

A package is a *promise*: these files, these versions, these dependencies, installed by these scripts, recorded in a database so they can be removed. The database is the important half — `dpkg -S` and `dpkg -L` can only answer their questions because every file's provenance was recorded at install time.

Building from source is the opposite trade: no database, no dependency solver, no removal path, but total control over options, versions and patches. `./configure && make && make install` puts files in `/usr/local` that no package manager knows about — which is why HLW's "Installation Practice" (HLW PDF p. 434) lists "It takes time" and "Custom packages do not automatically upgrade themselves" among the costs.

Underneath both is the same toolchain: preprocessor, compiler, assembler, linker, and a dynamic loader resolving shared libraries at runtime.

## When to use what

| Need | Use |
| --- | --- |
| Install something available | `apt-get install` / `dnf install` |
| Find a package | `apt-cache search` / `dnf search` |
| Who owns this file? | `dpkg -S` / `rpm -qf` |
| Is it installed and clean? | `dpkg -l`, `dpkg -s` |
| Preview an upgrade | `apt-cache policy`, `apt-get -s` |
| Build a small program | `gcc -Wall -o prog file.c` |
| Build a project | `make` (or `./configure && make`) |
| Install it | `sudo make install` — after `make -n install` |
| See a program's libraries | `ldd prog` |
| Add a library path properly | install + `ldconfig`, or `-Wl,-rpath` |
| Fix a bug in someone's source | `patch -p1 < file.patch` |

## Limits and failure modes

- **Packages are distribution-specific**; a `.deb` is not an `.rpm`.
- **`dpkg -i` does not resolve dependencies**; a half-installed package needs `apt-get -f install`.
- **Install scripts run as root**; a package is code, not data.
- **`apt-get` only knows what `apt-get update` fetched** ("Unable to locate package" is an index problem, not a missing package).
- **`make` needs tabs**, and "missing separator" means a space crept in.
- **`make install` overwrites**; dry-run first, and prefer `PREFIX`/`DESTDIR`.
- **Compile, header, linker and loader errors are four different problems**; the message tells you which stage failed.
- **`LD_LIBRARY_PATH` is the number-one cause of library problems** — it applies to every program you run.
- **A static binary never benefits from a library security fix.**
- **`.so` version numbers matter**: `libfoo.so.1` and `libfoo.so.2` are different ABIs.
- **`./configure` succeeds ≠ `make` succeeds**, and neither implies `make install` is safe.
- **Source installs are invisible to the package manager**, so nothing upgrades or removes them.
- **`patch` fuzz can apply a change in the wrong place**; read the patch, and prefer `git apply --check` first.

## Connections

- **Lesson 17**'s `PATH` decides whether `/usr/local/bin` wins.
- **Lesson 19**'s permissions and ownership are what `make install` needs root for.
- **Lesson 20**'s `tar` unpacks source; **lesson 36**'s compressors are its `.tar.gz`.
- **Lesson 36**'s archives are what a `.deb` contains, inside an `ar` archive.
- **Lesson 38**'s deploy script installs a package, not a source tree, precisely so it can be rolled back.
- **Lesson 33**'s repositories are network services: "unable to locate" is often a DNS or firewall problem.

## Check yourself

1. What does the low-level package tool do that the high-level one does not, and vice versa?
2. `dpkg -l` shows `ii` — what do the two letters mean?
3. How do you find out which package installed `/usr/bin/python3`?
4. Why does `dpkg -i` sometimes leave a system broken when `apt-get install` would not?
5. Name the four stages between source code and a running executable.
6. `undefined reference to 'foo'` — compile error, header error, or linker error? What is the likely fix?
7. Why does `make` rebuild everything after `touch greet.h`?
8. What does `ldd` show on the left and on the right?
9. Why is `LD_LIBRARY_PATH` discouraged?
10. What does `patch -p1` do that `patch -p0` does not?

### Answers

1. The low-level tool (`dpkg`, `rpm`) installs/removes package files and keeps the file database, with no repository knowledge; the high-level tool (`apt`, `dnf`) searches repositories, resolves dependencies and calls the low-level tool.
2. Desired state "install" and current status "installed" — the package is installed and nothing is half-configured.
3. `dpkg -S /usr/bin/python3` (on Red Hat, `rpm -qf /usr/bin/python3`).
4. Because `dpkg -i` performs no dependency resolution: it installs the package and fails its configuration steps if dependencies are missing, leaving it half-installed.
5. Preprocessing (headers/macros), compiling (to assembly/object code), assembling (to object files), linking (with libraries into an executable).
6. Linker error — the code compiled and the symbol was not found. Look for a missing `-l<library>`, a missing object file, or a library path issue.
7. Because the rules for `main.o` and `greet.o` list `greet.h` as a dependency; touching it makes it newer than the objects, so `make` recompiles them and then relinks.
8. On the left, the library names the executable requests (SONAMEs); on the right, where `ld.so` resolved them to on disk — or `not found`.
9. Because it takes precedence over the system cache for *every* program you run, which can cause mismatched or missing libraries and a measurable performance penalty.
10. `-p1` strips one leading path component from the filenames in the patch, so a patch generated in `package-1.23/` applies to a tree extracted with a different name.

## Exercises

1. On your machine, run `dpkg -l | wc -l`, then `dpkg -l 'bash*'` and explain every line — including the `un` ones.
2. Pick a command you use (`ls`, `grep`, `python3`) and find its package with `dpkg -S`, then list that package's files with `dpkg -L | head`.
3. Run `apt-get -s install rsync` (or any package). Read the simulation, then explain the difference between what it printed and what a real install would do.
4. Write `hello.c`, compile it with `gcc -Wall -o hello hello.c`, then reproduce a compile error, a header error and a linker error, and label each.
5. Compile the same program with and without `-static` and compare sizes. Explain the difference in one sentence.
6. Write a three-file program (`main.c`, `greet.c`, `greet.h`) and a Makefile with an `install` target using `PREFIX`. Run `make -n install`, then install into a scratch prefix.
7. Touch one header and confirm `make` rebuilds only what depends on it. Then touch nothing and confirm `make` says it is up to date.
8. Build a shared library, run a program against it without `LD_LIBRARY_PATH`, read the error, then fix it — first with `LD_LIBRARY_PATH` for one command only, then properly with `-Wl,-rpath`.
9. Create a two-line patch with `diff -u` and apply it with `patch -p0`; then regenerate the diff with a `dir/` prefix and apply it with `patch -p1`.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Source versus packages | TLC p. 156 | "with the early days of Linux, when one had to download and compile source code to install software. There isn’t anything wrong with compiling source code; in fact, having access to source code is the great wonder of Linux. It gives us (and everybody else) the ability to examine and improve the system. It’s just that having a precompiled package is faster and easier to deal with." |
| Two packaging camps | TLC p. 156 | "Different distributions use different packaging systems, and as a general rule, a package intended for one distribution is not compatible with another distribution. Most distributions fall into one of two camps of packaging technologies: the Debian .deb camp and the Red Hat .rpm camp." |
| What packages contain | TLC p. 157 | "includes metadata about the package, such as a text description of the package and its contents. Additionally, many packages contain pre- and post-installation scripts that perform configuration tasks before and after the package installation." |
| Maintainer and upstream | TLC p. 157 | "Package files are created by a person known as a package maintainer, often (but not always) an employee of the distribution vendor. The package maintainer gets the software in source code form from the upstream provider (the author of the program), compiles it, and creates the package metadata and any necessary installation scripts." |
| Repositories | TLC p. 157 | "Packages are made available to the users of a distribution in central repositories that may contain many thousands of packages, each specially built and maintained for the distribution. A distribution may maintain several different repositories for different stages of the software development life cycle." |
| Two tool layers | TLC p. 158 | "Package management systems usually consist of two types of tools." |
| Low-level is databased | TLC p. 158 | "Low-level tools that handle tasks such as installing and removing package files" |
| High-level resolves | TLC p. 158 | "High-level tools that perform metadata searching and dependency resolution" |
| No dependency resolution | TLC p. 159 | "Because this technique uses the low-level rpm program to perform the installation, no dependency resolution is performed." |
| dpkg cannot upgrade specifically | TLC p. 161 | "dpkg does not have a specific option for upgrading a package versus installing one as rpm does." |
| Drivers live in the kernel | TLC p. 163 | "Device drivers are handled in much the same way, except that instead of being separate items in a distribution’s repository, they become part of the Linux kernel." |
| Compiling defined | TLC p. 310 | "Simply put, compiling is the process of translating source code (the human-readable description of a program written by a programmer) into the native language of the computer’s processor." |
| Availability | TLC p. 310 | "Availability. Despite the number of precompiled programs in distribution repositories, some distributions may not include all the desired applications." |
| Timeliness | TLC p. 310 | "Timeliness. While some distributions specialize in cutting-edge versions of programs, many do not." |
| Linking and libraries | TLC p. 311 | "A process often used in conjunction with compiling is called linking." |
| Shared code in libraries | TLC p. 311 | "Providing support for common tasks is accomplished by what are called libraries." |
| Linker connects | TLC p. 311 | "A program called a linker is used to form the connections between the output of the compiler and the libraries that the compiled p" |
| gcc not installed by default | TLC p. 312 | "Most distributions do not install gcc by default. We can check to see whether the compiler is present like this" |
| Read README and INSTALL | TLC p. 314 | "It is always a good idea to carefully read the README and INSTALL files before attempting to build the program." |
| System headers | TLC p. 315 | "They are supplied by the system to support the compilation of every program." |
| configure then make | TLC p. 315 | "Most programs build with a simple, two-command sequence. ./configure make" |
| configure's job | TLC p. 315 | "The configure program is a shell script that is supplied with the source tree. Its job is to analyze the build environment." |
| No error messages is success | TLC p. 316 | "What’s important here is that there are no error messages. If there were, the configuration failed, and the program will not build until the errors are corrected." |
| Makefile is required | TLC p. 316 | "The makefile is a configuration file that instructs the make program exactly how to build the program. Without it, make will refuse to run." |
| Targets newer than dependencies | TLC p. 318 | "After make runs, we see that it has restored the target to being newer than the dependency." |
| Only what needs building | TLC p. 318 | "The ability of make to intelligently build only what needs building is a great benefit to programmers. While the time savings may not be apparent with our small project, it is very significant with larger projects." |
| make install needs root | TLC p. 318 | "sudo make install" |
| Three commands | TLC p. 319 | "In this chapter, we saw how three simple commands—./configure, make, and make install—can be used to build many source code packages." |
| Check the archive first | HLW PDF p. 425 | "Before you unpack, though, verify the contents of the archive with tar tvf or tar ztvf, because some packages don’t create their own subdirectories in the directory where you extract the archive." |
| Absolute paths in archives | HLW PDF p. 425 | "beware of packages that contain files with absolute pathnames" |
| configure generates Makefile | HLW PDF p. 427 | "For the end user, it’s easy; to generate a Makefile from Makefile.in, run configure" |
| Header search respects <> and "" | HLW PDF p. 402 | "Double quotes mean that the header file is not in a system include directory but that the compiler should otherwise search its include path. It often means that the include file is in the same directory as the source file." |
| cpp does the include work | HLW PDF p. 402 | "It turns out that the C compiler does not actually do the work of looking for all of these include files. That task falls to the C preprocessor, a program that the compiler runs on your source code before parsing the actual program." |
| Linker error diagnosis | HLW PDF p. 404 | "When the linker program examined the badobject.o object file, it couldn’t find the function that appears in bold, and as a consequence, it couldn’t create the executable." |
| Not always a missing library | HLW PDF p. 404 | "Undefined references do not always mean that you’re missing a library. One of the program’s object files could be missing in the link command." |
| Static libraries waste space | HLW PDF p. 405 | "However, library sizes are always increasing, as is the number of libraries in use, and this makes static libraries wasteful in terms of disk space and memory. In addition, if a static library is later found to be inadequate or insecure, there’s no way to change any executable linked against it, short of recompiling the executable." |
| Four shared library questions | HLW PDF p. 405 | "However, you can bring shared libraries under control if you know four things:" |
| .so suffix and ldd | HLW PDF p. 406 | "A shared library has a suffix that contains .so (shared object), as in libc-2.15.so and libc.so.6. To see what shared libraries a program uses, run ldd prog" |
| ld.so resolves at runtime | HLW PDF p. 406 | "In the interest of optimal performance and flexibility, executables alone don’t usually know the locations of their shared libraries; they know only the names of the libraries, and perhaps a little hint about where to find them. A small program named ld.so (the runtime dynamic linker/loader) finds and loads shared libraries for a program at runtime." |
| ldconfig after changes | HLW PDF p. 407 | "If you alter ld.so.conf or make a change to one of the shared library directories, you must rebuild the /etc/ld.so.cache file by hand with the following command" |
| ldconfig -v detail | HLW PDF p. 407 | "The -v option provides detailed information on libraries that ldconfig adds to the cache and any changes that it detects." |
| LD_LIBRARY_PATH is the culprit | HLW PDF p. 408 | "The number one cause of all shared library problems is the environment variable named LD_LIBRARY_PATH." |
| Never set it in startup files | HLW PDF p. 408 | "Never set LD_LIBRARY_PATH in shell startup files or when compiling software." |
| rpath alternative | HLW PDF p. 409 | "install shared libraries with -Wl,-rpath to create a runtime link path or simply use the static versions of obscure libraries." |
| make exists for this | HLW PDF p. 409 | "A program with more than one source code file or that requires strange compiler options is too cumbersome to compile by hand. This problem has been around for years, and the traditional Unix compile management utility that eases these pains is called make." |
| First target is default | HLW PDF p. 410 | "The first target is always the default, the target that make wants to build when you run make by itself on the command line." |
| Built-in rules | HLW PDF p. 411 | "So how does make know how to go from aux.c to aux.o? After all, aux.c is not in the Makefile. The answer is that make follows its built-in rules." |
| Tabs are the separator | HLW PDF p. 411 | "The whitespace before $(CC) is a tab. You must insert a tab before any real command, on its own line. Watch out for this: Makefile:7: *** missing separator. Stop." |
| Targets must be newer | HLW PDF p. 412 | "One last make fundamental is that targets should be up-to-date with their dependencies." |
| Standard make macros | HLW PDF p. 414 | "If you use LDFLAGS but do not want to combine the library name options with the search path, put the library name options in this file." |
| Dry-run install | HLW PDF p. 415 | "Copies files and compiled programs to what the Makefile thinks is the proper place on the system. This can be dangerous, so always run a make -n install first to see what will happen without actually running any commands." |
| Debuggers | HLW PDF p. 416 | "15.3 Debuggers" |
| Scripts need shebangs | HLW PDF p. 418 | "The first thing you need to know about any scripting language is that the first line of a script looks like the shebang of a Bourne shell script." |
| Java bytecode | HLW PDF p. 421 | "You’ll practically always encounter bytecode on Linux. Java bytecode files end in .class." |
| Patches are diffs | HLW PDF p. 435 | "Most changes to software source code are available as branches of the developer’s online version of the source code (such as a git repository). However, every now and then, you might get a patch that you need to apply against source code to fix bugs or add features. You may also see the term diff used as a synonym for patch, because the diff program produces the patch." |
| Read the patch headers | HLW PDF p. 435 | "Patches usually contain alterations to more than one file. Search the patch for three dashes in a row (---) to see the files that have alterations" |
| -p strips components | HLW PDF p. 436 | "If you have a slightly different version number (or you just renamed the directory), you can tell patch to strip leading path components." |
| Self-install trade-offs | HLW PDF p. 434 | "Here are the disadvantages: It takes time. Custom packages do not automatically upgrade themselves." |
