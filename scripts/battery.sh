#!/usr/bin/env bash
# scripts/battery.sh — [TT-12] STEP 1 item 5: battery_v5, the manager's
# merge/close validation chain as ONE detached, self-logging run.
#
# STAGES, IN ORDER: test -> strict -> axes -> san -> alloc -> lint -> mech
# -> recidentity.
# `recidentity` is new here (D136, 2026-09-30): `make test-recursion-identity`,
# the recursion landing gate. It sat red on main unnoticed because it was
# opt-in and nothing counted it. It is a battery stage and NOT a `make test`
# section because it builds a SECOND, pinned pre-producer compiler via
# `git archive` (~35 min on the Mac) and sweeps the whole corpus on four axes.
# It is LAST so its ~35 min never delays the verdicts of the stages before it,
# and it needs the repo's full git history (`tests/codegen/
# run_recursion_identity.sh` SKIPs loudly without one — read its stage log).
# `alloc` is new here ([REVW.U L5-R1]/D110, 2026-09-18): `make alloc`, the
# allocation-failure injector's own opt-in target (tests/core/alloc_check.c,
# tests/core/CLAUDE.md), given a home in the merge/close battery rather than
# left to run only when someone remembers — it was ~70s on ubuntubudu at
# landing (measure darwin's own cost before trusting that number here).
# Placed after `san` (a separate build axis, same shape) and before `lint`
# (cheap, unrelated) — it does not belong inside `test` itself (D110: the
# per-witness floors stay opt-in; `make test`'s own resource section 2b
# gained a coarser rc-level check on the SAME instrument, not the per-witness
# detail this stage runs).
# `axes` is new here ([TT-12] STEP 2, Frank's ruling 2026-09-03: "2 yes" —
# test-axes joins the union battery once STEP 1's pairwise wall fits the
# day/night rule). Every other stage's SHAPE is this row's own STEP 1
# measurement, not carried over from the manager's earlier ad-hoc
# battery_v4.sh unchanged:
#   - `test`  : $(TEST_MAKE_J) / PROCS=$(TEST_PROCS), defaulting to
#     `-j4 PROCS=3` — MEASURED (docs/dev/lanes/tt12b_report.md's K44
#     table): of the three shapes tried (-j12 PROCS=1: 1674s, rc=2, the
#     resource CPU-cap cell reds; -j4 PROCS=3: 1115s, rc=0, clean; -j2
#     PROCS=6: 1792s, rc=0, clean), -j4 PROCS=3 is BOTH the fastest and
#     the only one with zero failures — the default here. battery_v4 ran
#     plain `make -k -j12 test` (PROCS=nproc internally, uncapped), the
#     K44 double-parallelism shape (load 47.61 measured, TT-12 STEP 0 §5).
#   - `axes`  : tests/axes/run_axes.sh's own [TT-12] STEP 1 pairing (two
#     axes concurrently at PROCS=nproc/2 each) — battery_v4 never ran this
#     stage at all.
#   - `san`   : $(SAN_PROCS)-way `-P` over the serial script loop for the
#     30 structurally single-process scripts (item 3), after the D77
#     concurrent-vs-sequential check on the five whole-corpus identity
#     scripts found no shared-resource contention — see the report.
#     battery_v4 ran this fully serial (109.6 min at ~1.9 of 12 cores
#     busy, [TT-12] STEP 0 §2).
#   - `mech`  : PROCS=6, not battery_v4's PROCS=4 — [TT-8]'s own measured
#     setting (28:43 vs 36:36 on the 118-row matrix, byte-identical rows),
#     which battery_v4 was contradicting.
#   - `strict`/`lint` are unchanged (already fast, already whole-box-idle
#     by their own nature — [TT-12] STEP 0 §1: strict 10s, lint 50s).
#
# Runs DETACHED under setsid with a PID file, waits for nothing — a lane or
# the manager launches this and polls the log/trailer at its own cron tick
# (docs/dev/learnings.md §6: artifacts, never process greps). One heavy
# suite at a time on this box (memory `pcrec-box-concurrency`) — do not
# launch this alongside another lane's own heavy run or a pcrec-bench
# window; check `uptime` first.
#
# Usage: scripts/battery.sh [LOGDIR]
#   LOGDIR   directory for the per-stage logs + PID file (default:
#            build/battery_<timestamp>/, created if missing). Printed on
#            stdout before detaching so the caller can start polling.
#
# SIMULATE ([MONITOR-QUEUE], Frank 2026-10-24): BATTERY_SIMULATE=NAME[:STAGE]
# replaces ONLY each stage's payload (the `case "$stage"` of make commands)
# with sim_payload, a fake that writes a few log lines, sleeps SIM_STEP s (2)
# and exits with a scripted rc. Everything else is the real path: setsid
# detach, battery.pid, the trailer, the START/END/DONE lines, the stage list.
# The box lock is NOT taken (a simulated run must never wait behind, or block,
# a real suite). Scenarios (sim_payload): green; red[:STAGE=axes] (that stage
# exits 2, later stages still run); quiet[:STAGE=san] (that stage prints one
# line then sleeps SIM_QUIET s (12) silently); die[:STAGE=alloc] (the battery
# is SIGKILLed at that stage: no END, no DONE line); burst (strict and axes
# take 0 s: two ENDs within milliseconds). The trailer's second line records
# `== SIMULATED scenario=...` so a simulated log can never pass for a real one.
set -u

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR" || exit 9
. "$ROOT_DIR/scripts/tmpdir.sh"    # TMPDIR -> PCREC_TMPDIR (/var/tmp/pcrec-<user>)

