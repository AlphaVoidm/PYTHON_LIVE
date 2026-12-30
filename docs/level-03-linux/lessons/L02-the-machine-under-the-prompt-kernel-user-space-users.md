# The machine under the prompt: kernel, user space, users

Lesson 1 ended with a shell that had a PID. This lesson asks the next question: a PID in *what*? What is the structure that a process lives inside, what is allowed to touch what, and why does the answer explain most of the rules you will spend the rest of this level learning?

The answer is a three-level machine, and Ward draws it before he draws anything else.

## What it is: three levels

"A Linux system has three main levels." (HLW PDF p. 11). At the bottom, hardware: memory, CPUs, disks, network interfaces. In the middle, the kernel, "the core of the operating system" (HLW PDF p. 11). At the top, every running program at once.

Ward's definition of the kernel is worth reading twice, because both halves matter: "The kernel is software residing in memory that tells the CPU what to do." (HLW PDF p. 11). It is *software* — a program, loaded at boot, resident. It *tells the CPU what to do* — it is the only code allowed to drive the hardware directly. And its job description is mediation: "The kernel manages the hardware and acts primarily as an interface between the hardware and any running program." (HLW PDF p. 11).

Everything above the kernel is processes: "Processes—the running programs that the kernel manages—collectively make up the system's upper level, called user space." (HLW PDF p. 11). That includes your shell, your editor, `systemd`, and every server anyone ever told you to restart.

This is also where the naming argument comes from. Shotts, explaining why he refuses to write "GNU/Linux": "Technically speaking, Linux is the name of the operating system's kernel, nothing more." (TLC p. xxix). The kernel alone is not an operating system — "the kernel is very important, of course, since it makes the operating system go, but it's not enough to form a complete operating system." (TLC p. xxix). His own preference is cheeky but exact: "the kernel boots first and everything else runs on top of it" (TLC p. xxix), so if you must put two names in one word, the kernel's should come first.

## Why levels exist at all

Because nobody can hold a whole operating system in their head. "The most effective way to understand how an operating system works is through abstraction" (HLW PDF p. 10) — and Ward's car analogy is the honest version of what abstraction buys you: a passenger needs to know what the car does and how to open the door; a driver needs the pedals; a mechanic needs the bolts. You choose the level that matches the job.

Abstraction without organisation is just vagueness, so components are grouped into layers, "a classification (or grouping) of a component according to where that component sits between the user and the hardware" (HLW PDF p. 11). The layers are the abstraction's table of contents, and each one is allowed to be ignorant of the levels below it — which is exactly what lets a program written in 1985 still run.

## Kernel mode and user mode

Here is the sentence that makes the rest of the level make sense: "The kernel runs in kernel mode, and the user processes run in user mode." (HLW PDF p. 12). These are CPU modes, not conventions. Two consequences, one for each side of the line.

"Code running in kernel mode has unrestricted access to the processor and main memory." (HLW PDF p. 12) — and therefore can crash the machine. The memory only the kernel can reach is "kernel space" (HLW PDF p. 12). On the other side, "User mode, in comparison, restricts access to a (usually quite small) subset of memory and safe CPU operations." (HLW PDF p. 12), and the payoff is containment: "If a process makes a mistake and crashes, the consequences are limited and can be cleaned up by the kernel." (HLW PDF p. 12).

That boundary is not a story in a book; it is enforced by hardware and you can bump into it in one command:

```console
$ head -c 8 /proc/kcore
head: cannot open '/proc/kcore' for reading: Permission denied
$ dd if=/dev/mem bs=1 count=4
dd: failed to open '/dev/mem': Permission denied
$ ls -l /proc/kcore
-r-------- 1 root root 140735385104384 Dec 30 14:46 /proc/kcore
```

`/proc/kcore` *is* the kernel's own memory, offered as a file so debuggers can read it; `/dev/mem` is physical memory. Both exist, both are visible in the filesystem, and neither is readable by an ordinary process. The audit trail even when the kernel is willing to talk:

```console
$ head -2 /proc/kallsyms
0000000000000000 T startup_64
0000000000000000 T _stext
```

The kernel symbol table is readable — but every address is printed as zero, because a user process may know the *names* of kernel functions without being told where they live. That is the boundary again, this time as a policy (`kptr_restrict`) rather than a permission bit.

