#!/bin/bash
# primed_cond.sh BIN OUTDIR : u3fixd2's drill for "does K182's conditional rule (reseed only where
# the skip MOVED) suffice on a PRIMED machine without the s0-fresh fact?" (EXPERIMENT ONLY).
# Reuses lane u3fixd's F-3 tools (../../u3fixd_evidence/scripts): patch_reentry.py's in-scan primed
# re-entry reseeds ONLY on a move (`if (u3h + B > scan_position)`), i.e. exactly K182's rule; NO
# fact guard. Per row: the stamps, the fact (fresh_fact.py), the named witness, a 20,000-subject
# token fuzz against python3 `re` with the patched path's own move count (its REACH).
set -u
BIN=$1; O=$2; T=$(cd "$(dirname "$0")/../../u3fixd_evidence/scripts" && pwd); mkdir -p $O
row() { # tag B handoff-kind pattern witness tokens
  tag=$1; B=$2; hk=$3; pat=$4; wit=$5; toks=$6
  $BIN -p rx -fcomments --features all --harness=product -o $O/$tag.c --pattern "$pat" || return
  echo "$tag	$pat	$(grep -o 'RX_REQ_HANDOFF "[^"]*"' $O/$tag.c)	$(grep -o 'RX_DFA_PREFILTER "[^"]*"' $O/$tag.c)	fact: $(python3 -I $T/fresh_fact.py $O/$tag.c | cut -c1-40)"
  if [ "$hk" = run ]; then python3 -I $T/patch_reentry.py $O/$tag.c $O/$tag.re.c $B >/dev/null || { echo "  no patch site"; return; }
  else python3 -I $T/patch_reentry.py $O/$tag.c $O/$tag.re.c 0 $hk >/dev/null || { echo "  no patch site"; return; }; fi
  for v in $tag $tag.re; do
    gcc -O2 -w -DART="\"$O/$v.c\"" -o $O/$v.one $T/drv1.c && gcc -O2 -w -DART="\"$O/$v.c\"" -o $O/$v.fz $T/drvf.c || return
    want=$(python3 -I -c 'import re,sys; m=re.search(sys.argv[1],sys.argv[2]); print("%d %d"%m.span() if m else "nomatch(0)")' "$pat" "$wit")
    echo "  $v	witness '$wit': got $($O/$v.one "$wit") want $want"
    echo "  $v	token fuzz [$toks]: $(python3 -I $T/fuzz.py "$pat" "$toks" $O/$v.fz 20000 3 | tail -1)"
  done
}
# F-3's two fact-FAILS witnesses and its fact-HOLDS control, re-run at the K182 tree
row w1 0 memchr:88 '(?<=zq)(?<!bzq)X(?:bzqX)*c' '?zqXbzqXc' 'zq,bzqX,X,b,c,?'
row w5 4 run '(?<=YZQW)(?<!bYZQW)(?:bYZQW)*[^b]' '?YZQWbYZQWx' 'YZQW,bYZQW,b,x,Y,?'
row f6 4 run '(?<=YZQW)(?:bYZQW)*[^b]' '?YZQWbYZQWx' 'YZQW,bYZQW,b,x,Y,?'
# r199's CTX L(?:S L)* T family with a MULTI-byte context (a primed machine), K = 0 memchr entries
row c1 0 memchr:88 '(?<!bc)XYZ(?:bcXYZ)*d' 'XYZbcXYZd' 'XYZ,bcXYZ,bc,b,c,d,?'
row c2 0 memchr:88 '(?<!-x)XY(?:-xXY)*!' 'XY-xXY!' 'XY,-xXY,-x,-,x,!,?'
