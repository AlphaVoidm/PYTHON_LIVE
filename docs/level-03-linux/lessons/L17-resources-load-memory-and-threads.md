# Resources: load, CPU time, memory, I/O and threads

"There are three basic kinds of hardware resources: CPU, memory, and I/O." (HLW PDF p. 223). Every tool in this lesson is a view of how the kernel is dividing those three among processes — and the point is not tuning: "concentrate on understanding what the tools actually measure, and you will gain great insight into how the kernel works." Ward's warning at the top of the chapter is worth repeating before any numbers appear: "most Linux systems perform well under a distribution's default settings, and you can spend days trying to tune your machine's performance without meaningful results" (HLW PDF p. 231). Read this lesson as *seeing the kernel work*, not as a performance-tuning manual.

## What this machine actually has

The book's chapter 8 is built on `lsof`, `strace`, `ltrace`, `iostat`, `iotop` and `pidstat`. Most of those are not installed here:

| tool | here | substitute used below |
| --- | --- | --- |
| `top`, `ps` | present | — |
| `vmstat`, `free`, `uptime` | present | — |
| `nice`, `renice`, `ionice` | present | — |
| `lsof` | **absent** | `/proc/PID/fd`, `/proc/PID/cwd` |
| `strace`, `ltrace` | **absent** | `/proc/PID/io`, `/proc/PID/syscall`, `ps -o wchan` |
| `iostat`, `iotop` | **absent** | `vmstat -d`, `ps -o …` per process |
| `pidstat`, `sar` | **absent** | `vmstat` in a loop |
| `/usr/bin/time` | **absent** | the shell's builtin `time` |

That absence is not a disaster, because all of these programs are *readers of `/proc`*. Showing the source file is arguably better teaching than showing the wrapper, and every substitution below is a real transcript from this machine.

## Load average: a decaying average, not a percentage

"The load average is the average number of processes currently ready to run." (HLW PDF p. 234). "The uptime command tells you three load averages in addition to how long the kernel has been running" (HLW PDF p. 234), and "The three bolded numbers are the load averages for the past 1 minute, 5 minutes, and 15 minutes, respectively." (HLW PDF p. 234).

This machine has **2 CPUs** (`nproc` → `2`). Four busy processes were started and `uptime` sampled as the average climbed:

```console
$ uptime
 18:16:11 up  8:52,  0 user,  load average: 0.71, 0.80, 0.82
$ # four CPU-bound processes started here
== t=20s
 18:16:31 up  8:52,  0 user,  load average: 1.64, 1.00, 0.89
== t=45s
 18:16:56 up  8:53,  0 user,  load average: 2.45, 1.25, 0.98
== after
 18:17:21 up  8:53,  0 user,  load average: 2.98, 1.47, 1.06
```

Read the three columns separately and the whole thing makes sense: the 1-minute average ran to **2.98** (four runnable processes on two CPUs, so the queue is about two deep), the 5-minute average lagged at 1.47, and the 15-minute average had barely moved (1.06) because it remembers a quarter of an hour of idleness. Each process was getting about half a CPU:

```console
$ ps -o pid,ni,pri,%cpu,comm -C python3 | head -6
    PID  NI PRI %CPU COMMAND
 165647   0  19 49.7 python3
 165648   0  19 49.8 python3
 165649   0  19 49.8 python3
 165650   0  19 49.6 python3
```

Half, not 100%, because four runnable processes shared two cores. That is the arithmetic the book states plainly: "If you have two cores, a load average of 1 means that only one of the cores is likely active at any given time" (HLW PDF p. 235). A load of 4.0 on this machine means "twice as much work as capacity"; the same 4.0 on an eight-core machine means "half idle".

The decaying nature is the part that trips everyone up. Minutes after the spinners exited, `top` still reported the high 1-minute average while the CPU was doing nothing at all:

```console
top - 18:17:25 up  8:53,  0 user,  load average: 2.74, 1.44, 1.05
Tasks:  86 total,   1 running,  85 sleeping,   0 stopped,   0 zombie
%Cpu(s):  0.0 us,  0.0 sy,  0.0 ni,100.0 id,  0.0 wa,  0.0 hi,  0.0 si,  0.0 st
```

Load 2.74 with `100.0 id`. Both facts are true: load average is an exponential moving average of the run-queue length, so it describes the *last* minute, not *now*.

