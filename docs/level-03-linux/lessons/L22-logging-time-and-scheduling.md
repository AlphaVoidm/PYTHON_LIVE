# Logging, time and scheduled tasks

Three subjects that look unrelated and are not: a system that cannot tell you what happened cannot be repaired, a system that cannot tell *when* things happened cannot be debugged, and a system that only does what a human typed is not a system. This lesson is `syslog` versus `journald`, time zones and NTP, and cron versus systemd timers — and this machine is missing half of each pair, which makes the comparison unusually clear.

## Where configuration lives

"Most system configuration files on a Linux system are found in /etc." (HLW PDF p. 195). But `/etc` is no longer a flat pile of files:

```console
$ ls -F /etc | wc -l
126
$ ls -F /etc | grep -c '/$'
56
```

Fifty-six directories out of 126 entries. The book's claim that "most of the items there are now subdirectories" (HLW PDF p. 195) is *not* true on this image — 70 plain files survive — so treat it as a trend rather than a rule. The reason for the trend is stated well: "you can now place customizations in separate files in the configuration subdirectories" (HLW PDF p. 195), which is lesson 21's `/etc/systemd/system` versus `/usr/lib/systemd/system` split, and lesson 20's `/etc/grub.d`.

And "The basic guideline is that customizable configurations for a single machine" (HLW PDF p. 195) belong in `/etc`, while vendor defaults belong elsewhere. `/etc/chrony.conf` here is exactly one line — `include /etc/chrony/chrony.conf` — a pointer into a vendor-provided directory structure, which is the same pattern again.

## Logging: the two systems

"Most system programs write their diagnostic output to the syslog service." (HLW PDF p. 195), and the traditional daemon "funnels the output to a file, the screen, users, or some combination of these, or just ignores it" (HLW PDF p. 196). "Most Linux distributions run a new version of syslogd called rsyslogd that does much more than simply write log messages to files." (HLW PDF p. 196).

**rsyslog does not exist on this machine.** No `rsyslogd`, no `/etc/rsyslog.conf`, no `/etc/rsyslog.d`, no `/var/log/syslog` or `/var/log/messages` or `/var/log/kern.log` (lesson 20 found the same gap from the kernel side). What exists instead is systemd's journal:

```console
$ ps -eo pid,comm | grep journal
    284 systemd-journal
$ ls -l /var/log/journal/*/
-rw-r-----+ 1 root systemd-journal 1048576 Dec 30 20:19 system.journal
-rw-r-----+ 1 root systemd-journal 1048576 Jun 15  2026 system@0006544dc1d55cc5-78abe26d9444d7c0.journal~
-rw-r-----+ 1 root systemd-journal  306136 Dec 27 13:22 system@7de034e65b13425a97edbd7c0fcacdce-0000000000000001e7-0006544dc1d5117d.journal
$ journalctl --disk-usage
Archived and active journals take up 1.0M in the file system.
```

`systemd-journal` is `systemd-journald` truncated to 15 characters in `comm` — lesson 16's truncation, and the reason `grep journald` finds nothing. The active file is capped at 1 MiB, and files ending in `~` are archived (rotated) journals; their names encode the machine ID, a sequence number and the boot ID, which is how `journalctl -b` can reconstruct one boot out of a merged stream.

"The only way to know for sure which ones belong to rsyslogd is to look at its configuration file." (HLW PDF p. 196) — with no rsyslog, the equivalent question is "what is in the journal, and how do I filter it". The answer starts with writing a message:

```console
$ logger -p daemon.info "lesson21 test message: something bad just happened"
$ journalctl -q -n 1
Dec 30 20:19:46 e2b.local user[169637]: lesson21 test message: something bad just happened
```

"One of the easiest ways to test the system logger is to send a log message manually with the logger command" (HLW PDF p. 198) — and `-p daemon.info` is the book's `facility.priority` syntax. "The facility is a general category of message." (HLW PDF p. 197), and "The order of priorities from lowest to highest is debug, info, notice, warning, err, crit, alert, or emerg." (HLW PDF p. 197). Note how the priority is inclusive: "When you put a specific priority in a selector, rsyslogd sends messages with that priority and all higher priorities to the destination on that line." (HLW PDF p. 197) — which is what makes `-p err` below show errors *and worse*.

The journal keeps the same metadata as structured fields rather than as text:

