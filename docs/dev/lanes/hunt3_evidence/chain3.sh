#!/bin/bash
# chain3.sh : after chain 2: ill-formed utf8 text again (the same seeds, then caseless), the styles with looks, gates, calls and an empty start at -O2, and more mixed seeds
E=$(dirname "$(readlink -f "$0")"); S=/var/tmp/pcrec-pcrec/scratch/hunt3; export BIN=$S/hs.b
until [ -e $S/out/chain2.end ]; do sleep 10; done
r() { "$E/waitbox.sh" || exit 1; "$E/run.sh" "$@"; }
BROKEN=1 PROF=7 r i2 3800 240; BROKEN=1 PROF=6 r i3 3900 300
O2=10 STYLE=3 r y1 4000 300; O2=10 STYLE=4 r y2 4100 300; O2=10 STYLE=5 r y3 4200 300; O2=10 STYLE=7 r y4 4300 300; O2=10 STYLE=8 r y5 4400 300
r r1 4500 540; r r2 4600 540
echo ENDED > $S/out/chain3.end
