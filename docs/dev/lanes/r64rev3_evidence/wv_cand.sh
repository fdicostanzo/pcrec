#!/bin/bash
# r64rev3: builds wv_cand.c with gcc-16 (arm64) and runs every (layout, plant)
# cell, one process each, printing "layout plant rc line". Usage:
#   bash wv_cand.sh OUTDIR        (OUTDIR: a scratch directory; writes wv_cand and wv_cand.out)
set -u
here="$(cd "$(dirname "$0")" && pwd)"
out="$1"
mkdir -p "$out"
gcc-16 -O2 -Wall -Wextra -o "$out/wv_cand" "$here/wv_cand.c" || exit 2
: > "$out/wv_cand.out"
for lay in U L P; do
    for p in 0 1 50 51 54 55 59; do
        line="$(timeout 300 "$out/wv_cand" "$lay" "$p" 2>/dev/null)"; rc=$?
        printf '%s\t%s\trc=%s\t%s\n' "$lay" "$p" "$rc" "$line" | tee -a "$out/wv_cand.out"
    done
done