"A high load average does not necessarily mean that your system is having trouble." (HLW PDF p. 235) — but combined with a slowdown it points at memory: "the kernel can start to thrash, or rapidly swap memory for processes to and from the disk." (HLW PDF p. 235). This sandbox has **no swap at all** (`SwapTotal: 0 kB`), so the thrashing half of that story cannot be demonstrated here; it is quoted, labelled, and left alone.

## CPU time: user, system, and the difference from elapsed

"To find out how much CPU time a command uses during its lifetime, use time." (HLW PDF p. 232). `/usr/bin/time` is missing, so this is the shell's builtin, which reports three numbers and no page faults:

```console
$ time (find /usr/share -name '*.py' > /dev/null)

real	0m0.126s
user	0m0.004s
sys	0m0.041s
```

The meanings are the book's: user time is "The number of seconds that the CPU has spent running the program's own code", system time is "How much time the kernel spends doing the process's work (for example, reading files and directories)", and elapsed is "The total time it took to run the process from start to finish, including the time that the CPU spent doing other tasks." (HLW PDF p. 232). Note the shape of this particular result: 0.126 s of wall clock, but only 0.045 s of CPU — the `find` spent two thirds of its life waiting, mostly on the page cache and the filesystem.

Per-process CPU time is the `TIME`/`TIME+` column you have already met: cumulative CPU seconds since the process started, not a rate. `%CPU` in `top` is the rate; `TIME+` is the odometer. Confusing the two is the classic way to misread `top`.

## Priorities: nice values and what they actually do

"You can change the way the kernel schedules a process in order to give the process more or less CPU time than other processes." (HLW PDF p. 232). The knob is the *nice* value, and "By default, the nice value is 0." (HLW PDF p. 233). Nicer processes (higher number) yield; less nice ones (negative) demand. `nice` starts a command with a value:

```console
$ nice -n 10 sleep 45 &
$ ps -o pid,ni,pri,comm -p $pid
    PID  NI PRI COMMAND
 165661  10   9 sleep
```

`NI` is the nice value, `PRI` the kernel's resulting priority — and note the direction, which is the confusing part the book warns about: higher `NI` gives *lower* `PRI`. "The higher the number, the less likely the kernel is to schedule the process if others need CPU time." (HLW PDF p. 233). The kernel is doing "the nice value added to the current priority" arithmetic; you are only ever choosing the nice value.

Then the permission rule, which is lesson 15's rule again:

```console
$ renice 5 -p $pid          # asking for a *less* nice process
renice: failed to set priority for 165661 (process ID): Permission denied
$ echo $?
1
$ renice 15 -p $pid         # asking for a *nicer* process: always allowed for your own
165661 (process ID) old priority 10, new priority 15
$ ps -o pid,ni,pri,comm -p $pid
    PID  NI PRI COMMAND
 165661  15   4 sleep
```

You may always make your own process nicer; making it less nice (lower `NI`, i.e. more CPU) requires privilege, because it affects everyone else on the machine. With the sandbox's passwordless `sudo` — a **sandbox convenience, not a normal desktop** — the same call succeeds:

```console
$ sudo -n renice -5 -p 165739
165739 (process ID) old priority 0, new priority -5
$ ps -o pid,ni,pri,comm -p 165739
    PID  NI PRI COMMAND
 165739  -5  24 sleep
```

Ward's advice on that: "but doing so is almost always a bad idea because system processes may not get enough CPU time." (HLW PDF p. 234).

One inconsistency to expect and not panic about: `ps -l` prints a different `PRI` scale (0–139, where 80 means nice 0), while `top` prints the normalised 20-for-nice-0 view:

```console
$ ps -l -p $sp
F S   UID     PID    PPID  C PRI  NI ADDR SZ WCHAN  TTY          TIME CMD
0 S  1001  165674  165670  0  80   0 -   623 hrtime ?        00:00:00 sleep
```

`NI 0`, `PRI 80` in `ps -l`; `NI 0`, `PR 20` in `top`. Same process.

## Memory: free, /proc/meminfo, and what "used" means

"One of the simplest ways to check your system's memory status as a whole is to run the free command or view /proc/meminfo to see how much real memory is being used for caches and buffers." (HLW PDF p. 236):

