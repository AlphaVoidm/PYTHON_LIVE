# Processes: what runs, what `ps` shows, and signals

"In Chapter 1, we learned that a process is a running program. Each process on the system has a numeric process ID (PID)." (HLW PDF p. 47). That definition is small and almost everything in this level flows from it: a process has an identity, an owner (lesson 15), a parent, a state, and a way to be told to stop that is not a command but a *message*.

The book's opening sketch of boot is worth having in mind, because it explains why PID 1 matters: "When a system starts up, the kernel initiates a few of its own activities as processes and launches a program called init. init, in turn, runs a series of shell scripts (located in /etc) called init scripts, which start all the system services. Many of these services are implemented as daemon programs, programs that just sit in the background and do their thing without having any user interface." (TLC p. 100).

```console
$ ps -p 1 -o pid,comm,args
    PID COMMAND         COMMAND
      1 systemd         /sbin/init
```

A machine fact first: this system's PID 1 is **systemd**, invoked as `/sbin/init`. The book (2nd edition) says "init always getting PID 1" (TLC p. 100) — PID 1 is still the point, the name of the program changed. "The fact that a program can launch other programs is expressed in the process scheme as a parent process producing a child process." (TLC p. 100), and that parent/child link is a column in `ps`:

```console
$ ps -eo pid,ppid,stat,comm | head -6
    PID    PPID STAT COMMAND
      1       0 Ss   systemd
      2       0 S    kthreadd
      3       2 I<   rcu_gp
      4       2 I<   rcu_par_gp
      5       2    slub_flushwq
```

## ps: a snapshot

"by default, ps doesn't show us very much, just the processes associated with the current terminal session" (TLC p. 100).

```console
$ ps
    PID TTY          TIME CMD
 145822 ?        00:00:00 git
 164145 ?        00:00:00 bash
 164146 ?        00:00:00 bash
 164147 ?        00:00:00 npm exec next s
 164166 ?        00:00:00 sh
 164167 ?        00:00:00 next-server (v1
 164582 ?        00:00:00 bash
 164586 ?        00:00:00 ps
```

Four columns, and Ward names them: "PID. The process ID. TTY. The terminal device where the process is running… STAT. The process status… TIME. The amount of CPU time in minutes and seconds that the process has used so far… COMMAND." (HLW PDF pp. 47–48).

Every `TTY` here is `?`, because this session has no terminal at all — the same fact lesson 1 established. "The presence of a ? in the TTY column indicates no controlling terminal." (TLC p. 101).

"To make things more confusing, you can specify options in three different styles—Unix, BSD, and GNU." (HLW PDF p. 48). The BSD style is the one you will type:

```console
$ ps x | head -4
    PID TTY      STAT   TIME COMMAND
 145822 ?        S      0:00 /usr/lib/git-core/git credential-cache--daemon /tmp/vc/home/.cache/git/credential/socket
 164145 ?        Ss     0:00 bash -c bash "$0/run.cmd" > "$0/out.log" 2>&1; echo $? > "$0/exit" ...
 164146 ?        S      0:00 bash /tmp/arena-workspace/procs/website-395b7fa1/run.cmd
```

"Adding the x option (note that there is no leading dash) tells ps to show all of our processes regardless of what terminal (if any) they are controlled by." (TLC p. 101) — all of *ours*, which is why the `ps aux` form exists:

```console
$ ps aux | head -4
USER         PID %CPU %MEM    VSZ   RSS TTY      STAT START   TIME COMMAND
root           1  0.0  0.1 167228  4228 ?        Ss   09:09   0:04 /sbin/init
root           2  0.0  0.0      0     0 ?        S    09:09   0:00 [kthreadd]
root           3  0.0  0.0      0     0 ?        I<   09:09   0:00 [rcu_gp]
```

"ps ax Show all processes on the system, not just the ones you own." (HLW PDF p. 48), and `u` adds the detail columns: "USER User ID… %CPU… %MEM… VSZ Virtual memory size… RSS Resident set size. This is the amount of physical memory (RAM) the process is using in kilobytes… START Time when the process started." (TLC Table 10-2, p. 102). The bracketed names `[kthreadd]`, `[rcu_gp]` are kernel threads: no userspace memory (`VSZ` 0) and no command line.

