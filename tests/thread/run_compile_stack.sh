#!/usr/bin/env bash
# tests/thread/run_compile_stack.sh — [DD-10]: pcrec_compile() FITS the C-stack
# budget docs/spec/limits.md §3.10 states, on a thread of exactly that size.
#
# [TS-4]'s run_stackdepth_tests.sh asks this of a GENERATED MATCHER; this asks
# it of the COMPILER, which is a library a caller may run on any thread (D19).
# No sanitizer, for that script's reason: a sanitizer changes the stack a call
# needs.
#
# WHAT BOUNDS THE STACK, and so what the arms are. The compiler's recursion is
# bounded by the pattern's paren nesting, which the parser caps at
# PCREC_MAX_GROUP_DEPTH (250, PCRE2's own number); everything as long as the
# PATTERN rather than as deep as it (a concatenation, an alternation, a run of
# assertions) must be walked iteratively. So:
#
#   DEPTH  (tests/growth/depth_families.tsv, run by tests/growth/run_growth.py
#          --depth-only: [GROWTH-SWEEP] absorbed the table, which is not
#          kept here any more) each nesting family at depth 250 compiles on a COMPILE_STACK-byte
#          thread, and at 251 is refused by name ("parentheses are too deeply
#          nested"), never a crash. The families are the shapes measured worst
#          per level, plus the calls and the compound route (limits.md §3.10
#          names the worst).
#   UNBUILT a construct pcrec refuses as not implemented yet (conditionals,
#          branch reset) is refused by name at depth 250. When one lands this
#          arm fails, and the family moves to DEPTH and is measured.
#   WIDTH  each long-chain family COMPILES on the same thread, at a length
#          (2,000-100,000 elements) where a walk that recursed once per element
#          would need more than COMPILE_STACK even at a 48-byte frame — the
#          [DD-10] crash was 48 bytes per alternative in pcrec_minw. A refusal
#          is a failure: it would stop the compile before the walks it loads.
#          One row runs on a smaller thread (ALT_STACK): its walk is reached
#          only while the DFA is built, a few thousand alternatives at most.
#   MEMORY a chain's compile memory is about linear in its length, not its
#          square (K150: the landmark walk copied the prefix once per candidate,
#          2.5 GB at 4,000 elements). The chain compiles under a data cap
#          several times what it needs and far below what a copy per element
#          needs; the same compile under a cap below its need is refused "out
#          of memory", or the cap bounds nothing. And a pattern the emitted-code
#          limit refuses is refused in a small fraction of what its work would
#          take (K151 a call chain, K165 a call ring, K154 a pattern longer
#          than the limit itself): each under a data cap, with a control that
#          runs out of memory under the same cap when the limits are lifted.
#   CONTROL the same depth-250 pattern on a CONTROL_STACK-byte thread, below
#          the compiler's baseline, MUST die by signal. Without it a green run
#          is consistent with a driver that never ran the compile on the
#          thread it sized, or a guard page that catches nothing.
#
# A case that neither prints its line nor dies by a signal (the driver could
# not start, the timeout fired) is a failure in every arm.
#
# Every case prints its measured high-water mark (RECORD lines), which is where
# limits.md §3.10's numbers come from. COMPILE_STACK is read from
# `pcrec --list-limits` (PCREC_COMPILE_STACK_BUDGET), so this script and the
# spec cannot hold two copies of the number.
#
# THE BUDGET IS MEASURED AT THE DEFAULT BUILD FLAGS. A library built with other
# CFLAGS (an -O0 build uses several times the stack) is not what §3.10
# describes, so the script SKIPS, saying so, when make passes CFLAGS that did
# not come from the Makefile itself (COMPILE_STACK_CFLAGS_ORIGIN, make's
# $(origin CFLAGS); unset when run by hand, which assumes the default).
#
# Usage: bash tests/thread/run_compile_stack.sh
# Env:   CC (default gcc), KEEP=1, LIBPCREC (default <root>/build/libpcrec.a),
#        PCREC (default <root>/build/pcrec), COMPILE_STACK_CFLAGS_ORIGIN and
#        COMPILE_STACK_CFLAGS (set by make test-stackdepth)

set -u

. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
. "$ROOT_DIR/tests/lib/cc_resolve.sh"
. "$ROOT_DIR/tests/lib/timeout_bin.sh"
LIBPCREC="${LIBPCREC:-$ROOT_DIR/build/libpcrec.a}"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
KEEP="${KEEP:-0}"

case "${COMPILE_STACK_CFLAGS_ORIGIN:-file}" in
    file|undefined) ;;
    *)
        echo "SKIP: run_compile_stack.sh: the library was built with CFLAGS='${COMPILE_STACK_CFLAGS:-}' (from the ${COMPILE_STACK_CFLAGS_ORIGIN}), not the Makefile's default; docs/spec/limits.md §3.10's budget is measured at the default flags"
        exit 0 ;;
esac

limit() {   # limit NAME — its value from `pcrec --list-limits`
    "$TIMEOUT_BIN" 60 "$PCREC" --list-limits 2>/dev/null |
        awk -F'\t' -v n="$1" '$1 == n { print $2 }'
}
COMPILE_STACK="$(limit PCREC_COMPILE_STACK_BUDGET)"   # limits.md §3.10's budget
DEPTH="$(limit PCREC_MAX_GROUP_DEPTH)"
CONTROL_STACK=32768       # below the baseline every compile pays
case "$COMPILE_STACK$DEPTH" in
    ''|*[!0-9]*)
        echo "FAIL: [DD-10] could not read PCREC_COMPILE_STACK_BUDGET/PCREC_MAX_GROUP_DEPTH from '$PCREC --list-limits' (got '$COMPILE_STACK', '$DEPTH')"
        echo; echo "== Summary =="; echo "checks passed: 0"; echo "checks failed: 1"
        exit 1 ;;
esac

WORKDIR="$(mktemp -d "$TMPDIR/tmp.XXXXXXXXXX")"
cleanup() {
    if [ "$KEEP" = "1" ]; then echo "run_compile_stack.sh: KEEP=1, temp dir: $WORKDIR" >&2
    else rm -rf "$WORKDIR"; fi
}
trap cleanup EXIT

pass=0; fail=0
ok()     { echo "PASS: $*"; pass=$((pass + 1)); }
bad()    { echo "FAIL: $*"; fail=$((fail + 1)); }
record() { echo "RECORD: $*"; }

summary() {
    echo
    echo "== Summary =="
    echo "checks passed: $pass"
    echo "checks failed: $fail"
    [ "$fail" -eq 0 ]
    exit $?
}

DRIVER="$WORKDIR/compile_stack_driver"
# shellcheck disable=SC2086
if ! $CC -O2 -std=gnu11 -Wall -Wextra -I"$ROOT_DIR/lib" -o "$DRIVER" \
        "$SCRIPT_DIR/compile_stack_driver.c" "$LIBPCREC" -lpthread -lm \
        >"$WORKDIR/driver.log" 2>&1; then
    bad "[DD-10] could not build compile_stack_driver.c against $LIBPCREC: $(head -3 "$WORKDIR/driver.log")"
    summary
fi

# The DEPTH arm and the CONTROL run on tests/growth/growth_driver.c: the control
# must exercise the driver whose guard it vouches for (r73 HOUSE-1). The WIDTH
# and UNBUILT arms still use compile_stack_driver.c (their deletion is a plan row).
GDRIVER="$WORKDIR/growth_driver"
# shellcheck disable=SC2086
if ! $CC -O2 -std=gnu11 -Wall -Wextra -I"$ROOT_DIR/lib" -o "$GDRIVER" \
        "$ROOT_DIR/tests/growth/growth_driver.c" "$LIBPCREC" -lpthread -lm \
        >"$WORKDIR/gdriver.log" 2>&1; then
    bad "[DD-10] could not build tests/growth/growth_driver.c against $LIBPCREC: $(head -3 "$WORKDIR/gdriver.log")"
    summary
fi

# rep <string> <count> — <string> repeated <count> times.
rep() { local s="" i; for ((i = 0; i < $2; i++)); do s+="$1"; done; printf '%s' "$s"; }