```console
$ free -h
               total        used        free      shared  buff/cache   available
Mem:           3.8Gi       428Mi       2.1Gi       1.0Mi       1.6Gi       3.4Gi
Swap:             0B          0B          0B
$ grep -E '^(MemTotal|MemFree|MemAvailable|Buffers|Cached|SwapTotal):' /proc/meminfo
MemTotal:        4034452 kB
MemFree:         2193476 kB
MemAvailable:    3597092 kB
Buffers:           17852 kB
Cached:          1540800 kB
SwapTotal:             0 kB
```

The number that matters is `MemAvailable` (3.4 GiB), not `MemFree` (2.1 GiB): the 1.6 GiB of `buff/cache` is not lost memory, it is memory the kernel will hand back the moment a process needs it. `free` is a friendly formatting of `/proc/meminfo` and nothing more — check with `free` (no `-h`) against the `/proc` numbers above; they are the same kilobytes.

The kernel does not hand out all of a program's memory up front. "The kernel generally loads and allocates pages as a process needs them; this system is known as on-demand paging or just demand paging." (HLW PDF p. 236). That is why a process's `VSZ` (virtual size) can be far larger than what it is really using: 200 MiB of untouched address space costs nothing until touched.

## Page faults: the cost of on-demand paging

"If a memory page is not ready when a process wants to use it, the process triggers a page fault." (HLW PDF p. 237). Two kinds, and the difference is where the page comes from:

- **minor** — "A minor page fault occurs when the desired page is actually in main memory" (HLW PDF p. 237), just not yet mapped for this process;
- **major** — "which means that the kernel must load it from the disk or some other slow storage mechanism." (HLW PDF p. 237), and "A lot of major page faults will bog the system down because the kernel must do a substantial amount of work to provide the pages" (HLW PDF p. 237).

"The MINFL and MAJFL columns show the numbers of minor and major page faults." (HLW PDF p. 238). A 200 MiB allocation, touched one page at a time, versus a freshly started `sleep`:

```console
$ ps -o pid,rss,vsz,min_flt,maj_flt,comm -p $mp
    PID   RSS    VSZ  MINFL  MAJFL COMMAND
 165705 212904 218676  52047      0 python3
$ ps -o pid,min_flt,maj_flt,comm -p $p1
    PID  MINFL  MAJFL COMMAND
 165689    101      0 sleep
```

51 200 pages touched (200 MiB ÷ 4 KiB ≈ 51 200) and 52 047 minor faults — the mapping faults plus the interpreter's own startup. `MAJFL` is 0 for both because nothing had to come off disk: the binary and the interpreter were already in the page cache. That is exactly the book's observation that a second run of the same command usually has no major faults, since "the kernel would have cached the pages from the disk".

## vmstat: the whole system in one line

"Among the many tools available to monitor system performance, the vmstat command is one of the oldest, with minimal overhead." (HLW PDF p. 238). Its output is a header plus one line per sample:

```console
$ vmstat 1 3
procs -----------memory---------- ---swap-- -----io---- -system-- ------cpu-----
 r  b   swpd   free   buff  cache   si   so    bi    bo   in   cs us sy id wa st
 3  0      0 2189892  17880 1642436    0    0  1015  1153  270  612 16  3 81  1  0
 1  0      0 2189892  17880 1642436    0    0     0     0   98  133  0  1 100  0  0
 1  0      0 2189892  17880  1642436    0    0     0     0   71  112  0  0 100  0  0
```

"The output falls into categories: procs for processes, memory for memory usage, swap for the pages pulled in and out of swap" (HLW PDF p. 239), plus `io`, `system` and `cpu`. Column by column, with this machine as the example:

- `r` — runnable processes. 3 in the first line because the earlier spinners were still winding down.
- `b` — blocked in uninterruptible sleep, which is lesson 16's `D` state.
- `swpd`, `si`, `so` — swap used, pages swapped in, pages swapped out. All zero here, because this machine has no swap.
- `free`, `buff`, `cache` — the same memory numbers `free` showed, in kilobytes.
- `bi`, `bo` — blocks in and out, i.e. disk traffic.
- `in`, `cs` — interrupts and context switches per second: how hard the kernel itself is working.
- `us`, `sy`, `id`, `wa`, `st` — "the percentage of time that the CPU is spending on user tasks, system (kernel) tasks, idle time, and waiting for I/O." (HLW PDF p. 239).

And the trap: "the first one is an average for the entire uptime of the system." (HLW PDF p. 239) — that first line's `bi 1015 / bo 1153` is not happening now; it is the lifetime average since boot. Look at the second line onwards. This is the same lesson as `uptime`: a monitoring tool's first number is history.

