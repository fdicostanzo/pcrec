#!/bin/bash
# tot.sh TAG.. : what the runs with these tags found, their sums, and the count per switch set (tried, refused, same C, own C)
S=/var/tmp/pcrec-pcrec/scratch/hunt2/out; f=(); for t in "$@"; do f+=($S/$t.[0-9]*.txt); done
grep -ahE '^(WRONG|ERROR|SIGNAL|IN|INTERNAL|COMPILER|GCC|STOPPED|PCRE2REF)' "${f[@]}" | cut -c1-700 | sort | uniq -c | sort -rn | head -${MAX:-40}
grep -ah '^DONE' "${f[@]}" | awk '{for(i=2;i<=NF;i++){split($i,a,"=");if(a[2]!=""&&a[1]!="seed")t[a[1]]+=a[2]; else if($i~/^O[02]/)o[$i]++}}END{for(k in t)printf "%s=%d ",k,t[k];for(k in o)printf "%s:%d ",k,o[k];print ""}'
grep -ahc '^GIVEUP' "${f[@]}" | paste -sd+ | bc | sed 's/^/giveups /'
[ -n "$SETS" ] && grep -ah '^SET' "${f[@]}" | awk -F'\t' '{split($3,f," ");for(i in f){split(f[i],a,"=");t[$2","a[1]]+=a[2]};n[$2]=1}END{for(k in n)print k"\t"t[k",tried"]"\t"t[k",refused"]"\t"t[k",same-C"]"\t"t[k",own-C"]}' | sort
true
