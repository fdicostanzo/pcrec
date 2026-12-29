#!/bin/bash
# chain6.sh : after K277, with the scratch copy whose one condition is changed (hs.fix), so that K277 hides nothing: the aimed family, the looks and the end-pinned styles, everything mixed; then today's build on the aimed family, new seed
E=$(dirname "$(readlink -f "$0")"); S=/var/tmp/pcrec-pcrec/scratch/hunt3; export BIN=$S/hs.fix; w() { "$E/waitbox.sh" || exit 1; }
w; "$E/runfile.sh" z1 $S/edge2.txt 2; w; O2=5 STYLE=3 "$E/run.sh" z2 7000 540; w; O2=5 STYLE=5 "$E/run.sh" z3 7100 480; w; "$E/run.sh" z4 7200 540
w; BIN=$S/hs.b "$E/runfile.sh" z5 $S/edge2.txt 2; echo ENDED > $S/out/chain6.end