`vmstat -s` is a plain-language dump of the same counters, which is the easiest way to see what "context switch" means concretely:

```console
$ vmstat -s | tail -6
            0 pages swapped in
            0 pages swapped out
     17238160 interrupts
     39050700 CPU context switches
   1798622622 boot time
       165682 forks
```

39 million context switches against 16.5 thousand forks: switching between processes is cheap and constant, starting one is comparatively rare. That ratio is the reason threads exist (below).

## I/O: iostat is missing, ionice is not

"By default, vmstat shows you some general I/O statistics." (HLW PDF p. 241), and `vmstat -d` breaks them out per disk:

```console
$ vmstat -d | head -4
disk- ------------reads------------ ------------writes----------- -----IO------
       total merged sectors      ms  total merged sectors      ms    cur    sec
loop0      0      0       0       0      0      0       0       0      0      0
loop1      0      0       0       0      0      0       0       0      0      0
```

The book's `iostat` is absent, but the idea it teaches — "try starting out with a tool just for I/O called iostat" (HLW PDF p. 241) — is the same five numbers: transfers per second, kilobytes read and written per second, and totals. `iotop` is absent too, and with it the `TID`-instead-of-`PID` view: "The iotop tool is one of the few utilities that displays threads instead of processes." (HLW PDF p. 243).

What *is* present is the priority knob for I/O, `ionice`, and it works on a live process:

```console
$ ionice -p $pid
best-effort: prio 4
$ ionice -c idle -p $pid
$ ionice -p $pid
idle
```

"The PRIO (priority) column indicates the I/O priority." (HLW PDF p. 243); the classes are "be Best-effort. The kernel does its best to fairly schedule I/O for this class." (HLW PDF p. 243), `rt` (real-time, jumps the queue) and `idle` ("only when there is no other I/O to be done" — HLW PDF p. 243). `best-effort: prio 4` is the default every process gets; `idle` is what you would set on a nightly backup so it cannot starve an interactive user.

## Threads: one process, several schedulable pieces

"A thread is very similar to a process—it has an identifier (TID, or thread ID), and the kernel schedules and runs threads just like processes." (HLW PDF p. 229). The difference is ownership of resources: "all threads inside a single process share their system resources and some memory." (HLW PDF p. 229).

"A process with one thread is single-threaded, and a process with more than one thread is multithreaded." (HLW PDF p. 229), and every process starts single-threaded with a *main thread* whose TID equals the PID. "To display the thread information in ps, add the m option." (HLW PDF p. 230) — a Python program with three worker threads:

```console
$ ps m -o pid,tid,comm -p $tp
    PID     TID COMMAND
 165716       - python3
      -  165716 -
      -  165718 -
      -  165719 -
      -  165720 -
$ ps -o pid,nlwp,comm -p $tp
    PID NLWP COMMAND
 165716    4 python3
```

One process, four threads: the line with the PID is the process, the dash-PID lines are its threads, and `NLWP` ("number of light-weight processes") counts them. `top -H` shows the same thing with per-thread CPU:

```console
$ top -H -b -n1 -p $tp | tail -5
    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
 165716 user      20   0  235240   8640   5416 S  99.9   0.2   0:01.17 python3
 165718 user      20   0  235240   8640   5416 S  33.3   0.2   0:00.39 python3
 165719 user      20   0  235240   8640   5416 R  33.3   0.2   0:00.39 python3
 165720 user      20   0  235240   8640   5416 R  33.3   0.2   0:00.36 python3
```

Three observations worth the whole section:

1. **Every thread shows the same `VIRT`, `RES` and `SHR`.** They share one address space; a thread does not have its own memory, only its own stack.
2. **Only the PID line has a meaningful `PID` column**; the rest are TIDs. `ps -eLf | wc -l` on this machine gives **113** lines for 86-odd processes — that gap is the threads.
3. **The four threads together never exceed one CPU.** The spinners are 100% + 33% + 33% + 33% ≈ 100%, not 400%, because CPython's global interpreter lock serialises bytecode execution. A multithreaded program is not automatically parallel — that depends on the runtime, not on Linux. The kernel dutifully scheduled four threads; the language let only one run at a time.

