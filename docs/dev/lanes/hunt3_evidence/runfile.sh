#!/bin/bash
# runfile.sh TAG FILE [O] : the patterns of FILE (gen_hand.py's format), every switch set, in 10 processes
S=/var/tmp/pcrec-pcrec/scratch/hunt3; BIN=${BIN:-$S/hs}; mkdir -p $S/out $S/tmp; export TMPDIR=$S/tmp
if ps -C hs,hs.b,hs.fix,hsp -o pid= | grep -q .; then echo "BUSY: a run is still going (the work folders are shared)"; exit 1; fi
if compgen -G '/home/pcrec/projects/pcrec/worktrees/.boxqueue/[rp]*ing/*timing*' >/dev/null; then echo "REFUSED: a timing job runs or waits"; exit 1; fi
for ((i = 0; i < 10; i++)); do mkdir -p $S/f$i; awk "NR % 10 == $i" "$2" > $S/f$i/in
  nice -n 19 gnutimeout 1200 $BIN -f $S/f$i/in $S/f$i ${3:-0} > $S/out/$1.$i.txt 2> $S/out/$1.$i.err & done; wait; echo "ENDED $(cat $S/out/$1.[0-9].txt | grep -ac ^DONE) of 10 processes finished" > $S/out/$1.end; cat $S/out/$1.end