For one process there is a neat shortcut: "to inspect the current shell process, you could use ps u $$, because $$ is a shell variable that evaluates to the current shell's PID" (HLW PDF p. 48) — parameter expansion from lesson 9 doing real work.

## STAT: the process state

The `STAT` column is a one-letter answer to "what is it doing?" (TLC Table 10-1, p. 101):

| state | meaning |
| --- | --- |
| `R` | running, or ready to run |
| `S` | sleeping, waiting for an event |
| `D` | uninterruptible sleep, waiting on I/O |
| `T` | stopped |
| `Z` | zombie: terminated, not yet reaped by its parent |
| `<` | high priority ("less nice") |
| `N` | low priority ("nice") |

Extra letters get appended: `Ss` is a sleeping session leader, `I<` an idle kernel thread at high priority. You will meet `<` and `N` properly in lesson 17.

## top: the same information, moving

"The ps command can reveal a lot about what the machine is doing, it provides only a snapshot… To see a more dynamic view of the machine's activity, we use the top command." (TLC p. 102). Since a transcript of a full-screen program is unreadable, the batch mode is the honest version:

```console
$ top -b -n1 | head -6
top - 17:59:05 up  8:50,  0 user,  load average: 0.81, 0.85, 0.85
Tasks:  90 total,   1 running,  89 sleeping,   0 stopped,   0 zombie
%Cpu(s):  0.0 us, 33.3 sy,  0.0 ni, 33.3 id, 33.3 wa,  0.0 hi,  0.0 si,  0.0 st
MiB Mem :   3939.9 total,   2208.8 free,   414.1 used,   1567.6 buff/cache
MiB Swap:      0.0 total,      0.0 free,      0.0 used.   3525.8 avail Mem
```

The summary rows are the interesting part (TLC Table 10-3, pp. 103–104): uptime, the task counts by state, the CPU split, memory and swap. "Load average refers to the number of processes that are waiting to run… Values less than 1.0 indicate that the machine is not busy." (TLC p. 103) — three numbers, for 1, 5 and 15 minutes. Lesson 17 is entirely about those numbers.

```console
$ uptime
 17:59:06 up  8:50,  0 user,  load average: 0.74, 0.84, 0.84
$ vmstat 1 2 | tail -2
 1  0      0 2261840  13648 1591712    0    0  1018  1151  269  612 16  3 81  1  0
 1  0      0 2261840  13648 1591712    0    0     0     0  122  162  0  0 100  0  0
```

`vmstat` "Outputs a snapshot of system resource usage including memory, swap, and disk I/O. To see a continuous display, follow the command with a time delay (in seconds) for updates." (TLC p. 111). `pstree` — the book's process-tree tool — is **not installed** here; `ps -eo pid,ppid` reconstructs the same information, which is what the section above did.

## Job control

"Normally, when you run a Unix command from the shell, you don't get the shell prompt back until the program finishes executing. However, you can detach a process from the shell and put it in the "background" with the ampersand (&); this gives you the prompt back." (HLW PDF p. 50).

```console
$ bash -c '
> sleep 60 &
> pid=$!
> echo "started pid=$pid"
> jobs
> ps -o pid,stat,comm -p $pid'
started pid=164598
[1]+  Running                 sleep 60 &
    PID STAT COMMAND
 164598 S    sleep
```

`[1]` is the *job* number and `164598` is the *PID*: "This message is part of a shell feature called job control. With this message, the shell is telling us that we have started job number 1 ([1]) and that it has PID 28236." (TLC p. 105). `jobs` lists them. `fg %1` brings one back, `bg %1` continues a stopped one in the background (TLC pp. 106), and the keyboard sends the signals:

- **ctrl-C** sends `INT` — "pressing ctrl-C interrupts a program. This means we are politely asking the program to terminate." (TLC p. 105).
- **ctrl-Z** sends `TSTP`, which stops the process without killing it (TLC p. 106).

Ward's warning about the second one is the voice of experience: "It's common for users to press CTRL-Z instead of CTRL-c, forget about what they were running, and eventually end up with numerous suspended processes hanging around. To see if you've accidentally suspended any processes on your current terminal, run the jobs command." (HLW PDF pp. 49–50).

## Signals: kill does not kill

