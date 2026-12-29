#!/bin/bash
# waitfor.sh FILE [SECONDS] : until FILE is there, or a run found something new, or the time is up; says which
O=/var/tmp/pcrec-pcrec/scratch/hunt4/out; n() { cat $O/{seq,nl,same,utf,two,alt,rnd,long,cap,edge}*/out.* 2>/dev/null | grep -ac '^WRONG\|^SIGNAL\|^INTERNAL\|^ERROR\|^JITDIFF\|^GCC'; }
b=$(n); for ((i = 0; i < ${2:-580}; i += 10)); do [ -e "$1" ] && { echo "there"; exit; }; [ $(n) != $b ] && { echo "NEW FIND"; exit; }; sleep 10; done; echo "time is up"
