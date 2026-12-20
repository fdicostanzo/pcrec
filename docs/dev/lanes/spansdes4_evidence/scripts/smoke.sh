#!/bin/bash
P=/var/tmp/pcrec-claude/scratch/spansdes4
for pat in '[ab]cd' 'x[ab]' '(?:ab|cd)e' 'foo|bar' '[Qq]uit' 'x[^ab]*[ab]' 'ab|cd'; do for fl in "" "--engine=vm"; do
 for v in p3 p4 p4h p4n; do b=$P/var/$v/pcrec; [ $v = p3 ] && b=$P/p3/build/pcrec; timeout 30 $b -p rx $fl --features all -o $P/smoke/$v/t.c --pattern "$pat" 2>$P/smoke/$v/t.err; echo "rc=$?" >> $P/smoke/$v/t.err; done
 printf '%-16s %-12s p4=%s p4h=%s(%s) p4n=%s\n' "$pat" "$fl" $(cmp -s $P/smoke/p3/t.c $P/smoke/p4/t.c && echo same || echo DIFF) $(cmp -s $P/smoke/p3/t.c $P/smoke/p4h/t.c && echo same || echo DIFF) "$(tail -1 $P/smoke/p4h/t.err)" $(cmp -s $P/smoke/p3/t.c $P/smoke/p4n/t.c && echo same || echo DIFF); done; done
