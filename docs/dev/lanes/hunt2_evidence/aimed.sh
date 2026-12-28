#!/bin/bash
# aimed.sh plants SECONDS : each weakly seen plant on the shape made for it ; aimed.sh hunt TAG SEED SECONDS : the same shapes, no plant, 8 processes, 3 at -O2
S=/var/tmp/pcrec-pcrec/scratch/hunt2; E=$(dirname "$(readlink -f "$0")"); export TMPDIR=$S/tmp; "$E/waitbox.sh" || exit 1
if [ "$1" = plants ]; then
  p() { mkdir -p $S/p$1; o=$S/out/aimed.p$1.txt; SHAPE=$2 AIM=$3 PLANT=$1 nice -n 19 gnutimeout 900 $S/hcp 9$1 $SEC $S/p$1 0 > $o 2>/dev/null; echo "plant $1 shape $2/$3: patterns wrong $(grep -a '^WRONG' $o | cut -f4 | sort -u | wc -l) giveup-3 $(grep -ac '^GIVEUP-3' $o) $(grep -a ^DONE $o | cut -d' ' -f3-6)"; }
  SEC=$2; p 10 70 0 & p 12 70 0 & p 13 90 0 & p 14 90 0 & p 15 110 4 & p 16 110 4 & p 9 110 1 & p 27 110 8 & wait; "$E/waitbox.sh"
  p 26 110 7 & p 24 110 3 & p 5 110 0 & p 8 110 1 & p 21 110 2 & p 20 110 2 & (export NOGC=1; p 30 70 0) & p 7 70 0 & wait
else
  i=0; for a in "70 0" "70 0" "90 0" "110 4" "110 1" "110 8" "110 7" "110 0"; do set -- "$1" "$2" "$3" "$4" $a; o=0; [ $i -ge 5 ] && o=2; mkdir -p $S/w$i
    SHAPE=$5 AIM=$6 nice -n 19 gnutimeout 900 $S/hc $(($3+i)) $4 $S/w$i $o > $S/out/$2.$i.txt 2>/dev/null & i=$((i+1)); done; wait; echo ENDED > $S/out/$2.end
fi
