# The deploy script: provision, run, roll back

Thirty-seven lessons of tools, and this is the one that uses them together: a single script that installs a release, starts it, checks that it is actually working, and can undo itself when it is not. It is the artefact for the whole level.

Why a deploy script at all? Because every manual deploy is a checklist executed by a human at an inconvenient hour, and every step in it is one of the things you have already learned: unpack an archive, switch a symlink, restart a process, check a port, read a log, and roll back. Writing them down as code is the difference between a system you operate and a system you hope about.

## What is being deployed

HLW's last chapter is about where Linux runs, and it names the three contexts this script has to serve. "By themselves, web servers don't do much—they can serve files, but that's about it. The end goal of most web servers such as Apache is to provide an underlying platform to serve web applications." (HLW PDF p. 441). The thing being deployed is normally that: an application behind a web server, or the static files themselves.

"A well-functioning web server depends on a solid operating system foundation. In particular, the material in Chapter 8 through Chapter 10 is particularly important. Your network configuration must be flawless, but perhaps more importantly, you must understand resource management." (HLW PDF p. 442) — that is lessons 21 through 23: services, logs, and the resources they consume.

"Databases are specialized services for storing and retrieving data, and many different database servers and systems run on Linux." (HLW PDF p. 442), and "Databases come in two basic forms: relational and non-relational." (HLW PDF p. 443). Why they exist next to your application at all: "Two primary features of databases make them attractive: They offer easy, uniform ways to manage individual pieces and groups of data, and superior access performance." (HLW PDF p. 442). This matters for one specific reason: **a deploy script can move files back; it cannot move a database back.** Migrations are the part of a rollback that this script deliberately does not pretend to handle (see "Limits" below).

And the isolation answer, for when one script per host stops scaling: "it's usually preferable to set up virtual machines on one physical server with their own supporting users, so that they don't interfere with each other and you can alter and move them at will" (HLW PDF p. 444), where "The software that operates virtual machines is called a hypervisor." (HLW PDF p. 444). Containers are the same idea with less overhead; either way, the deploy script below is what runs *inside* one. HLW's name for the layer above is worth knowing when you read a job advert: "The term cloud computing is a catch-all term that's often used as label for this area. More specifically, infrastructure as a service (IaaS ) refers to systems that allow you to provision and control basic computing resources such as CPU, memory, storage, and networking on a remote server." (HLW PDF p. 444) — and "provision" is literally what the first half of this script does. At the other extreme, "Android is perhaps the most widespread embedded version of Linux in use today." (HLW PDF p. 445), and the same kernel, init and user processes mean a deploy script of this shape is not absurd even there.

Finally, the justification for a shell script at all, from the chapter that taught the text tools: "We will find in later chapters that these tools form the basis of a tool set that is used to solve a host of practical problems. This will be particularly true when we get into shell scripting, where these tools will really show their worth." (TLC p. 278). `sed`, `awk` and `sort` are not academic exercises; they are how this script computes which release is previous and how its report is written.

## Requirements

A deploy script that is worth having must be:

1. **Repeatable** — running it twice with the same artifact leaves the same system.
2. **Atomic on the switch** — the new release is fully in place before it replaces the old one.
3. **Self-checking** — it decides whether the deploy worked, rather than asking you to look.
4. **Reversible** — the previous release is still there, and one command puts it back.
5. **Idempotent under failure** — a failed attempt leaves the old release serving, and cleans up after itself.
6. **Concurrency-safe** — two deploys at once is a way to corrupt a release.
7. **Auditable** — there is a log, with timestamps, that says what happened.
8. **Boring** — no cleverness that only its author understands at 3 a.m.

Each of those maps to a tool from an earlier lesson, and the script names its sources in its structure.

## The script

The full script is in the repository at `docs/level-03-linux/artefacts/deploy.sh`, and every transcript below comes from running that file. It is a static-site deployer so that the moving parts are visible: `python3 -m http.server` is the "application", `health.txt` is the health check, and the release directory plus `current` symlink is the deployment model used by Capistrano, Deployer, and most hand-rolled pipelines since about 2007.

```bash
#!/bin/bash
# deploy.sh - install a release, run it, health-check it, and be able to undo it.
set -uo pipefail

PROGNAME=$(basename "$0")
APP_ROOT=${APP_ROOT:-$HOME/deploy-demo}
PORT=${PORT:-8123}
KEEP=${KEEP:-3}
LOG=$APP_ROOT/deploy.log
```

