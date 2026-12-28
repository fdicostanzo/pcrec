#!/bin/bash
# chain5.sh : after chain 4: --simd's sets on more patterns; then the weakly seen plants, each on patterns its rule's switch changes (240 s, one process each)
E=$(dirname "$(readlink -f "$0")"); export S=/var/tmp/pcrec-pcrec/scratch/hunt3; until [ -e $S/out/chain4.end ]; do sleep 10; done; export BIN=$S/hs.b TMPDIR=$S/tmp
"$E/waitbox.sh" || exit 1; SIMD=1 "$E/run.sh" s2 6000 540; "$E/waitbox.sh" || exit 1
p() { mkdir -p $S/p$1; o=$S/out/aim.p$1.txt; PLANT=$1 NEED=$2 nice -n 19 gnutimeout 900 $S/hsp 9$1 240 $S/p$1 0 > $o 2>/dev/null
  echo "plant $1 only $2: patterns-wrong $(grep -a '^WRONG' $o | cut -f4 | sort -u | wc -l) lines $(grep -ac '^WRONG' $o) internal $(grep -ac '^INTERNAL' $o) $(grep -a ^DONE $o | cut -d' ' -f4-5)"; }
(p 1 no-offset-skip & p 5 no-offset-skip & p 10 no-start-pinned & p 12 no-start-landing & p 13 no-landmark-walk & p 14 vm,no-vm-anchor-bound & p 24 no-rev-end-onewalk & p 4 no-req-handoff & p 0 no-offset-skip & wait) | sort -k2n > $S/out/aim.sum
echo ENDED > $S/out/chain5.end
