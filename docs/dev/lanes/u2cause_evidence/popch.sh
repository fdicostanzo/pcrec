#!/usr/bin/env bash
# popch.sh FLAG LEVEL : over the Mac gcc-16 movers at LEVEL, whole-object .text compare (labels cut) of OLD, OLD+F, NEW, NEW+F
export TMPDIR=/var/tmp/pcrec-claude/scratch/u2cause/tmp
FL=$1; L=${2:-2}; B=/var/tmp/pcrec-claude/scratch/u2time/macb; T=$(mktemp -d /var/tmp/pcrec-claude/scratch/u2cause/tmp/pc.XXXX)
cut() { awk "/^_rx__search:/,/LFE/" "$1" | grep -v -E '^\s*\.(cfi|file|ident|section|build_version|subsections)|^L[A-Z]*[0-9]+:' | sed -E 's/L[A-Z]*[0-9]+/L/g'; }
for id in $(awk -F'\t' -v l=O$L '$2 ~ /gcc/ && $3==l && $9=="y" {print $4}' /var/tmp/pcrec-claude/scratch/u2time/mac_census.tsv); do
  for v in o n; do gcc-16 -O$L -w -fPIC -S -o $T/$v.s $B/$v/$id.c; gcc-16 -O$L -w -fPIC $FL -S -o $T/$v.f.s $B/$v/$id.c; cut $T/$v.s > $T/$v; cut $T/$v.f.s > $T/$v.f; done
  a=$(cmp -s $T/o $T/o.f && echo oF=o || echo oF!=o); b=$(cmp -s $T/n.f $T/o && echo nF=o || echo nF!=o); c=$(cmp -s $T/n.f $T/o.f && echo nF=oF || echo nF!=oF)
  echo "$id $a $b $c"
done
