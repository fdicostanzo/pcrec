#!/bin/sh
# wait for load under 2, then time each selected pattern over 16 layouts on core 6
S=/var/tmp/pcrec-pcrec/scratch/letterrate
while [ "$(cut -d. -f1 /proc/loadavg)" -ge 2 ]; do sleep 15; done
: > $S/times.tsv
n=0
while [ $n -lt 26 ]; do
  k=0
  while [ $k -lt 16 ]; do
    timeout 30 taskset -c 6 $S/tm/$n/p$k $k $S/prose.txt $S/log.txt | sed "s/^/$n\t$k\t/" >> $S/times.tsv
    k=$((k+1))
  done
  echo "done $n $(cut -d' ' -f1 /proc/loadavg)"
  n=$((n+1))
done
echo ALLDONE
#!/bin/sh
S=/var/tmp/pcrec-pcrec/scratch/letterrate
while [ "$(cut -d. -f1 /proc/loadavg)" -ge 2 ]; do sleep 10; done
: > $S/t3.tsv
go(){ n=$1; shift; k=0; while [ $k -lt 16 ]; do timeout 30 taskset -c 6 $S/tm/$n/p$k $k "$@" | sed "s/^/$n\t$k\t/" >> $S/t3.tsv; k=$((k+1)); done; }
go 0 $S/prose.txt $S/p_Q.txt; go 100 $S/prose.txt $S/p_Q.txt
go 10 $S/prose.txt $S/p_j.txt; go 101 $S/prose.txt $S/p_j.txt
go 21 $S/prose.txt $S/p_noc.txt
go 8 $S/log.txt $S/l_5x.txt
go 13 $S/prose.txt $S/p_1b.txt
echo ALLDONE
