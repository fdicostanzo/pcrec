#!/bin/bash
# mkvar.sh NAME "-DA -DB": $P/var/NAME/{pcrec,pcrec-harness} = p3 with finder.c, window_ask.c, window_ren.c rebuilt under the defines
P=/var/tmp/pcrec-claude/scratch/spansdes4; T=$P/p3; N=$1; DEFS=$2; O=$P/var/$N; rm -rf "$O"; mkdir -p $O; cp $T/build/libpcrec.a $O/libpcrec.a
for b in finder window_ask window_ren; do
  (cd $T && gcc-16 -O2 -g -std=gnu11 -Wall -Wextra $DEFS -c -o $O/$b.o memfn/src/$b.c) || exit 1
  ar rcs $O/libpcrec.a $O/$b.o || exit 1; done
(cd $T && gcc-16 -O2 -g -std=gnu11 -w -Ilib -Isrc -o $O/pcrec cli/main.c $O/libpcrec.a && gcc-16 -O2 -g -std=gnu11 -w -Ilib -Isrc -DPCREC_HARNESS -o $O/pcrec-harness cli/main.c $O/libpcrec.a) || exit 1
echo "built $N ($DEFS)"