"The kill command doesn't exactly "kill" processes; rather, it sends them signals. Signals are one of several ways that the operating system communicates with programs." (TLC p. 107). Ward's phrasing is the same from the other end: "A signal is a message to a process from the kernel. When you run kill, you're asking the kernel to send a signal to another process." (HLW PDF p. 48).

The common signals (TLC Table 10-4, p. 108):

| no. | name | what it means |
| --- | --- | --- |
| 1 | `HUP` | hang up; daemons often reread their config |
| 2 | `INT` | interrupt — what ctrl-C sends |
| 9 | `KILL` | kernel terminates it, no cleanup, not catchable |
| 15 | `TERM` | terminate — the default for `kill` |
| 18 | `CONT` | resume after `STOP`/`TSTP` |
| 19 | `STOP` | pause, not catchable |
| 20 | `TSTP` | ctrl-Z, catchable |

Here is the state machine, measured rather than described:

```console
$ kill -0 $pid; echo "status=$?"
status=0
$ kill -STOP $pid && ps -o pid,stat,comm -p $pid
    PID STAT COMMAND
 164598 T    sleep
$ kill -CONT $pid && ps -o pid,stat,comm -p $pid
    PID STAT COMMAND
 164598 S    sleep
$ kill $pid; sleep 0.2; ps -o pid,stat,comm -p $pid; echo "status=$?"
    PID STAT COMMAND
status=1
```

`S` → `T` → `S` → gone, with `kill -0` as a liveness probe (signal 0 is the "are you there?" no-op — it reports permission and existence, sends nothing). The `status=1` from `ps` is the third state in this lesson's vocabulary: no such process.

That the last one worked is a *choice by the program*: `sleep` does not handle `TERM`, so the default action applies. A program that catches the signal behaves differently:

```console
$ cat trapdemo.sh
#!/bin/bash
trap "echo \"caught TERM, cleaning up\"; exit 0" TERM
echo "running as $$"
while true; do sleep 1; done
$ ./trapdemo.sh &
[1] 164611
$ kill -TERM 164611
caught TERM, cleaning up
```

The process printed a message and exited **0** — the cleanup `trap` exists for, and the reason `TERM` is the default rather than `KILL`. Ignoring it entirely also works, and then only `KILL` remains:

```console
$ bash -c 'trap "" TERM; while true; do sleep 1; done' &
$ kill -TERM $pid; ps -o pid,stat,comm -p $pid
    PID STAT COMMAND
 164615 S    bash
$ kill -9 $pid
bash: line 7: 164615 Killed                  bash -c "trap \"\" TERM; while true; do sleep 1; done"
```

"This is special. Whereas programs may choose to handle signals sent to them in different ways, including ignoring them all together, the KILL signal is never actually sent to the target program. Rather, the kernel immediately terminates the process. When a process is terminated in this manner, it is given no opportunity to "clean up" after itself or save its work. For this reason, the KILL signal should be used only as a last resort when other termination signals fail." (TLC p. 108). Ward is equally direct: "Use this as a last resort." and "You should not kill processes indiscriminately, especially if you don't know what they're doing. You may be shooting yourself in the foot." (HLW PDF p. 49).

Signals can be named, numbered, or prefixed: `kill -INT`, `kill -2`, `kill -SIGINT` all do the same thing. "For the curious, you can display a complete list of signals with the following command" (TLC p. 109):

```console
$ kill -l | head -4
 1) SIGHUP	 2) SIGINT	 3) SIGQUIT	 4) SIGILL	 5) SIGTRAP
 6) SIGABRT	 7) SIGBUS	 8) SIGFPE	 9) SIGKILL	10) SIGUSR1
11) SIGSEGV	12) SIGUSR2	13) SIGPIPE	14) SIGALRM	15) SIGTERM
16) SIGSTKFLT	17) SIGCHLD	18) SIGCONT	19) SIGSTOP	20) SIGTSTP
```

Lesson 8 already met `SIGPIPE` from the other side, when `yes | head -n 2` killed `yes` without anyone asking.

"Processes, like files, have owners, and you must be the owner of a process (or the superuser) to send it signals with kill." (TLC p. 109) — which is lesson 15's rule applied to a different object, and the source of Ward's "Operation not permitted: This usually happens when you try to kill a process that you don't own." (HLW PDF p. 47).

## Beyond the book's tools: killall is absent, pkill is not

