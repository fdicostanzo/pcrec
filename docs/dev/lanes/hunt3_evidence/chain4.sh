#!/bin/bash
# chain4.sh : after chain 3: small mixed shapes, new seeds, byte and utf8, one in two at -O2; then the hand patterns with --simd's sets
E=$(dirname "$(readlink -f "$0")"); S=/var/tmp/pcrec-pcrec/scratch/hunt3; export BIN=$S/hs.b
until [ -e $S/out/chain3.end ]; do sleep 10; done
for k in 2 3 4 5 6; do "$E/waitbox.sh" || exit 1; python3 -I $E/gen_small.py mix 1$k 9000 > $S/mix$k.txt; "$E/runfile.sh" x$k $S/mix$k.txt $((k % 2 * 2)); done
for k in 2 3; do "$E/waitbox.sh" || exit 1; python3 -I $E/gen_small.py utf 2$k 6000 > $S/utf1$k.txt; "$E/runfile.sh" x1$k $S/utf1$k.txt $((k % 2 * 2)); done
"$E/waitbox.sh" || exit 1; SIMD=1 "$E/runfile.sh" h5 $S/hand.txt 2
echo ENDED > $S/out/chain4.end
