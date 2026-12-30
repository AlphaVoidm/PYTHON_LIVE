# The user space start: init, units and services

Lesson 20 ended with one line of kernel log — `Run /sbin/init as init process` — and this lesson is everything after it. "The point where the kernel starts its first user-space process, init, is significant" (HLW PDF p. 148), and the reason is structural: "User space is far more modular." (HLW PDF p. 148). The kernel's boot is one fixed path written by a small group; everything from PID 1 onward is a configuration decision.

"User space starts in roughly this order" (HLW PDF p. 148):

1. init
2. Essential low-level services such as udevd and syslogd
3. Network configuration
4. Mid- and high-level services (cron, printing, and so on)
5. Login prompts, GUIs, and other high-level applications

This lesson covers stages 1–4 and the first half of 5, on a machine where the init is modern and the bus it talks over is missing.

## Three inits, and which one you have

"init" is a job title, not a program. "Its main purpose is to start and stop the essential service processes on the system, but newer versions have more responsibilities." (HLW PDF p. 149). The book profiles three implementations: System V init, Upstart, and systemd, and draws the distinction that matters:

- "systemd is goal oriented." (HLW PDF p. 149) — you name a target, systemd works out the dependencies.
- "Upstart is reactionary." (HLW PDF p. 149) — events fire, jobs run, jobs emit more events.
- Old-style SysV init runs one script at a time, which is simple to reason about and slow to boot; "systemd can also defer the start of a service until it is absolutely needed." (HLW PDF p. 149).

Legacy vocabulary: a system's "state of the machine is called its runlevel, which is denoted by a number from 0 through 6" (HLW PDF p. 150) — 0 halt, 1 single-user, 3 multi-user text, 5 graphical, 6 reboot. "But runlevels are becoming a thing of the past." (HLW PDF p. 151); systemd keeps `runlevel<N>.target` shims only for SysV compatibility.

Identifying the init is a three-question test: "If your system has /usr/lib/systemd and /etc/systemd directories, you have systemd." (HLW PDF p. 151); failing that, Upstart has `/etc/init/*.conf`, and SysV has `/etc/inittab`.

```console
$ ls -d /usr/lib/systemd /etc/systemd
/etc/systemd
/usr/lib/systemd
$ systemctl --version | head -1
systemd 252 (252.39-1~deb12u2)
$ cat /proc/1/comm
systemd
$ ls /etc/inittab /etc/init
/etc/inittab
ls: cannot access '/etc/init': No such file or directory
```

The first rule fires: systemd. But note the relic — `/etc/inittab` exists, and the second rule ("you have /etc/inittab file, you're probably running System V init") would point the wrong way. The book's tests are ordered heuristics, and this machine was provisioned by scripts that left an init tab behind: the file is not read by systemd's normal path and nothing in `dmesg` mentions it. Identification by evidence (`/proc/1/comm`, `systemctl --version`) beats identification by file presence.

## What systemd does at boot

"Let's outline what happens when systemd runs at boot time" (HLW PDF p. 152):

1. systemd loads its configuration.
2. "systemd determines its boot goal, which is usually named default.target" (HLW PDF p. 152).
3. It resolves the dependency tree of that goal.
4. It activates the dependencies and the goal.
5. After boot it reacts to events (uevents, timers, socket traffic) and activates more.

The goal is a symlink, and it is visible without any running system:

```console
$ ls -l /lib/systemd/system/default.target
lrwxrwxrwx 1 root root 16 Apr 27  2026 /lib/systemd/system/default.target -> graphical.target
```

`graphical.target` is the goal — despite six text consoles and no X server, which is a useful reminder that a target is a *labelling* of what to start, not a guarantee that every member started successfully.

## Units: everything is a unit

"One of the most interesting things about systemd is that it does not just operate processes and services; it can also mount filesystems, monitor network sockets, run timers, and more. Each type of capability is called a unit type, and each specific capability is called a unit. When you turn on a unit, you activate it." (HLW PDF p. 152).

The three boot-critical types are "Service units" (daemons), "Mount units" (filesystems) and "Target units" — "Control other units, usually by grouping them." (HLW PDF p. 152), and "The default boot goal is usually a target unit that groups together a number of service and mount units as dependencies." (HLW PDF p. 153).

How many exist here, by type:

```console
$ ls /lib/systemd/system/*.service | wc -l
110
$ ls /lib/systemd/system/*.target | wc -l
76
$ ls /lib/systemd/system/*.socket | wc -l
12
$ ls /lib/systemd/system/*.mount | wc -l
9
$ ls /lib/systemd/system/*.timer | wc -l
7
```