## What the kernel actually does

Ward lists four areas, and the list is worth memorising because every later chapter is one of them: "The kernel is in charge of managing tasks in four general system areas" (HLW PDF p. 14) — processes, memory, device drivers, and "system calls and support". The first one is stated as scheduling: "The kernel is responsible for determining which processes are allowed to use the CPU." (HLW PDF p. 14). The fourth is the interface itself: "Processes normally use system calls to communicate with the kernel." (HLW PDF p. 14).

The mechanism that makes multitasking look real is the time slice. One CPU runs one process at a time; "The act of one process giving up control of the CPU to another process is called a context switch." (HLW PDF p. 15), and the timer interrupt is what forces it. Ward's punchline is the answer to a question beginners rarely think to ask: "The context switch answers the important question of when the kernel runs." (HLW PDF p. 15). The kernel is not a background daemon sitting beside your programs; it runs *in the gaps between them*, on the way in and out of every system call.

Memory is the second job, and the reason it is hard is that five things must be true at once: the kernel needs private memory, each process needs its own, processes must not read each other's, sharing must still be possible, and the machine must be able to use more memory than it physically has (HLW PDF p. 16). The hardware that makes this feasible is named exactly: "Modern CPUs include a memory management unit (MMU) that enables a memory access scheme called virtual memory." (HLW PDF p. 16). With it, "the kernel sets up each process to act as if it had an entire machine to itself" (HLW PDF p. 16) — every process sees addresses starting near zero, and the MMU translates them per process.

You can see the lie your process is told:

```console
$ head -4 /proc/$$/maps
55b8b8ccd000-55b8b8cfc000 r--p 00000000 fe:00 1004                       /usr/bin/bash
55b8b8cfc000-55b8b8dbd000 r-xp 0002f000 fe:00 1004                       /usr/bin/bash
55b8b8dbd000-55b8b8df5000 r--p 000f0000 fe:00 1004                       /usr/bin/bash
55b8b8df5000-55b8b8df9000 r--p 00128000 fe:00 1004                       /usr/bin/bash
```

Four segments of `bash`, at addresses like `0x55b8b8ccd000`, with permissions per segment (`r--p` readable-not-executable, `r-xp` executable). That map is the page table the kernel maintains for this process, rendered as text. Nothing in it is a physical address.

## Processes are made by copying, then replacing

The kernel's third and fourth jobs meet in two system calls, and Ward gives them one line each: "When a process calls fork(), the kernel creates a nearly identical copy of the process." and "When a process calls exec(program), the kernel starts program, replacing the current process." (HLW PDF p. 17).

This is not a shell feature. It is the way every program starts, and Ward says so: the shell you type into forks a copy of itself, and the copy immediately execs the program — which is precisely what lesson 1's `type -a date` was showing.

A twelve-line C program makes the copy visible, including the part that surprises people: after `fork()`, parent and child have *separate* memory.

```c
#include <stdio.h>
#include <unistd.h>
#include <sys/wait.h>

int main(void) {
    int shared = 7;
    printf("parent: pid=%d shared=%d\n", (int)getpid(), shared); fflush(stdout);
    pid_t child = fork();
    if (child == 0) {
        shared = 99;                       /* this process's copy only */
        printf("child:  pid=%d ppid=%d shared=%d\n", (int)getpid(), (int)getppid(), shared); fflush(stdout);
        execlp("id", "id", "-u", (char *)0);   /* does not return if it works */
        _exit(127);
    }
    int status = 0;
    waitpid(child, &status, 0);
    printf("parent: child %d exited %d, shared still %d\n",
           (int)child, WEXITSTATUS(status), shared);
    return 0;
}
```

```console
$ gcc -Wall -o forkdemo forkdemo.c && ./forkdemo
parent: pid=153664 shared=7
child:  pid=153665 ppid=153664 shared=99
1001
parent: child 153665 exited 0, shared still 7
```

Read the four lines as four facts. The child's PID is different, so it is a different process. Its parent is the parent's PID, so `fork()` records parentage. The child set `shared = 99` and the parent's `shared` is still 7, because the copy is copy-on-write memory, not a shared variable. And the bare `1001` is the *output of `id -u`*, running as a completely different program: `exec` replaced the child's memory image, which is why nothing after `execlp` ran.

That last point bit me while writing this lesson. The first run printed no `child:` line at all:

```console
$ ./forkdemo          # before adding fflush(stdout)
1001
parent: pid=153654 shared=7
parent: child 153655 exited 0, shared still 7
```

The child had `printf`-ed, but stdout was a pipe, so the line was sitting in a buffer in the child's memory — and `exec` throws that memory away before it is ever flushed. The `fflush(stdout)` in the source above exists because of that run, and the lesson is a real one about this layer boundary: buffered output is memory, and memory does not survive `exec`.

## Users: the same boundary, one level up

"A user is an entity that can run processes and own files" (HLW PDF p. 20), but the kernel does not store names: "the kernel does not manage the usernames; instead, it identifies users by simple numeric identifiers called userids" (HLW PDF p. 20). The names live in `/etc/passwd`, a user-space file that user-space programs read; the kernel works in numbers.

```console
$ id
uid=1001(user) gid=1001(user) groups=1001(user),27(sudo),100(users)
$ ps -o pid=,user=,comm= -p 1
      1 root     systemd
$ ls -ld /root
drwx------ 3 root root 60 Jun 15  2026 /root
$ ls /root
ls: cannot access '/root': permission denied
$ getent group sudo
sudo:x:27:user
```

The purpose of users is stated plainly: "Users exist primarily to support permissions and boundaries." (HLW PDF p. 20). Everything above is that sentence in practice — a numeric identity (1001), a group membership that grants `sudo` (27), a directory owned by another user whose mode bits (lesson 14) refuse entry, and a credentialless username lookup.

Root is the escape hatch, and Ward is careful about what it is: "The root user is an exception to the preceding rules because root may terminate and alter another user's processes and read any file on the local system." (HLW PDF p. 20). Hence "root is known as the superuser" (HLW PDF p. 20). But the exception does not cross the mode boundary: "as powerful as the root user is, it still runs in the operating system's user mode, not kernel mode" (HLW PDF p. 21). Root can ask the kernel for anything; root is still asking.

And one more primitive: "Groups are sets of users." (HLW PDF p. 21) — the sharing mechanism, which is why `sudo` is a group rather than a flag.

## How to see the layers from the prompt

Four families of window, each used repeatedly later in this level:

```console
$ uname -s; uname -r; uname -m
Linux
6.1.158+
x86_64
$ cat /proc/version
Linux version 6.1.158+ (root@runnervmeorf1) (gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0, GNU ld (GNU Binutils for Ubuntu) 2.42) #1 SMP PREEMPT_DYNAMIC Mon May 11 18:48:24 UTC 2026
$ nproc
2
$ grep -m1 "model name" /proc/cpuinfo
model name	: Intel(R) Xeon(R) Processor @ 2.60GHz
$ head -3 /proc/meminfo
MemTotal:        4034452 kB
MemFree:         2433096 kB
MemAvailable:    3609328 kB
```

`uname` asks the kernel; `/proc/version` is the kernel's build string; `nproc` and `/proc/cpuinfo` describe the hardware the kernel is driving; `/proc/meminfo` is the memory the kernel is accounting. None of these are files on a disk — `/proc` is a pseudo-filesystem generated by the kernel on request (lesson 18 comes back to that). `/sys`, which also exists here, is the same idea for devices.

"Most of the real action on a Linux system happens in user space." (HLW PDF p. 18), and most of what you will do in this level is user-space work: processes, files, services. But every one of those actions ends at the same doorway.

## Why it works

Three mechanisms, in the order they matter:

**A mode bit on the CPU.** Kernel mode is a hardware state; the CPU refuses privileged instructions and refuses memory outside the current map when the bit is clear. The book's "unrestricted access" is literally that bit.

**A per-process address map.** The MMU plus the kernel's page tables give every process a private, translated view of memory. Isolation is not politeness; it is a translation that does not contain the other process's pages.

**One controlled doorway.** A user process cannot call kernel code directly — it executes a trap instruction that switches mode and jumps to a fixed entry point. Those entry points are the system calls (`fork`, `exec`, `open`, `read`, `write`), so the kernel can check arguments, check permissions, and refuse.

Everything above, from `chmod` to `systemctl`, is built from those three. That is why a lesson on permissions (14) and a lesson on processes (16) both start by redrawing this picture.

## When this matters, and when it does not

