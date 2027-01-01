#!/usr/bin/env bash
# cloud_gather.sh — the shard-result record and the ONE verdict of a cloud run ([CLOUD-SUITE] piece A).
# Called by .github/workflows/cloud-test.yml, and runnable locally on fabricated results (no GitHub),
# which is how tests/ci/cloud_gather.test proves it.
#
#   cloud_gather.sh record SHARD RC LOGFILE OUTFILE
#       SHARD  e.g. 2/3.   RC  the shard step's exit status, or `none` when it never wrote one (killed,
#       timed out).   LOGFILE the shard's test log (may be absent).   OUTFILE the result file written:
#       `key=value` lines: shard, rc, cpu_model, cpu_flags (the /proc/cpuinfo `flags` line, one line),
#       skip_lines (log lines naming SKIP; 40 of them go to skips.txt beside it and the verdict prints them as
#       `shard K/N: SKIP-LINE: ..`: a skipped row is listed, never green by absence. Lines that START with SKIP come
#       first; of the others, a passing check's line and a zero count name no skipped row and are left out), sha, runner,
#       wall_s (the shard step's `time` trailer, seconds; `?` if the log has none -- what REWEIGHT-DUE reads).
#       Beside it, units.tsv: the shard's per-unit seconds (tests/ci/cloud_units.py; $CLOUD_SECTIONS_TSV, if set,
#       is the sectiontimes report to read the sections from) -- what tests/ci/cloud_measure.py reads.
#       Beside it, errors.txt: the log's failing lines (tests/ci/cloud_failures.sh: every FAIL form, make `*** [...] Error`,
#       `FATAL:`, sanitizer reports; at most 60), which the verdict prints under a red shard.
#   cloud_gather.sh gather EXPECTED RESULTS_DIR OUTFILE [KEY=VALUE..]
#       EXPECTED   space-separated shards the run must have, e.g. "1/3 2/3 3/3".
#       RESULTS_DIR holds one directory per downloaded artifact, `cloud-shard-<slug>/result.txt` (+ errors.txt),
#       <slug> = `cloud_gather.sh slug K/N` (KofN): the ONE name both the upload and this gather use.
#       OUTFILE    the verdict file; first line `VERDICT GREEN` or `VERDICT RED`. KEY=VALUE args
#                  (branch, sha, owner, kind, name, run) are echoed into its header.
#       GREEN only if EVERY expected shard has a result with rc=0. A shard with no result (cancelled,
#       timed out before the record step, runner lost), a result with rc!=0 or rc=none, a result
#       naming a different shard, or an empty EXPECTED is RED, by shard name. Exit 0 GREEN, 1 RED.
#       INFRA ($CLOUD_INFRA_SHARDS, space-separated K/N, from tests/ci/cloud_infra.py shards): a shard with no result
#       whose job's TEST step passed and whose artifact UPLOAD failed (GitHub 502s) is `INFRA: shard K/N ..`, not RED.
#       Only INFRA lines and no RED line = `VERDICT INFRA` (still exit 1: the job must fail so `gh run rerun --failed` picks
#       it up; scripts/queuewatch reruns such a run ONCE and reports CLOUD-INFRA if the second attempt is infra too).
#       A real RED anywhere keeps the verdict RED.
#       A kind whose slowest shard's wall_s exceeds the shard table's `# predicted_shard_s=` by the kinds table's
#       `reweight_margin` percent adds ONE `REWEIGHT-DUE kind=K slowest=..s plan=..s` line to the verdict (and
#       is NOT red: the run's answer is unaffected). The periodic step it asks for: tests/ci/CLAUDE.md "Reweighting".
#   cloud_gather.sh slug K/N        the artifact-name suffix of shard K/N
#   cloud_gather.sh shards KIND     the shard list a kind runs; tests/ci/cloud_kinds.sh owns it (exit 2 for
#       an undefined kind).
set -u
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
SKIP_LIST_MAX=40    # UNMEASURED: skip lines listed per shard in the verdict (skip_lines counts them all)

slug() { echo "${1%/*}of${1#*/}"; }
# err_lines SHARD ERRORS: the failing lines the record step kept, under a red shard
err_lines() {
    [ -s "$2" ] || return 0
    while IFS= read -r l; do red="$red
RED:   shard $1: $l"; done < "$2"
}   # the ONE artifact/directory name of a shard K/N: cloud-shard-<slug>