# nest <open> <core> <close> <depth> [<pre> [<post>]] — the pattern nested
# <depth> levels deep, between <pre> and <post>. <open> is a printf format
# given the level's index, so a family whose groups must differ (named groups)
# can number them; <post> is one given the depth, so it can name the innermost
# group; a format with no conversion prints as itself. A <core> holding a
# conversion is printed once per level, given the group numbers 1..<depth>
# (`\\%d`: one backreference to every group, `\1\2…\N`); one with none
# prints as itself.
nest() {
    local i el
    printf '%s' "${5:-}"
    for ((i = 0; i < $4; i++)); do
        # shellcheck disable=SC2059
        printf -v el "$1" "$i"; printf '%s' "$el"
    done
    case "$2" in
        *%*) for ((i = 1; i <= $4; i++)); do
                 # shellcheck disable=SC2059
                 printf -v el "$2" "$i"; printf '%s' "$el"
             done ;;
        *)   printf '%s' "$2" ;;
    esac
    rep "$3" "$4"
    # shellcheck disable=SC2059
    printf "${6:-}" "$4"
}

# chain <depth-free element printf format> <count> <separator> — element i is
# printf "$1" i, so alternatives are distinct (nothing folds them away).
chain() {
    local i el out=""
    for ((i = 0; i < $2; i++)); do
        [ "$i" -gt 0 ] && out+="$3"
        # shellcheck disable=SC2059
        printf -v el "$1" "$i"
        out+="$el"
    done
    printf '%s' "$out"
}

# run <label> <stack> <pattern-file> [features [engine]] — sets RC_LINE and
# HOW: `ran` (the driver printed its line and exited 0), `died` (killed by a
# signal, rc >= 128: the overflow the guard catches) or `error` (anything
# else: the driver could not start, or the timeout fired, rc 124, which is no
# evidence about the stack either way). Only `ran` prints a RECORD line.
run() {
    local label="$1" stack="$2" pf="$3"; shift 3
    local out rc
    out="$("$TIMEOUT_BIN" 300 "$DRIVER" "$stack" "$pf" "$@" 2>"$WORKDIR/run.err")"
    rc=$?
    RC_LINE="$out"
    if [ "$rc" -eq 0 ] && [ -n "$out" ]; then
        HOW=ran; record "$label stack=$stack ${out%% msg=*}"
    elif [ "$rc" -ge 128 ]; then
        HOW=died; RC_LINE="killed, exit $rc"
    else
        HOW=error; RC_LINE="exit $rc: $(head -2 "$WORKDIR/run.err")"
    fi
}

# ---- DEPTH ----------------------------------------------------------------
# The depth table is tests/growth/depth_families.tsv ([GROWTH-SWEEP]: one table,
# not two; its header carries what each family is for). Every row is a pair
# (owner ruling limit-test-criteria): a LIMIT cell at depth 250 that must compile on the
# COMPILE_STACK-byte thread and run its matcher, and its STABILITY twin at 251 that must be
# refused by name ("parentheses are too deeply nested"); tests/growth/run_growth.py runs them
# (uncapped column only; the memory ladder is `make test-growth`'s).
growth_out="$("$TIMEOUT_BIN" 3000 python3 -I "$ROOT_DIR/tests/growth/run_growth.py" --depth-only 2>&1)"
growth_rc=$?
printf '%s\n' "$growth_out" | grep -E '^(RECORD|FAIL|KNOWN-RED|FIXED-RED):'
gp="$(printf '%s\n' "$growth_out" | sed -n 's/^runs passed: //p')"
gf="$(printf '%s\n' "$growth_out" | sed -n 's/^runs failed: //p')"
# THE POPULATION IS COUNTED (learnings §3, populations nobody counts): two cells
# per table row, and never fewer than DEPTH_FLOOR, so a deleted row, a stale
# ONLY= or an empty selection cannot read as a smaller green. Each count line
# is tested on its own (a missing line must not vanish into the other's
# digits), and the runner's own exit status is a verdict too.
DEPTH_FLOOR=66
depth_rows="$(grep -cvE '^(#|$)' "$ROOT_DIR/tests/growth/depth_families.tsv")"
case "$gp" in ''|*[!0-9]*) gp_bad=1 ;; *) gp_bad=0 ;; esac
case "$gf" in ''|*[!0-9]*) gf_bad=1 ;; *) gf_bad=0 ;; esac
if [ "$gp_bad" -eq 1 ] || [ "$gf_bad" -eq 1 ]; then
    bad "[DD-10] the depth arm (tests/growth/run_growth.py --depth-only) printed no \"runs passed\" / \"runs failed\" count (rc $growth_rc): $(printf '%s' "$growth_out" | tail -3)"
