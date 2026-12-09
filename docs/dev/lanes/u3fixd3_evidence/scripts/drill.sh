#!/bin/bash
# drill.sh OUTDIR SET[:flags]... : run row3.sh over drill/SET.tsv, 4-way parallel, CTL=1
S=/var/tmp/pcrec-pcrec/scratch/u3fixd3; out=$1; shift; mkdir -p $out
export CTL=1 N=${N:-3000}
for spec in "$@"; do
  set=${spec%%:*}; fl=""; [ "$set" != "$spec" ] && fl=${spec#*:}
  : > $out/$set.out
  while IFS=$'\t' read -r tag pat toks; do printf '%s\0%s\0%s\0' "$tag" "$pat" "$toks"; done < $S/drill/$set.tsv |
    xargs -0 -n3 -P4 bash -c 'r=$('"$S"'/row3.sh "$1" "$2" "$3" '"$fl"'); echo "$r" >> '"$out/$set"'.out' _
  echo "DONE $set $(wc -l < $out/$set.out)" >> $out/progress
done
echo DRILL-COMPLETE >> $out/progress