case "${1:-}" in
slug) slug "${2:?shard K/N}" ;;
shards) bash "$here/cloud_kinds.sh" shards "${2:-}" ;;
record)
    shard=${2:?shard} rc=${3:?rc} log=${4:-/dev/null} out=${5:?outfile}
    model=$(sed -n 's/^model name[[:space:]]*:[[:space:]]*//p' /proc/cpuinfo 2>/dev/null | head -1)
    flags=$(sed -n 's/^flags[[:space:]]*:[[:space:]]*//p' /proc/cpuinfo 2>/dev/null | head -1)
    skip_re='(^|[^A-Za-z])SKIP(S|PED)?([^A-Za-z]|$)'
    skips=$(grep -ciE "$skip_re" "$log" 2>/dev/null); skips=${skips:-0}
    mkdir -p "$(dirname "$out")"
    grep -aiE "$skip_re" "$log" 2>/dev/null | LC_ALL=C awk -v max="$SKIP_LIST_MAX" '
        { u = toupper($0) }
        u ~ /^[ \t]*SKIP/ { a[++n] = $0; next }
        u ~ /^[ \t]*(PASS|OK)([^A-Z]|$)/ || u ~ /SKIP(S|PED)?[ :=]+0([^0-9]|$)/ || u ~ /(^|[^0-9.])0 SKIP/ { next }
        { b[++m] = $0 }
        END { for (i = 1; i <= n + m && i <= max; i++) print substr(i <= n ? a[i] : b[i - n], 1, 200)
              if (n + m > max) printf "(+%d more in the shard log)\n", n + m - max }' > "$(dirname "$out")/skips.txt"
    wall=$(awk '/^real[[:space:]]/ {s=$2; m=s; sub(/m.*/,"",m); sec=s; sub(/^[0-9]+m/,"",sec); sub(/s$/,"",sec); w=m*60+sec} END {if (w != "") printf "%d", w}' "$log" 2>/dev/null)
    python3 -I "$here/cloud_units.py" record "$log" "$(dirname "$out")/units.tsv" "${CLOUD_SECTIONS_TSV:-}" >/dev/null 2>&1 || true
    # the failing lines of any kind of shard: the ONE extractor (tests/ci/cloud_failures.sh), shared with the early alert and --status
    bash "$here/cloud_failures.sh" 60 < "$log" > "$(dirname "$out")/errors.txt" 2>/dev/null
    { echo "shard=$shard"; echo "rc=$rc"; echo "cpu_model=${model:-unknown}"; echo "cpu_flags=${flags:-unknown}"
      echo "skip_lines=$skips"; echo "sha=${GITHUB_SHA:-unknown}"; echo "runner=${RUNNER_NAME:-unknown}"; echo "wall_s=${wall:-?}"; } > "$out" ;;
gather)
    expected=${2-} dir=${3:?results dir} out=${4:?outfile}; shift 4
    red=""; body=""; slowest=0; infra=""
    kind=""; for kv in "$@"; do case $kv in kind=*) kind=${kv#kind=} ;; esac; done
    [ -n "$expected" ] || red="$red
RED: no expected shard list (the plan job produced none)"
    for s in $expected; do
        d=$dir/cloud-shard-$(slug "$s"); f=$d/result.txt
        if [ ! -f "$f" ] && case " ${CLOUD_INFRA_SHARDS:-} " in *" $s "*) true ;; *) false ;; esac; then
            infra="$infra
INFRA: shard $s: its test step passed but its artifact upload failed (GitHub infrastructure); no result to read"
            body="$body
shard $s: INFRA"; continue
        fi
        if [ ! -f "$f" ]; then
            red="$red
RED: shard $s MISSING: no result (cancelled, timed out, or the runner died before it recorded)"
            body="$body
shard $s: MISSING"; continue
        fi
        got=$(sed -n 's/^shard=//p' "$f" | head -1); rc=$(sed -n 's/^rc=//p' "$f" | head -1)
        flags=$(sed -n 's/^cpu_flags=//p' "$f" | head -1); model=$(sed -n 's/^cpu_model=//p' "$f" | head -1)
        sk=$(sed -n 's/^skip_lines=//p' "$f" | head -1)
        w=$(sed -n 's/^wall_s=//p' "$f" | head -1)
        case ${w:-} in ''|*[!0-9]*) ;; *) [ "$w" -le "$slowest" ] || slowest=$w ;; esac
        body="$body
shard $s: rc=${rc:-?} skip_lines=${sk:-?} cpu=\"${model:-?}\"
shard $s: cpu_flags=${flags:-?}"
        # what was skipped, by name: a skipped row is listed, never green by absence
        if [ -s "$d/skips.txt" ]; then
            while IFS= read -r l; do body="$body
