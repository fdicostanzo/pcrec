#!/usr/bin/env bash
# tests/bool_ops/run_span_check.sh — [CHECKERS] U7c, U7d: `A & B` programs against libpcre2 and the Python definition
# (span_answers.py's header), asked of
#   slice, full             every machine, built in process (span_check.c's header);
#   emit-slice, emit-full   the emitted C, compiled and run (emit_check.c's and emit_drive.h's headers).
# run_bool_ops_tests.sh runs both slices; the full ones are `make test-span-check` (opt-in): about 2.5 CPU minutes, twice
# (the second pass is the serial control), and about 20 CPU minutes, most of them gcc's.
#
# Usage: bash tests/bool_ops/run_span_check.sh slice|full|emit-slice|emit-full
# Env: CC, LIBPCREC, SANFLAGS (as every suite), JOBS (default nproc), KEEP=1
#      SPAN_NO_SERIAL=1 leaves the serial control out of a full run (a development aid; it prints a NOTE).
#
# Every family is cut into parts; one job writes a part's answers and runs the check on them. A job that fails, or a
# part with no COUNT line, is a FAIL, so a dead worker cannot shorten a population. The counts of each family, summed
# over its parts, are pinned in span_counts.tsv (`wrong=0` among them), whose families must be the ones run here. The
# emitted runs also count the search each artifact chose and are red on one that no program took. They have no serial
# control: the workers are the ones `full` controls.
set -u

. "$(dirname "$0")/../../scripts/tmpdir.sh"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
. "$ROOT_DIR/tests/lib/timeout_bin.sh"
. "$ROOT_DIR/tests/lib/unit_cc.sh"
. "$ROOT_DIR/tests/lib/resolve_pcre2.sh"   # [ORACLE-LINK] D98: PCREC_PCRE2_PATH, the library the C oracles use
[ -n "${PCREC_PCRE2_PATH:-}" ] && export ANDSPIKE_PCRE2="${ANDSPIKE_PCRE2:-${PCREC_PCRE2_PATH}}"
MODE="${1:-slice}"
JOBS="${JOBS:-$(nproc 2>/dev/null || echo 4)}"
FAMILIES="core ctx anch loop nl split utf8 outer look alts chain"
case "$MODE" in
    slice)      PARTS=2;  STRIDE=13 ;;
    full)       PARTS=16; STRIDE=1 ;;
    emit-slice) PARTS=2;  STRIDE=39 ;;
    emit-full)  PARTS=48; STRIDE=1 ;;
    *) echo "usage: run_span_check.sh slice|full|emit-slice|emit-full" >&2; exit 2 ;;
esac
case "$MODE" in emit-*) CHECK=emit_check; FAMILIES="$FAMILIES route census" ;; *) CHECK=span_check ;; esac
parts_of() { case "$1" in route|census) echo 1 ;; *) echo "$PARTS" ;; esac; }   # these two are small, and never cut

WORKDIR="$(mktemp -d "$TMPDIR/tmp.XXXXXXXXXX")"
cleanup() {
    if [ "${KEEP:-0}" = "1" ]; then echo "span_check: KEEP=1, temp dir: $WORKDIR" >&2
    else rm -rf "$WORKDIR"; fi
}
trap cleanup EXIT
fail=0
ok()  { echo "PASS: $1"; }
bad() { echo "FAIL: $1" >&2; fail=1; }

if ! unit_build "$WORKDIR/$CHECK" "$SCRIPT_DIR/$CHECK.c"; then
    echo "FAIL: span_check: FAILED TO BUILD $CHECK.c" >&2; exit 1
fi

# The machines' shape and the design's own lines: no oracle needed. Both at once; the bound is for a hang: pins takes
# 13 s, and 42 s under AddressSanitizer, more on a cloud runner.
SHAPES=""; [ "$CHECK" = span_check ] && SHAPES="pins:13 named:19"
for what in $SHAPES; do
    ( "$TIMEOUT_BIN" 300 "$WORKDIR/span_check" "${what%:*}" >"$WORKDIR/${what%:*}" 2>&1; echo $? >"$WORKDIR/${what%:*}.rc" ) &
done
wait
for what in $SHAPES; do
    rc="$(cat "$WORKDIR/${what%:*}.rc")"
    n="$(grep -c '^PASS' "$WORKDIR/${what%:*}")"
    if [ "$rc" = 0 ] && [ "$n" = "${what#*:}" ]; then ok "span_check ${what%:*}: $n"
    else grep -v '^PASS' "$WORKDIR/${what%:*}" >&2; bad "span_check ${what%:*}: rc $rc, $n of ${what#*:}"; fi
done

python3 -I "$SCRIPT_DIR/span_answers.py" named 0 1 >/dev/null 2>"$WORKDIR/probe"; rc=$?
if [ "$rc" = 77 ]; then
    echo "SKIP: span_check answers: libpcre2-8-0 absent (not a pass)"
    exit "$fail"
fi

