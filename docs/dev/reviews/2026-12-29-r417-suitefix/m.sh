# usage: m.sh PCREC name...
S=/var/tmp/pcrec-pcrec/scratch/crit-suitefix
P=$1; shift
for n in "$@"; do
  PCREC_WALK_TRACE=1 timeout 200 perf stat -x, -e instructions:u,task-clock -o $S/perf.txt -- /home/pcrec/projects/pcrec/scripts/watchdog -s 180 -m 3g -c 120 -l crit -L $S/wd.log -- $P -e utf8 --engine=vm --max-emit-code-bytes=4000000 -p rx -o $S/out.c $S/$n.rxt > $S/$n.log 2>&1
  rc=$?
  /usr/bin/time -f "%MkB %Us %es" -o $S/time.txt timeout 200 $P -e utf8 --engine=vm --max-emit-code-bytes=4000000 -p rx -o $S/out.c $S/$n.rxt >/dev/null 2>&1
  echo "$n rc=$rc $(awk -F, '/instructions/{printf "ins=%.2fG ",$1/1e9} /task-clock/{printf "tc=%.2fs",$1/1000}' $S/perf.txt) $(tail -1 $S/time.txt) classeq=$(awk -F'\t' '$1=="WALKWORK"&&$2=="classeq"{print $3" "$4}' $S/$n.log | head -2 | tr '\n' ' ') $(grep -v WALKWORK $S/$n.log | head -1 | cut -c1-90)"
done