That is 110 possible services on a machine that runs a handful — the point Ward makes about the dependency graph: "many units don't run by default".

## A real unit file, line by line

The format is deliberately boring: "with section names in brackets ([]) and variable and value assignments (options) in each section" (HLW PDF p. 157). Here is a local unit from this machine, `/etc/systemd/system/chronyd.service`, trimmed to the lines worth discussing:

```ini
[Unit]
Description=chrony, an NTP client/server
Conflicts=openntpd.service ntp.service ntpsec.service
Wants=time-sync.target
Before=time-sync.target
After=network.target
ConditionCapability=CAP_SYS_TIME

[Service]
Type=forking
PIDFile=/run/chrony/chronyd.pid
User=_chrony
ExecStart=!/usr/sbin/chronyd $DAEMON_OPTS
# ...30 lines of sandboxing: ProtectSystem=strict, PrivateTmp=yes,
# RestrictNamespaces=yes, SystemCallFilter=~@mount @reboot @swap ...

[Install]
WantedBy=multi-user.target
```

Everything from the book is present in miniature:

- **`Conflicts=`** — "Negative dependencies. When activating a unit with a Conflict dependency, systemd automatically deactivates the dependency if it is active." (HLW PDF p. 154). Only one NTP daemon may run.
- **`Wants=`** — "Dependencies for activation only. Upon activating a unit, systemd activates the unit's Wants dependencies, but it doesn't care if those dependencies fail." (HLW PDF p. 154), and it "is especially significant because it does not propagate failures to other units" (HLW PDF p. 154). Time sync is desirable, not mandatory.
- **`Before=` / `After=`** — ordering, separate from dependency: "Before. The current unit will activate before the listed unit(s)." and "After. The current unit activates after the listed unit(s)." (HLW PDF p. 155). Dependency says *whether*, ordering says *when*.
- **`ConditionCapability=CAP_SYS_TIME`** — a condition: "If a conditional dependency in a unit is false when systemd tries to activate the unit, the unit does not activate" (HLW PDF p. 155). No capability, no chronyd, and no error either.
- **`Type=forking` + `PIDFile=`** — how systemd tracks a daemon that detaches (below).
- **`ExecStart=!`** — the leading `!` means "run this with elevated privileges despite `User=`", the standard trick for a daemon that drops its own privileges.
- **`[Install] WantedBy=`** — the *enabling* mechanism, not a runtime dependency.

Two more shapes worth having in your head. A **target** (`multi-user.target`) is almost content-free:

```ini
[Unit]
Description=Multi-User System
Requires=basic.target
Conflicts=rescue.service rescue.target
After=basic.target rescue.service rescue.target
AllowIsolate=yes
```

And a **template** uses `@` and specifiers: "Anything after the @ is called the instance" (HLW PDF p. 159), and `getty@.service` — "Getty on %I" — is instantiated once per virtual terminal. "A specifier is another variable-like feature often found in unit files." (HLW PDF p. 159).

## Enabling is not starting

The [Install] section is inert at runtime: "During normal operation, systemd ignores the [Install] section." What `systemctl enable` does is create a symlink in a `.wants` directory named after the target. Here is the mechanism, unmounted from any daemon:

```console
$ ls -l /etc/systemd/system/getty.target.wants/
lrwxrwxrwx 1 root root 34 Jun 15  2026 getty@tty1.service -> /lib/systemd/system/getty@.service
$ ls -l /etc/systemd/system/multi-user.target.wants/
lrwxrwxrwx 1 root root 39 Jun 15  2026 chrony-wait.service -> /lib/systemd/system/chrony-wait.service
lrwxrwxrwx 1 root root 33 Jan  1  1970 chrony.service -> etc/systemd/system/chrony.service
lrwxrwxrwx 1 root root 40 Jun 10  2026 e2scrub_reap.service -> /lib/systemd/system/e2scrub_reap.service
lrwxrwxrwx 1 root root 31 Jan  1  1970 envd.service -> etc/systemd/system/envd.service
```

"Enabling a unit is different from activating a unit." (HLW PDF p. 159): the symlink is a permanent statement about the *next* boot; `systemctl start` is about now. And a `.wants` directory can also exist in the unit directory itself — `/lib/systemd/system/getty.target.wants/getty-static.service` is one, shipped by the distribution.

Look closely at the third line of that listing, because it is a real bug in a stock image:

```console
$ readlink -f /etc/systemd/system/multi-user.target.wants/chrony.service
$ test -e /etc/systemd/system/multi-user.target.wants/chrony.service && echo present || echo missing
missing
```

