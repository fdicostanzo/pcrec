#!/bin/bash
# r70 basestrip: run BASE's pcrec (STRIP_PCREC, built from 190e82816) with every `--memfn=no-walk-rotated` argument
# removed (BASE has no such row). emit_sweep's --ref-bin for the deny census: BASE (no flag) against the lane tip
# with --memfn=no-walk-rotated; 0 movers in the C streams proves the deny restores BASE's bytes exactly.
#   STRIP_PCREC=.../src_ref/build/pcrec basestrip.sh ARGS...
P=${STRIP_PCREC:?STRIP_PCREC}
a=()
for x in "$@"; do [ "$x" = --memfn=no-walk-rotated ] || a+=("$x"); done
exec "$P" "${a[@]}"