# One part: the answers $1.ans of family $2, part $3 of $4, asked; its COUNT line in $1.out, or the reason in $1.bad.
# rc 1 with a COUNT line is wrong answers: the count says how many, and is not the pinned one.
one_part() {
    local d="$1" rc
    "$TIMEOUT_BIN" 900 python3 -I "$SCRIPT_DIR/span_answers.py" "$2" "$3" "$4" "$STRIDE" >"$d.ans" 2>"$d.err" || { echo "rc $? (answers)" >"$d.bad"; return; }
    if [ "$CHECK" = span_check ]; then "$TIMEOUT_BIN" 900 "$WORKDIR/span_check" answers "$d.ans" >"$d.out" 2>>"$d.err"; rc=$?
    else
        # shellcheck disable=SC2086
        "$TIMEOUT_BIN" 900 "$WORKDIR/emit_check" write "$d.ans" "$d.c" 2>>"$d.err" &&
            "$TIMEOUT_BIN" 900 "$CC" -O1 -Wall -Wextra -Werror ${GENCFLAGS:-} ${SANFLAGS:-} -I"$SCRIPT_DIR" -o "$d.x" "$d.c" 2>>"$d.err" ||
            { echo "rc $? (the C)" >"$d.bad"; return; }
        "$TIMEOUT_BIN" 900 "$d.x" "$d.ans" >"$d.out" 2>>"$d.err"; rc=$?
        [ "${KEEP:-0}" = 1 ] || : >"$d.c"        # 5 to 20 MB each
    fi
    [ "$rc" = 0 ] || { [ "$rc" = 1 ] && grep -q "^COUNT " "$d.out"; } || echo "rc $rc (asked)" >"$d.bad"
}
export -f one_part
export TIMEOUT_BIN SCRIPT_DIR WORKDIR STRIDE CHECK CC GENCFLAGS SANFLAGS KEEP

# Runs every part of every family, $1 at a time, into directory $2; one "family part COUNT..." line each, in order.
sweep() {
    mkdir -p "$2"
    local f p n
    for f in $FAMILIES; do n="$(parts_of "$f")"; for ((p = 0; p < n; p++)); do echo "$2/$f.$p $f $p $n"; done; done |
        xargs -P "$1" -L 1 bash -c 'one_part "$@"' _
    for f in $FAMILIES; do n="$(parts_of "$f")"; for ((p = 0; p < n; p++)); do
        if [ -e "$2/$f.$p.bad" ]; then
            echo "$f $p FAILED $(cat "$2/$f.$p.bad")"
            head -c 3000 "$2/$f.$p.err" >&2
        elif [ "$(grep -c '^COUNT ' "$2/$f.$p.out" 2>/dev/null)" != 1 ]; then echo "$f $p NO COUNT LINE"
        else
            grep -q ' wrong=0$' "$2/$f.$p.out" || head -c 3000 "$2/$f.$p.err" >&2
            echo "$f $p $(grep '^COUNT ' "$2/$f.$p.out")"
        fi
    done; done
}
listed="$(awk -F'\t' -v m="$MODE" '$1 == m { printf "%s%s", (n++ ? " " : ""), $2 }' "$SCRIPT_DIR/span_counts.tsv")"
if [ "$listed" = "$FAMILIES" ]; then ok "span_check $MODE: the families run are the ones span_counts.tsv pins"
else bad "span_check $MODE: runs '$FAMILIES', span_counts.tsv pins '$listed'"; fi
sweep "$JOBS" "$WORKDIR/par" >"$WORKDIR/par.lines"
if grep -v ' COUNT ' "$WORKDIR/par.lines" >&2; then bad "span_check $MODE: a part has no count (above)"; fi
for f in $FAMILIES; do
    got="$(awk -v f="$f" '$1 == f && $3 == "COUNT" { for (i = 4; i <= NF; i++) { split($i, a, "="); if (!(a[1] in s)) k[++n] = a[1]; s[a[1]] += a[2] } }
        END { for (i = 1; i <= n; i++) printf "%s%s=%d", (i > 1 ? " " : ""), k[i], s[k[i]] }' "$WORKDIR/par.lines")"
    want="$(awk -F'\t' -v m="$MODE" -v f="$f" '$1 == m && $2 == f { print $3 }' "$SCRIPT_DIR/span_counts.tsv")"
    # an emitted run's routes are counted below, not pinned: a new optimization may move a program from one to another
    if [ -n "$want" ] && [ "$(sed 's/ unanchored=.* wrong=/ wrong=/' <<<"$got")" = "$want" ]; then ok "span_check $MODE $f: $got"
    else bad "span_check $MODE $f: got '$got', pinned '$want' (span_counts.tsv)"; fi
done
if [ "$CHECK" = emit_check ]; then
    none="$(awk '$3 == "COUNT" { for (i = 8; i < NF; i++) { split($i, a, "="); s[a[1]] += a[2] } } END { for (r in s) { n++; if (!s[r]) printf "%s ", r }; if (n != 10) printf "(%d routes of 10)", n }' "$WORKDIR/par.lines")"
    if [ -z "$none" ]; then ok "span_check $MODE: each of the 10 routes was taken"
    else bad "span_check $MODE: no program took: $none"; fi
fi
if [ "$MODE" = full ]; then
    if [ "${SPAN_NO_SERIAL:-0}" = 1 ]; then echo "NOTE: span_check: the serial control was left out"
    else
        sweep 1 "$WORKDIR/ser" >"$WORKDIR/ser.lines"
        if cmp -s "$WORKDIR/par.lines" "$WORKDIR/ser.lines"; then ok "span_check: one job at a time gives the same $(wc -l <"$WORKDIR/ser.lines") lines"
        else diff "$WORKDIR/par.lines" "$WORKDIR/ser.lines" >&2; bad "span_check: the serial run differs"; fi
    fi
fi
exit "$fail"