The symlink's target is the relative path `etc/systemd/system/chrony.service` — missing its leading slash — so from inside `multi-user.target.wants/` it points nowhere, and `/etc/systemd/system/chrony.service` does not exist either (the file is `chronyd.service`). A dangling enable link like this costs nothing at boot (systemd logs `not-found` and moves on) but it means *the unit you thought was enabled is not*. It is also the clearest possible argument for `systemctl is-enabled` over reading directories by eye — a tool that, on this machine, cannot run at all:

```console
$ systemctl is-enabled chronyd.service
Failed to connect to bus: No such file or directory
```

## Why `systemctl` does not work here, and what does

Every `systemctl` verb that touches state goes through D-Bus to PID 1. This machine has systemd as PID 1 but **no D-Bus**: `/run/dbus` does not exist, and neither `dbus-daemon` nor `dbus-broker` is installed. Hence:

```console
$ systemctl --version | head -1
systemd 252 (252.39-1~deb12u2)
$ systemctl status
Failed to connect to bus: No such file or directory
$ systemctl list-units
Failed to connect to bus: No such file or directory
$ systemctl get-default
Failed to connect to bus: No such file or directory
$ systemctl cat chronyd.service
Failed to connect to bus: No such file or directory
```

`--version` works because it is a local `execve`; everything else is a conversation. On a normal desktop the same commands return unit lists, status blocks with the cgroup tree and the last journal lines, and `systemctl show -p UnitPath` prints the search path. Here, the offline equivalents are the files themselves: `cat` the unit, `readlink` the `.wants` links, and read `/lib/systemd/system/default.target`. That is genuinely all `is-enabled` is doing.

One offline tool does work, and it is a good one:

```console
$ systemd-analyze verify /etc/systemd/system/chronyd.service
chrony.service: Command 'man chronyd(8)' failed with code 1
chrony.service: Command 'man chronyc(1)' failed with code 1
chrony.service: Command 'man chrony.conf(5)' failed with code 1
```

It parsed the unit, resolved what it could, and complained only about `Documentation=` lines it tried to open with `man` (also not installed — lesson 1). No syntax errors, no missing executables. `systemd-analyze verify` is the one systemd tool you can run on a broken or foreign system with confidence, which makes it the right first command when a unit "does not start" and you cannot log in.

## Tracking the processes a unit starts

"systemd uses control groups (cgroups), an optional Linux kernel feature that allows for finer tracking of a process hierarchy." (HLW PDF p. 163). A service that forks twice is still one cgroup, so systemd knows what "stop" means without guessing. The unit says how the service starts, via `Type=`:

- `Type=simple` — the process does not fork; it *is* the service.
- "Type=forking The service forks, and systemd expects the original service process to terminate." — what chronyd does, with `PIDFile=` naming where the real PID landed.
- `Type=notify` / `Type=dbus` — the service announces readiness itself.
- `Type=oneshot` — the process exits when done, and "you will almost certainly need to add a RemainAfterExit=yes option so that systemd will still regard the service as active even after its processes terminate." (HLW PDF p. 164).
- "Type=idle. This simply instructs systemd not to start the service until there are no active jobs." (HLW PDF p. 164).

This machine's `getty-static.service` is a textbook `oneshot`, and it explains something you can see in `ps`:

```ini
[Unit]
Description=getty on tty2-tty6 if dbus and logind are not available
ConditionPathExists=/dev/tty0
ConditionPathExists=!/usr/bin/dbus-daemon
ConditionPathExists=!/usr/bin/dbus-broker
[Service]
Type=oneshot
ExecStart=systemctl --no-block start getty@tty2.service getty@tty3.service getty@tty4.service getty@tty5.service getty@tty6.service
RemainAfterExit=true
```

Read the conditions: start these gettys **only if** `/dev/tty0` exists and there is **no** D-Bus daemon (`!` negates). On this machine that premise is true — no `dbus-daemon`, no `dbus-broker` — so the oneshot ran, started five more getty instances, and `RemainAfterExit=true` keeps the unit "active" although its process is long gone. Here is the result:

```console
$ ps ao pid,ppid,args | grep agetty | grep -v grep
    327       1 /sbin/agetty -o -p -- \u --noclear - linux
    329       1 /sbin/agetty -o -p -- \u --noclear - linux
    330       1 /sbin/agetty -o -p -- \u --noclear - linux
    331       1 /sbin/agetty -o -p -- \u --noclear - linux
    332       1 /sbin/agetty -o -p -- \u --noclear - linux
    348       1 /sbin/agetty -o -p -- \u --noclear - linux
```

