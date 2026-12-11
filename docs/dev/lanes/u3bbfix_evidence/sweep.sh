#!/usr/bin/env bash
# sweep.sh TAG: identity arms of the u3bbfix build.
#   default: fix vs BASE (edac5b629, the lane's parent)    -> must be 0 movers
#   lever:   fix vs SUBJECT (c935b3e90, r208's frozen tip) -> the fix's own movers
# Binaries: BASE = scratch/u3bb/base-*, SUBJECT = scratch/u3bbfix/subj/build/*.
set -u
TREE=/home/pcrec/projects/pcrec/worktrees/u3bb; S=/var/tmp/pcrec-pcrec/scratch/u3bbfix; T=$1
B=/var/tmp/pcrec-pcrec/scratch/u3bb/base; SUBJ=$S/subj/build
mkdir -p $S/sw/$T; cp $TREE/build/pcrec $S/sw/$T/new-pcrec; cp $TREE/build/pcrec-harness $S/sw/$T/new-harness
builtin cd "$TREE" || exit 1
nice -n 10 python3 -I scripts/emit_sweep.py --tree $TREE --ref-bin $B-pcrec --bin $S/sw/$T/new-pcrec --jobs 8 --out $S/sw/$T/def > $S/sw/$T/def.log 2>&1; echo "default rc=$?"
nice -n 10 python3 -I scripts/emit_sweep.py --tree $TREE --ref-bin $SUBJ/pcrec-harness --bin $S/sw/$T/new-harness --jobs 8 --no-differ-floor --extra=--harness=product --streams c-default,stderr --movers-out $S/sw/$T/lever_movers.txt --out $S/sw/$T/lev > $S/sw/$T/lev.log 2>&1; echo "lever rc=$?"
grep -h "movers=" $S/sw/$T/def.log $S/sw/$T/lev.log
echo SWEEP_DONE
