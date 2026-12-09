#!/usr/bin/env bash
P=/home/pcrec/projects/pcrec; W=$P/worktrees/u3dial; S=/var/tmp/pcrec-pcrec/scratch/u3dial
rm -rf $S/pinplain; mkdir -p $S/pinplain; git -C $W archive 6a59f8296 | tar -x -C $S/pinplain
nice -n 19 make -C $S/pinplain -j8 build/pcrec-harness build/pcrec > $S/make_pinplain.log 2>&1; echo rc=$?