"it's also possible to send signals to multiple processes matching a specified program or username by using the killall command" (TLC p. 109). `killall` is **not installed** here, so that transcript stays book-derived. `pgrep` and `pkill` are present, and they match patterns rather than exact names:

```console
$ sleep 30 &
$ pgrep -a sleep
164624 sleep 30
$ pkill -f 'sleep 30'
```

One caution learned the hard way while writing this lesson: `pkill -f` matches against the **full command line**, including the shell that is running the command that contains the pattern — the demonstration killed its own parent shell. Use `pkill -x name` (exact, no `-f`) unless you mean the wide match, and check with `pgrep` first.

## Zombies

A zombie is not a mistake in the kernel; it is the process table waiting for an acknowledgement. "A defunct or "zombie" process. This is a child process that has terminated but has not been cleaned up by its parent." (TLC p. 101). A parent clears it by calling `wait()`, and until then the exit status has to live somewhere.

```console
$ python3 - <<'PY'
import os, time, subprocess
pid = os.fork()
if pid == 0:
    os._exit(0)          # child exits immediately, parent never waits
time.sleep(0.3)
print(subprocess.run(["ps","-o","pid,ppid,stat,comm","-p",str(pid)],
                     capture_output=True,text=True).stdout.strip())
print("child pid was", pid)
os.waitpid(pid,0)
print("after waitpid:")
print(subprocess.run(["ps","-o","pid,stat,comm","-p",str(pid)],
                     capture_output=True,text=True).stdout.strip() or "(gone)")
PY
    PID    PPID STAT COMMAND
 164632  164631 Z    python3
child pid was 164632
after waitpid:
(gone)
```

`Z` while unreaped, gone the moment the parent waited. A zombie consumes no CPU and no memory — only a slot in the process table — which is why a few are harmless and thousands are a bug.

## Shutting down

Four commands, one of which is a schedule: `halt`, `poweroff`, `reboot` and `shutdown`. "The shutdown command is a bit more interesting. With it, we can specify which of the actions to perform (halt, power down, or reboot) and provide a time delay to the shutdown event." (TLC p. 110) — `shutdown -h now` to halt, `shutdown -r now` to reboot, and "Once the shutdown command is executed, a message is "broadcast" to all logged-in users warning them of the impending event."

**These are not demonstrated in this lesson, on purpose**: this machine is the machine serving the page you are reading, and `shutdown -h now` would end the session mid-sentence. It is also worth noting what "shutting down" involves: "The process of shutting down the system involves the orderly termination of all the processes on the system, as well as performing some vital housekeeping chores (such as syncing all of the mounted file systems) before the system powers off." (TLC p. 110) — every process gets the signal treatment this lesson described.

## Why it works

The kernel keeps a table of processes. Each entry has a PID, a parent, an owner (effective and real UID, lesson 15), a state, and a set of open file descriptors (lesson 7). The scheduler decides which `R` process runs; everything else is `S`, `D` or `T` waiting for something.

Signals are the *only* legitimate way to interrupt a process from outside, and they are asynchronous by design: a program installs a handler for `TERM` (as `trap` did above), and the kernel runs it at some point after the signal arrives. `KILL` and `STOP` bypass that machinery entirely, which is exactly why they cannot be caught and why they cannot be replaced by anything else.

`ps` reads the table; `top` reads it repeatedly; `kill` writes one field of one entry. Nothing in this lesson needed a special API — every tool is a view of, or a nudge to, the same table.

## When to use what

Use `ps aux` (or `ps -eo ...`) to find a PID, `top`/`uptime` to see whether the machine is busy at all, `kill -TERM` (plain `kill`) to ask a process to stop, and `kill -9` only when it refuses after a few seconds.

Do not start with `kill -9`; do not kill PIDs you have not identified (`ps -p <pid> -o pid,ppid,args` first); do not `pkill -f` a pattern you have not run through `pgrep`; do not leave `TSTP`-stopped jobs lying around; and do not assume a process you started is the process you are killing — shells, pipelines and `sudo` all change the PID you think you have.

## Limits and failure modes