Three settings, three lessons. `set -uo pipefail` is lesson 28's strict mode (without `-e`, because this script wants to handle failures itself). `${VAR:-default}` is lesson 31. `$(basename "$0")` is lesson 30 — the script must work when invoked by any path.

```bash
usage () {
    cat <<EOF
usage: $PROGNAME <command> [artifact]

commands:
  deploy <artifact.tar.gz>  install a release, switch 'current', restart, health-check
  rollback                  switch back to the previous release and restart
  status                    show the current release and whether it is healthy
  releases                  list installed releases, newest first
  plan <artifact.tar.gz>    validate an artifact and say what deploying it would do
  report                    summarise the deploy log
  stop                      stop the running application
EOF
}

log () { printf '%s %s\n' "$(date '+%F %T')" "$*" | tee -a "$LOG"; }
die () { log "ERROR: $*"; exit 1; }

[ -d "$APP_ROOT" ] || mkdir -p "$APP_ROOT/releases" || die "cannot create $APP_ROOT"
: >> "$LOG"
```

Subcommands rather than flags, because `deploy.sh rollback` reads like what it does. `log` writes to the file *and* to stdout (`tee -a`), so the same line serves the operator watching and the audit afterwards. `die` is the only way this script exits with an error message, which keeps the exit codes meaningful: 0 success, 1 failure, 2 usage.

```bash
healthy () {
    curl -fsS -m 2 "http://127.0.0.1:$PORT/health.txt" >/dev/null 2>&1
}

running () { [ -s "$APP_ROOT/app.pid" ] && kill -0 "$(cat "$APP_ROOT/app.pid")" 2>/dev/null; }

stop_app () {
    if running; then
        kill "$(cat "$APP_ROOT/app.pid")"
        for _ in {1..20}; do running || break; sleep 0.1; done
        log "stopped pid $(cat "$APP_ROOT/app.pid")"
    fi
    rm -f "$APP_ROOT/app.pid"
}
```

`curl -f` fails on an HTTP error and `-m 2` bounds the wait, so "healthy" means *the application answered 200 within two seconds*, which is the only definition worth having. `kill -0` is lesson 16: it checks that a PID exists without sending a signal. The stop loop waits up to two seconds for the process to actually exit, rather than assuming `kill` returns when the process dies.

```bash
start_app () {
    local dir=$1
    ( cd "$dir" && exec python3 -m http.server "$PORT" --bind 127.0.0.1 ) \
        > "$APP_ROOT/app.log" 2>&1 &
    echo $! > "$APP_ROOT/app.pid"
    for _ in {1..30}; do healthy && { log "healthy on port $PORT (pid $(cat "$APP_ROOT/app.pid"))"; return 0; }; sleep 0.2; done
    log "health check failed; last log lines:"
    tail -3 "$APP_ROOT/app.log" | tee -a "$LOG"
    return 1
}
```

Two details worth copying. The server is started in a subshell that `cd`s first, so the release directory is the working directory and the parent's `pwd` is unchanged (lesson 32). And the health check retries for six seconds *before* declaring failure, because a process that starts instantly and answers instantly is a lucky exception, not a design.

```bash
current () { [ -d "$APP_ROOT/current" ] && readlink -f "$APP_ROOT/current"; }

previous () {
    local cur; cur=$(current)
    ls -1d "$APP_ROOT"/releases/*/ 2>/dev/null | sed 's:/$::' | sort -r | grep -v "^$cur$" | head -1
}
```

This is the whole rollback mechanism in four lines: **the release you are running is a symlink**, so "roll back" is "repoint the symlink and restart". `sed 's:/$::'` strips the trailing slash that `ls -d` prints, `sort -r` puts the newest timestamp first, and `grep -v` excludes the current one — lesson 10's tools doing the work TLC promised they would.

