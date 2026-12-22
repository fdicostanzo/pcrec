#!/bin/bash
# run_all.sh OUTDIR [JOBS]: every family and plant of the span model into OUTDIR (JOBS processes, default 3; 1 = the serial
# control), then the verdict line. Red when an unplanted family has a mismatch in any arm or a plant changes nothing.
set -u; D=$(cd "$(dirname "$0")" && pwd); O=$1; J=${2:-3}; mkdir -p "$O"; export PYTHONDONTWRITEBYTECODE=1
python3 "$D/run_span.py" named > "$O/named.txt"
for p in "" nodrop deadswap dead-in revnotest; do PLANT=$p python3 "$D/run_span.py" pins 2>&1 | grep -v '^ *File\|^Trace\|^  '; done > "$O/pins.txt"
python3 "$D/run_span.py" flat > "$O/flat.txt" || exit 1
{ for f in core ctx anch loop nest nl call split; do python3 "$D/run_span.py" $f "$J"; done; } > "$O/families.txt"
# every plant on the family that sees it best; oldloop runs libpcre2 too: DEF and MACH agree under it, only libpcre2 is red
{ for x in dead-in:ctx revnotest:ctx nodrop:ctx deadswap:ctx bodykey:ctx bodypol:ctx nodrop:core mixevery:anch mixno:anch dollarend:nl callthrough:call derivefirst:split; do
      PLANT=${x%:*} P2=0 python3 "$D/run_span.py" ${x#*:} "$J"; done
  PLANT=oldloop python3 "$D/run_span.py" loop "$J"; } > "$O/plants.txt"
python3 "$D/count_span.py" > "$O/counts.txt"
bad=$(grep -c DIFFERS "$O/named.txt"); fam=$(grep -c '^[a-z]* plant=' "$O/families.txt")
ok=$(grep -c 'machine-wrong=0 libpcre2-differs=0$' "$O/families.txt")
red=$(grep '^[a-z]* plant=' "$O/plants.txt" | grep -vc 'machine-wrong=0 libpcre2-differs=\(0\|not run\)$'); np=$(grep -c '^[a-z]* plant=' "$O/plants.txt")
echo "families clean $ok of $fam; plants red $red of $np (nodrop on core is the one expected 0); named wrong $bad" | tee "$O/verdict.txt"
[ "$ok" = 8 ] && [ "$fam" = 8 ] && [ "$np" = 13 ] && [ "$red" = 12 ] && [ "$bad" = 0 ]
