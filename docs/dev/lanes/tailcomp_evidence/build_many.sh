#!/bin/bash
# tailcomp: build_cell.sh over a list of patterns, both arms.
E=/home/pcrec/projects/pcrec/worktrees/tailcomp/docs/dev/lanes/tailcomp_evidence
PC=/home/pcrec/projects/pcrec-bench/build/pcrec-6a59f8296/build/pcrec
O=$1; shift
for p in "$@"; do for a in caps nocaps; do printf '%s %s: ' $p $a; timeout 600 $E/build_cell.sh $PC $p $a $O >/dev/null 2>&1 && echo ok || echo FAIL; done; done