Six gettys, every one with **PPID 1** — the direct proof that systemd starts services itself rather than through scripts, which is the whole difference from "traditional init systems, [where] service daemons are expected to start themselves from scripts" (HLW PDF p. 150). And the command line you see is exactly the `ExecStart=` of `getty@.service` with `%I` expanded. `ps` is a `systemctl status` substitute on this machine, and not a bad one.

## On-demand activation

The most systemd-specific idea is that a unit can wait until something *uses* it. You describe the resource as its own unit — a socket, a path, a device — and "systemd monitors the resource" (HLW PDF p. 165); on first access it blocks the client, starts the service, and hands the resource over. The book's example is an echo service:

```ini
# echo.socket
[Unit]
Description=echo socket
[Socket]
ListenStream=22222
Accept=yes
```

```ini
# echo@.service
[Unit]
Description=echo service
[Service]
ExecStart=-/bin/cat
StandardInput=socket
```

"The link is done by naming convention" — `echo.socket` starts `echo@.service` because the prefixes match — and `Accept=yes` means systemd accepts each connection itself and spawns an instance per client, which is why the service unit has an `@`. This cannot be demonstrated here (no bus, no `systemctl start`), but the same effect is trivially observable in a running desktop system: `systemctl list-units --type=socket` shows several active sockets whose services are `inactive (dead)` until something connects.

## Upstart and System V, briefly

Neither is on this machine (`/etc/init` absent; `/etc/inittab` present but orphaned), so both are book material, kept short:

- **Upstart.** "The Upstart version of init revolves around jobs and events." (HLW PDF p. 171). A job file says `start on virtual-filesystems` and `stop on runlevel [06]`; the boot is a cascade of events. Powerful, but the ordering lives in event names, which is why it lost to systemd's declarative dependencies.
- **System V.** `/etc/inittab` names runlevels and the scripts to run in each, `/etc/rc<N>.d/` holds symlinks to `/etc/init.d/` scripts, and the "link farm" decides order by numbering (`S20foo`, `K80bar`). Two surviving commands: `telinit` — "To control System V init, use telinit." (HLW PDF p. 189) — and `run-parts`, which "exists solely to run the programs in a given directory" (HLW PDF p. 189). systemd still supports these scripts through `runlevel<N>.target` ("systemd activates runlevel<N>.target, where N is the runlevel" — HLW PDF p. 170), but serially, and without much benefit.

## Shutting down

"The proper way to shut down a Linux machine is to use the shutdown command." (HLW PDF p. 189) — `shutdown -h now`, `-r now`, or `-r +10` for a delay. "The shutdown process takes several seconds. You should never reset or power off a machine during this stage." (HLW PDF p. 190). With a delay, "shutdown notifies anyone logged on that the machine is going down, but it does little real work" (HLW PDF p. 190) — it writes `/etc/nologin` to keep new logins out and waits.

The sequence itself is lesson 16's signal story at system scale (HLW PDF p. 190):

1. "init asks every process to shut down cleanly."
2. If a process ignores that, init kills it, "first trying a TERM signal".
3. If TERM fails, "init uses the KILL signal on any stragglers".
4. System files are locked into place.
5. All filesystems except root are unmounted.
6. Root is remounted read-only.
7. Buffered data is flushed with `sync`.
8. The kernel is told to reboot or stop.

Steps 2–3 are `TERM` then `KILL` — the exact escalation from lesson 16, now performed by PID 1 — and step 7 is lesson 19's page cache being made durable. `halt`, `poweroff` and `reboot` are thin wrappers around this; `-f` forces it and skips steps 1–7, which is the "disorderly shutdown" that lesson 19's `fsck` exists to clean up after.

Not demonstrated here, for the obvious reason: this machine serves the page you are reading.

## initramfs, and the emergency path

Lesson 20 mentioned the initial RAM filesystem; this chapter explains it. "Think of this as a little user-space wedge that goes in front of the normal user mode start." (HLW PDF p. 191). The need: "in order to mount its root file-system, it needs driver support for the underlying storage mechanism" (HLW PDF p. 191), those drivers are often loadable modules, and modules are files on a filesystem the kernel cannot mount yet. So an archive of modules plus a tiny init is loaded with the kernel; that init loads the driver, mounts the real root, and hands over.

It is optional: "if your kernel has all the drivers it needs to mount your root filesystem, you can omit the initial RAM filesystem in your boot loader configuration" (HLW PDF p. 192), which saves a second or two. This machine is the extreme case of that: no `/boot`, no initrd, and a `virtio_blk` driver built into the kernel — the wedge was never needed.

