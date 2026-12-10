#!/bin/bash
# Answer-identity fuzz of each patched lever variant against its VM twin (find-all spans per record).
set -u
S=/var/tmp/pcrec-pcrec/scratch/u3slow
mkdir -p $S/fz
fb() { # dir artname -> binary
  [ -x $S/fz/$2 ] || gcc -O2 -w -include $1/$2.h -o $S/fz/$2 $S/fuzzdrv.c $1/$2.c
}
chk() { # cell variant subjects
  local c=$1 v=$2 subj=$3
  fb $S/art twin_${c}_plain; fb $S/xart ${v}_${c}_plain
  $R/scripts/watchdog -l u3slow-fz -s 120 -m 1g -- $S/fz/twin_${c}_plain $subj > $S/fz/twin_${c}.$(basename $subj).out
  $R/scripts/watchdog -l u3slow-fz -s 120 -m 1g -- $S/fz/${v}_${c}_plain $subj > $S/fz/${v}_${c}.$(basename $subj).out
  local nd=$(diff $S/fz/twin_${c}.$(basename $subj).out $S/fz/${v}_${c}.$(basename $subj).out | grep -c '^<')
  local nm=$(grep -c ' [0-9]' $S/fz/twin_${c}.$(basename $subj).out)
  printf '%s\t%s\t%s\trecords_with_matches=%s\tdiffering_records=%s\n' $c $v $(basename $subj) $nm $nd
}
R=/home/pcrec/projects/pcrec
chk grow-lb-ab64 rehand $S/fz_ab64.bin
chk grow-lb-ab64 both $S/fz_ab64.bin
chk grow-lb-ab64 sync $S/fz_ab64.bin
chk end-lb-c-z rehandnr $S/fz_endlb.bin
for c in grow-nlb-x300 grow-lb-a300 grow-lb-alnum36; do chk $c both $S/fz_lit.bin; chk $c sync $S/fz_lit.bin; done
chk grow-lb-alnum36 rehand $S/fz_lit.bin
chk reach-dense sync $S/fz_lit.bin
for c in asr-lb-varwidth asr-lb-neg lkb-neg; do chk $c rehand $S/fz_lit.bin; done