elif [ "$growth_rc" -ne 0 ] && [ "$gf" -eq 0 ]; then
    bad "[DD-10] the depth arm exited $growth_rc with no failed cell counted: $(printf '%s' "$growth_out" | tail -3)"
elif [ $((gp + gf)) -ne $((2 * depth_rows)) ] || [ $((gp + gf)) -lt "$DEPTH_FLOOR" ]; then
    bad "[DD-10] the depth arm ran $((gp + gf)) cells; the table has $depth_rows rows (2 cells each, floor $DEPTH_FLOOR): the population shrank or the selection is empty"
else
    pass=$((pass + gp)); fail=$((fail + gf))
    [ "$gf" -eq 0 ] && echo "PASS: $gp depth cells (every family at $DEPTH compiles on a $COMPILE_STACK-byte thread, at $((DEPTH + 1)) is refused by name)"
fi

# pattern <cell id> — a depth cell's pattern, from the same table.
cell_pattern() { python3 -I "$ROOT_DIR/tests/growth/run_growth.py" --pattern "$1"; }

# The compound families' REACH: each depth-250 pattern must take the
# compound route, or the family measures a plain compile under another name.
for name in compound litcompound; do
    if "$TIMEOUT_BIN" 300 "$PCREC" -p rx --features all -o "$WORKDIR/$name.c" \
            --pattern "$(cell_pattern "depth/$name@$DEPTH")" 2>/dev/null &&
       grep -q '"compound"' "$WORKDIR/$name.c"; then
        ok "$name nested $DEPTH deep takes the compound route (its stamps read \"compound\")"
    else
        bad "[DD-10] $name nested $DEPTH deep no longer takes the compound route: pick a family the route admits (limits.md §3.10 measured it)"
    fi
done

# ---- UNBUILT --------------------------------------------------------------
unbuilt_case() {   # <name> <pattern-file>
    run "$1" "$COMPILE_STACK" "$2"
    case "$HOW:$RC_LINE" in
        ran:rc=-1\ *"not implemented"*) ok "$1: refused as not implemented, not a crash" ;;
        ran:rc=0\ *) bad "[DD-10] $1 now COMPILES: the construct has landed, so move it to tests/growth/depth_families.tsv and measure it against limits.md §3.10" ;;
        *) bad "[DD-10] $1: $HOW, $RC_LINE" ;;
    esac
}
nest '(?(1)' a ')' "$DEPTH" '(a)' > "$WORKDIR/u1.pat"; unbuilt_case "conditionals nested $DEPTH deep" "$WORKDIR/u1.pat"
nest '(?|' a ')' "$DEPTH" > "$WORKDIR/u2.pat";        unbuilt_case "branch resets nested $DEPTH deep" "$WORKDIR/u2.pat"

