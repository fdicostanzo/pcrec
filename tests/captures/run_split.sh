#!/usr/bin/env bash
# tests/captures/run_split.sh -- [ENG-TDFA] U4d: the VM-FREE SEARCH (docs/spec/tuning.md 2.63): its text
# beside the denied artifact's over the whole corpus, which patterns take it, the answers of both against libpcre2, and the hand-written witnesses (split_cases.tsv), those with a check build of the compiler too
# (-DPCREC_CAND_TRACE -DPCREC_SIZE_FLOOR_CHECK). What is asked, the populations and their floors are in split_check.py's header.
#
# Why it is a check of its own: that such a search cannot give up, that match-here did not move and that no other artifact did
# are properties of the text, which no answer shows. About 90 s at 4 jobs.
# Env: PCREC, HARNESS_BIN (default pcrec-harness beside PCREC), CC, GENCFLAGS, JOBS (default PROCS, else procs_default.sh), KEEP=1,
#      SPLIT_CHECK_BUILD=BIN (a pcrec-harness check build already made).
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
. "$ROOT_DIR/tests/lib/cc_resolve.sh"
. "$ROOT_DIR/tests/lib/resolve_pcre2.sh"
. "$ROOT_DIR/tests/lib/timeout_bin.sh"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"; BIN_DIR="$(dirname "$PCREC")"
HARNESS_BIN="${HARNESS_BIN:-$BIN_DIR/pcrec-harness}"
JOBS="${JOBS:-${PROCS:-$(bash "$ROOT_DIR/tests/lib/procs_default.sh")}}"
[ -x "$PCREC" ] && [ -x "$HARNESS_BIN" ] ||
    { echo "FAIL: vm-free-search: no compiler and harness in $BIN_DIR, run \`make\` first" >&2; exit 1; }
ONLY=text,movers,answers,cases
if [ "${PCRE2_AVAILABLE:-0}" != 1 ]; then
    echo "SKIP: vm-free-search against libpcre2: libpcre2-8 is not available; only the text over the corpus is asked, and the edge of the kept scan (D257) is not checked: pcrec's own stamp picks the twin"
    ONLY=text
fi
WORKDIR="$(mktemp -d "${TMPDIR:-/tmp}/pcrec-split.XXXXXX")"
[ "${KEEP:-0}" = 1 ] || trap 'rm -rf "$WORKDIR"' EXIT
CHECK="${SPLIT_CHECK_BUILD:-}"
if [ -z "$CHECK" ] && [ "$ONLY" != text ]; then
    if ! "$TIMEOUT_BIN" 900 make -s -C "$ROOT_DIR" -j"$JOBS" CC="$CC" BUILD_DIR="$WORKDIR/check" \
            CFLAGS="-O1 -DPCREC_CAND_TRACE -DPCREC_SIZE_FLOOR_CHECK" all > "$WORKDIR/check.log" 2>&1; then
        tail -20 "$WORKDIR/check.log"
        echo "FAIL: vm-free-search: the check build does not build"
        printf 'checks passed: 0\nchecks failed: 1\n'
        exit 1
    fi
    CHECK="$WORKDIR/check/pcrec-harness"
fi
# The artifact that exports the search alone, which only a program linked with the library can ask for.
. "$ROOT_DIR/tests/lib/unit_cc.sh"
LIBPCREC="$BIN_DIR/libpcrec.a"
if ! unit_build "$WORKDIR/split_entries" "$SCRIPT_DIR/split_entries.c"; then
    echo "FAIL: vm-free-search: split_entries.c does not build"
    printf 'checks passed: 0\nchecks failed: 1\n'
    exit 1
fi
export CC GENCFLAGS PCRE2_CFLAGS PCRE2_LIBS
# [K37] a bound for a hang; every compile and every run has its own inside.
"$TIMEOUT_BIN" 3600 python3 -I "$SCRIPT_DIR/split_check.py" "$PCREC" "$HARNESS_BIN" "$WORKDIR" --only "$ONLY" \
    ${CHECK:+--check-build "$CHECK"} --entries "$WORKDIR/split_entries" -j "$JOBS"
