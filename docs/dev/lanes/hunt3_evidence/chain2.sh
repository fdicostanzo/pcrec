#!/bin/bash
# chain2.sh : after chain 1: the hand patterns, every three-item sequence, the small mixed shapes (BIN: the build that reads \n in an alphabet)
E=$(dirname "$(readlink -f "$0")"); S=/var/tmp/pcrec-pcrec/scratch/hunt3; export BIN=$S/hs.f
until [ -e $S/out/chain1.end ]; do sleep 10; done
f() { "$E/waitbox.sh" || exit 1; "$E/runfile.sh" "$@"; }
f h3 $S/hand.txt 2; f h4 $S/hand.txt 0; f q1 $S/seq.txt 0; f x1 $S/mix1.txt 2; f u1 $S/utf2.txt 0
echo ENDED > $S/out/chain2.end