"Threads can confuse things when it comes to resource monitoring because individual threads in a multithreaded process can consume resources simultaneously." (HLW PDF p. 231). That, plus "You need to know a lot about how a multithreaded program was written in order to act on one thread at a time" (HLW PDF p. 231), is why lessons like this one work at process granularity and mention threads as an exception.

## lsof by hand: /proc/PID/fd

"The lsof command lists open files and the processes using them." (HLW PDF p. 224) — including "network resources, dynamic libraries, pipes, and more", with columns `COMMAND PID USER FD TYPE DEVICE SIZE NODE NAME` (HLW PDF p. 225). `lsof` is not installed here, but its data source is a directory. Open a file on descriptor 3 and look:

```console
$ exec 3</etc/hostname
$ ls -l /proc/$$/fd
lr-x------ 1 user user 64 Dec 30 18:17 0 -> /dev/null
l-wx------ 1 user user 64 Dec 30 18:17 1 -> pipe:[490581]
l-wx------ 1 user user 64 Dec 30 18:17 2 -> pipe:[490582]
lr-x------ 1 user user 64 Dec 30 18:17 3 -> /etc/hostname
$ ls -l /proc/$$/cwd
lrwxrwxrwx 1 user user 0 Dec 30 18:17 /proc/165684/cwd -> /tmp/rs
```

