#!/bin/bash
# run.sh OLD NEW CURED PARK -- every run behind revision 3's numbers, into results/. OLD: T's compiler; NEW: T + caretarch2_evidence/feature_patch.py;
# CURED: NEW + the review's tried_fixes.patch (G1, G2).
# PARK: NEW + caretarch_evidence/park_patch.py. One step at a time, at most three busy processes; no step starts above load 16 or from 00:40.
H=$(dirname "$(readlink -f "$0")"); E2=$H/../caretarch2_evidence; R=$H/results; OLD=$1; NEW=$2; CUR=$3; PARK=$4
s() { while [ "$(cut -d. -f1 /proc/loadavg)" -ge 16 ]; do sleep 5; done
      t=$(date +%H%M); [ "$t" -ge 0038 ] && [ "$t" -lt 0800 ] && { echo "HOLD before: $*" >&2; exit 3; }; echo "$(date +%T) $*" >&2; nice python3 "$@"; }
for e in byte utf8; do s $E2/drill.py $OLD $CUR $R/drill_$e.tsv --enc $e > $R/drill_$e.txt; done
for e in byte utf8; do
  s $H/price.py $OLD $CUR $R/drill_$e.tsv ordinary $R/price_$e.tsv --skip-split --enc $e; python3 $H/psum.py $R/price_$e.tsv > $R/price_$e.txt
  s $H/orc.py $OLD $CUR $e --file $R/drill_$e.tsv ordinary,does-not-fit > $R/orc_$e.txt
done
s $H/orc.py $OLD $NEW byte --file $R/drill_byte.tsv ordinary,does-not-fit > $R/orc_byte_uncured.txt   # control: must be red on K199's pattern
CARET_ISL=1 s $H/orc.py $OLD $CUR utf8 --file $E2/results/drill_ucp_open.tsv ordinary,does-not-fit '(*UCP)' > $R/orc_ucp.txt
for e in byte utf8; do s $H/price.py $OLD $NEW $R/drill_$e.tsv ordinary $R/price_${e}_uncured.tsv --skip-split --enc $e; python3 $H/psum.py $R/price_${e}_uncured.tsv > $R/price_${e}_uncured.txt; done
CARET_ALL=1 s $H/price.py $OLD $NEW $R/drill_byte.tsv line-start $R/line_jump.tsv --jump
CARET_ALL=1 s $H/price.py $OLD $PARK $R/drill_byte.tsv line-start $R/line_park.tsv
python3 $H/psum.py $R/line_jump.tsv $R/line_park.tsv > $R/line.txt
for e in byte utf8; do   # the splits the feature changes inside
  python3 -c 'import sys
for l in open(sys.argv[1], encoding="latin1"):
    x = l.split("\t")
    if x[0] == "ordinary" and x[1] == "moved" and "/split/" in x[3]: sys.stdout.buffer.write(l.encode("latin1"))' $R/drill_$e.tsv > $R/split_changed_$e.tsv
  s $H/price.py $OLD $CUR $R/split_changed_$e.tsv ordinary $R/price_split_$e.tsv --enc $e
done
s $E2/growth.py $OLD $CUR > $R/growth.txt
s $H/witness.py $OLD $CUR > $R/witness.txt; s $H/witness.py $OLD $NEW > $R/witness_uncured.txt
echo "$(date +%T) RUN DONE"
