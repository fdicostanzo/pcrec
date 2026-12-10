#!/bin/bash
S=/var/tmp/pcrec-pcrec/scratch/u3fixd3; out=$1; mkdir -p $out; export N=${N:-3000}
: > $out/gD.out
while IFS=$'\t' read -r tag pat toks; do fl=""; [ "$tag" = D11 ] && fl="-e utf8"; printf '%s\0%s\0%s\0%s\0' "$tag" "$pat" "$toks" "$fl"; done < $S/drill/gD.tsv |
  xargs -0 -n4 -P4 bash -c 'r=$('"$S"'/rowD.sh "$1" "$2" "$3" $4); echo "$r" >> '"$out"'/gD.out' _
echo DRILL-COMPLETE >> $out/progress