# [MACPORT] util-linux setsid (used below to detach) is absent on macOS.
# Same perl POSIX::setsid() replacement scripts/watchdog uses — see that
# script's own comment for the verification (pid==sid==pgid, identical to
# setsid(1)) and for why the wrapper below needs `exec`: without it, the
# backgrounded `bash -c "..."` job's own subshell would be a SEPARATE,
# un-killable process from the detached battery run, which is exactly the
# failure this file's whole "detached, self-logging" design depends on
# not happening.
if command -v setsid >/dev/null 2>&1; then
    _battery_setsid() { exec setsid "$@"; }
else
    _battery_setsid() {
        exec perl -e 'use POSIX qw(setsid); setsid(); exec { $ARGV[0] } @ARGV or exit 127;' -- "$@"
    }
fi
# [MACPORT] tests/lib/ncpu.sh / loadavg.sh: real darwin sources for
# `nproc`/`/proc/loadavg` (this file's own AXES_PROCS default and the
# trailer's load line, below) instead of a silent 2/0.
. "$ROOT_DIR/tests/lib/ncpu.sh"
. "$ROOT_DIR/tests/lib/loadavg.sh"
# [SANTRIAGE] tests/lib/cc_resolve.sh: the `san`/`lint` stages below compile
# the COMPILER AXIS directly via top-level `make` rules ($(CC), the
# Makefile's own `CC ?= gcc` default) rather than through any test script's
# own CC resolution (tests/harness/run.sh's cc_resolve.sh use, fixed at
# c480414c, covers only the COMPILEE axis inside the harness). On this box
# bare `gcc`/`cc` is Apple clang, which REJECTS `-fsanitize=leak` outright
# ("unsupported option ... for target arm64-apple-darwin") and has no
# `-fanalyzer` at all — so `make san`/`make lint` failed/no-opped in zero
# seconds under the [TT-12] battery's first-ever darwin run
# (docs/dev/lanes/santriage_report.md). gcc-16 accepts both (verified: a
# direct `gcc-16 -fsanitize=address,undefined,leak -c` on the exact failing
# TU succeeds; `gcc-16 -fanalyzer -fsyntax-only` succeeds). Resolve once
# here and pass it explicitly to those two stages only — `test`/`strict`/
# `axes`/`mech` build fine under plain ISO C with whatever $(CC) already is
# and are unaffected by this fix, so their result stays exactly what it was.
. "$ROOT_DIR/tests/lib/cc_resolve.sh"

TS="$(date +%Y%m%d_%H%M%S)"
LOGDIR="${1:-$ROOT_DIR/build/battery_$TS}"
mkdir -p "$LOGDIR"
PIDFILE="$LOGDIR/battery.pid"
TRAILER="$LOGDIR/trailer.log"

# [TT-12] STEP 1 item 4 (K44) — the test stage's own outer-make -j /
# inner-suite PROCS split; see docs/dev/lanes/tt12b_report.md's table.
# Overridable so a re-measurement doesn't require editing this file.
TEST_MAKE_J="${TEST_MAKE_J:-4}"
TEST_PROCS="${TEST_PROCS:-3}"
# [TT-8] mech's own measured setting, not battery_v4's PROCS=4.
MECH_PROCS="${MECH_PROCS:-6}"
# item 3 — san's -P width over the 30 structurally single-process scripts.
SAN_PROCS="${SAN_PROCS:-4}"
# item 1 — pairwise axes; run_axes.sh derives PROCS/2 itself from whatever
# PROCS it is given, so this is the PRE-pairing width (nproc by default).
AXES_PROCS="${AXES_PROCS:-$NCPU}"