shard $s: SKIP-LINE: $l"; done < "$d/skips.txt"
        fi
        [ "$got" = "$s" ] || red="$red
RED: shard $s result names shard '${got:-?}'"
        if [ "${rc:-}" = none ]; then
            # the test step never wrote an rc: killed at the step's time limit (or the runner died). Name the shard's units that
            # did not finish (the table's rows minus the units.tsv the shard left) -- a timed-out shard is not a generic red.
            unrun=""
            sel=$(bash "$here/cloud_kinds.sh" get "$kind" selector 2>/dev/null)
            if [ -n "$sel" ] && [ "$sel" != - ] && [ -f "${ROOT:-$here/../..}/$sel" ]; then
                unrun=$(bash "$here/cloud_table.sh" rows "${ROOT:-$here/../..}/$sel" "$s" 2>/dev/null | while IFS= read -r u; do
                    awk -F'\t' -v u="$u" '$1 == u {f=1} END {exit !f}' "$d/units.tsv" 2>/dev/null || printf '%s ' "$u"; done)
            fi
            red="$red
RED: shard $s TIMEOUT: no rc recorded -- the shard's step hit its time limit (or the runner died) before the run finished; not a verdict on the code. Units not finished: ${unrun:-unknown (no table row list)}"
            # what it had already printed before the limit: a real failure is not hidden by the timeout
            err_lines "$s" "$d/errors.txt"
        elif [ "${rc:-}" != 0 ]; then
            # [K292] a suite's own limit that fired prints "(not a verdict on the code)". A shard is a TIMEOUT only if
            # every failing line kept is that phrase or make's `*** [`, and one section went red (a second one may have
            # failed without a line of its own); the run stays RED either way: nothing was measured.
            why="rc=${rc:-?} (nonzero or never written)"
            secs=$(sed -n 's/.*\*\*\* \[\(Makefile:[0-9]*: \)\{0,1\}\([^]]*\)\] Error.*/\2/p' "$d/errors.txt" 2>/dev/null |
                grep -vx test-shard | LC_ALL=C sort -u | tr '\n' ' ')
            secs=${secs% }
            if grep -qF '(not a verdict on the code)' "$d/errors.txt" 2>/dev/null; then
                if grep -vF '(not a verdict on the code)' "$d/errors.txt" | grep -qvF '*** [' || [[ $secs = *" "* ]]; then
                    why="$why, and a suite's own limit fired"
                else
                    why="TIMEOUT: a suite's own limit fired (rc=$rc); not a verdict on the code"
                fi
            fi
            [[ $secs != *" "* ]] || why="$why; sections red: $secs"
            red="$red
RED: shard $s $why"
            # the failing lines the record step kept, make's `*** [...] Error` among them
            err_lines "$s" "$d/errors.txt"
        fi
    done
    # REWEIGHT-DUE: the slowest shard's wall past the table's predicted slowest shard by the kind's margin
    due=""
    if [ -n "$kind" ] && [ "$slowest" -gt 0 ]; then
        sel=$(bash "$here/cloud_kinds.sh" get "$kind" selector 2>/dev/null)
        margin=$(bash "$here/cloud_kinds.sh" get "$kind" reweight_margin 2>/dev/null)
        plan=$(sed -n 's/^# predicted_shard_s=//p' "${ROOT:-$here/../..}/$sel" 2>/dev/null | head -1)
        case ${plan:-x}${margin:-x} in *[!0-9]*) ;; *)
            if [ $((slowest * 100)) -gt $((plan * (100 + margin))) ]; then
                due="REWEIGHT-DUE kind=$kind slowest=${slowest}s plan=${plan}s"; fi ;; esac
    fi
    { if [ -n "$red" ]; then echo "VERDICT RED"; elif [ -n "$infra" ]; then echo "VERDICT INFRA"; else echo "VERDICT GREEN"; fi
      for kv in "$@"; do echo "$kv"; done
      [ -z "$due" ] || echo "$due"
      echo "expected=$expected"
      printf '%s\n' "${body#$'\n'}"
      [ -z "$infra" ] || printf '%s\n' "${infra#$'\n'}"
      [ -z "$red" ] || printf '%s\n' "${red#$'\n'}"; } > "$out"
    [ -z "$red$infra" ] ;;
*) sed -n '2,/^set -u/p' "$0" | sed '$d; s/^# \{0,1\}//'; exit 64 ;;
esac
