#!/bin/bash
# tot.sh TAG.. : findings of these runs, and their sums. SETS=1: the count per switch set
S=/var/tmp/pcrec-pcrec/scratch/hunt4/out; f=(); for t in "$@"; do f+=($S/$t/out.*); done
for t in "$@"; do echo "$t: $(cat $S/$t/end 2>/dev/null || echo running) of $(ls $S/$t/in.* | wc -l), bad rc: $(grep -vc 'rc=0' $S/$t/rc)"; done
echo "wrong patterns $(grep -ah '^WRONG' "${f[@]}" | cut -f4 | sort -u | wc -l)"; grep -ah '^WRONG' "${f[@]}" | cut -f3 | sort | uniq -c
grep -ahE '^(WRONG|ERROR|SIGNAL|IN|INTERNAL|GCC|STOPPED|JITDIFF|DLOPEN)' "${f[@]}" | sort -u | cut -c1-330 | head -${MAX:-15}
grep -ah '^PCRE2REFUSES' "${f[@]}" | wc -l | sed 's/^/libpcre2 refuses /'
grep -ah '^DONE' "${f[@]}" | tr -d '|:' | awk '{for(i=3;i<=NF;i++){split($i,a,"=");if(a[2]!="")t[a[1]]+=a[2]}}END{for(k in t)printf "%s=%d ",k,t[k];print ""}'
[ -n "$SETS" ] && grep -ah '^SET' "${f[@]}" | awk -F'\t' '{split($3,f," ");for(i in f){split(f[i],a,"=");t[$2","a[1]]+=a[2]};n[$2]=1}END{for(k in n)print k"\ttried "t[k",tried"]"\trefused "t[k",refused"]"\tsame-C "t[k",same-C"]"\town-C "t[k",own-C"]}' | sort
true
