#!/usr/bin/env bash
# tests/memfn/mk_mftrace_lib.sh OUT LIB [KITFLAGS...] — the TRACED library G2's
# --rows half links against ([MEMFN-ROWCON] N4 follow-up, G2rows): a copy of
# LIB (build/libpcrec.a) whose kit members are swapped for the same sources
# compiled with -DMF_TRACE, so a G2 process prints the kit's exit REACH lines
# (memfn/docs/trace_format.md). Built by `make` (the build/libpcrec_mftrace.a
# rule) so a blinded G2 author never needs memfn/src. tests/memfn/rows_check.py
# builds the same swap for itself; this file is the make-side copy, kept to
# the same recipe (every memfn/src/*.c, -O1, each member exactly once in LIB).
set -eu
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
out=$1; lib=$2; shift 2
CC="${CC:-cc}"
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
. "$root/tests/lib/list_files.sh"    # pop_pin: EXACT population pins (D209 item 4; tests/lib/populations.tsv)
tmp="$(mktemp -d "${TMPDIR:-/var/tmp}/mftrlib.XXXXXX")"
trap 'rm -rf "$tmp"' EXIT
cp "$lib" "$tmp/lib.a"
names=""
nkit=0
for s in "$root"/memfn/src/*.c; do
    b=$(basename "${s%.c}").o
    [ "$(ar t "$tmp/lib.a" | grep -cx "$b")" = 1 ] || { echo "mk_mftrace_lib: $lib holds no single member $b" >&2; exit 1; }
    "$CC" "$@" -O1 -DMF_TRACE -c -o "$tmp/$b" "$s"
    names="$names $b"
    nkit=$((nkit + 1))
done
pop_pin kit_src_c "$nkit" || exit 1    # every kit .c re-traced: the population, EXACT
(cd "$tmp" && ar d lib.a $names && ar r lib.a $names 2>/dev/null && ranlib lib.a)
mv "$tmp/lib.a" "$out"
