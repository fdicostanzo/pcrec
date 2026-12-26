#!/usr/bin/env bash
# lowcaps.sh OUT SIDE -- builds SIDE/pcrec and SIDE/pcrec-harness (SIDE: old or new) of the tree it is run in,
# with the lowered limits of tests/codegen/run_fallback_table.sh, into OUT/<limits>/SIDE for sweep.py.
set -eu
OUT="$1"; SIDE="$2"; ROOT="$PWD"
. "$ROOT/tests/lib/lib_srcs.sh"
srcs=$(pcrec_lib_srcs "$ROOT" | tr '\n' ' ')
one() {   # one LIMITS FLAGS..
    local d="$OUT/$1/$SIDE"; shift
    mkdir -p "$d"
    # shellcheck disable=SC2086
    nice -n 19 gcc -O1 -w -std=gnu11 -Ilib -Isrc "$@" -o "$d/pcrec" cli/main.c $srcs
    # shellcheck disable=SC2086
    [ "$SIDE" = old ] || nice -n 19 gcc -O1 -w -std=gnu11 -Ilib -Isrc -DPCREC_HARNESS "$@" -o "$d/pcrec-harness" cli/main.c $srcs
}
S="-DPCREC_MAX_VM_EMIT_CODE_BYTES=31920 -DPCREC_MAX_EMIT_BYTES=60000 -DPCREC_SIZE_TERM_THRESHOLD=10000"
# shellcheck disable=SC2086
one lowsize $S
# shellcheck disable=SC2086
one lowboth $S -DPCREC_MAX_AUTO_DFA_ELEMS=3000
