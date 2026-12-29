#!/bin/bash
# proof.sh COPY FILE : FILE through tests/harness/run.sh with COPY/build/pcrec (made by plant.sh), once unplanted (PLANT=0) and once per plant
S=/var/tmp/pcrec-pcrec/scratch/runrows; W=/home/pcrec/projects/pcrec/worktrees/runrows
COPY=$1; FILE=$2
for p in 0 1 2 9 10 18; do
  mkdir -p $S/tmp$p
  (   PLANT=$p PCREC=$COPY/build/pcrec TMPDIR=$S/tmp$p nice -n 5 bash $W/tests/harness/run.sh "$FILE" > $S/proof.$p.log 2>&1; echo "rc=$?" >> $S/proof.$p.log ) &
done
wait