# ---- WIDTH ----------------------------------------------------------------
width_case() {   # <name> <pattern-file> [features [engine]]; WIDTH_STACK overrides the thread
    local name="$1" pf="$2" stack="${WIDTH_STACK:-$COMPILE_STACK}"; shift 2
    run "$name" "$stack" "$pf" "$@"
    case "$HOW:$RC_LINE" in
        ran:rc=0\ *) ok "$name compiles on a $stack-byte thread" ;;
        ran:*) bad "[DD-10] $name was REFUSED (${RC_LINE#* msg=}): the case no longer reaches the walks it was chosen to load" ;;
        died:*) bad "[DD-10] $name KILLED pcrec_compile ($RC_LINE) on a $stack-byte thread: some walk recurses once per element of a chain" ;;
        *) bad "[DD-10] $name: the driver did not run to completion ($RC_LINE)" ;;
    esac
}
# 10,000 and not more: 20,000 captures exceed PCREC_MAX_VM_NODES and are
# refused before any walk runs. 10,000 frames of 48 bytes is still 480,000.
chain '(%dx)' 10000 '|' > "$WORKDIR/w1.pat";   width_case "alternation of 10000 captures" "$WORKDIR/w1.pat"
chain '%dx' 20000 '|'   > "$WORKDIR/w2.pat";   width_case "alternation of 20000 literals" "$WORKDIR/w2.pat"
rep 'a' 20000           > "$WORKDIR/w3.pat";   width_case "a 20000-byte literal" "$WORKDIR/w3.pat"
{ printf 'x'; rep '\b' 20000; } > "$WORKDIR/w4.pat"; width_case "20000 trailing zero-width assertions" "$WORKDIR/w4.pat"
{ rep '\A' 40000; printf 'a'; } > "$WORKDIR/w5.pat"; width_case "40000 leading zero-width assertions" "$WORKDIR/w5.pat"
{ printf '(?:'; rep 'ab' 10000; printf ')+'; } > "$WORKDIR/w6.pat"; width_case "a quantified 20000-byte literal on the VM" "$WORKDIR/w6.pat" all 2
{ printf '(?<='; chain '%dx' 2000 '|'; printf ')y'; } > "$WORKDIR/w7.pat"; width_case "a lookbehind of 2000 alternatives" "$WORKDIR/w7.pat"
# K148: the run sits BETWEEN two byte classes, so it is in the prefix of a
# landmark candidate (src/gen/lmwalk.c), which w4 and w5 never are; and inside
# an element, where only the element's own width walk meets it. 100,000: a
# recursive walk is caught from about 5 bytes a frame (20,000 needed 20).
{ printf '[ab]'; rep '\b' 100000; printf '[cd]@'; } > "$WORKDIR/w8.pat"; width_case "100000 zero-width assertions between two classes" "$WORKDIR/w8.pat"
{ printf 'x(?:'; rep '\b' 100000; printf 'z)?y'; } > "$WORKDIR/w9.pat"; width_case "100000 zero-width assertions inside an optional group" "$WORKDIR/w9.pat"
# Its alternation twin. The alternatives open with distinct overlapping classes
# (nothing folds or factors them); 4,000 and not more: a longer one passes the
# DFA's budget and the walk is not reached. 4,000 frames is about 105 KB over
# the 40 KB baseline, so the thread is 96 KB.
ALT_STACK=98304
python3 -I -c '
L = "abcdefghijklmnop"
print("x(?:" + "|".join("[q" + "".join(c for k, c in enumerate(L) if (i + 1) >> k & 1) + "]%d" % i
                         for i in range(4000)) + ")?y", end="")' > "$WORKDIR/w10.pat"
WIDTH_STACK=$ALT_STACK width_case "4000 unfactorable alternatives in an optional group" "$WORKDIR/w10.pat"

# ---- MEMORY ---------------------------------------------------------------
# K150. `(?:a|b)` x 4,000 has 4,000 landmark candidates. Measured 2026-12-21:
# 90 MB resident, 2.5 GB when each candidate copied its prefix; the caps are
# RLIMIT_DATA (growth_driver.c `one CAP STACK RAISE FEATURES ENGINE PATFILE`).
MEM_CAP=$((192 << 20)); MEM_CTL=$((32 << 20))
rep '(?:a|b)' 4000 > "$WORKDIR/m1.pat"
mem_run() { mout="$("$TIMEOUT_BIN" 300 "$GDRIVER" one "$1" "$COMPILE_STACK" 0 all 0 "$WORKDIR/${2:-m1}.pat" 2>"$WORKDIR/mem.err")"; mrc=$?; }
if [ "$(uname -s)" = Darwin ]; then
    echo "SKIP: [K150] the MEMORY arm: macOS does not enforce RLIMIT_DATA (tests/lib/heapcap.h), so neither cap would bind"
else
mem_run "$MEM_CAP"
case "$mrc:$mout" in
    0:rc=0\ *) ok "4000 class elements compile under a $MEM_CAP-byte data cap" ;;
    *) bad "[K150] 4000 class elements do not compile under a $MEM_CAP-byte data cap (exit $mrc: ${mout:-$(head -2 "$WORKDIR/mem.err")}): some pass keeps a copy per element of a chain" ;;
esac
mem_run "$MEM_CTL"
case "$mrc:$mout" in
    0:rc=-1\ *"out of memory"*) ok "control: the same compile under a $MEM_CTL-byte data cap is refused out of memory, so the cap binds" ;;
    *) bad "[K150] control: the same compile under a $MEM_CTL-byte data cap was not refused out of memory (exit $mrc: ${mout:-$(head -2 "$WORKDIR/mem.err")}): the cap bounds nothing" ;;