```console
$ journalctl -q -n 1 -o verbose
Wed 2026-12-30 20:19:46.310870 UTC [s=81c07399c4ff4486816f58e22069191c;i=857;b=7b0855bcf0a84d24b70a1151226e8045;…]
    _TRANSPORT=syslog
    _UID=1001
    _BOOT_ID=7b0855bcf0a84d24b70a1151226e8045
    _HOSTNAME=e2b.local
    PRIORITY=6
    SYSLOG_FACILITY=3
    SYSLOG_IDENTIFIER=user
    MESSAGE=lesson21 test message: something bad just happened
    _PID=169637
    _COMM=logger
```

`PRIORITY=6` is `info`, `SYSLOG_FACILITY=3` is `daemon` — the selector from the book, preserved as integers. `SYSLOG_IDENTIFIER=user` is the syslog *tag* (logger defaults it to the login name), while `_COMM=logger` is the process's actual name; when a service logs, the identifier is usually the service name, which is how `journalctl -u` can filter by unit. The `_BOOT_ID` and `_PID` are fields rsyslog never had, and they are what make "show me this boot's errors" possible:

```console
$ journalctl -q -p err -n 3
Dec 30 13:32:28 e2b.local git-daemon[136132]: '/tmp/vc/proto/srv/project.git': repository not exported.
$ journalctl -q --since "1 hour ago" | tail -2
Dec 30 20:19:46 e2b.local user[169637]: lesson21 test message: something bad just happened
```

`-p err`, `--since`, `-b`, `-u unit`, `-f` to follow, `-o json`/`verbose` to see fields: the journal's query language replaces rsyslog's routing rules, and the price is that there is no plain-text file to `grep` when the daemon is down.

One limit worth knowing, and it bit this lesson: this user cannot read most of the journal.

```console
$ journalctl -b -q -k | wc -l
0
```

`journalctl` prints a hint that "Users in groups 'adm', 'systemd-journal' can see all messages" and then shows only the caller's own records. Lesson 20 saw the same restriction from the kernel side. Traditional syslog solved this with group-readable files (`$FileGroup adm`, `$FileCreateMode 0640`); the journal solves it with ACLs on the file (`+` in `ls -l`) plus the journal group. Either way: **logging is an access-control problem, not just a storage problem.**

### Rotation and disk

"Most distributions automatically trim the files in /var/log with automatic invocations of logrotate or a similar utility" (HLW PDF p. 198). `logrotate` is not installed here; the journal rotates itself, capping the active file and archiving older ones, with `SystemMaxUse=` and `journalctl --vacuum-size=` as the knobs. The failure mode is the same in both worlds, and it is the book's: "when log files fill their disk partitions" (HLW PDF p. 198). Lesson 19's `df -h` is the tool you will reach for; lesson 19's deleted-but-open problem is exactly what a rotated log held open by a process looks like.

## Time

"Unix machines depend on accurate timekeeping." (HLW PDF p. 204) — and the kernel's clock is not a nice date, it is a counter: it "represents the current time as the number of seconds since 12:00 midnight on January 1, 1970, UTC" (HLW PDF p. 205).

```console
$ date
Wed Dec 30 20:19:49 UTC 2026
$ date +%s
1798661989
```

That number is what every timestamp in this course — `dmesg`'s `[0.345290]`, `stat`'s mtimes, the journal's cursors — is ultimately derived from. The human form is a user-space conversion: "The local time zone is controlled by the file /etc/localtime." (HLW PDF p. 205).

```console
$ ls -l /etc/localtime
lrwxrwxrwx 1 root root 27 Jun 10  2026 /etc/localtime -> /usr/share/zoneinfo/Etc/UTC
$ ls /usr/share/zoneinfo | wc -l
71
$ TZ=America/New_York date
Wed Dec 30 15:19:49 EST 2026
$ TZ=Asia/Tokyo date
Thu Dec 31 05:19:49 JST 2026
```

"To use a time zone other than the system default for just one shell session, set the TZ environment variable" (HLW PDF p. 205) — and the two lines above are the same instant (20:19:49 UTC) rendered as EST (−5) and JST (+9), with Tokyo already on the next day. `TZ=... command` scopes it to one command, and it is the only reliable way to test time-zone-sensitive code on a machine whose system zone you do not want to change.

`timedatectl` would normally be the tool for all of this, and it fails like every other systemd client here:

