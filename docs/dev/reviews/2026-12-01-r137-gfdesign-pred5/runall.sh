#!/bin/bash
# r137: the rev 4 predicate-level runs, serial, nice 19 (scratch copies; -I -B, nothing written beside the model).
# Scripts insert their own directory into sys.path, so no directory change is needed.
T=/var/tmp/pcrec-pcrec/scratch/crit-gfdesign-pred5/run
export PTREE=/home/pcrec/projects/pcrec
R="nice -n 19 timeout 1800 python3 -I -B"
for arm in "member scope all" "member scope any" "member keep all" "member keep any" "member drop any" "exempt drop any"; do
  set -- $arm; tag="$1_$2_$3"
  PEEK_MODE=$1 PEEK_LIFE=$2 PEEK_READ=$3 $R $T/pred_witnesses.py > $T/w_$tag.out 2>&1
  PEEK_MODE=$1 PEEK_LIFE=$2 PEEK_READ=$3 $R $T/pred_hostcaret.py > $T/h_$tag.out 2>&1
  PEEK_MODE=$1 PEEK_LIFE=$2 PEEK_READ=$3 $R $T/pred_peeklife.py > $T/l_$tag.out 2>&1
done
echo PREDDONE > $T/pred.done
for s in 125 7; do SEED=$s PEEK_MODE=member PEEK_LIFE=scope PEEK_READ=all $R $T/run_f4_rev3_p4.py > $T/f4_scope_s$s.out 2>&1; done
PEEK_MODE=member PEEK_LIFE=scope PEEK_READ=all $R $T/min_whole3_p4.py > $T/min_whole_scope.out 2>&1
PEEK_MODE=member PEEK_LIFE=scope PEEK_READ=all $R $T/run_f8_rev3_p4.py > $T/f8_scope.out 2>&1
PEEK_MODE=member PEEK_LIFE=scope PEEK_READ=all $R $T/ref_k2.py > $T/ref_k2.out 2>&1
echo ALLDONE > $T/all.done
