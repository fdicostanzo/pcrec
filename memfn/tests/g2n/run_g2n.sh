#!/bin/sh
# run_g2n.sh -- G2-N: the blinded answer-and-read-bound test of artifacts
# compiled at -fmemfn-simd=armv8-a (neon_v_d27_extract.md; D27 author).
#
#   memfn/tests/g2n/run_g2n.sh [--serial] [--seed S] [--patterns N] [--work DIR]
#                  [--pcrec PATH] [--keep]
#
# One trailer line:  g2n: DONE rc=N patterns=.. reach=.. answered_reach=.. ...
# rc 0 = green; rc 1 = red (a FAIL line, a floor, a missing witness ...).
# On a host that is not arm64 it prints "g2n: SKIP ..." and the trailer with
# rc=0 skipped=1: a skip is loud in the log; make test's trailer does not
# count it (it reads the section as run, r229 F8); only the mech g2n arm
# scores it (a skipped arm, never a detection).
#
# Parallel by default: a pool of one job per CPU (xargs -P).  --serial runs
# the same jobs one at a time; the printed output is identical either way
# (every per-pattern result is a file, aggregated in pattern order).
#
# Self-test (the runner's own sabotage; each must turn the run red):
#   G2N_SABOTAGE=expect   pattern 0's first expected answer is corrupted
#   G2N_SABOTAGE=fault    the driver reads s[n] at HIGH on subject 0
#   G2N_SABOTAGE=noguard  the guard pages are not protected
#   G2N_SABOTAGE=hang     the driver spins on subject 0 at LOW
#   G2N_SABOTAGE=iff      the compile-surface IFF expectation is inverted
#   G2N_SABOTAGE=floor    both floors are raised above any possible count
#
# Wiring (lane g2nwire): `make test-memfn-g2n` runs this from the repo root; the
# default --pcrec is the repo build/pcrec (ROOT = three levels above this file).
#
# Scope: writes only under $PCREC_TMPDIR (default /var/tmp/pcrec-$USER).
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../../.." && pwd)   # repo root (wired from memfn/tests/g2n/)

SEED=20261212
PATTERNS=700
SERIAL=0
KEEP=0
PCREC=$ROOT/build/pcrec
WORK=
while [ $# -gt 0 ]; do
    case $1 in
        --serial) SERIAL=1 ;;
        --seed) SEED=$2; shift ;;
        --patterns) PATTERNS=$2; shift ;;
        --work) WORK=$2; shift ;;
        --pcrec) PCREC=$2; shift ;;
        --keep) KEEP=1 ;;
        *) echo "run_g2n.sh: unknown argument $1" >&2; exit 2 ;;
    esac
    shift
done

# --- FLOORS (K35: measured, less ~10 %, as literals) -----------------------
# Measured 2026-12-12 at the defaults above (seed 20261212, 700 patterns,
# up to 240 subjects/pattern) on the M1 Max (arm64, 10 cores) with the cell's
# prebuilt build/pcrec: reach = 152 artifacts whose MEMFN_FORMS carries a
# span-vector@ token; answered runs of those artifacts (subject x placement
# x compiler, the -fmemfn-simd arm, all three answers equal to python re) =
# 143828.  Floors = measured less ~10 %: 152 -> 137, 143828 -> 129400.  They hold ONLY at the default seed and size:
# a run with --seed/--patterns other than the defaults reports the counts
# and does not floor them (the trailer says floors=off).
REACH_FLOOR=137
RUNS_FLOOR=129400
DEFAULT_RUN=1
[ "$SEED" = 20261212 ] && [ "$PATTERNS" = 700 ] || DEFAULT_RUN=0
if [ "${G2N_SABOTAGE:-}" = floor ]; then
    REACH_FLOOR=1000000; RUNS_FLOOR=1000000000; DEFAULT_RUN=1
fi

# --- host ------------------------------------------------------------------
arch=$(uname -m)
case $arch in
    arm64|aarch64) ;;
    *)
        echo "g2n: SKIP host is $arch, not arm64: G2-N tests the armv8-a SIMD target and runs only on an arm64 host"
        echo "g2n: DONE rc=0 skipped=1 patterns=0 reach=0 answered_reach=0"
        exit 0 ;;
esac

if [ -z "${PCREC_TMPDIR:-}" ]; then PCREC_TMPDIR=/var/tmp/pcrec-$(id -un); fi
( umask 077; mkdir -p "$PCREC_TMPDIR" )
export PCREC_TMPDIR TMPDIR=$PCREC_TMPDIR
[ -n "$WORK" ] || WORK=$PCREC_TMPDIR/scratch/g2n/run.$$
rm -rf "$WORK"
mkdir -p "$WORK/res" || exit 2

