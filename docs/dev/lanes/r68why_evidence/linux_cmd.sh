#!/usr/bin/env bash
# r68why: COMPILE ONLY (no timing) on main's Linux box. Needs mkvar.py and ans.c beside this file in
# /var/tmp/pcrec-pcrec/scratch/r68why/ (copied from the Mac's /var/tmp/pcrec-claude/scratch/r68why/).
# Emits gcc -O2 -S for the five rows' H and W, the 7 variants' asm, their .so (for a later timing, if cleared),
# and an answer check (variant == its arm, matches + hash on freq/near/none/dense; no clock read).
set -u
O=/var/tmp/pcrec-pcrec/scratch/r68why; L=/var/tmp/pcrec-pcrec/scratch/r68a/run-x86-gcc-O2-86e0f37e2; C=$L/c; B=$L/bundle/b
mkdir -p $O/asm $O/so $O/var
gcc --version | head -1 > $O/gcc.txt
for a in H W; do for i in 009 025 043 040 026; do
  nice gcc -O2 -w -S -I$C/$a -o $O/asm/$a.$i.s $C/$a/r68a_$i.c
  nice gcc -O2 -w -shared -fPIC -I$C/$a -o $O/so/$a.$i.so $C/$a/r68a_$i.c
done; done
python3 -I $O/mkvar.py $C $O/var
gcc -O2 -w -o $O/ans $O/ans.c -ldl
for f in $O/var/*.c; do n=$(basename $f .c); a=${n%%.*}; i=$(echo $n | cut -d. -f2)
  nice gcc -O2 -w -S -I$C/$a -o $O/asm/$n.s $f
  nice gcc -O2 -w -shared -fPIC -I$C/$a -o $O/so/$n.so $f
  set -- $B/r68a_$i/freq.set $B/r68a_$i/near $B/r68a_$i/none $B/r68a_$i/dense
  x=$($O/ans $O/so/$n.so "$@" | awk '{printf "%s:%s ",$2,$3}'); y=$($O/ans $O/so/$a.$i.so "$@" | awk '{printf "%s:%s ",$2,$3}')
  [ -n "$x" ] && [ "$x" = "$y" ] && echo "SAME $n $x" || echo "DIFF $n | $x | $y"
done | tee $O/answers.txt
sha256sum $C/H/r68a_0{09,25,43,40,26}.c $C/W/r68a_0{09,25,43,40,26}.c > $O/inputs.sha256
tar -C $O -czf $O/r68why_asm.tgz asm answers.txt gcc.txt inputs.sha256 && ls -la $O/r68why_asm.tgz