# sim_payload STAGE: the ONLY payload that runs under BATTERY_SIMULATE (see the header)
sim_payload() {
    local stage=$1 name=${BATTERY_SIMULATE%%:*} arg="" step=${SIM_STEP:-2} rc=0
    case "$BATTERY_SIMULATE" in *:*) arg=${BATTERY_SIMULATE#*:} ;; esac
    echo "simulated payload for stage $stage (scenario $BATTERY_SIMULATE)"
    case "$name:$stage" in burst:strict|burst:axes) step=0 ;; esac
    [ "$step" = 0 ] || sleep "$step"
    echo "simulated output line 1 of stage $stage"
    if [ "$name" = quiet ] && [ "$stage" = "${arg:-san}" ]; then echo "simulated stage $stage going quiet"; sleep "${SIM_QUIET:-12}"; fi
    if [ "$name" = die ] && [ "$stage" = "${arg:-alloc}" ]; then echo "simulated stage $stage: battery killed"; kill -9 $$; sleep 5; fi
    if [ "$name" = red ] && [ "$stage" = "${arg:-axes}" ]; then echo "simulated FAIL in stage $stage"; rc=2; fi
    echo "simulated output line 2 of stage $stage"
    return $rc
}

run_battery() {
    local overall=0 rc
    {
        echo "== battery_v5 start $(date -Iseconds) on $(git rev-parse --short HEAD 2>/dev/null || echo unknown)"
        echo "== load at start: $(uptime)"
        echo "== shape: test -j$TEST_MAKE_J PROCS=$TEST_PROCS | axes PROCS=$AXES_PROCS (paired) | san -P$SAN_PROCS | mech PROCS=$MECH_PROCS"
    } >> "$TRAILER"

    # BATTERY_STAGES (added 2026-09-09, K54): space-separated stage subset,
    # default all of them. Exists because darwin san is K54-pathological (gcc
    # libasan on arm64 — minutes per trivial compile); until that
    # investigation rules, a Mac battery runs BATTERY_STAGES="test strict
    # axes lint mech" and san rides the Linux executor channel. The trailer
    # records the chosen set so a reduced run can never masquerade as full.
    local stages="${BATTERY_STAGES:-test strict axes san alloc lint mech recidentity}"
    echo "== stages: $stages" >> "$TRAILER"
    [ -n "${BATTERY_SIMULATE:-}" ] && echo "== SIMULATED scenario=$BATTERY_SIMULATE (no real stage runs)" >> "$TRAILER"
    for stage in $stages; do
        local slog="$LOGDIR/$stage.log"
        echo "== stage $stage START $(date -Iseconds) load=$(load3)" >> "$TRAILER"
        if [ -n "${BATTERY_SIMULATE:-}" ]; then
            sim_payload "$stage" > "$slog" 2>&1
        else
        case "$stage" in
            test)
                # ARTSIZE_COMMIT=1: the full battery is main's deliberate run, the one that updates the committed
                # docs/dev/artifact_size_log.tsv (lane wtclean, 2026-11-25; ordinary runs write the temp root).
                # ENC_MAX_BLOCKS=0: test-encoding-checks' §8.5 differential over the whole corpus, not `make test`'s
                # 250-block slice (docs/testing.md "The encoding seam's checks").
                ARTSIZE_COMMIT=1 ENC_MAX_BLOCKS=0 make -k -j"$TEST_MAKE_J" PROCS="$TEST_PROCS" test > "$slog" 2>&1
                ;;
            strict)
                make strict > "$slog" 2>&1
                ;;
            axes)
                # [CC-DIFF] STEP 2 (2026-09-04, manager's ruling): AXES_FULL=1
                # is what makes the battery's axes stage sweep the FULL set.
                # tests/axes/run_axes.sh runs the `--vm-entry-shape` ordinal's
                # two REACHABLE-BY-DEFAULT rungs unconditionally and its other
                # two only under this env, so the day's `make test-axes` pays
                # two extra corpus runs and the battery pays four. The battery
                # is where the whole product belongs; the day's suite is where
                # four permanent full-corpus runs were judged too much.
                #
                # [AXBATCH] (2026-09-10, lane axbatch, docs/dev/lanes/
                # axbatch_report.md): HARNESS_BATCH=64 measured green here —
                # identical answer-identity/refusal counts per axis, wall
                # well under the 5h37m/5h45m unbatched precedent this stage
                # has run at in the last two batteries. NOT ACTIVATED — the
                # one-line swap below is commented pending the manager's own
                # timing (the standing "no merge mid-battery" rule: this
                # activates at the START of a battery, never mid-run).
                # ACTIVATED 2026-09-10 (manager, at the post-s5 belt-and-
                # suspenders battery — the double-duty run that validates
                # this line and gives [TT-4M-TIME] its clean number).
                AXES_FULL=1 HARNESS_BATCH=64 PROCS="$AXES_PROCS" make test-axes > "$slog" 2>&1
                ;;
            san)
                SAN_PROCS="$SAN_PROCS" make CC="$CC" san > "$slog" 2>&1
                ;;
            alloc)
                # [REVW.U L5-R1]/D110: an ordinary build+test shape (the
                # `test`/`strict` pattern, no $CC override) — the allocator
                # injector needs no sanitizer/analyzer support from the
                # toolchain, unlike `san`/`lint`'s own darwin-clang problem.
                make alloc > "$slog" 2>&1
                ;;
            lint)
                make CC="$CC" lint > "$slog" 2>&1
                ;;
            mech)
                PROCS="$MECH_PROCS" make mech > "$slog" 2>&1
                ;;
            recidentity)
                # D136: an ordinary build+test shape (no $CC override). The
                # verdict is make's own rc (`*** [test-recursion-identity]
                # Error` in the stage log), like every other stage here.
                make test-recursion-identity > "$slog" 2>&1
                ;;
        esac
        fi
        rc=$?
        echo "== stage $stage rc=$rc END $(date -Iseconds)" >> "$TRAILER"
        [ "$rc" -ne 0 ] && overall=1
    done

    echo "== BATTERY DONE rc=$overall $(date -Iseconds)" >> "$TRAILER"
}

