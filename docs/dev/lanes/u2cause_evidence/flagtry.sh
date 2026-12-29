#!/usr/bin/env bash
# flagtry.sh ID FLAGS... : for each flag F, gcc-16 -O2 F on OLD and NEW; print whether OLD+F==OLD and NEW+F==OLD+F (scan fn asm, labels cut)
export TMPDIR=/var/tmp/pcrec-claude/scratch/u2cause/tmp
id=$1; shift; B=${BUNDLE:-/var/tmp/pcrec-claude/scratch/u2time/macb}; T=$(mktemp -d /var/tmp/pcrec-claude/scratch/u2cause/tmp/ft.XXXX)
cut() { awk '/^_rx__search:/,/LFE/' "$1" | grep -v -E '^\s*\.cfi|^L[A-Z]*[0-9]+:' | sed -E 's/L[A-Z]*[0-9]+/L/g'; }
gcc-16 -O2 -w -fPIC -S -o $T/o.s $B/o/$id.c; cut $T/o.s > $T/o.c0
for F in "$@"; do
  gcc-16 -O2 -w -fPIC $F -S -o $T/of.s $B/o/$id.c; gcc-16 -O2 -w -fPIC $F -S -o $T/nf.s $B/n/$id.c
  cut $T/of.s > $T/of; cut $T/nf.s > $T/nf
  a=$(cmp -s $T/o.c0 $T/of && echo same || echo moved); b=$(cmp -s $T/of $T/nf && echo NEW=OLD || echo differ)
  echo "$id $F: OLD+F vs OLD $a; NEW+F vs OLD+F $b"
done