# GNU timeout (bare `timeout` on the Mac is GNU; gtimeout/gnutimeout elsewhere)
TB=
for t in gnutimeout gtimeout timeout; do
    if command -v $t >/dev/null 2>&1 && $t --version 2>/dev/null | grep -q GNU; then TB=$t; break; fi
done
missing=
[ -n "$TB" ] || missing="$missing GNU-timeout"
for t in gcc-16 gcc python3; do command -v $t >/dev/null 2>&1 || missing="$missing $t"; done
[ -x "$PCREC" ] || missing="$missing $PCREC"
if [ -n "$missing" ]; then
    echo "g2n: FAIL missing tools:$missing"
    echo "g2n: DONE rc=1 patterns=0 reach=0 answered_reach=0"
    exit 1
fi
export G2N_TIMEOUT_BIN=$TB

if [ "$SERIAL" = 1 ]; then NJ=1; else NJ=$(sysctl -n hw.ncpu 2>/dev/null || nproc 2>/dev/null || echo 4); fi

echo "g2n: seed=$SEED patterns=$PATTERNS pcrec=build/pcrec target=-fmemfn-simd=armv8-a control=-fno-memfn-simd"

i=0
while [ $i -lt "$PATTERNS" ]; do echo $i; i=$((i + 1)); done |
    xargs -P "$NJ" -I{} python3 -I "$HERE/g2n_job.py" --seed "$SEED" --index {} \
        --work "$WORK" --pcrec "$PCREC"

# --- aggregate, in pattern order ------------------------------------------
missing_res=0
i=0
: > "$WORK/all.txt"
while [ $i -lt "$PATTERNS" ]; do
    f=$WORK/res/$(printf %05d $i).txt
    if [ -f "$f" ]; then cat "$f" >> "$WORK/all.txt"; else missing_res=$((missing_res + 1)); fi
    i=$((i + 1))
done

awk -v reach_floor=$REACH_FLOOR -v runs_floor=$RUNS_FLOOR -v floors=$DEFAULT_RUN \
    -v missing_res=$missing_res -v want=$PATTERNS '
function kv(k,   i, a) { for (i = 1; i <= NF; i++) { split($i, a, "="); if (a[1] == k) return a[2] } return "" }
/^P / {
    np++
    if (kv("refused") == "1") refused++
    reach += kv("reach")
    runs += kv("answered_reach")
    if (kv("reach") == 1) reach_runs_all += kv("runs_on")
    srf += kv("surface_refused")
    if ($NF == "FAIL") nfailpat++
    fam = kv("fam"); famn[fam]++; if (kv("reach") == 1) famr[fam]++
}
/^FAIL / { print; nfail++ }
END {
    rc = 0
    for (f in famn) line = line sprintf(" %s=%d/%d", f, famr[f] + 0, famn[f])
    n = split(line, parts, " "); # sort the family census for a stable print
    for (i = 1; i <= n; i++) for (j = i + 1; j <= n; j++) if (parts[j] < parts[i]) { t = parts[i]; parts[i] = parts[j]; parts[j] = t }
    s = ""; for (i = 1; i <= n; i++) if (parts[i] != "") s = s " " parts[i]
    print "g2n: families (reaching/total):" s
    if (missing_res > 0 || np != want) { print "g2n: FAIL " missing_res " pattern results missing"; rc = 1 }
    if (nfail > 0) { print "g2n: FAIL " nfail " failure lines on " nfailpat " patterns"; rc = 1 }
    if (floors) {
        if (reach < reach_floor) { print "g2n: FAIL reach " reach " < floor " reach_floor " (a space that never builds a NEON block proves nothing)"; rc = 1 }
        if (runs < runs_floor) { print "g2n: FAIL answered runs of reaching artifacts " runs " < floor " runs_floor; rc = 1 }
    }
    if (reach == 0) { print "g2n: FAIL reach 0"; rc = 1 }
    printf "g2n: compile surface: %d refusals under -march=armv8-a+nosimd / -mgeneral-regs-only (gcc-16, clang), all where MEMFN_FORMS names an arm64 level\n", srf
    printf "g2n: DONE rc=%d patterns=%d refused=%d reach=%d reach_floor=%s answered_reach=%d/%d runs_floor=%s failing_patterns=%d floors=%s\n", \
        rc, np, refused + 0, reach, (floors ? reach_floor : "-"), runs, reach_runs_all + 0, \
        (floors ? runs_floor : "-"), nfailpat + 0, (floors ? "on" : "off")
    exit rc
}' "$WORK/all.txt"
rc=$?
if [ "$KEEP" = 0 ] && [ $rc = 0 ]; then rm -rf "$WORK"; else echo "g2n: work kept at $WORK" >&2; fi
exit $rc