You need this model the moment a message says *permission denied*, *operation not permitted*, *cannot allocate memory*, or *no such device* — those are three different layers answering. You need it when a container "is Linux" but `uname -r` shows the host's kernel, because containers are a user-space illusion over one shared kernel. You need it to understand why `sudo` cannot fix a kernel bug, and why a kernel panic takes every process down at once.

You do not need it to get work done. Most days, "the kernel is the bit that says no" is enough. Ward himself moves on immediately: the next chapter "starts your journey by teaching you some user-space basics" (HLW PDF p. 21), because the details only stick once you have typed them.

## Limits and failure modes

- **Root is not the kernel.** Overreach with root and you can destroy data and break the system, but you cannot (for example) run kernel code; that needs a module or a new kernel. Confusing the two produces the belief that `sudo` can fix anything.
- **The `/proc` windows are not free.** Every read is a kernel request; on a loaded machine, reading `/proc/*/maps` for a thousand processes is work, not free inspection.
- **Symbol addresses are deliberately zeroed.** `kptr_restrict` means "no addresses even when the file is readable", so a security tutorial that expects `kallsyms` to print real addresses will not reproduce on a modern distribution.
- **A container is not a machine.** PID 1 inside a container is often not `systemd`, and `uname` reports the host kernel. Every "levels" diagram in this lesson applies to the *host*; the container adds a namespace layer on top, which lesson 21 touches.
- **Buffered output dies at `exec`.** As the first `forkdemo` run showed. It is not a bug; it is the process image being replaced.

## Connections

- **Lesson 1** established the shell as a user process; this lesson supplies the frame it lives in.
- **Lesson 14** turns "users and groups" into the bits that enforce it; **lesson 16** turns "processes" into `ps` and signals; **lesson 18** makes `/proc` and `/sys` practical.
- **Lesson 21** is about the first user-space process, `init`/`systemd`, and why it is the one process that is not forked from a shell.
- **Lesson 24** onward writes programs in the language the kernel is driven in: shell scripts that fork and exec for a living.

## Check yourself

1. Which of these is *not* in kernel space: `/proc/kcore`, the page table, `bash`'s text segment, the system-call entry point?
2. `fork()` returns twice and `exec()` never returns to the caller. Why does that make the shell's job easy?
3. Why does the kernel use numeric userids rather than usernames?
4. `ls /root` fails but `ls -ld /root` succeeds. What did each one ask the kernel for?
5. Why did the first `forkdemo` run lose the child's `printf` line?

### Answers

1. `bash`'s text segment — it is user space, mapped by a page table the kernel maintains. The other three are kernel-side.
2. Because "run a program" is exactly two steps: duplicate me (`fork`), become it (`exec`). The parent gets a PID back to wait on; the child never needs a return path.
3. Because the kernel needs a fixed-width number to compare against inode and process metadata, while names are an administrative convenience that can change. Names live in `/etc/passwd`, a user-space file.
4. `ls -ld` only stats the directory entry, which is allowed if you can reach the parent; `ls /root` tries to read the directory's contents, which its mode bits (`drwx------`, owner root) refuse.
5. The parent's stdout was a pipe, so it was block-buffered; the child inherited an unflushed copy of the buffer, and `exec` replaced the child's memory before that buffer was written out.

## Exercises