echo "battery.sh: logging to $LOGDIR (trailer: $TRAILER)"
echo "battery.sh: poll the trailer for stage START/END/rc lines and the final '== BATTERY DONE rc=' line"
if [ -n "${BATTERY_SIMULATE:-}" ]; then echo "battery.sh: SIMULATED ($BATTERY_SIMULATE): fake stage payloads, no box lock"
else echo "battery.sh: takes the box lock (scripts/boxlock status); a wait for another holder is logged in setsid.log"; fi

# THE BOX LOCK ([runkit], scripts/boxlock): the battery holds it for its whole
# run (every stage is heavy; the stages that take it themselves — mech,
# test-axes — nest under it). It waits for a holder, naming it in setsid.log;
# PCREC_BOXLOCK=0 opts out.
if [ -n "${BATTERY_SIMULATE:-}" ]; then LOCKCMD=(); else LOCKCMD=("$ROOT_DIR/scripts/boxlock" run --label battery --); fi
_battery_setsid ${LOCKCMD[@]+"${LOCKCMD[@]}"} bash -c "$(declare -f run_battery sim_payload); ROOT_DIR=$(printf '%q' "$ROOT_DIR"); cd \"\$ROOT_DIR\"; LOGDIR=$(printf '%q' "$LOGDIR"); TRAILER=$(printf '%q' "$TRAILER"); TEST_MAKE_J=$(printf '%q' "$TEST_MAKE_J"); TEST_PROCS=$(printf '%q' "$TEST_PROCS"); MECH_PROCS=$(printf '%q' "$MECH_PROCS"); SAN_PROCS=$(printf '%q' "$SAN_PROCS"); AXES_PROCS=$(printf '%q' "$AXES_PROCS"); CC=$(printf '%q' "$CC"); BATTERY_SIMULATE=$(printf '%q' "${BATTERY_SIMULATE:-}"); SIM_STEP=$(printf '%q' "${SIM_STEP:-2}"); SIM_QUIET=$(printf '%q' "${SIM_QUIET:-12}"); run_battery" \
    < /dev/null > "$LOGDIR/setsid.log" 2>&1 &
echo $! > "$PIDFILE"
disown
echo "battery.sh: detached, pid $(cat "$PIDFILE")"
