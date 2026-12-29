#!/bin/bash
# chain5.sh : after chain 4: the aimed list, then every planted mistake on every generator's list
S=/var/tmp/pcrec-pcrec/scratch/hunt4; E=/home/pcrec/projects/pcrec/worktrees/hunt4/docs/dev/lanes/hunt4_evidence
while [ ! -e $S/out/utf2/end ]; do sleep 5; done
$E/run.sh edge1 $S/edge.1.txt
NP=12000 GENS="two alt edge same3 seq3" $E/plants2.sh pr $S/pr.txt 1 2 9 18
NP=1500 $E/plants2.sh pq $S/pq.txt 3 4 5 6 7 8 10 11 12 13 14 15 16 17
