#!/bin/bash
# build.sh RDIR CC TAG -- compile every arm of every cell (render.sh's RDIR) with CC into
# RDIR/TAG/: the timing binary (csdrv.c) and the correctness binary (artcheck.c).
# gcc-16: -O2 -march=armv8-a (neon_v §13's flags); Apple clang: -O2 (arm64 default).
set -eu
R=$1; CC=$2; TAG=$3; C=$(cd "$(dirname "$0")" && pwd); O=$R/$TAG; mkdir -p "$O"
FL="-O2"; case $CC in gcc-16*) FL="-O2 -march=armv8-a";; esac
for f in "$R"/dflt_*.c "$R"/a_*.c "$R"/hors_*.c "$R"/b0t_*.c "$R"/b_*.c "$R"/c_*.c "$R"/c2_*.c "$R"/ref_*.c "$R"/bt_*.c "$R"/ct_*.c "$R"/nv_on.c "$R"/nv_neon2.c; do
  base=$(basename "$f" .c)
  $CC $FL -w -Dmain=genmain -I"$R" -c -o "$O/$base.o" "$f"
  $CC $FL -o "$O/t_$base" "$C/csdrv.c" "$O/$base.o"
  $CC $FL -o "$O/k_$base" "$C/artcheck.c" "$O/$base.o"
done
echo "built $(ls "$O"/t_* | wc -l) arms with $CC"