esac
# K194, K154: two ACCEPTED alternations, whose memory no size limit bounds.
# Resident: 200 alternatives opening with ever longer runs of one letter 19 MB
# since K197 (2026-12-22; 113 MB when a level of the prefix factoring builds
# every rest as a tree, S4813, and 3.5 GB with a bucket table per pass, before
# K194), so its cap is 64 MB; 70,657 literal ones 113 MB (348 MB with a set per
# character, 2026-12-21).
python3 -I -c 'print("|".join("a" * (i + 1) + "b" for i in range(200)), end="")' > "$WORKDIR/m6.pat"
python3 -I -c 'print("|".join("%dx" % i for i in range(70657)), end="")' > "$WORKDIR/m7.pat"
for m in "K194 m6 $((64 << 20)) 200 alternatives sharing ever longer prefixes" "K154 m7 $MEM_CAP 70657 literal alternatives"; do
    read -r mid mpat mcap mwhat <<< "$m"
    mem_run "$mcap" "$mpat"
    case "$mrc:$mout" in
        0:rc=0\ *) ok "$mwhat compile under a $mcap-byte data cap" ;;
        *) bad "[$mid] $mwhat do not compile under a $mcap-byte data cap (exit $mrc: ${mout:-$(head -2 "$WORKDIR/mem.err")}): the alternation merge keeps scratch or sets per pass" ;;
    esac
done
fi

# K151, K165, K154: work that ends in the emitted-code refusal. Measured
# 2026-12-21, resident: chain of 1,000 calls 6 MB (over 3 GB when every target
# had a row of every slot), ring of 1,000 5 MB (99 MB when each round of the
# possessify fixpoint kept its links), 1,000,000 alternatives 11 MB (5.6 GB
# when the pattern was compiled before it was measured).
early_case() {   # early_case ID WHAT CAP PATFILE REFUSAL — refused by size under CAP, by the refusal named (the text of the pattern, or the program)
    mout="$("$TIMEOUT_BIN" 120 "$GDRIVER" one "$3" "$COMPILE_STACK" 0 all 0 "$4" 2>"$WORKDIR/mem.err")"; mrc=$?
    case "$mrc:$mout" in
        0:rc=-1\ *"pattern too large: $5"*"emitted code (limit "*) ok "$2 is refused by the emitted-code limit ('$5 ..') under a $3-byte data cap" ;;
        0:rc=-1\ *"emitted code (limit "*) bad "[$1] $2 is refused by the emitted-code limit, but not by the refusal '$5 ..' this case is about: ${mout##* msg=}" ;;
        *) bad "[$1] $2 is not refused by the emitted-code limit under a $3-byte data cap (exit $mrc: ${mout:-$(head -2 "$WORKDIR/mem.err")}): a pass does its whole work before the limit is asked" ;;
    esac
}
python3 -I -c 'import sys; n=1000; sys.stdout.write("".join("(?<g%d>a(?&g%d)?)" % (i, i + 1) for i in range(n)) + "(?<g%d>b)" % n)' > "$WORKDIR/m2.pat"
python3 -I -c 'import sys; n=1000; sys.stdout.write("".join("(?<g%d>a(?&g%d)?)" % (i, i + 1) for i in range(n)) + "(?<g%d>b(?&g0)?)" % n)' > "$WORKDIR/m3.pat"
python3 -I -c 'import sys; sys.stdout.write("|".join("%dx" % i for i in range(1000000)))' > "$WORKDIR/m4.pat"
python3 -I -c 'import sys; sys.stdout.write("a*b" * 160000)' > "$WORKDIR/m5.pat"
EARLY_CAP=$((24 << 20))
early_case K151 "a chain of 1000 calls" "$EARLY_CAP" "$WORKDIR/m2.pat" "at least"
python3 -I -c 'import sys; n=3000; sys.stdout.write("".join("(?<g%d>a(?&g%d)?)" % (i, i + 1) for i in range(n)) + "(?<g%d>b)" % n)' > "$WORKDIR/m8.pat"
early_case K196 "a chain of 3000 calls" "$EARLY_CAP" "$WORKDIR/m8.pat" "at least"   # 11 MB; 144 when every save list is built
early_case K165 "a ring of 1000 calls" "$EARLY_CAP" "$WORKDIR/m3.pat" "at least"
early_case K154 "a 1000000-way alternation" "$EARLY_CAP" "$WORKDIR/m4.pat" "its own text is 7888889 bytes"
# The longest text the K154 test lets through: 238 MB resident, over 1.5 GB
# when the program's text was written out before it was measured.
early_case K151 "160000 starred elements (480,000 bytes)" $((384 << 20)) "$WORKDIR/m5.pat" "at least"
mout="$("$TIMEOUT_BIN" 120 "$GDRIVER" one "$EARLY_CAP" "$COMPILE_STACK" 1 all 0 "$WORKDIR/m2.pat" 2>"$WORKDIR/mem.err")"; mrc=$?
case "$mrc:$mout" in
    0:rc=-1\ *"out of memory"*) ok "control: with the size limits lifted the chain of 1000 calls runs out of memory under the same $EARLY_CAP-byte cap, so the limit is what stops it" ;;
    *) bad "[K151] control: with the size limits lifted the chain of 1000 calls was not refused out of memory under a $EARLY_CAP-byte data cap (exit $mrc: ${mout:-$(head -2 "$WORKDIR/mem.err")}): the cap bounds nothing" ;;