```console
$ timedatectl
Failed to connect to bus: No such file or directory
```

The `date`/`/etc/localtime`/`TZ` facts are the fallback, and they are the layer `timedatectl` writes to.

### Network time, with a surprise

The right way to keep time is not to set it: "you can run a Network Time Protocol (NTP) daemon to maintain the time using a remote server" (HLW PDF p. 205). "If your machine doesn't have a permanent Internet connection, you can use a daemon like chronyd to maintain the time during disconnections" (HLW PDF p. 206) — and chrony is what is running here:

```console
$ ps -eo pid,comm | grep chrony
    320 chronyd
    322 chronyd
$ chronyc tracking
Reference ID    : 50484330 (PHC0)
Stratum         : 1
Ref time (UTC)  : Wed Dec 30 20:19:49 2026
$ chronyc sources
MS Name/IP address         Stratum Poll Reach LastRx Last sample
===============================================================================
#* PHC0                          0   2   377     2     -4ns[   -9ns] +/-   27ns
```

`chronyc` works because it talks to `chronyd` over chrony's own socket, not D-Bus — the one daemon in this lesson that answers questions. Read the source name: **PHC0**, a *PTP hardware clock*, stratum 0/1, synced to within tens of nanoseconds. This virtual machine is taking its time from the hypervisor's clock rather than from an NTP server on the internet, which is both a reminder that "NTP" is a protocol family and an illustration of why a VM's clock can jump when the host does.

The hardware clock commands (`hwclock --hctosys --utc`, `hwclock --systohc --utc`) are absent, along with any RTC: a container has no battery-backed clock to synchronise, so "Keep your hardware clock in Universal Coordinated Time (UTC) in order to avoid any trouble with time zone or daylight savings time corrections." (HLW PDF p. 204) is advice for physical machines.

## Scheduling: cron

"The Unix cron service runs programs repeatedly on a fixed schedule." (HLW PDF p. 206) — "Most experienced administrators consider cron to be vital to the system because it can perform automatic system maintenance." (HLW PDF p. 206).

The format is five fields, and "The five fields at the beginning of this line, delimited by whitespace, specify the scheduled time" (HLW PDF p. 206): minute, hour, day of month, month, day of week (0 and 7 are Sunday). "A star (*) in any field means to match every value." (HLW PDF p. 207). So the book's examples:

```cron
15 09 * * *     /home/juser/bin/spmake      # daily at 09:15
15 09 14 * *    /home/juser/bin/spmake      # monthly, on the 14th
15 09 5,14 * *  /home/juser/bin/spmake      # on the 5th and 14th
```

Installing one is a command, not a file edit: "the crontab command installs, lists, edits, and removes" your table, per user, in `/var/spool/cron/crontabs`, which is not world-writable. "To list your cron jobs, run crontab -l. To remove the crontab, use crontab -r." (HLW PDF p. 208); `crontab -e` edits and reinstalls in one step and validates the syntax on the way back in.

System jobs live in `/etc/crontab` (or `/etc/cron.d/`), where "this version has an additional field inserted before the command to run—the user that should run the job" (HLW PDF p. 208). That one extra field is the difference between the two formats and a classic source of "my job never runs".

**None of it is here.** `crontab`, `cron`, `crond`, `at`, `atq`, `atrm` are all missing, and there is no `/etc/crontab`. What this machine has is systemd timers:

```console
$ ls /lib/systemd/system/*.timer | sed 's|.*/||'
apt-daily-upgrade.timer
apt-daily.timer
chrony-dnssrv@.timer
dpkg-db-backup.timer
e2scrub_all.timer
fstrim.timer
systemd-tmpfiles-clean.timer
$ grep -vE '^\s*#|^$' /lib/systemd/system/apt-daily.timer
[Unit]
Description=Daily apt download activities
[Timer]
OnCalendar=*-*-* 6,18:00
RandomizedDelaySec=12h
Persistent=true
[Install]
WantedBy=timers.target
```

Read it as a cron line in another notation: `OnCalendar=*-*-* 6,18:00` is "at 06:00 and 18:00 every day" — the same five-ish fields, a different syntax. `RandomizedDelaySec=12h` is the thing cron cannot do without a wrapper script: spread every machine's 06:00 job over a twelve-hour window so the package mirror is not hit by fifty thousand servers at once. `Persistent=true` catches up a missed run after downtime, which cron silently skips.

