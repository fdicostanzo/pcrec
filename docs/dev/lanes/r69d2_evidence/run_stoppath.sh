#!/usr/bin/env bash
# run_stoppath.sh EVDIR: the counter over every WL row of the 606, subject = mend (the design's text) and r67 (S6075's
# planted form), gcc-16 -O2 and -O3 (Mac, DIRECTIONAL). Inputs: EVDIR/{mend,r67}/ID.c from wdcensus.py, EVDIR/wl_ids.txt.
set -u
E=$1
export TMPDIR=/var/tmp/pcrec-claude/scratch/r69d2/tmp
for c in "mend -O2 mend_O2" "r67 -O2 s6075_O2" "mend -O3 mend_O3" "r67 -O3 s6075_O3"; do
  set -- $c
  timeout 1500 python3 -I "$E/stoppath.py" gcc-16 "$2" "$E/$1" "$E/sp_$3_run" $(cat "$E/wl_ids.txt") > "$E/stoppath_$3.txt"
done
echo ALLDONE > "$E/sp.done"
