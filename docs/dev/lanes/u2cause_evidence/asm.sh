#!/usr/bin/env bash
# asm.sh ID [O] : gcc-16 arm64 and clang x86 -S of OLD/NEW for one bundle row, scan function only (lane u2cause, scratch)
export TMPDIR=/var/tmp/pcrec-claude/scratch/u2cause/tmp
id=$1; O=${2:-2}; A=/var/tmp/pcrec-claude/scratch/u2cause/asm; B=${BUNDLE:-/var/tmp/pcrec-claude/scratch/u2time/macb}; I=/var/tmp/pcrec-claude/scratch/u2cause/xinc
for v in o n; do
  gcc-16 -O$O -w -fPIC -S -o $A/$id.$v.g$O.s $B/$v/$id.c || exit 1
  clang -target x86_64-linux-gnu -isystem $I -O$O -w -fPIC -S -o $A/$id.$v.cx$O.s $B/$v/$id.c || exit 1
done
