#!/bin/bash
# r67rev2: the full-population job (from the r425 round's .coord/fulljob.sh, outputs pointed at this lane's scratch):
# stage 2 (tokens, machine code -O2/-O3 arm64+x86 clang, gcc-16 movers -O2/-O3, warnings, five answer arms on the
# guard-page driver with planted subjects, plants S5992/S5993/S5994) over ALL 606 rows, then the LOOP-12 fold scan
# over every rewritten row; under the Mac suite FILE lock.
R=/var/tmp/pcrec-claude/scratch/r67rev2; export TMPDIR=$R/tmp PCREC_TMPDIR=/var/tmp/pcrec-claude
LOCK=/Users/claude/pcrec/worktrees/.mac-suite.lock
ST=$R/STATUS.txt
( set -o noclobber; echo "owner r67rev2 $(date '+%Y-%m-%d %H:%M') full census stage2b+fold (605 rows)" > $LOCK ) 2>/dev/null || { echo "LOCK HELD: $(cat $LOCK)" > $ST; exit 7; }
echo "full job: RUNNING since $(date +%H:%M)" > $ST
nice python3 -I $R/kit/stage2b.py $R/popv 1 > $R/stage2b_all.out 2>&1; echo "stage2b rc=$?" > $R/rcs
nice python3 -I $R/kit/fold2.py $R/popv $R/foldv $(python3 -c "
import json;print(' '.join(x['id'] for x in json.load(open('$R/popv/stage1.json')) if x.get('rewritten')))") > $R/fold_all.out 2>&1; echo "fold rc=$?" >> $R/rcs
rm -f /Users/claude/pcrec/worktrees/.mac-suite.lock
echo "full job: DONE $(date +%H:%M) ($(tr '\n' ' ' < $R/rcs)); results: $R/stage2b_all.out $R/fold_all.out" > $ST
