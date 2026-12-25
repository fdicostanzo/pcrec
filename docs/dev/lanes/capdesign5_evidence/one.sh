S=/var/tmp/pcrec-pcrec/scratch/crit-u4d
N=14 $S/q.sh --pattern "$1"; D=$(ls -td $S/w/tmp.*|head -1); mkdir -p $D/n; $S/trial/build/pcrec -p rx --features all --no-captures -o $D/n/x.c --pattern "$1"
for x in a b n; do gcc -O2 -w -I$D/$x -o $D/m$x $S/cost/m.c $D/$x/x.c; done; grep -h "DFA_SCAN \|DFA_PREFILTER " $D/n/x.c|tr '\n' ' '; echo
for f in "${@:2}"; do echo -n "$(basename $f): "; for x in a b n; do for N in 200 100; do perf stat -x, -e instructions:u $D/m$x $f $N 0 2>&1 >/dev/null| cut -d, -f1; done | paste -sd' ' | awk -v x=$x '{printf "%s %d  ",x,($1-$2)/100}'; done; echo; done
