#!/usr/bin/env bash
# sweep.sh TAG [BASE_PREFIX]: default + lever identity arms, current worktree build vs base binaries
set -u
TREE=/home/pcrec/projects/pcrec/worktrees/u3bb; S=/var/tmp/pcrec-pcrec/scratch/u3bb; T=$1; B=${2:-$S/base}
mkdir -p $S/sw/$T; cp $TREE/build/pcrec $S/sw/$T/new-pcrec; cp $TREE/build/pcrec-harness $S/sw/$T/new-harness
builtin cd "$TREE" || exit 1
nice -n 10 python3 -I scripts/emit_sweep.py --tree $TREE --ref-bin $B-pcrec --bin $S/sw/$T/new-pcrec --jobs 8 --out $S/sw/$T/def > $S/sw/$T/def.log 2>&1; echo "default rc=$?"
nice -n 10 python3 -I scripts/emit_sweep.py --tree $TREE --ref-bin $B-harness --bin $S/sw/$T/new-harness --jobs 8 --no-differ-floor --extra=--harness=product --streams c-default,stderr --movers-out $S/sw/$T/lever_movers.txt --out $S/sw/$T/lev > $S/sw/$T/lev.log 2>&1; echo "lever rc=$?"
grep -h "movers=" $S/sw/$T/def.log $S/sw/$T/lev.log
echo SWEEP_DONE
