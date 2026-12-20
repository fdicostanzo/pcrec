#!/bin/bash
# usage: plant.sh NAME SRC=DEFINE [SRC=DEFINE..] -> $D/plants/NAME/{libpcrec.a,pcrec}: the prototype with each SRC (memfn/src) rebuilt under -DDEFINE
S=/var/tmp/pcrec-claude/scratch/spansdes3; D=$S/ev/drv; P=$S/proto; N=$1; shift
O=$D/plants/$N; mkdir -p $O; cp $P/build/libpcrec.a $O/libpcrec.a
for sd in "$@"; do SRC=${sd%%=*}; DEF=${sd#*=}; b=$(basename $SRC .c)
  (cd $P && gcc-16 -O2 -g -std=gnu11 -w -D$DEF -c -o $O/$b.o memfn/src/$SRC) || exit 1
  ar rcs $O/libpcrec.a $O/$b.o; done
(cd $P && gcc-16 -O2 -w -Ilib -Isrc -o $O/pcrec cli/main.c $O/libpcrec.a) || exit 1
echo "plant $N built: $*"
