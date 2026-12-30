#!/usr/bin/env bash
# capnight: section 6's selection on the tree TREE, by the design's own scripts. select.sh TREE BENCH OUTDIR   (~6 min, J=4)
set -eu
export TREE=$1 BENCH=$2; O=$3; H=$(cd "$(dirname "$0")" && pwd); L=$H/..; mkdir -p "$O/run"
export BASE=$TREE/build/pcrec-harness TESTS=$TREE/tests J=${J:-4} SPIKE_DIR=$TREE/studies/dfacap_spike TRIAL=$H/trial.sh PYTHONDONTWRITEBYTECODE=1
[ -s "$O/recount.tsv" ] || CAPMODE=recount python3 "$L/capdesign_evidence/recount.py" > "$O/recount.tsv"
head -c 27000 "$TREE/APPROACH.md" | LC_ALL=C tr -d '\200-\377' > "$O/prose.txt"
python3 "$L/capdesign2_evidence/classes.py" "$O/recount.tsv" > "$O/classes.tsv"
SCR=$O/run TUNE=0 python3 "$L/capdesign2_evidence/split3.py" "$O/recount.tsv" "$O/prose.txt" > "$O/split_0.tsv"
python3 "$L/capdesign2_evidence/timeset.py" "$O/classes.tsv" "$O/split_0.tsv" > "$O/timeset.txt"
echo "select.sh COMPLETE splits $(($(wc -l < "$O/classes.tsv") - 1))"
