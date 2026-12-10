#!/bin/bash
# hazard.sh BIN OUTDIR : fix B's soundness experiment (EXPERIMENT ONLY, no compiler change).
# For each row: compile under --harness=product, compute S0-IS-FRESH (fresh_fact.py), hand-patch
# B's in-scan primed handoff re-entry with NO fact guard (patch_reentry.py), and run the named
# witness plus two fuzzes of 30,000 subjects each against python3 `re`: a RANDOM-ALPHABET fuzz and a
# TOKEN fuzz built from the pattern's own pieces. Prints one line per (row, artifact, fuzz).
set -u
BIN=$1; O=$2; D=$(cd "$(dirname "$0")" && pwd); mkdir -p $O
row() { # tag B handoff-kind pattern witness-subject alphabet tokens
  tag=$1; B=$2; hk=$3; pat=$4; wit=$5; alpha=$6; toks=$7
  $BIN -p rx -fcomments --features all --harness=product -o $O/$tag.c --pattern "$pat" || return
  echo "$tag	$pat	$(grep -o 'RX_REQ_HANDOFF "[^"]*"' $O/$tag.c)	$(grep -o 'RX_DFA_PREFILTER "[^"]*"' $O/$tag.c)	fact: $(python3 -I $D/fresh_fact.py $O/$tag.c | cut -c1-48)"
  if [ "$hk" = run ]; then python3 -I $D/patch_reentry.py $O/$tag.c $O/$tag.re.c $B >/dev/null
  else python3 -I $D/patch_reentry.py $O/$tag.c $O/$tag.re.c 0 $hk >/dev/null; fi
  for v in $tag $tag.re; do
    gcc -O2 -w -DART="\"$O/$v.c\"" -o $O/$v.one $D/drv1.c && gcc -O2 -w -DART="\"$O/$v.c\"" -o $O/$v.fz $D/drvf.c || return
    want=$(python3 -I -c 'import re,sys; m=re.search(sys.argv[1],sys.argv[2]); print("%d %d"%m.span() if m else "nomatch(0)")' "$pat" "$wit")
    echo "  $v	witness '$wit': got $($O/$v.one "$wit") want $want"
    echo "  $v	random fuzz [$alpha]: $(python3 -I $D/fuzz.py "$pat" "$alpha" $O/$v.fz 30000 1 | tail -1)"
    echo "  $v	token fuzz [$toks]: $(python3 -I $D/fuzz.py "$pat" "$toks" $O/$v.fz 30000 2 | tail -1)"
  done
}
row w1 0 memchr:88 '(?<=zq)(?<!bzq)X(?:bzqX)*c' '?zqXbzqXc' 'zqXbc?' 'zq,bzqX,X,b,c,?'
row w5 4 run '(?<=YZQW)(?<!bYZQW)(?:bYZQW)*[^b]' '?YZQWbYZQWx' 'YZQWbx' 'YZQW,bYZQW,b,x,Y,?'
row f6 4 run '(?<=YZQW)(?:bYZQW)*[^b]' '?YZQWbYZQWx' 'YZQWbx' 'YZQW,bYZQW,b,x,Y,?'
