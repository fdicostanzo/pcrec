#!/usr/bin/env bash
# one pattern's groups on the VM (today's default: off) against on the DFA (on), today's main, gcc -O2, on the kit's texts; twin = off again
set -u
M=/home/pcrec/projects/pcrec; D=/var/tmp/pcrec-pcrec/scratch/main-c15/two; L=/var/tmp/pcrec-pcrec/scratch/r68a/run-x86-gcc-O2-86e0f37e2; T=$L/bundle/t
gcc -O2 -w -DLM_PERF -o $D/drv $L/tools/drv.c -ldl || exit 1
one() { # NAME PATTERN
  local n=$1 p=$2
  $M/build/pcrec-harness -p rx --features all -o $D/$n.off.c --pattern "$p" && cp $D/$n.off.c $D/$n.twin.c
  $M/build/pcrec-harness --harness=vm-free-search -p rx --features all -o $D/$n.on.c --pattern "$p"
  for a in off twin on; do sed -i "s/$n\.[a-z]*\.h/$n.$a.h/" $D/$n.$a.c; [ $a = twin ] && cp $D/$n.off.h $D/$n.twin.h; gcc -O2 -w -shared -fPIC -I$D -o $D/$n.$a.so $D/$n.$a.c || exit 1; done
}
one w2 '\b(\w\w)\b'; one d4 '\b(\d{4})\b'; one d4s '(\d{4})-(\d{2})-(\d{2})'
: > $D/out
for r in 1 2 3 4 5 6 7; do for n in w2 d4 d4s; do for a in off on twin; do taskset -c 6 $D/drv $D/$n.$a.so 5 1000000 $T/prose $T/log $T/source $T/records $D/spaces $D/letters | sed "s/^/$n $a /" >> $D/out; done; done; done
python3 -I - $D/out <<'P'
import sys, statistics as S, collections
d = collections.defaultdict(list); m = {}
for l in open(sys.argv[1]):
    f = l.split(); d[f[0], f[2].rsplit('/')[-1], f[1]].append(float(f[8])); m.setdefault((f[0], f[2].rsplit('/')[-1]), set()).add((f[4], f[5]))
print('pattern text matches | cycles a byte: off (twin) -> on [min..max] | ratio')
for (n, t), a in m.items():
    o, w, k = (d[n, t, x] for x in ('off', 'twin', 'on'))
    print(n, t, sorted(a), '| %.3f (%.3f) -> %.3f [%.3f..%.3f] | %.2f' % (S.median(o), S.median(w), S.median(k), min(k), max(k), S.median(k) / S.median(o)))
P