- **`ps` is a snapshot.** It says nothing about the last hour; that is `top`/`vmstat`, or lesson 17's accounting.
- **`TERM` can be ignored**, by design; `KILL` cannot, also by design, and neither can be negotiated.
- **`KILL` loses work.** Any unflushed buffer, temp file or half-written database page simply stops existing.
- **`STOP` is invisible to the process**, and stopped processes keep their memory and their locks.
- **Zombies accumulate** if the parent never waits, and they cannot be killed — only reaped (or their parent killed, at which point PID 1 adopts and reaps).
- **`kill -9 -1`** signals every process you own. There is no undo.
- **TTY-less processes** cannot be reached by ctrl-C at all; you need the PID.
- **Signal numbers are Linux's**, not POSIX's in every case (`SIGSTKFLT`, `SIGPWR` differ per architecture).
- **`killall` may not exist**; `pkill`/`pgrep` are not interchangeable with it, and `-f` is a footgun.

## Connections

- **Lesson 15** gave processes their owners; this lesson gives them identities and messages.
- **Lesson 7** is why a background process writing to stdout makes a mess: "The best way to make sure that a background process doesn't bother you is to redirect its output." (HLW PDF p. 50).
- **Lesson 8**'s `SIGPIPE` is one of these signals in the wild.
- **Lesson 17** reads the CPU/memory columns seriously; **lesson 32** traps signals in scripts; **lesson 34** manages services, which are processes with supervision.
- **Lesson 38**'s deploy script must stop the old service with `TERM`, wait, and only then consider `-9`.

## Check yourself

1. What are the four default `ps` columns, and what does `?` in the TTY column mean?
2. What signal does ctrl-C send, and what does ctrl-Z send? Which one can a program ignore?
3. You sent `kill -TERM` and the process is still there. Give two possible reasons and the next command you would run.
4. What is a zombie, and why can you not kill it?
5. Why is `kill -9` a last resort rather than a first move?

### Answers

1. PID, TTY, TIME, CMD; `?` means the process has no controlling terminal.
2. ctrl-C sends `INT`, ctrl-Z sends `TSTP`; a program may catch or ignore either (only `KILL` and `STOP` are uncatchable).
3. It traps or ignores `TERM`, or it is stuck in uninterruptible I/O (`D`). Check `ps -o pid,stat,comm -p <pid>` for state, then decide whether `KILL` is warranted.
4. A terminated child whose exit status the parent has not collected; it holds a process-table slot, not CPU or memory, and only `wait()` (or the parent dying) removes it.
5. Because it skips the program's cleanup, can corrupt files mid-write, and is unnecessary for anything that still responds to `TERM`.

## Exercises

