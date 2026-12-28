#!/bin/bash
# chain4.sh : after chain 3: captures on the same shapes, then utf8 again
S=/var/tmp/pcrec-pcrec/scratch/hunt4; E=/home/pcrec/projects/pcrec/worktrees/hunt4/docs/dev/lanes/hunt4_evidence
while [ ! -e $S/out/rnd2/end ]; do sleep 5; done
$E/run.sh cap1 $S/cap.txt; python3 $E/gen_back.py utf 2 5000 > $S/utf.2.txt; $E/run.sh utf2 $S/utf.2.txt 2