Every line is one `FD` row of an `lsof` listing: `0`, `1`, `2` are stdin, stdout, stderr (lesson 7's three standard descriptors, both redirected here because the session has no terminal), `3` is the file just opened, and `pipe:[490581]` is a pipe — `lsof` calls that `TYPE FIFO`. The `cwd` line is exactly the `cwd` rows Ward highlights in his sample output: "These lines indicate the current working directories of the processes." (HLW PDF p. 225). And `/proc/165684/maps` (29 lines for a bash) is what the `mem REG … /lib/...so` rows are: shared libraries and files mapped into memory.

"To list the open files for a particular process ID, run: `lsof -p pid`" (HLW PDF p. 226) — with `/proc` that is `ls -l /proc/<pid>/fd`, which needs no privilege for your own processes and `sudo` for anyone else's.

## strace by hand: /proc/PID/io and /proc/PID/syscall

"The strace utility prints all the system calls that a process makes." (HLW PDF p. 227) — the classic way to answer "why does it die immediately?", because the failing `open()` shows up with its errno: "strace reports the exact error and gives you a small description of the error." (HLW PDF p. 228). `strace` and `ltrace` ("The ltrace command tracks shared library calls." — HLW PDF p. 228) are both absent, and **no transcript of them is fabricated here**. What `/proc` offers is the summary rather than the stream:

```console
$ cat /proc/$p2/io
rchar: 3980
wchar: 0
syscr: 8
syscw: 0
read_bytes: 0
write_bytes: 0
cancelled_write_bytes: 0
$ cat /proc/$p2/syscall
230 0x0 0x0 0x7ffdb5939780 0x7ffdb59397c0 0x0 0x0 0x7ffdb5939768 0x7fcddea1a503
$ ps -o pid,wchan:16,comm -p $p2
    PID WCHAN            COMMAND
 165692 hrtimer_nanoslee sleep
```

`syscr`/`syscw` are read and write system calls made, `rchar`/`wchar` bytes moved through them, and `syscall` prints *the syscall it is blocked in right now* — `230` is `clock_nanosleep`. `WCHAN` is the kernel function it sleeps in: `hrtimer_nanoslee` (truncated from `hrtimer_nanosleep`). Together these answer the practical question `strace` answers — "what is it waiting for?" — without the trace. When you need the actual sequence of calls, install `strace`; `sudo apt install strace` is the command, and this machine has no route to a package mirror, which is why it is missing.

## pidstat and sar

`pidstat` is the per-process timeseries — "The pidstat utility allows you to see the resource consumption of a process over time in the style of vmstat." (HLW PDF p. 243) — and `sar` ("With sar, you can look back at a particular time to see what your system was doing." — HLW PDF p. 245) is the historical one. Neither is installed. The poor-person's `pidstat -p <pid> 1` is a loop, and it is worth writing once because it shows what the tool really is:

```console
$ while :; do ps -o pid,%cpu,rss,time -p $pid; sleep 1; done
```

`sar`'s job — history — has no `/proc` equivalent, because `/proc` only ever describes *now*. If you need history you must record it while it happens; that is the entire reason `sar` exists and why it runs as a daemon.

## Why it works

All of these tools read the same structures in `/proc`, and every number in them is a kernel counter: time charged to a process's `utime`/`stime`, pages resident, faults taken, blocks moved, context switches done. The kernel updates them as a side effect of doing the work; nothing is sampled from outside.

Load average is derived, not counted: the kernel tracks the run-queue length at every timer tick and exponentially smooths it over 1, 5 and 15 minutes. That is why it lags reality and why a single instantaneous `top` can show `2.74` while the CPU is 100% idle — both readings are correct, about different windows.

`nice` only ever *hints*. The scheduler combines the nice value with dynamic priority and the process's recent CPU use, so a nice-19 process still runs when nothing else wants the CPU, and a nice-0 process can still be preempted. Priorities redistribute contention; they never reserve anything.

## When to use what

- "Is the machine busy?" → `uptime` (load vs core count).
- "What is using the CPU *now*?" → `top`, sorted by `%CPU` (`P`, the default).
- "What did *this command* cost?" → `time`.
- "Am I out of memory?" → `free -h`, read `available`, not `free`.
- "Is it swapping or doing I/O?" → `vmstat 1`, watch `si`/`so`/`wa`.
- "Which process is thrashing the disk?" → `iotop` if you have it, `vmstat -d` plus `ps -o …` if you do not.
- "What is this process waiting on?" → `ps -o wchan`, `/proc/<pid>/syscall`, then `strace` when the summary is not enough.
- "Is it one process or many threads?" → `ps -o pid,nlwp` and `top -H`.

## Limits and failure modes

- **Load average is not a percentage** and does not know your core count; compare it to `nproc`.
- **`%CPU` can exceed 100%** for a multithreaded process (`top` shows per-thread lines summing over cores), and `TIME+` is cumulative, not a rate.
- **`free`'s `used` is not "memory you have lost"**; the cache is reclaimable, and `available` is the honest number.
- **`MAJFL` counts disk fetches**, so a "slow" process with zero major faults is not I/O-bound on disk.
- **`vmstat`'s first line is the lifetime average** — the most common misinterpretation of the tool.
- **A single sample of anything can mislead**; every tool here is one instant or one smoothed window.
- **Nice values are hints**, and lowering them requires privilege; a nice value cannot make a process finish faster, only change who runs first.
- **Threads share memory**, so per-thread memory accounting is meaningless — `RES`/`SHR` are identical across threads of one process.
- **`/proc` is Linux-only** (`ps`, `top`, `free`, `vmstat` exist on other Unixes; `/proc/PID/fd` as a directory of symlinks is a Linux convention).
- **Missing tools are not a philosophy** — `lsof`, `strace`, `iostat`, `iotop`, `pidstat` are one `apt install` away on a normal machine, and installing them is the right answer when `/proc` gets tedious.

## Connections

- **Lesson 16** supplied the process table, states and signals; this lesson reads the same table for numbers.
- **Lesson 15** is why `renice` to a lower nice value needs root.
- **Lesson 7**'s file descriptors are literally the `0`/`1`/`2`/`3` entries in `/proc/PID/fd`, and pipes are the `pipe:[…]` rows.
- **Lesson 13**'s `find` is the tool whose CPU cost was measured above with `time`.
- **Lesson 18** turns to devices and mounts, which is where `iostat`'s per-device numbers come from.
- **Lesson 38**'s deploy script should check `nproc` and load before starting a build, and `/proc/<pid>/io` is a cheap way to see whether a service is doing anything at all.

## Check yourself

1. Load average is 3.9 on a four-core machine. Is the machine overloaded? What if it were 3.9 on one core?
2. Why can load average be 2.74 while `top` says the CPU is 100% idle?
3. Which `free` number should you read to decide whether you need more RAM, and why not `free`?
4. You see `MINFL 52047`, `MAJFL 0`. What has the process been doing, and has it waited on the disk?
5. `ps -o pid,nlwp` says 8 but `ps` shows one line. What are the other seven, and why do they all show the same `RES`?

### Answers

1. On four cores, 3.9 is nearly saturated but not overloaded — four runnable processes fit. On one core, 3.9 means roughly four times the available capacity: a long queue and everything running at about a quarter speed.
2. Because load average is exponentially smoothed over 1, 5 and 15 minutes; the work finished, and the average is still decaying toward the new, quiet reality.
3. `available` — it counts the reclaimable `buff/cache`. `free` alone makes a healthy machine look starved, which is what "Linux ate my RAM" articles are about.
4. It has touched about 52 000 pages of memory (200 MiB) that were already in RAM, so it suffered minor faults only; zero major faults means it did not have to wait on disk.
5. Seven threads of the same process. They share one address space, so `RES`, `SHR` and `VIRT` are identical; only the TID and the per-thread stack differ.

## Exercises

1. Run `nproc`, then start `nproc + 2` CPU-bound loops for a minute and record `uptime` every 15 seconds. Plot the three averages by hand and explain which one "noticed" first.
2. Start `sleep 300 &` and change its nice value in both directions. Record the exact error for the direction that fails and the `PRI` values before and after.
3. Allocate 100 MiB in Python, touch every page, and compare `min_flt` with `nproc`-independent arithmetic: how many 4 KiB pages is that, and how close is `MINFL`?
4. Write the `while :; do ps …; sleep 1; done` loop as a one-liner that prints the timestamp, `%cpu`, `rss` and `time` for a PID of your choice. Why is this worse than `pidstat`?
5. Use `ps m -o pid,tid,comm` on a program you know to be multithreaded (a browser, the JVM, or a Python script with `threading`). How many threads? Do they all show the same `RES`?
6. Reproduce `lsof /usr` (or as much of it as you care about) using `/proc/*/fd` and a loop. What do you lose compared with the real tool?

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Three hardware resources | HLW PDF p. 223 | "There are three basic kinds of hardware resources: CPU, memory, and I/O." |
| Understand what the tools measure | HLW PDF p. 223 | "concentrate on understanding what the tools actually measure" |
| Most systems are fine untuned | HLW PDF p. 231 | "most Linux systems perform well under a distribution's default settings, and you can spend days trying to tune your machine's performance without meaningful results" |
| See the kernel dividing resources | HLW PDF p. 231 | "think about seeing the kernel in action as it divides resources among processes" |
| top beats ps for a live view | HLW PDF p. 224 | "The top program is often more useful than ps because it displays the current system status as well as many of the fields in a ps listing, and it updates the display every second." |
| top's default sort | HLW PDF p. 224 | "Sorts by current CPU usage (the default)." |
| Load average definition | HLW PDF p. 234 | "The load average is the average number of processes currently ready to run." |
| uptime reports three averages | HLW PDF p. 234 | "The uptime command tells you three load averages in addition to how long the kernel has been running" |
| The three windows | HLW PDF p. 234 | "The three bolded numbers are the load averages for the past 1 minute, 5 minutes, and 15 minutes, respectively." |
| Two cores, load 1 | HLW PDF p. 235 | "If you have two cores, a load average of 1 means that only one of the cores is likely active at any given time" |
| Multiple cores are normal | HLW PDF p. 235 | "Most modern systems have more than one processor core or CPU, so multiple processes can easily run simultaneously." |
| High load is not automatically trouble | HLW PDF p. 235 | "A high load average does not necessarily mean that your system is having trouble." |
| Thrashing | HLW PDF p. 235 | "the kernel can start to thrash, or rapidly swap memory for processes to and from the disk" |
| time measures lifetime CPU | HLW PDF p. 232 | "To find out how much CPU time a command uses during its lifetime, use time." |
| User time | HLW PDF p. 232 | "The number of seconds that the CPU has spent running the program's own code" |
| System time | HLW PDF p. 232 | "How much time the kernel spends doing the process's work (for example, reading files and directories)" |
| Elapsed time | HLW PDF p. 232 | "The total time it took to run the process from start to finish, including the time that the CPU spent doing other tasks." |
| Priorities are adjustable | HLW PDF p. 232 | "You can change the way the kernel schedules a process in order to give the process more or less CPU time than other processes." |
| Nice 0 is the default | HLW PDF p. 233 | "By default, the nice value is 0." |
| Higher PRI runs later | HLW PDF p. 233 | "The higher the number, the less likely the kernel is to schedule the process if others need CPU time." |
| Kernel adds nice to priority | HLW PDF p. 233 | "The kernel adds the nice value to the current priority to determine the next time slot for the process." |
| Negative nice values are a bad idea | HLW PDF p. 234 | "but doing so is almost always a bad idea because system processes may not get enough CPU time" |
| free or /proc/meminfo | HLW PDF p. 236 | "to run the free command or view /proc/meminfo to see how much real memory is being used for caches and buffers" |
| Demand paging | HLW PDF p. 236 | "The kernel generally loads and allocates pages as a process needs them; this system is known as on-demand paging or just demand paging." |
| What a page fault is | HLW PDF p. 237 | "If a memory page is not ready when a process wants to use it, the process triggers a page fault." |
| Minor fault definition | HLW PDF p. 237 | "A minor page fault occurs when the desired page is actually in main memory" |
| Major fault definition | HLW PDF p. 237 | "which means that the kernel must load it from the disk or some other slow storage mechanism" |
| Major faults are expensive | HLW PDF p. 237 | "A lot of major page faults will bog the system down because the kernel must do a substantial amount of work to provide the pages" |
| MINFL/MAJFL columns | HLW PDF p. 238 | "The MINFL and MAJFL columns show the numbers of minor and major page faults." |
| vmstat is old and cheap | HLW PDF p. 238 | "Among the many tools available to monitor system performance, the vmstat command is one of the oldest, with minimal overhead." |
| vmstat's categories | HLW PDF p. 239 | "The output falls into categories: procs for processes, memory for memory usage, swap for the pages pulled in and out of swap" |
| First vmstat line is an average | HLW PDF p. 239 | "the first one is an average for the entire uptime of the system" |
| CPU columns | HLW PDF p. 239 | "the percentage of time that the CPU is spending on user tasks, system (kernel) tasks, idle time, and waiting for I/O" |
| Blocked processes | HLW PDF p. 240 | "a few processes are blocked (prevented from running) while waiting for memory pages" |
| vmstat does I/O too | HLW PDF p. 241 | "By default, vmstat shows you some general I/O statistics." |
| iostat is the I/O specialist | HLW PDF p. 241 | "try starting out with a tool just for I/O called iostat" |
| iotop shows threads | HLW PDF p. 243 | "The iotop tool is one of the few utilities that displays threads instead of processes." |
| I/O priority column | HLW PDF p. 243 | "The PRIO (priority) column indicates the I/O priority." |
| Best-effort class | HLW PDF p. 243 | "be Best-effort. The kernel does its best to fairly schedule I/O for this class." |
| pidstat is per-process vmstat | HLW PDF p. 243 | "The pidstat utility allows you to see the resource consumption of a process over time in the style of vmstat." |
| pidstat's other modes | HLW PDF p. 244 | "you can use the -r option to monitor memory and -d to turn on disk monitoring" |
| sar records history | HLW PDF p. 245 | "With sar, you can look back at a particular time to see what your system was doing." |
| Servers need this too | HLW PDF p. 244 | "high-performance network servers require intense system resource monitoring" |
| Threads have TIDs | HLW PDF p. 229 | "A thread is very similar to a process—it has an identifier (TID, or thread ID), and the kernel schedules and runs threads just like processes." |
| Threads share resources | HLW PDF p. 229 | "all threads inside a single process share their system resources and some memory" |
| Single vs multithreaded | HLW PDF p. 229 | "A process with one thread is single-threaded, and a process with more than one thread is multithreaded." |
| ps m shows threads | HLW PDF p. 230 | "To display the thread information in ps, add the m option." |
| Threads share the CPU | HLW PDF p. 231 | "individual threads in a multithreaded process can consume resources simultaneously" |
| Per-thread actions are unwise | HLW PDF p. 231 | "You need to know a lot about how a multithreaded program was written in order to act on one thread at a time" |
| lsof lists open files | HLW PDF p. 224 | "The lsof command lists open files and the processes using them." |
| lsof's cwd rows | HLW PDF p. 225 | "These lines indicate the current working directories of the processes." |
| lsof -p | HLW PDF p. 226 | "To list the open files for a particular process ID, run:" |
| strace prints syscalls | HLW PDF p. 227 | "The strace utility prints all the system calls that a process makes." |
| strace explains errors | HLW PDF p. 228 | "strace reports the exact error and gives you a small description of the error." |
| ltrace tracks libraries | HLW PDF p. 228 | "The ltrace command tracks shared library calls." |
| top is the dynamic view | TLC p. 102 | "To see a more dynamic view of the machine's activity, we use the top command." |
| Load average counts the run queue | TLC p. 103 | "Load average refers to the number of processes that are waiting to run" |
| vmstat is a resource snapshot | TLC p. 111 | "Outputs a snapshot of system resource usage including memory, swap, and disk I/O." |
