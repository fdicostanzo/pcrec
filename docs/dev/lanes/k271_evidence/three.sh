P=$1; S=/var/tmp/pcrec-pcrec/scratch/k271
while IFS= read -r p; do perf stat -x, -e instructions:u -o $S/st $P -e utf8 -p rx -o - --pattern "$p" >$S/n.c 2>/dev/null; perf stat -x, -e instructions:u -o $S/st0 $P -e utf8 -p rx -fno-one-pass-caret -o - --pattern "$p" >$S/n0.c 2>/dev/null; $S/base-pcrec -e utf8 -p rx -o - --pattern "$p" >$S/n1.c 2>/dev/null; cmp $S/n.c $S/n0.c && cmp $S/n.c $S/n1.c && echo same; echo "$(grep -h instr $S/st $S/st0 | cut -d, -f1 | paste -sd' ' | awk '{print $1,$2,$1/$2}')"; done <<'E'
^(?:\p{L}{1,17} ){2}|(?:\p{L}{1,8} ){2}
(?:^|\s)\p{L}+.*x.{0,33}
(?:\p{L}+|^a)(?:\p{L}{1,26} ){2}
E