esac

# K196: patterns whose larger unroll factors no limit admits, under one 200 MB
# cap: every attempt stops at the size limits, the smallest factor ships.
# Measured 2026-12-22, resident, before and after: six nested {41} 2,975 and
# 39 MB, the ring of 20 calls 597 and 15, the optional nest 1,605 and 127, the
# sequence over 4,096 and 26, twelve nested {41} over 120 s and 0.1 s. The two
# class alternations are 8,001 words each to the island analysis, which declines
# them at every emitted copy: 3,082 and 24 MB, 1,106 and 40 (K208).
STOP_CAP=$((200 << 20))
python3 -I - "$WORKDIR" <<'PYEOF'
import sys
def nest(b, d, o, c):
    for _ in range(d): b = o + b + c
    return b
P = {
 "n1": nest("a|b", 6, "(", "){41}"),
 "n2": "(?:((?:(?:(?:(?:(?:a(?>b|cb)d|e){1,20}f){1,20}g){1,20}h){1,20}i)(?2)?)"
       + "".join("(a(?%d)?)" % (j % 20 + 1) for j in range(2, 21)) + "){0}x(?1)",
 "n3": "(?:(?:(?:(?:[^x]y|y){20}|y){1,20}|y){20}){0,9}needle",
 "n4": nest("(?:a|bc)d" * 300, 4, "(?:", "|0){17}"),
 "n5": nest("a|b", 12, "(?:", "){41}"),
 "n6": "(x(?2))(" + "(a)?" * 2200 + ")" + nest("(?1)", 5, "(?:", "){8}"),
 "n7": "(?:" + "".join("(%s(?%d)?)" % (nest("(?>a|bc)", 7, "(?:", "){41}"), (j + 1) % 12 + 1)
       for j in range(12)) + "){0}x(?1)",
 "n8": nest("(?:[a-t][a-t][a-t]|z)", 3, "(?:", "){41}"),
 "n9": "(?:[a-t][a-t][a-t]|z)" * 160,
}
for k, p in P.items(): open("%s/%s.pat" % (sys.argv[1], k), "w").write(p)
PYEOF
for m in "n1 six nested {41}" "n2 a ring of 20 calls" "n3 an optional nest of repeats" "n4 a sequence in four repeats" "n5 twelve nested {41}" \
         "n8 a class alternation in three nested {41}" "n9 160 class alternations in a row"; do
    read -r mpat mwhat <<< "$m"
    mout="$("$TIMEOUT_BIN" 10 "$GDRIVER" one "$STOP_CAP" "$COMPILE_STACK" 0 all 2 "$WORKDIR/$mpat.pat" 2>"$WORKDIR/mem.err")"; mrc=$?
    case "$mrc:$mout" in
        0:rc=0\ *) ok "$mwhat compile on the VM under a $STOP_CAP-byte data cap, in 10 s" ;;
        *) bad "[K196] $mwhat: not compiled on the VM under a $STOP_CAP-byte data cap in 10 s (exit $mrc: ${mout:-$(head -2 "$WORKDIR/mem.err")}): an attempt does work its size limit should have stopped" ;;
    esac