The book already saw this coming: "The proposed replacements are actually just parts of the newer versions of init" (HLW PDF p. 209), and it was right about direction while being cautious about timing — "neither systemd nor Upstart currently has all of the capabilities of cron" (HLW PDF p. 209). On this image the replacement is complete: no cron at all.

The practical translation table:

| cron | systemd timer |
| --- | --- |
| `crontab -e` | a `.timer` + matching `.service` unit |
| `15 09 * * *` | `OnCalendar=*-*-* 09:15:00` |
| (wrapper script with `sleep $RANDOM`) | `RandomizedDelaySec=` |
| missed runs are lost | `Persistent=true` |
| `MAILTO=` | `journalctl -u` |
| `crontab -l` | `systemctl list-timers` (needs a bus) |

### One-shot tasks

"To run a job once in the future without using cron, use the at service." (HLW PDF p. 209) — `at 22:30`, type commands, end with ctrl-D. "To check that the job has been scheduled, use atq. To remove it, use atrm." (HLW PDF p. 209). `at` is absent here, so the modern equivalent is `systemd-run --on-active=…` or the blunt `sleep 600 && shutdown -h now &` — and the book's own use case, "tell the system to shut down in the future" (HLW PDF p. 209), is exactly what `shutdown -h +10` does natively (lesson 21).

## Why it works

Logging, time and scheduling all rest on the same trick: a privileged process owns a resource that everyone else writes to or reads from. `journald` owns the log socket and the files; programs do not append to `/var/log` themselves. The kernel owns the clock and only ever counts seconds; every human-readable date is a user-space conversion against `/etc/localtime` and `TZ`. And a scheduler owns a table of future events and a clock to compare against them — whether it is `crond` reading `/var/spool/cron`, `atd` reading a spool, or `systemd` evaluating `OnCalendar=` against its monotonic and realtime clocks.

That is also why these three fail together in a container: no syslog socket, no RTC, no D-Bus means the "owner" processes are either absent or unreachable, and the fallbacks are the files themselves.

## When to use what

- "What happened at 03:00?" → `journalctl --since "03:00" --until "04:00"`, with `-p err` to cut the noise.
- "What happened in *this* boot?" → `journalctl -b`; "last boot" → `-b -1`.
- "Which unit is complaining?" → `journalctl -u unit -f`.
- "Test my logging pipeline" → `logger -p facility.priority "message"` and go find it.
- "What time is it, really?" → `date -u`, `date +%s`, and `chronyc tracking` for the *quality* of the answer.
- "Why is my script's timestamp wrong in another time zone?" → `TZ=` scoping, not editing `/etc/localtime`.
- "Run this every night" → a `.timer` (or cron, if the system still has it) — never a `while true; sleep 86400` loop.
- "Is the nightly job actually running?" → `systemctl list-timers` / `journalctl -u the-job`, not the absence of complaints.

## Limits and failure modes

- **No journal daemon, no structured logs**; with no rsyslog either, text logs simply do not exist on this machine.
- **`journalctl` without group membership shows only your own records** — a silent, partial answer that looks complete.
- **Journal files are binary and rotated**; you cannot `tail -f` them, and `~`-suffixed archives need `journalctl`, not `cat`.
- **`logger` succeeds even when nothing is listening** in some configurations — it returned 0 here because journald owns `/dev/log`; test by finding the message, not by trusting the exit status.
- **`TZ` affects display only**; it cannot change the epoch, and a process started before `TZ` was set keeps the old value.
- **`/etc/localtime` is a binary blob**; a bad copy breaks every date on the machine, which is why it is usually a symlink into `zoneinfo`.
- **VMs can jump** — a PHC synchronised to the host is excellent until the host is suspended.
- **`OnCalendar=` has its own syntax** (`*-*-*`), not cron's; a translated entry that "looks right" is a common bug.
- **Timers need their `.service`**; a timer without one fails at fire time, not at enable time.
- **`at`/`cron` absence breaks legacy scripts silently** — `crontab -e` failing is the only warning you get.

## Connections

