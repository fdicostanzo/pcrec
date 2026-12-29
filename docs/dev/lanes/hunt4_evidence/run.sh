#!/bin/bash
# run.sh TAG FILE [O] : FILE's patterns through hunt_back in N (8) processes, in pieces of PIECE (400) patterns; before EACH piece it looks
# for a timing job and for a new line in the rulings file (prints it to TAG.rulings; a line that begins STOP ends the run). BIN picks the program.
S=/var/tmp/pcrec-pcrec/scratch/hunt4; R=/home/pcrec/projects/pcrec/worktrees/hunt4/docs/dev/lanes/hunt4_rulings.md
export BIN=${BIN:-$S/hb} T=$1 O=${3:-0} S R N=${N:-8}; D=$S/out/$T; [ -e $D ] && { echo "TAG USED"; exit 1; }; mkdir -p $D $S/tmp; export TMPDIR=$S/tmp D
split -l ${PIECE:-400} -d -a 4 "$2" $D/in.
one() { f=$1; k=${f##*.}; w=$S/w.$T.$2; mkdir -p $w
  while compgen -G '/home/pcrec/projects/pcrec/worktrees/.boxqueue/[rp]*ing/*timing*' >/dev/null; do sleep 10; done
  cat $R > $D/rulings.$2 2>/dev/null; grep -q '^STOP' $R 2>/dev/null && exit 255
  [ $(date +%H%M) -ge 1920 ] && exit 255
  nice -n 19 gnutimeout 3000 $BIN $f $w $O > $D/out.$k 2> $D/err.$k; echo "$k rc=$?" >> $D/rc; }
export -f one
ls $D/in.* | xargs -P $N --process-slot-var=SLOT -I{} bash -c 'one {} $SLOT'
echo "ENDED pieces $(ls $D/in.* | wc -l) done $(cat $D/out.* | grep -ac ^DONE)" > $D/end
