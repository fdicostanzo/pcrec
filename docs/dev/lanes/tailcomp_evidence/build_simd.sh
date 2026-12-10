#!/bin/bash
# tailcomp: the caps arm with the opt-in kit SIMD layer (-fmemfn-simd).
E=/home/pcrec/projects/pcrec/worktrees/tailcomp/docs/dev/lanes/tailcomp_evidence
PC=/home/pcrec/projects/pcrec-bench/build/pcrec-6a59f8296/build/pcrec
O=$1; shift
for p in "$@"; do printf '%s: ' $p; timeout 600 $E/build_cell.sh $PC $p caps $O -fmemfn-simd >/dev/null 2>&1 && grep -E '^#define RX_MEMFN_(FORMS|LIBC)' $O/$p.caps.x.c | tr '\n' ' '; echo; done