done
# A count that reached its stop is refused, never used: 32,768 inlined calls
# that each save 4,400 slots at the default factor, with the size limits lifted.
# The ladder then goes straight to K=1, where one copy of the call is left: the
# factors between can number the slots and need over 4 GB to list them (K207).
for m in "--unroll=8" ""; do
    nout="$( (ulimit -d $((STOP_CAP / 1024)); exec "$TIMEOUT_BIN" 30 "$PCREC" -p rx --features all --engine=vm $m \
        --max-emit-code-bytes=4000000000 --max-emit-bytes=4000000000 -o "$WORKDIR/n6.c" --pattern "$(cat "$WORKDIR/n6.pat")") 2>&1 )"; mrc=$?
    if [ -n "$m" ]; then
        case "$mrc:$nout" in
            1:*"more save slots than can be numbered"*) ok "a save-slot count past its stop is refused under a $STOP_CAP-byte data cap, with the size limits lifted" ;;
            *) bad "[K196] a save-slot count past its stop is not refused for it (exit $mrc: $(printf %s "$nout" | head -c 200))" ;;
        esac
    elif [ "$mrc" -eq 0 ] && grep -q '^#define RX_UNROLL_K 1$' "$WORKDIR/n6.c"; then
        ok "the same pattern ships at K=1 under the same cap when the factor is the compiler's"
    else
        bad "[K207] the save-slot witness does not ship at K=1 under a $STOP_CAP-byte data cap (exit $mrc: $(printf %s "$nout" | head -c 200))"
    fi
done

# Slot counts that already prove the VM-node limit is passed refuse before the
# program is begun: 4 MB, against over 2 GB when it is built up to the limit. In
# a ring of calls they also leave the save lists unbuilt (r294 F9): 9 MB, against
# 1,330 when the lists are written for a refusal already certain.
for m in "n5 twelve nested {41}" "n7 a ring of twelve calls, each over seven nested {41},"; do
    read -r mpat mwhat <<< "$m"
    nout="$( (ulimit -d $((STOP_CAP / 1024)); exec "$TIMEOUT_BIN" 30 "$PCREC" -p rx --features all --engine=vm --unroll=8 \
        --max-emit-code-bytes=4000000000 --max-emit-bytes=4000000000 -o "$WORKDIR/$mpat.c" --pattern "$(cat "$WORKDIR/$mpat.pat")") 2>&1 )"
    case "$nout" in
        *"VM exceeds"*) ok "$mwhat at --unroll=8: refused by the VM-node limit under a $STOP_CAP-byte data cap, with the byte limits lifted" ;;
        *) bad "[K196] $mwhat at --unroll=8: not refused by the VM-node limit under a $STOP_CAP-byte data cap: $(printf %s "$nout" | head -c 200)" ;;
    esac
done

# ---- CONTROL --------------------------------------------------------------
# The depth-250 pattern on a CONTROL_STACK thread, through growth_driver (the
# driver the depth cells run on): `one CAP STACK RAISE FEATURES ENGINE PATFILE`
# with the depth cells' own settings (no cap, raise 1, all features, engine 0).
cell_pattern "depth/grp@$DEPTH" > "$WORKDIR/control.pat"
cout="$("$TIMEOUT_BIN" 300 "$GDRIVER" one 0 "$CONTROL_STACK" 1 all 0 "$WORKDIR/control.pat" 2>"$WORKDIR/control.err")"
crc=$?
if [ "$crc" -ge 128 ]; then
    ok "control: the same compile on a $CONTROL_STACK-byte thread dies by signal (exit $crc), so the guard catches an overflow"
elif [ "$crc" -eq 0 ] && case "$cout" in rc=-9\ *) true;; *) false;; esac; then
    bad "[DD-10] control: the driver's thread never started (${cout%% msg=*}) on a $CONTROL_STACK-byte stack: the control tested nothing (check CONTROL_STACK against the system's minimum thread stack), not a guard result"
elif [ "$crc" -eq 0 ] && [ -n "$cout" ]; then
    bad "[DD-10] control: a compile on a $CONTROL_STACK-byte thread did NOT die (${cout%% msg=*}) — either the compiler's baseline fell below it (lower CONTROL_STACK) or the driver is not running the compile on the thread it sized"
else
    bad "[DD-10] control: the driver did not run to completion (exit $crc: $(head -2 "$WORKDIR/control.err")), which says nothing about the guard"
fi

summary
