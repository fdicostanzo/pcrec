#!/bin/bash
# chain7.sh : the aimed family again with the changed condition, one run after the other: 5,000 lines at -O0, 1,000 others at -O2
E=$(dirname "$(readlink -f "$0")"); S=/var/tmp/pcrec-pcrec/scratch/hunt3; export BIN=$S/hs.fix
"$E/waitbox.sh" && "$E/runfile.sh" z8 $S/e8.txt 0; "$E/waitbox.sh" && "$E/runfile.sh" z9 $S/e9.txt 2; echo ENDED > $S/out/chain7.end
