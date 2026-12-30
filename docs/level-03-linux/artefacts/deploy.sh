#!/bin/bash
# deploy.sh - install a release, run it, health-check it, and be able to undo it.
set -uo pipefail

PROGNAME=$(basename "$0")
APP_ROOT=${APP_ROOT:-$HOME/deploy-demo}
PORT=${PORT:-8123}
KEEP=${KEEP:-3}
LOG=$APP_ROOT/deploy.log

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

current () { [ -d "$APP_ROOT/current" ] && readlink -f "$APP_ROOT/current"; }

previous () {
    local cur; cur=$(current)
    ls -1d "$APP_ROOT"/releases/*/ 2>/dev/null | sed 's:/$::' | sort -r | grep -v "^$cur$" | head -1
}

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
