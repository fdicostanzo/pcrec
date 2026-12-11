#!/bin/bash
# build.sh RDIR CC TAG -- compile the arms this note times (classscan/build.sh's flags and
# driver), into RDIR/TAG/: t_ARM (classscan/csdrv.c), t2_ARM (cjdrv.c: + exactk, solid) and k_ARM (classscan/artcheck.c).
set -eu
R=$1; CC=$2; TAG=$3; D=$(cd "$(dirname "$0")" && pwd); C=$D/../classscan; O=$R/$TAG; mkdir -p "$O"
FL="-O2"; case $CC in gcc-16*) FL="-O2 -march=armv8-a";; esac
for f in "$R"/dflt_*.c "$R"/a_*.c "$R"/hors_*.c "$R"/b0t_*.c "$R"/b_*.c "$R"/bt_*.c "$R"/b4*_*.c "$R"/bf_*.c "$R"/bu_*.c "$R"/bft_*.c "$R"/but_*.c "$R"/c2_*.c; do
  base=$(basename "$f" .c)
  $CC $FL -w -Dmain=genmain -I"$R" -c -o "$O/$base.o" "$f"
  $CC $FL -o "$O/t_$base" "$C/csdrv.c" "$O/$base.o"
  $CC $FL -o "$O/t2_$base" "$D/cjdrv.c" "$O/$base.o"
  $CC $FL -o "$O/k_$base" "$C/artcheck.c" "$O/$base.o"
done
echo "built $(ls "$O"/t_* | wc -l) arms with $CC"