- **Lesson 20**'s `dmesg` and **lesson 21**'s `journalctl -u` are the two halves of "where do I look"; this lesson explains what backs them.
- **Lesson 15**'s groups (`adm`, `systemd-journal`) decide who can read the logs.
- **Lesson 19**'s `df` is the log-full alarm; its deleted-but-open finding is what a held-open rotated log looks like.
- **Lesson 21**'s units are the scheduler here; `apt-daily.timer` is a unit pair, not a crontab.
- **Lesson 16**'s `kill` and lesson 21's shutdown both depend on the clock for their timeouts.
- **Lesson 38**'s deploy script will need all three: a log line it can find again, a timestamp it can trust, and a timer or a cron entry for the nightly run.

## Check yourself

1. `logger -p daemon.info` and `logger -p kern.err` — which one reaches a rule matching `*.err`? Why?
2. `journalctl -p err` shows a warning line. Is that a bug? Explain the priority ordering.
3. `date` says 20:19 UTC and `TZ=Asia/Tokyo date` says 05:19 the next day. What is the same and what is different?
4. Write the cron line for 03:30 every day, and the `OnCalendar=` equivalent.
5. Why can this machine's `journalctl -b -k` return nothing even though the journal is 1 MiB and growing?
6. What does `RandomizedDelaySec=12h` protect against, and how would you do it with cron?

### Answers

1. `kern.err` — a selector with a priority matches that priority *and higher*, and `err` (3) is higher than `info` (6), so the info message never matches `*.err`. (`*.info` matches both.)
2. Not a bug: `-p err` means "err and worse", and the numbers run debug 7 … err 3 … emerg 0, so a lower number is more severe. A warning (4) is *less* severe than err and would not match — if you saw one, check the output with `-o verbose` for its actual `PRIORITY=`.
3. The epoch is identical; only the rendering differs, because `TZ` selects a zoneinfo file and applies its offset and DST rules. Tokyo is nine hours ahead, so the same instant falls on the next calendar day.
4. `30 03 * * * command` and `OnCalendar=*-*-* 03:30:00`.
5. The journal is full of records this user is not allowed to read: `-k` selects kernel messages, which come from a different source and require `adm` or `systemd-journal` membership. The file exists and is readable by the daemon, not by you.
6. Thundering-herd load — thousands of machines firing the same job at the same second. With cron you would wrap the command in `sleep $((RANDOM % 43200))`; systemd does it declaratively.

## Exercises

