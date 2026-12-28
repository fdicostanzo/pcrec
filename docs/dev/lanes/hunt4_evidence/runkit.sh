#!/bin/bash
# runkit.sh TAG FILE : FILE through group 3's hunt_skip (all its switch sets, long texts), 8 processes; prints what it found and the two sets' counts
S=/var/tmp/pcrec-pcrec/scratch/hunt4; mkdir -p $S/out/$1; export TMPDIR=$S/tmp
for i in 0 1 2 3 4 5 6 7; do mkdir -p $S/k$i; awk "NR % 8 == $i" $2 > $S/k$i/in; nice -n 19 gnutimeout 3000 $S/hs -f $S/k$i/in $S/k$i 0 > $S/out/$1/$i.txt 2> $S/out/$1/$i.err & done; wait
grep -ahE '^(WRONG|ERROR|SIGNAL|INTERNAL|GCC)' $S/out/$1/*.txt | cut -c1-300 | head -20
for s in m:no-span-loop m:no-pres-ctx; do grep -ah "^SET.$s" $S/out/$1/*.txt | sed 's/.*own-C=//' | paste -sd+ | bc | sed "s/^/$s changed the C of /"; done; grep -ah ^DONE $S/out/$1/*.txt | cut -c1-200
