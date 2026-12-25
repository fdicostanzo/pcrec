# F1: match-here moves with the split (unroll factor chosen from the whole artifact)
S=/var/tmp/pcrec-pcrec/scratch/crit-u4d
p='(a)x*foo'; for i in 1 2 3 4 5 6 7 8 9; do p="$p[a-c][b-d]"; done; p="$p(?:(?:[a-c]x|[b-d]y){2,30}(?:[a-c]x|[b-d]y){2,8}){1,2}"
printf '@--tune=-1 %s\n' "$p" > $S/f1.txt; python3 $S/mh.py $S/f1.txt | cut -c1-330
for x in a b; do gcc -O2 -w -I$S/mh/$x -o $S/mh/mn$x $S/mn9.c $S/mh/$x/x.c; $S/mh/mn$x; perf stat -e instructions:u $S/mh/mn$x 2>&1 | grep instr; done
