#!/usr/bin/env bash
# tests/memfn/run_nomem.sh — R-59 (K222): every kit entry that allocates
# outside the caller's arena answers a refused C-heap block with MF_NOMEM
# (memfn.h "THE OUT-OF-MEMORY ANSWER"). Run by tests/memfn/run_link_checks.sh
# (`make test-memfn-link`); runnable alone (~20 s on the Mac).
#
# Builds the kit twice under $TMPDIR, every memfn/src file `-include
# tests/memfn/nomem_inject.h` (malloc/calloc/realloc/free routed to the
# driver's counted heap): plain, and -DMF_TRACE (the define's trace checks
# allocate too). Links tests/memfn/nomem_check.c against each and runs it:
# per case every heap call of the clean path is refused once, and each
# refusal must answer MF_NOMEM, write no caller rows and strand no block.
# The driver's floors hold each case's heap-call count (K35); the walk over
# memfn/src is pinned by name (kit_src_c, tests/lib/populations.tsv).
#
# Prints the driver's lines and its `checks passed:` / `checks failed:`
# trailer per build; exit 1 on any failure.
set -euo pipefail
. "$(dirname "$0")/../../scripts/tmpdir.sh"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
. "$ROOT_DIR/tests/lib/cc_resolve.sh"
. "$ROOT_DIR/tests/lib/timeout_bin.sh"
. "$ROOT_DIR/tests/lib/list_files.sh"
KITDIR="$ROOT_DIR/memfn"
WORKDIR="$(mktemp -d "${TMPDIR:-/tmp}/pcrec-memfn-nomem.XXXXXX")"
trap 'rm -rf "$WORKDIR"' EXIT
rc=0
nkitc="$(ls "$KITDIR"/src/*.c | wc -l | tr -d ' ')"
if ! pin_msg="$(pop_pin kit_src_c "$nkitc" 2>&1)"; then
    echo "FAIL: [R-59 population] $pin_msg"
    rc=1
fi
for build in plain trace; do
    d="$WORKDIR/$build"
    mkdir -p "$d"
    kdef=""; ddef=""
    if [ "$build" = trace ]; then kdef="-DMF_TRACE"; ddef="-DNM_TRACE"; fi
    echo "== R-59 ($build build): a refused heap block is MF_NOMEM =="
    for f in "$KITDIR"/src/*.c; do
        # shellcheck disable=SC2086
        "$CC" -O1 -std=gnu11 $kdef -include "$ROOT_DIR/tests/memfn/nomem_inject.h" \
            -I"$KITDIR/include" -c -o "$d/$(basename "$f" .c).o" "$f" \
            || { echo "FAIL: [R-59] $build: $f does not compile"; rc=1; }
    done
    # shellcheck disable=SC2086
    if ! "$CC" -O1 -std=gnu11 -Wall -Wextra -Werror $ddef -I"$KITDIR/include" -I"$KITDIR/src" \
            -o "$d/nomem_check" "$ROOT_DIR/tests/memfn/nomem_check.c" "$d"/*.o; then
        echo "FAIL: [R-59] $build: nomem_check does not link"
        rc=1
        continue
    fi
    "$TIMEOUT_BIN" 600 "$d/nomem_check" 2>/dev/null || rc=1
done
exit "$rc"