1. Run `uname -r`, then `cat /proc/version | head -1`. Which part of the second line could not have been produced from user space alone, and why?
2. Write a C or Python program that prints its own PID and its parent's PID, run it from the prompt, then find the same two PIDs in `ps -o pid=,ppid=,comm=`. Identify the shell.
3. Read `/proc/self/status` and list every field that reports memory. Compare with `/proc/meminfo` — which are per-process, which are system-wide?
4. As your own user, try `ls /etc/shadow`. Then explain, in terms of this lesson's two boundaries, why the answer is not the kernel's fault.
5. Run `./forkdemo` with stdout redirected to a file and again to a terminal (`| cat` versus directly), removing the `fflush` calls. Explain the difference in ordering.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Abstraction is the way to understand an OS | HLW PDF p. 10 | "The most effective way to understand how an operating system works is through abstraction" |
| A Linux system has three levels | HLW PDF p. 11 | "A Linux system has three main levels." |
| Layers are ordered by distance from the hardware | HLW PDF p. 11 | "a classification (or grouping) of a component according to where that component sits between the user and the hardware" |
| The kernel is the core of the operating system | HLW PDF p. 11 | "The next level up is the kernel, which is the core of the operating system." |
| The kernel is resident software that drives the CPU | HLW PDF p. 11 | "The kernel is software residing in memory that tells the CPU what to do." |
| The kernel mediates between hardware and programs | HLW PDF p. 11 | "The kernel manages the hardware and acts primarily as an interface between the hardware and any running program." |
| User space is all the processes | HLW PDF p. 11 | "Processes—the running programs that the kernel manages—collectively make up the system's upper level, called user space." |
| Kernel mode and user mode are different execution modes | HLW PDF p. 12 | "The kernel runs in kernel mode, and the user processes run in user mode." |
| Kernel mode has unrestricted access | HLW PDF p. 12 | "Code running in kernel mode has unrestricted access to the processor and main memory." |
| Kernel space is the memory only the kernel reaches | HLW PDF p. 12 | "The area that only the kernel can access is called kernel space." |
| User mode restricts memory and CPU operations | HLW PDF p. 12 | "User mode, in comparison, restricts access to a (usually quite small) subset of memory and safe CPU operations." |
| A crashing user process is contained | HLW PDF p. 12 | "If a process makes a mistake and crashes, the consequences are limited and can be cleaned up by the kernel." |
| A bit is one binary digit | HLW PDF p. 13 | "Each 0 or 1 is called a bit." |
| The CPU operates on memory | HLW PDF p. 13 | "A CPU is just an operator on memory; it reads its instructions and data from the memory and writes data back out to the memory." |
| The kernel has four management areas | HLW PDF p. 14 | "The kernel is in charge of managing tasks in four general system areas" |
| The kernel schedules processes onto the CPU | HLW PDF p. 14 | "The kernel is responsible for determining which processes are allowed to use the CPU." |
| Processes talk to the kernel through system calls | HLW PDF p. 14 | "Processes normally use system calls to communicate with the kernel." |
| A context switch hands the CPU to another process | HLW PDF p. 15 | "The act of one process giving up control of the CPU to another process is called a context switch." |
| Context switches are when the kernel runs | HLW PDF p. 15 | "The context switch answers the important question of when the kernel runs." |
| Virtual memory is enabled by the MMU | HLW PDF p. 16 | "Modern CPUs include a memory management unit (MMU) that enables a memory access scheme called virtual memory." |
| Each process sees a whole machine | HLW PDF p. 16 | "the kernel sets up each process to act as if it had an entire machine to itself" |
| fork() copies the process | HLW PDF p. 17 | "When a process calls fork(), the kernel creates a nearly identical copy of the process." |
| exec() replaces the process image | HLW PDF p. 17 | "When a process calls exec(program), the kernel starts program, replacing the current process." |
| User space is the memory allocated to processes | HLW PDF p. 18 | "the main memory that the kernel allocates for user processes is called user space" |
| Most work happens in user space | HLW PDF p. 18 | "Most of the real action on a Linux system happens in user space." |
| A user is something that runs processes and owns files | HLW PDF p. 20 | "A user is an entity that can run processes and own files." |
| The kernel identifies users by number | HLW PDF p. 20 | "the kernel does not manage the usernames; instead, it identifies users by simple numeric identifiers called userids" |
| Users exist to create permissions and boundaries | HLW PDF p. 20 | "Users exist primarily to support permissions and boundaries." |
| Root may do what other users may not | HLW PDF p. 20 | "The root user is an exception to the preceding rules because root may terminate and alter another user's processes and read any file on the local system." |
| Root is the superuser | HLW PDF p. 20 | "root is known as the superuser" |
| Root still runs in user mode | HLW PDF p. 21 | "as powerful as the root user is, it still runs in the operating system's user mode, not kernel mode" |
| Groups are sets of users | HLW PDF p. 21 | "Groups are sets of users." |
| "Linux" names only the kernel | TLC p. xxix | "Technically speaking, Linux is the name of the operating system's kernel, nothing more." |
| The kernel alone is not an operating system | TLC p. xxix | "the kernel is very important, of course, since it makes the operating system go, but it's not enough to form a complete operating system." |
| The kernel boots first; everything else runs on it | TLC p. xxix | "the kernel boots first and everything else runs on top of it" |