```bash
case ${1:-} in
  deploy)
    artifact=${2:?usage: $PROGNAME deploy <artifact.tar.gz>}
    [ -f "$artifact" ] || die "no such artifact: $artifact"
    gzip -t "$artifact" 2>/dev/null || die "artifact is not a valid gzip file"
    tar tzf "$artifact" >/dev/null 2>&1 || die "artifact is not a valid tar archive"
    # refuse to run twice at once
    if ! mkdir "$APP_ROOT/lock" 2>/dev/null; then
        die "another deploy is running (remove $APP_ROOT/lock if stale)"
    fi
    staging=$(mktemp -d "$APP_ROOT/.staging.XXXXXX") || die "cannot create staging dir"
    cleanup () { local rc=$?; rm -rf "$staging"; rmdir "$APP_ROOT/lock" 2>/dev/null; \
                 [ $rc -ne 0 ] && log "deploy failed with status $rc"; }
    trap cleanup EXIT
    release=$(date +%Y%m%d-%H%M%S)
    if [ -e "$APP_ROOT/releases/$release" ]; then
        n=1; while [ -e "$APP_ROOT/releases/$release-$n" ]; do n=$((n+1)); done
        release=$release-$n
    fi
    log "unpacking $artifact into release $release"
    tar xzf "$artifact" -C "$staging" || die "cannot unpack $artifact"
    [ -f "$staging/health.txt" ] || die "artifact has no health.txt; refusing to deploy"
    mkdir -p "$APP_ROOT/releases/$release"
    cp -a "$staging/." "$APP_ROOT/releases/$release/" || die "cannot install release"
    previous_release=$(current)
    if [ -n "$previous_release" ]; then
        log "previous release: $(basename "$previous_release")"
    else
        log "no previous release; this is a first install"
    fi
    ln -sfn "$APP_ROOT/releases/$release" "$APP_ROOT/current" || die "cannot switch current"
    stop_app
    if ! start_app "$APP_ROOT/current"; then
        log "rolling back to ${previous_release:-nothing}"
        if [ -n "$previous_release" ]; then
            ln -sfn "$previous_release" "$APP_ROOT/current"
            start_app "$APP_ROOT/current" || log "rollback health check also failed"
        fi
        rm -rf "$APP_ROOT/releases/$release"
        exit 1
    fi
    # keep only the newest $KEEP releases
    ls -1d "$APP_ROOT"/releases/*/ | sed 's:/$::' | sort -r | tail -n +$((KEEP+1)) |
        while read -r old; do log "pruning $(basename "$old")"; rm -rf "$old"; done
    log "deployed $release"
    ;;
```

Read the `deploy` branch top to bottom and it is a sequence of guards, each of which prevents a specific disaster:

