#!/bin/bash
# chain2.sh : after chain 1 (rnd1's end), the next runs one after another
S=/var/tmp/pcrec-pcrec/scratch/hunt4; E=/home/pcrec/projects/pcrec/worktrees/hunt4/docs/dev/lanes/hunt4_evidence
while [ ! -e $S/out/rnd1/end ]; do sleep 5; done
$E/plants.sh pl1 $S/plantmix.txt 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 > $S/pl1.txt 2>&1
$E/run.sh nl3 $S/nl3.txt; $E/run.sh same3 $S/same3.txt; $E/run.sh utf1 $S/utf.1.txt; $E/run.sh seq4 $S/seq4.txt