**Single-user mode** is the other way to a shell: "The idea is that the system quickly boots to a root shell instead of going through the whole mess of services." (HLW PDF p. 193). SysV calls it runlevel 1; with GRUB you append `-s` to the kernel parameters (lesson 20's `init=` parameter is the modern variant). But "live images are nearly always considered preferable" (HLW PDF p. 193), because single-user mode has no network, no GUI, and possibly no working terminal — and lesson 15's password check still applies.

## getty and login

"getty is a program that attaches to terminals and displays a login prompt." (HLW PDF p. 203). The six processes above are that program:

```console
$ ps -o pid,ppid,user,tty,stat,args -p 327
    PID    PPID USER     TT       STAT COMMAND
    327       1 root     tty1     Ss+  /sbin/agetty -o -p -- \u --noclear - linux
$ ls -l /dev/tty1
crw------- 1 root root 4, 1 Jun 15  2026 /dev/tty1
```

`Ss+` is lesson 16's STAT: a session leader in the foreground of its terminal. `/dev/tty1` is lesson 18's device node, major 4 minor 1 — `TTYPath=/dev/%I` from the unit file with `%I` = `tty1`. When you type a name, `agetty` execs `login`, which consults `/etc/passwd` and `/etc/shadow` (lesson 15) and starts your shell. "Virtual terminals ignore the baud rate" (HLW PDF p. 203); the `38400` in the book's example is a serial-era relic kept for compatibility.

One wrinkle worth naming: this machine has six gettys and no D-Bus, which is precisely the condition `getty-static.service` was written for — a distribution's workaround for systems where `logind` will not be there to manage sessions. That is what systemd units look like in the wild: small, conditional, and full of local history.

## What a service actually is

The rest of the book's Part 10 starts here, and the definition is refreshingly concrete: "A server program can listen to a port on its own or through a secondary server." (HLW PDF p. 298). A real one, started by hand in five seconds:

```console
$ python3 -m http.server 8080 --bind 127.0.0.1 &
server pid=168895
$ ss -ltnp | grep 8080
LISTEN 0      5          127.0.0.1:8080       0.0.0.0:*    users:(("python3",pid=168895,fd=3))
$ ps -o pid,ppid,stat,args -p 168895
    PID    PPID STAT COMMAND
 168895  168890 S    python3 -m http.server 8080 --bind 127.0.0.1
```

`ss` shows the listening socket, the bound address, and — via `/proc` (lesson 17) — the PID and file descriptor behind it. This is the same information `systemctl status` gives for a service unit, assembled by hand.

Talking to it is the book's telnet exercise, with `nc` standing in for the missing `telnet`:

```console
$ printf 'GET / HTTP/1.0\r\n\r\n' | nc -w 2 127.0.0.1 8080 | head -8
HTTP/1.0 200 OK
Server: SimpleHTTP/0.6 Python/3.11.2
Date: Wed, 30 Dec 2026 20:09:25 GMT
Content-type: text/html
Content-Length: 30
Last-Modified: Wed, 30 Dec 2026 20:09:23 GMT

<h1>hello from a service</h1>
```

"the remote host has a web server process listening on TCP port 80" (HLW PDF p. 299) and "telnet was the client that initiated the connection" (HLW PDF p. 299) — same two facts, on port 8080. `curl --trace-ascii` shows the same exchange from the client's side, in the book's exact format:

```console
$ curl -s --trace-ascii trace.txt http://127.0.0.1:8080/ >/dev/null; head -8 trace.txt
== Info:   Trying 127.0.0.1:8080...
== Info: Connected to 127.0.0.1 (127.0.0.1) port 8080 (#0)
=> Send header, 78 bytes (0x4e)
0000: GET / HTTP/1.1
0010: Host: 127.0.0.1:8080
0026: User-Agent: curl/7.88.1
003f: Accept: */*
```

"The first line here is curl debugging output telling you what it will do next." (HLW PDF p. 300) — "Trying…", "Connected…" are transport-layer events; the `GET` line is the application layer starting. `telnet does not work with UDP or any transport layer other than TCP." (HLW PDF p. 299), and `nc` is the general-purpose replacement.

After `kill $srv`, `ss -ltn` still showed a `LISTEN` on `169.254.0.21:8080` with no owning process: that is this sandbox's port-forwarder, holding the port so it can proxy a browser to a server that may or may not be running. A useful reminder that "who is listening" can have an answer outside your own process table — and a preview of the networking lessons.

## Why it works

The kernel's only obligation to user space is to `execve` PID 1. Everything after that is a program deciding what else to run, and systemd's version of that decision is a graph: units are nodes, `Requires=`/`Wants=` are edges, `Before=`/`After=` order them, and `Condition*=` prune them. Because the graph is data rather than code, it can be resolved in parallel, inspected offline (as this lesson did), and extended by dropping a file in `/etc/systemd/system`.

`enable` is a symlink and `start` is a D-Bus message. That asymmetry is why a machine can look "configured" and behave differently — the symlink only matters at the next boot, and only if it is not dangling.

A unit's `ExecStart=` *is* a process, visible in `ps` with `PPID 1`. That single fact collapses most of the mystery: services are ordinary processes (lesson 16) started by an ordinary parent, tracked in cgroups so that even a double-forked daemon cannot escape.

## When to use what

- "What runs here?" → `systemctl list-units` (or `ps ao pid,ppid,args` when there is no bus).
- "Is it enabled for boot?" → `systemctl is-enabled`, or `readlink` the `.wants` symlink.
- "Why didn't it start?" → `systemctl status`, then `systemd-analyze verify`, then the conditions in the unit file.
- "Make it permanent?" → `/etc/systemd/system/*.service` + `systemctl enable --now`.
- "Reload after editing?" → `systemctl daemon-reload`, then `restart`.
- "Follow its output?" → `journalctl -u unit -f` (bus-dependent; `ps` and the unit file are the fallback).
- "Shut down safely?" → `shutdown -h now`, never `-f` unless the alternative is worse.

## Limits and failure modes

- **A unit that is enabled is not necessarily running**, and one that is running is not necessarily enabled.
- **Dangling enable symlinks fail silently**, as `chrony.service` here does.
- **Without D-Bus, `systemctl` cannot do anything but print its version** — a real failure mode on minimal containers, and the reason tooling must not assume it works.
- **`Type=` misdeclared** makes systemd think a service is ready too early (`forking` without `PIDFile=`) or never (`simple` for a daemonising program).
- **Conditions are silent**: a false `ConditionPathExists=` means "skipped", not "failed", and `systemctl status` would say `inactive (dead)` with no error.
- **Templates need instances**; `systemctl start getty@.service` is wrong, `getty@tty1.service` is right.
- **Targets are labels, not guarantees** — `graphical.target` here with no X server.
- **Shutdown is a countdown**: interrupting it leaves a filesystem for `fsck` (lesson 19).
- **A listening port is not a service unit**: manually started servers vanish on reboot and are invisible to `systemctl`, which is why deployments use units (lesson 38) and not `nohup`.

## Connections

- **Lesson 16** gave processes and signals: shutdown is TERM-then-KILL at system scale, and every unit's `ExecStart=` is a real process with `PPID 1`.
- **Lesson 15**'s `/etc/passwd` and `/etc/shadow` are what `login` reads after `getty`.
- **Lesson 18**'s `/dev/tty1` is `TTYPath=/dev/%I`; **lesson 19**'s `fsck` is why shutdown is orderly and root remounts read-only.
- **Lesson 17**'s `/proc` is how `ss` found the PID behind a socket.
- **Lesson 20** ended at `Run /sbin/init as init process`; this lesson is what that process did next.
- **Lesson 22** goes into the network services this lesson only peeked at; **lesson 34** (deployment) will turn a hand-started server into a unit.

## Check yourself

1. You have `/usr/lib/systemd`, `/etc/systemd` **and** `/etc/inittab`. Which init are you running, and how do you prove it?
2. What is the difference between `systemctl enable` and `systemctl start`?
3. Your unit is "enabled" but never runs at boot. Give three causes visible in the files alone.
4. Why does `systemctl` print "Failed to connect to bus" on this machine, and which systemd tool still works?
5. Six `agetty` processes have PPID 1. What does that tell you about how systemd starts services?
6. What is `Type=oneshot` + `RemainAfterExit=yes` for? Name a real unit here that uses it.

### Answers

1. systemd — `/proc/1/comm` says `systemd`, `systemctl --version` reports 252, and `/etc/init` is absent. The `/etc/inittab` is an unread relic from the image's provisioning; the book's tests are ordered heuristics.
2. `enable` writes a symlink in a `.wants` directory and changes the *next* boot; `start` asks the running systemd to activate the unit now. Doing both is `--now`.
3. A dangling `.wants` symlink (wrong target, as with `chrony.service`); a false `Condition*=` line; and a missing `[Install]` section, so `enable` never created a link at all. Also possible: the unit is only reachable from a target that is not the default goal.
4. Every state query is a D-Bus call, and this machine has no `dbus-daemon`, no `dbus-broker`, and no `/run/dbus`. `systemd-analyze verify` still works because it only parses files.
5. That systemd itself forked them — services are direct children of PID 1, not of an init script, which is the "service daemons start themselves from scripts" problem solved.
6. A service whose process finishes (a setup task) but which should remain "active" so nothing else re-runs it or so dependents can see it as satisfied; `getty-static.service` on this machine is exactly that.

## Exercises

1. Identify the init on any three machines you can reach, using `/proc/1/comm`, the directory test, and `systemctl --version`. Where do they disagree, and which evidence do you trust?
2. Read `/lib/systemd/system/default.target` with `readlink` and trace one level: what does your `graphical.target` (or `multi-user.target`) `Requires=` and `Wants=`?
3. Find a unit file with `[Install]` and reproduce the symlink that `enable` would create — by hand, in a scratch directory. What would a *dangling* one look like?
4. Compare `Type=simple`, `forking` and `idle` in three units on your system. For each, what would `ps` show at the moment the service is "ready"?
5. Explain `getty-static.service` line by line, including why it exists only when D-Bus is absent.
6. Start `python3 -m http.server` on a free port, find it with `ss -ltnp`, talk to it with `nc`, and then explain why killing it does not necessarily remove the port from `ss`.
7. Write the shutdown sequence from memory, then check which steps would be skipped by `shutdown -h -f now`.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| init is where user space begins | HLW PDF p. 148 | "The point where the kernel starts its first user-space process, init, is significant" |
| User space is modular | HLW PDF p. 148 | "User space is far more modular." |
| The startup order | HLW PDF p. 148 | "User space starts in roughly this order" |
| init's job | HLW PDF p. 149 | "Its main purpose is to start and stop the essential service processes on the system, but newer versions have more responsibilities." |
| systemd is goal oriented | HLW PDF p. 149 | "systemd is goal oriented." |
| Upstart is reactionary | HLW PDF p. 149 | "Upstart is reactionary." |
| Deferred starts | HLW PDF p. 149 | "systemd can also defer the start of a service until it is absolutely needed." |
| Daemons used to self-start | HLW PDF p. 150 | "In traditional init systems, service daemons are expected to start themselves from scripts." |
| Runlevels are 0–6 | HLW PDF p. 150 | "this state of the machine is called its runlevel, which is denoted by a number from 0 through 6" |
| Runlevels are legacy | HLW PDF p. 151 | "But runlevels are becoming a thing of the past." |
| The systemd identification test | HLW PDF p. 151 | "If your system has /usr/lib/systemd and /etc/systemd directories, you have systemd." |
| The boot goal | HLW PDF p. 152 | "systemd determines its boot goal, which is usually named default.target" |
| Activating a unit | HLW PDF p. 152 | "When you turn on a unit, you activate it." |
| Service units | HLW PDF p. 152 | "Service units. Control the traditional service daemons on a Unix system." |
| Target units | HLW PDF p. 152 | "Target units. Control other units, usually by grouping them." |
| The goal is a grouping | HLW PDF p. 153 | "The default boot goal is usually a target unit that groups together a number of service and mount units as dependencies." |
| Few units run by default | HLW PDF p. 153 | "many units don't run by default" |
| Requires | HLW PDF p. 154 | "Strict dependencies." |
| Wants | HLW PDF p. 154 | "Dependencies for activation only. Upon activating a unit, systemd activates the unit's Wants dependencies, but it doesn't care if those dependencies fail." |
| Requisite | HLW PDF p. 154 | "Units that must already be active." |
| Conflicts | HLW PDF p. 154 | "Negative dependencies. When activating a unit with a Conflict dependency, systemd automatically deactivates the dependency if it is active." |
| Wants does not propagate failure | HLW PDF p. 154 | "is especially significant because it does not propagate failures to other units" |
| Before | HLW PDF p. 155 | "Before. The current unit will activate before the listed unit(s)." |
| After | HLW PDF p. 155 | "After. The current unit activates after the listed unit(s)." |
| Conditions skip units | HLW PDF p. 155 | "If a conditional dependency in a unit is false when systemd tries to activate the unit, the unit does not activate" |
| Two config directories | HLW PDF p. 156 | "there are two main directories for systemd configuration" |
| Don't edit the vendor directory | HLW PDF p. 156 | "Avoid making changes to the system unit directory because your distribution will maintain it for you." |
| Prefer /etc | HLW PDF p. 156 | "always change /etc" |
| Unit file format | HLW PDF p. 157 | "with section names in brackets ([]) and variable and value assignments (options) in each section" |
| Install is ignored at runtime | HLW PDF p. 158 | "During normal operation, systemd ignores the [Install] section." |
| Enable reads Install | HLW PDF p. 158 | "When you enable a unit, systemd reads the [Install] section" |
| Enable is not activate | HLW PDF p. 159 | "Enabling a unit is different from activating a unit." |
| Specifiers | HLW PDF p. 159 | "A specifier is another variable-like feature often found in unit files." |
| Instances | HLW PDF p. 159 | "Anything after the @ is called the instance" |
| systemctl's role | HLW PDF p. 159 | "allows you to activate and deactivate services, list status, reload the configuration, and much more" |
| status is the useful verb | HLW PDF p. 160 | "A particularly useful systemctl operation is getting the status of a unit." |
| Reloading configuration | HLW PDF p. 161 | "you can tell systemd to reload the file in one of two ways" |
| Jobs | HLW PDF p. 161 | "Requests to activate, reactivate, and restart units are known as jobs in systemd" |
| Where to put your units | HLW PDF p. 162 | "You should normally put your own unit files in the system configuration directory /etc/systemd/system" |
| cgroups track services | HLW PDF p. 163 | "systemd uses control groups (cgroups), an optional Linux kernel feature that allows for finer tracking of a process hierarchy." |
| Type=forking | HLW PDF p. 164 | "Type=forking The service forks, and systemd expects the original service process to terminate." |
| oneshot needs RemainAfterExit | HLW PDF p. 164 | "you will almost certainly need to add a RemainAfterExit=yes option so that systemd will still regard the service as active even after its processes terminate" |
| Type=idle | HLW PDF p. 164 | "Type=idle. This simply instructs systemd not to start the service until there are no active jobs." |
| systemd watches the resource | HLW PDF p. 165 | "systemd monitors the resource" |
| Socket naming convention | HLW PDF p. 168 | "The link is done by naming convention" |
| Accept=yes | HLW PDF p. 169 | "That option instructs systemd not only to listen on the port, but also to accept incoming connections" |
| SysV compatibility targets | HLW PDF p. 170 | "systemd activates runlevel<N>.target, where N is the runlevel" |
| Upstart is jobs and events | HLW PDF p. 171 | "The Upstart version of init revolves around jobs and events." |
| run-parts | HLW PDF p. 189 | "it exists solely to run the programs in a given directory" |
| telinit | HLW PDF p. 189 | "To control System V init, use telinit." |
| Shutdown is the right way | HLW PDF p. 189 | "The proper way to shut down a Linux machine is to use the shutdown command." |
| Don't interrupt shutdown | HLW PDF p. 190 | "The shutdown process takes several seconds. You should never reset or power off a machine during this stage." |
| A delayed shutdown mostly waits | HLW PDF p. 190 | "shutdown notifies anyone logged on that the machine is going down, but it does little real work" |
| Shutdown asks first | HLW PDF p. 190 | "init asks every process to shut down cleanly." |
| Then TERM | HLW PDF p. 190 | "first trying a TERM signal" |
| Then KILL | HLW PDF p. 190 | "init uses the KILL signal on any stragglers" |
| initramfs is a wedge | HLW PDF p. 191 | "Think of this as a little user-space wedge that goes in front of the normal user mode start." |
| Root needs a driver | HLW PDF p. 191 | "in order to mount its root file-system, it needs driver support for the underlying storage mechanism" |
| initramfs can be skipped | HLW PDF p. 192 | "if your kernel has all the drivers it needs to mount your root filesystem, you can omit the initial RAM filesystem in your boot loader configuration" |
| Single-user mode is minimal | HLW PDF p. 193 | "The idea is that the system quickly boots to a root shell instead of going through the whole mess of services." |
| Live images win | HLW PDF p. 193 | "live images are nearly always considered preferable" |
| getty shows a login prompt | HLW PDF p. 203 | "getty is a program that attaches to terminals and displays a login prompt." |
| Baud rates are relics | HLW PDF p. 203 | "Virtual terminals ignore the baud rate" |
| Servers listen on ports | HLW PDF p. 298 | "A server program can listen to a port on its own or through a secondary server." |
| A listener is running | HLW PDF p. 299 | "the remote host has a web server process listening on TCP port 80" |
| The client initiates | HLW PDF p. 299 | "telnet was the client that initiated the connection" |
| telnet is TCP-only | HLW PDF p. 299 | "telnet does not work with UDP or any transport layer other than TCP." |
| curl's first lines are local | HLW PDF p. 300 | "The first line here is curl debugging output telling you what it will do next." |
| init runs the services | TLC p. 100 | "When a system starts up, the kernel initiates a few of its own activities as processes and launches a program called init." |