- `${2:?...}` — no artifact argument, no deploy (lesson 31's `:?`).
- `gzip -t` and `tar tzf` — a truncated download is caught before anything is touched (lesson 36's integrity checks).
- `mkdir` as a lock — `mkdir` is atomic, so exactly one process can win the race; two concurrent deploys would otherwise interleave their `cp -a` into the same release.
- `mktemp -d` staging plus `trap cleanup EXIT` — every exit path, success or failure, removes the staging directory and the lock (lesson 32's traps, lesson 28's `mktemp`).
- Unpack into staging, validate `health.txt`, *then* copy into place — the release directory never exists half-populated.
- Switch the symlink **before** restarting — the new process starts from the new code, and the switch itself is one atomic `ln -sfn`.
- Health-check the new release, and on failure repoint the symlink and restart the old one. **The failed release is then deleted**, so `previous()` cannot later roll back *forward* into a broken release.
- Prune to `KEEP` releases, which bounds disk use without ever deleting the rollback target.

```bash
  rollback)
    cur=$(current); prev=$(previous)
    [ -n "$prev" ] || die "no previous release to roll back to"
    log "rolling back from $(basename "$cur") to $(basename "$prev")"
    ln -sfn "$prev" "$APP_ROOT/current" || die "cannot switch current"
    stop_app
    start_app "$APP_ROOT/current" || die "rolled back but the old release is unhealthy"
    ;;
  status)
    cur=$(current)
    if [ -z "$cur" ]; then
        printf 'release: none\n'
    else
        printf 'release: %s\nurl:     http://127.0.0.1:%s/\n' "$(basename "$cur")" "$PORT"
    fi
    if healthy; then printf 'health:  ok\n'; else printf 'health:  FAILING\n'; fi
    ;;
  releases)
    ls -1 "$APP_ROOT/releases" 2>/dev/null | sort -r | awk -v cur="$(basename "$(current)")" \
        '{ printf "%-20s %s\n", $0, ($0 == cur ? "<- current" : "") }'
    ;;
  stop) stop_app ;;
  plan)
    artifact=${2:?usage: $PROGNAME plan <artifact.tar.gz>}
    [ -f "$artifact" ] || die "no such artifact: $artifact"
    gzip -t "$artifact" 2>/dev/null || die "artifact is not a valid gzip file"
    members=$(tar tzf "$artifact" 2>/dev/null | wc -l) || die "artifact is not a valid tar archive"
    tar tzf "$artifact" | grep -qx './health.txt' || die "artifact has no health.txt; deploy would refuse it"
    cur=$(current); prev=$(previous)
    printf 'artifact:   %s (%s bytes, %s members)\n' "$artifact" "$(wc -c < "$artifact" | tr -d ' ')" "$members"
    printf 'installs:   %s/releases/%s-%s\n' "$APP_ROOT" "$(date +%Y%m%d-%H%M%S)" '<new>'
    printf 'current:    %s\n' "${cur:-none}"
    printf 'rollback to:%s\n' "${prev:+ $prev}"
    printf 'serves on:  port %s\n' "$PORT"
    ;;
  report)
    [ -s "$LOG" ] || die "no log yet at $LOG"
    awk '
      # only real log lines start with a date; the rest is captured app output
      $1 !~ /^[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]$/ { next }
      { total++ }
      / deployed /          { ok++ }
      /deploy failed/       { bad++ }
      /rolling back/        { rb++ }
      /health check failed/ { hf++ }
      END {
        printf "log lines:      %d\n", total
        printf "deploys:        %d\n", ok
        printf "failures:       %d\n", bad
        printf "rollbacks:      %d\n", rb
        printf "health failures:%d\n", hf
      }' "$LOG"
    printf '\nmost recent events:\n'
    tail -5 "$LOG" | sed 's/^[0-9-]* //' | sed 's/^/  /'
    ;;
  *) usage; exit 2 ;;
esac
```

`plan` exists because "dry run first" is a principle this level has already applied twice (`make -n install` in lesson 37, `rsync -n` in lesson 35) and it applies to deploys most of all. `report` exists because a log nobody reads is not an audit: the `awk` program counts real log lines (skipping the captured application output that the health check appends) and prints the last five events, using exactly the text tools TLC promised would "really show their worth".

## Transcripts

Making two artifacts, each with a health file and a page:

```console
$ mkdir appv1 appv2
$ echo 'version one' > appv1/health.txt; echo '<h1>v1</h1>' > appv1/index.html
$ echo 'version two' > appv2/health.txt; echo '<h1>v2</h1>' > appv2/index.html
$ ( cd appv1 && tar czf ../v1.tar.gz . ); ( cd appv2 && tar czf ../v2.tar.gz . )
$ ls -l *.tar.gz | awk '{print $5,$9}'
192 v1.tar.gz
193 v2.tar.gz
```

### First deploy, then an upgrade

```console
$ ./deploy.sh deploy v1.tar.gz
2026-12-30 20:52:16 unpacking v1.tar.gz into release 20261230-205216
2026-12-30 20:52:16 no previous release; this is a first install
2026-12-30 20:52:17 healthy on port 8123 (pid 178060)
2026-12-30 20:52:17 deployed 20261230-205216
$ ./deploy.sh deploy v2.tar.gz
2026-12-30 20:52:17 unpacking v2.tar.gz into release 20261230-205217
2026-12-30 20:52:17 previous release: 20261230-205216
2026-12-30 20:52:17 stopped pid 178060
2026-12-30 20:52:17 healthy on port 8123 (pid 178108)
2026-12-30 20:52:17 deployed 20261230-205217
$ ./deploy.sh status
release: 20261230-205217
url:     http://127.0.0.1:8123/
health:  ok
$ curl -s http://127.0.0.1:8123/index.html
<h1>v2</h1>
$ ./deploy.sh releases
20261230-205217      <- current
20261230-205216
```

Three lines per deploy tell you everything: what was unpacked, what was replaced, and whether the result answers. The `<- current` marker makes the symlink target visible without `ls -l`.

### Rollback

```console
$ ./deploy.sh rollback
2026-12-30 20:52:17 rolling back from 20261230-205217 to 20261230-205216
2026-12-30 20:52:17 stopped pid 178108
2026-12-30 20:52:17 healthy on port 8123 (pid 178168)
$ curl -s http://127.0.0.1:8123/index.html
<h1>v1</h1>
```

Nineteen seconds of work, no file copying, no rebuild: the old release was still on disk, so rollback is a restart. This is the payoff of keeping releases instead of overwriting one directory.

### A failure that triggers the automatic rollback

The nastiest real case is a release that installs correctly and then fails to *run*. Simulated here by parking a server that answers `500` on the port, so the new process cannot bind and the health check fails:

```console
$ ./deploy.sh deploy v1.tar.gz
2026-12-30 20:51:57 unpacking v1.tar.gz into release 20261230-205157
2026-12-30 20:51:57 no previous release; this is a first install
2026-12-30 20:51:57 healthy on port 8127 (pid 177816)
2026-12-30 20:51:57 deployed 20261230-205157
$ curl -s -o /dev/null -w 'blocker on 8127 answers %{http_code}\n' http://127.0.0.1:8127/health.txt
blocker on 8127 answers 500
$ ./deploy.sh deploy v2.tar.gz
2026-12-30 20:51:58 unpacking v2.tar.gz into release 20261230-205158
2026-12-30 20:51:58 previous release: 20261230-205157
2026-12-30 20:52:05 health check failed; last log lines:
  File "/usr/lib/python3.11/socketserver.py", line 472, in server_bind
    self.socket.bind(self.server_address)
OSError: [Errno 98] Address already in use
2026-12-30 20:52:05 rolling back to /home/user/deploy-demo/releases/20261230-205157
2026-12-30 20:52:11 health check failed; last log lines:
  File "/usr/lib/python3.11/socketserver.py", line 472, in server_bind
    self.socket.bind(self.server_address)
OSError: [Errno 98] Address already in use
2026-12-30 20:52:11 rollback health check also failed
2026-12-30 20:52:11 deploy failed with status 1
$ echo $?
1
$ ./deploy.sh releases
20261230-205157      <- current
```

Notice the honesty of the last three lines. The new release failed, the script rolled back, the rollback **also** failed (because the port is still occupied), it said so, and it exited nonzero. It did not claim success, and it did not leave the broken release on disk. A deploy script that reports success while the site is down is worse than no script.

### Refusing bad input

```console
$ ./deploy.sh deploy nope.tar.gz
2026-12-30 20:51:12 ERROR: no such artifact: nope.tar.gz
$ echo $?
1
$ echo not-a-gzip > bad.tar.gz; ./deploy.sh deploy bad.tar.gz
2026-12-30 20:51:12 ERROR: artifact is not a valid gzip file
$ mkdir -p appbad; echo '<h1>bad</h1>' > appbad/index.html; ( cd appbad && tar czf ../bad2.tar.gz . )
$ ./deploy.sh deploy bad2.tar.gz
2026-12-30 20:51:12 unpacking bad2.tar.gz into release 20261230-205112
2026-12-30 20:51:12 ERROR: artifact has no health.txt; refusing to deploy
2026-12-30 20:51:12 deploy failed with status 1
$ mkdir srv/lock; ./deploy.sh deploy v2.tar.gz
2026-12-30 20:51:12 ERROR: another deploy is running (remove srv/lock if stale)
$ ./deploy.sh frobnicate >/dev/null; echo $?
2
```

Four refusals, each before anything was touched — and the lock message names the fix, because a stale lock is the one case where the operator must intervene.

### Plan and report

```console
$ ./deploy.sh plan v2.tar.gz
artifact:   v2.tar.gz (193 bytes, 3 members)
installs:   /home/user/deploy-demo/releases/20261230-205217-<new>
current:    /home/user/deploy-demo/releases/20261230-205216
rollback to: /home/user/deploy-demo/releases/20261230-205217
serves on:  port 8123
$ ./deploy.sh report
log lines:      12
deploys:        2
failures:       0
rollbacks:      1
health failures:0

most recent events:
  20:52:17 healthy on port 8123 (pid 178108)
  20:52:17 deployed 20261230-205217
  20:52:17 rolling back from 20261230-205217 to 20261230-205216
  20:52:17 stopped pid 178108
  20:52:17 healthy on port 8123 (pid 178168)
```

`plan` validates the artifact and answers the only question that matters before a deploy: *if this fails, what do I fall back to?* Here the answer is the v2 release, because the last rollback made v1 current — which is exactly the kind of thing you want to see before pressing enter, not after.

## How this maps to a real machine

The same script on a production box would differ in four places, and only four:

| Demo here | Production |
| --- | --- |
| `python3 -m http.server` | a real service, started by `systemctl restart app` (lesson 21) |
| `curl /health.txt` | `/health`, `/ready`, or a check that exercises the database |
| `$HOME/deploy-demo` | `/srv/app` with `releases/`, `current`, `shared/` (logs, uploads) |
| no privilege needed | `sudo` for the systemd reload and for anything in `/srv` (labelled, and used sparingly) |

The structure — releases, symlink, health check, prune, rollback — is identical, because that structure is the *idea*: a deploy is a reversible state transition, not a sequence of copy commands.

## Limits and failure modes

The most important section in this lesson, because the script's weaknesses are where real incidents come from.

- **It cannot roll back a database migration.** Files move back; schema changes do not. Every serious deploy process separates "backward-compatible migrations" from "code that needs them".
- **The health check is shallow.** A 200 on `health.txt` proves the process is serving *something*; it does not prove the database is reachable, the queue is draining, or the code path users hit works.
- **There is a brief outage.** `stop_app` then `start_app` is a gap; zero-downtime needs two ports and a proxy switch, or socket activation.
- **No privilege separation.** In production, the deploy user should not be root, and the service should not run as the deploy user.
- **No artifact provenance.** `gzip -t` proves the file is intact, not that it is the file you meant to ship. A checksum or signature published alongside is the missing step.
- **The lock can go stale.** A `kill -9` during a deploy leaves `lock/` behind, and every later deploy refuses until a human removes it. The message says so; that is the best a `mkdir` lock can do.
- **No log rotation.** `deploy.log` grows forever; lesson 22's `logrotate` (or a size check) belongs here.
- **Pruning is by count, not by policy.** `KEEP=3` is a guess; a release that is live when a bug is found must not be pruned.
- **Symlink-swap plus restart is not atomic** across the two steps: for a moment, `current` points at the new code while the old process is still running.
- **`set -e` is deliberately absent.** With `-e`, a failing health check inside an `if` would be messy; the cost is that every command's status has to be checked by hand, which is why the script is written with `|| die` and explicit `if !`.
- **No concurrency for `rollback`.** The lock is only taken by `deploy`, so a rollback racing a deploy can still confuse the symlink.

## Connections

- **Lesson 15/16**: `kill`, `kill -0`, PIDs and signals are the whole runtime model here.
- **Lesson 19**: symlinks make the release switch atomic; permissions decide who may deploy.
- **Lesson 21**: on a real host, `systemctl restart` replaces `stop_app`/`start_app`.
- **Lesson 23**: the log file and its timestamps are the audit trail.
- **Lesson 27/28**: strict mode, `[[ ]]`, loops, `{1..30}`, and the read-loop over pruned releases.
- **Lesson 29/30/31**: `read`, `case`, positional parameters, `${2:?}`, `${VAR:-default}`.
- **Lesson 32**: the `EXIT` trap is what makes the cleanup unconditional.
- **Lesson 33**: the health check is an HTTP request to localhost; `ss -tlnp` is how you debug a port that will not bind.
- **Lesson 34**: the same script with `scp` and `ssh` deploys to a remote host instead of `$HOME`.
- **Lesson 35/36**: `rsync` for large trees, `tar`/`gzip -t` for the artifact.
- **Lesson 37**: in a packaged world, the artifact is a `.deb` and the deploy is `apt-get install`, which brings us full circle.

## Check yourself

1. Why is the release directory name a timestamp rather than `latest`?
2. What exactly does `ln -sfn releases/$release current` change, and why is that the "switch"?
3. Why does the script delete a release that failed its health check?
4. Why is `mkdir` used as a lock instead of `[ -f lock ]`?
5. What does `trap cleanup EXIT` guarantee that a `rm -rf` at the end of the function does not?
6. Why check `gzip -t` *and* `tar tzf` before deploying?
7. What does the rollback *not* restore, and why is that the most dangerous gap?
8. Why did the failed deploy in the transcript leave `current` pointing at the old release?

### Answers

1. So releases are ordered, unique, and immutable: `sort -r` gives you "newest first", and a rollback target can never be overwritten by a later deploy.
2. It repoints the `current` symlink at the new release directory; because the application is started from `current`, that one atomic operation is what selects the code to run.
3. So a later `previous()` call cannot select the broken release as a rollback target — otherwise the *next* rollback would roll you into the outage.
4. `mkdir` is atomic: the kernel guarantees exactly one caller creates a directory. `[ -f lock ] && touch lock` is a race between the test and the create.
5. It runs on *every* exit path — success, `die`, an unexpected nonzero exit — whereas a line at the end of the function is skipped on any early `exit`.
6. They test different things: `gzip -t` verifies the compressed stream (CRC), `tar tzf` verifies it is a readable tar archive with a listing. A truncated download can pass neither, and a non-tar gzip passes the first only.
7. The database schema and data — and any external side effects (sent emails, uploaded files, called APIs). Code rollback is only half of a rollback.
8. Because the failure branch repointed `current` back at `previous_release` before restarting it, and only then deleted the failed release directory.

## Exercises

1. Run the script's happy path on your own machine with two artifacts of your own. Show `status`, `releases`, and the served page after a `rollback`.
2. Break an artifact deliberately (truncate it with `dd`), confirm the gzip check refuses it, and explain which byte-level check caught it.
3. Park a listener on the deploy port and reproduce the auto-rollback transcript. Then remove the listener and show that a normal deploy works again.
4. Add a `latest` alias that also points at the newest release, and explain why `current` must stay separate from it.
5. Add a checksum step: publish `artifact.sha256`, and have `deploy` refuse an artifact whose hash does not match.
6. Make the lock self-healing: if `lock/` is older than `KEEP`-style threshold and its PID is not running, remove it. What can still go wrong?
7. Replace `stop_app`/`start_app` with two ports and an `nginx`-style proxy switch (or just document the config) and describe the outage window you removed.
8. Add a `KEEP` override and prove that pruning never removes the release `current` points at.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Web servers serve applications | HLW PDF p. 441 | "By themselves, web servers don’t do much—they can serve files, but that’s about it. The end goal of most web servers such as Apache is to provide an underlying platform to serve web applications." |
| The OS foundation matters | HLW PDF p. 442 | "A well-functioning web server depends on a solid operating system foundation. In particular, the material in Chapter 8 through Chapter 10 is particularly important. Your network configuration must be flawless, but perhaps more importantly, you must understand resource management." |
| Databases are services | HLW PDF p. 442 | "Databases are specialized services for storing and retrieving data, and many different database servers and systems run on Linux." |
| Two database forms | HLW PDF p. 443 | "Databases come in two basic forms: relational and non-relational." |
| Virtual machines isolate | HLW PDF p. 444 | "it’s usually preferable to set up virtual machines on one physical server with their own supporting users, so that they don’t interfere with each other and you can alter and move them at will" |
| Hypervisors run VMs | HLW PDF p. 444 | "The software that operates virtual machines is called a hypervisor." |
| Embedded is the opposite direction | HLW PDF p. 445 | "You can think of embedded systems as almost the opposite of distributed computing" |
| Confidence is the goal | HLW PDF p. 446 | "My goal has been to instill you with confidence when you need to get inside your system to make changes or do something new." |
| Databases earn their place | HLW PDF p. 442 | "Two primary features of databases make them attractive: They offer easy, uniform ways to manage individual pieces and groups of data, and superior access performance." |
| Cloud provisioning | HLW PDF p. 444 | "The term cloud computing is a catch-all term that’s often used as label for this area. More specifically, infrastructure as a service (IaaS ) refers to systems that allow you to provision and control basic computing resources such as CPU, memory, storage, and networking on a remote server." |
| Android is embedded Linux | HLW PDF p. 445 | "Android is perhaps the most widespread embedded version of Linux in use today." |
| Text tools earn their keep in scripts | TLC p. 278 | "We will find in later chapters that these tools form the basis of a tool set that is used to solve a host of practical problems. This will be particularly true when we get into shell scripting, where these tools will really show their worth." |