1. Send yourself three messages with `logger` at three priorities, then find each one with `journalctl -p` and with `journalctl -o verbose`. Which fields tell you the facility and the priority?
2. Compare `date`, `date -u`, `TZ=UTC date` and `date +%s`. Then convert that epoch back with `date -d @<epoch>` (if available) and check the round trip.
3. List `/usr/share/zoneinfo` and find three aliases (e.g. `UTC`, `Etc/UTC`, `Zulu`). Why do aliases exist?
4. Read a `.timer` and its matching `.service` and write the cron line each one is equivalent to.
5. Find a log file in `/var/log` that is a plain text file, and one that is not. What tool opens each?
6. Write a one-shot "in 60 seconds" job in two ways: with `at` (if installed) and with `systemd-run --on-active=60` or a backgrounded `sleep`. What happens to each if the machine reboots?
7. Explain why `logger` returned 0 even though `rsyslogd` is not installed. What would you check if the message had *not* appeared?

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| /etc holds most config | HLW PDF p. 195 | "Most system configuration files on a Linux system are found in /etc." |
| Subdirectory trend | HLW PDF p. 195 | "most of the items there are now subdirectories" |
| Drop-in customisations | HLW PDF p. 195 | "you can now place customizations in separate files in the configuration subdirectories" |
| What belongs in /etc | HLW PDF p. 195 | "The basic guideline is that customizable configurations for a single machine" |
| Programs log to syslog | HLW PDF p. 195 | "Most system programs write their diagnostic output to the syslog service." |
| syslogd routes messages | HLW PDF p. 196 | "funnels the output to a file, the screen, users, or some combination of these, or just ignores it" |
| rsyslogd is the modern logger | HLW PDF p. 196 | "Most Linux distributions run a new version of syslogd called rsyslogd that does much more than simply write log messages to files." |
| The logger matters most when things break | HLW PDF p. 196 | "The system logger is one of the most important parts of the system." |
| Config decides ownership of logs | HLW PDF p. 196 | "The only way to know for sure which ones belong to rsyslogd is to look at its configuration file." |
| Selector and action | HLW PDF p. 196 | "A traditional rule has a selector and an action to show how to catch logs and where to send them, respectively." |
| Facility is a category | HLW PDF p. 197 | "The facility is a general category of message." |
| Priority order | HLW PDF p. 197 | "The order of priorities from lowest to highest is debug, info, notice, warning, err, crit, alert, or emerg." |
| Priority is inclusive | HLW PDF p. 197 | "When you put a specific priority in a selector, rsyslogd sends messages with that priority and all higher priorities to the destination on that line." |
| none excludes a facility | HLW PDF p. 197 | "To exclude log messages from a facility in rsyslog.conf, specify a priority of none" |
| Extensions are directives | HLW PDF p. 197 | "The configuration extensions are called directives" |
| Directives start with $ | HLW PDF p. 198 | "usually begin with a $" |
| logger tests the pipeline | HLW PDF p. 198 | "One of the easiest ways to test the system logger is to send a log message manually with the logger command" |
| Full disks are the classic failure | HLW PDF p. 198 | "when log files fill their disk partitions" |
| logrotate trims logs | HLW PDF p. 198 | "Most distributions automatically trim the files in /var/log with automatic invocations of logrotate or a similar utility" |
| Syslog has no true standard | HLW PDF p. 199 | "Unix system logging has never had a true standard, but efforts are underway to change that." |
| Accurate time matters | HLW PDF p. 204 | "Unix machines depend on accurate timekeeping." |
| The kernel sets time from the RTC | HLW PDF p. 204 | "The kernel usually sets its time based on the RTC at boot time" |
| Keep the RTC in UTC | HLW PDF p. 204 | "Keep your hardware clock in Universal Coordinated Time (UTC) in order to avoid any trouble with time zone or daylight savings time corrections." |
| The kernel drifts | HLW PDF p. 204 | "Unfortunately, the kernel is even worse at keeping time than the RTC" |
| Epoch definition | HLW PDF p. 205 | "represents the current time as the number of seconds since 12:00 midnight on January 1, 1970, UTC" |
| localtime is the zone | HLW PDF p. 205 | "The local time zone is controlled by the file /etc/localtime." |
| zoneinfo holds the zones | HLW PDF p. 205 | "The time zone files on your system are in /usr/share/zoneinfo." |
| TZ for one session | HLW PDF p. 205 | "To use a time zone other than the system default for just one shell session, set the TZ environment variable" |
| NTP keeps time | HLW PDF p. 205 | "you can run a Network Time Protocol (NTP) daemon to maintain the time using a remote server" |
| chronyd works offline | HLW PDF p. 206 | "you can use a daemon like chronyd to maintain the time during disconnections" |
| What cron does | HLW PDF p. 206 | "The Unix cron service runs programs repeatedly on a fixed schedule." |
| cron is vital | HLW PDF p. 206 | "Most experienced administrators consider cron to be vital to the system because it can perform automatic system maintenance." |
| A job is a crontab line | HLW PDF p. 206 | "The program running through cron is called a cron job." |
| The five time fields | HLW PDF p. 206 | "The five fields at the beginning of this line, delimited by whitespace, specify the scheduled time" |
| Star matches everything | HLW PDF p. 207 | "A star (*) in any field means to match every value." |
| Output is mailed | HLW PDF p. 207 | "If the cron job generates standard output or an error or exits abnormally, cron should mail this information to you." |
| Per-user crontabs | HLW PDF p. 208 | "Each user can have his or her own crontab file, which means that every system may have multiple crontabs" |
| Listing and removing | HLW PDF p. 208 | "To list your cron jobs, run crontab -l. To remove the crontab, use crontab -r." |
| /etc/crontab for the system | HLW PDF p. 208 | "Linux distributions normally have an /etc/crontab file." |
| The extra user field | HLW PDF p. 208 | "an additional field inserted before the command to run" |
| Timers are the replacements | HLW PDF p. 209 | "The proposed replacements are actually just parts of the newer versions of init" |
| cron still has unique features | HLW PDF p. 209 | "neither systemd nor Upstart currently has all of the capabilities of cron" |
| at runs a job once | HLW PDF p. 209 | "To run a job once in the future without using cron, use the at service." |
| atq and atrm | HLW PDF p. 209 | "To check that the job has been scheduled, use atq. To remove it, use atrm." |
| Watching logs live | TLC p. 172 | "a great way to watch what the system is doing in near real-time" |