1. Run `ps`, `ps x`, `ps aux` and `ps -eo pid,ppid,stat,comm` and write a sentence for each explaining the scope difference.
2. Start `sleep 300 &`, then walk it through `STOP`, `CONT` and `TERM`, capturing the `STAT` column at each stage.
3. Write a script that traps `TERM` and prints a message, kill it politely, and then modify it to `trap '' TERM` and kill it with `KILL`. Explain the exit statuses.
4. Create a zombie with `fork()` (or Python's `os.fork`), observe it in `ps`, then reap it and observe it disappear. What is its PPID before and after?
5. Start three `sleep` processes and stop them all with one command. Which tool did you use, and why is `pkill -f sleep` risky while writing this exercise?

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| A process is a running program with a PID | HLW PDF p. 47 | "Recall from Chapter 1 that a process is a running program. Each process on the system has a numeric process ID (PID)." |
| Boot starts with the kernel launching init | TLC p. 100 | "When a system starts up, the kernel initiates a few of its own activities as processes and launches a program called init." |
| Services are daemons with no user interface | TLC p. 100 | "Many of these services are implemented as daemon programs, programs that just sit in the background and do their thing without having any user interface." |
| init is PID 1 | TLC p. 100 | "PIDs are assigned in ascending order, with init always getting PID 1." |
| Processes have parents and children | TLC p. 100 | "The fact that a program can launch other programs is expressed in the process scheme as a parent process producing a child process." |
| Plain `ps` shows only your terminal's processes | TLC p. 100 | "by default, ps doesn't show us very much, just the processes associated with the current terminal session" |
| TTY `?` means no controlling terminal | TLC p. 101 | "The presence of a ? in the TTY column indicates no controlling terminal." |
| `ps x` shows all of your processes | TLC p. 101 | "Adding the x option (note that there is no leading dash) tells ps to show all of our processes regardless of what terminal (if any) they are controlled by." |
| `ps ax` shows everyone's processes | HLW PDF p. 48 | "ps ax Show all processes on the system, not just the ones you own." |
| `$$` is the shell's PID | HLW PDF p. 48 | "because $$ is a shell variable that evaluates to the current shell's PID" |
| There are three ps option styles | HLW PDF p. 48 | "you can specify options in three different styles—Unix, BSD, and GNU" |
| TIME is CPU time consumed | HLW PDF p. 47 | "The amount of CPU time in minutes and seconds that the process has used so far." |
| STAT is the process state | HLW PDF p. 47 | "The process status, that is, what the process is doing and where its memory resides." |
| The state letters | TLC p. 101 | "R Running. This means the process is running or ready to run." |
| Z is an unreaped child | TLC p. 101 | "A defunct or "zombie" process. This is a child process that has terminated but has not been cleaned up by its parent." |
| BSD `ps` column meanings | TLC p. 102 | "RSS Resident set size. This is the amount of physical memory (RAM) the process is using in kilobytes." |
| top is a live view | TLC p. 102 | "To see a more dynamic view of the machine's activity, we use the top command." |
| Load average counts runnable processes | TLC p. 103 | "Load average refers to the number of processes that are waiting to run" |
| vmstat reports resource use | TLC p. 111 | "Outputs a snapshot of system resource usage including memory, swap, and disk I/O." |
| `&` puts a command in the background | HLW PDF p. 50 | "you can detach a process from the shell and put it in the "background" with the ampersand (&); this gives you the prompt back" |
| `&` prints a job number and PID | TLC p. 105 | "With this message, the shell is telling us that we have started job number 1 ([1]) and that it has PID 28236." |
| ctrl-C interrupts politely | TLC p. 105 | "pressing ctrl-C interrupts a program. This means we are politely asking the program to terminate." |
| ctrl-Z stops without killing | TLC p. 106 | "To stop a foreground process and place it in the background, press ctrl-Z." |
| Suspended jobs linger and confuse | HLW PDF pp. 49–50 | "It's common for users to press CTRL-Z instead of CTRL-c, forget about what they were running, and eventually end up with numerous suspended processes hanging around." |
| `jobs` lists stopped jobs | HLW PDF p. 50 | "To see if you've accidentally suspended any processes on your current terminal, run the jobs command." |
| kill sends signals, it does not kill | TLC p. 107 | "The kill command doesn't exactly "kill" processes; rather, it sends them signals." |
| A signal is a kernel message | HLW PDF p. 48 | "A signal is a message to a process from the kernel." |
| TERM is the default | HLW PDF p. 48 | "The default is TERM, or terminate." |
| KILL skips cleanup entirely | TLC p. 108 | "the KILL signal is never actually sent to the target program. Rather, the kernel immediately terminates the process." |
| KILL is a last resort | TLC p. 108 | "For this reason, the KILL signal should be used only as a last resort when other termination signals fail." |
| Don't kill indiscriminately | HLW PDF p. 49 | "You should not kill processes indiscriminately, especially if you don't know what they're doing." |
| STOP and CONT pause and resume | HLW PDF p. 49 | "A stopped process is still in memory, ready to pick up where it left off." |
| `kill -l` lists all signals | TLC p. 109 | "For the curious, you can display a complete list of signals with the following command" |
| Signals may be numbers or names | TLC p. 109 | "signals may be specified either by number or by name, including the name prefixed with the letters SIG" |
| Only the owner may signal a process | TLC p. 109 | "Processes, like files, have owners, and you must be the owner of a process (or the superuser) to send it signals with kill." |
| "Operation not permitted" is a foreign process | HLW PDF p. 47 | "This usually happens when you try to kill a process that you don't own." |
| killall signals by name | TLC p. 109 | "it's also possible to send signals to multiple processes matching a specified program or username by using the killall command" |
| Redirect a background process's output | HLW PDF p. 50 | "The best way to make sure that a background process doesn't bother you is to redirect its output" |
| shutdown takes an action and a delay | TLC p. 110 | "we can specify which of the actions to perform (halt, power down, or reboot) and provide a time delay to the shutdown event" |
| Shutdown is orderly | TLC p. 110 | "The process of shutting down the system involves the orderly termination of all the processes on the system" |
| Shutdown broadcasts a warning | TLC p. 110 | "a message is "broadcast" to all logged-in users warning them of the impending event" |
