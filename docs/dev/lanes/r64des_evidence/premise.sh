#!/bin/sh
# r64des premise test: the six R-64 patterns under three -fmemfn-simd targets
# (and the default), with and without captures. Usage: premise.sh WORKTREE OUTDIR
W=$1; O=$2; mkdir -p "$O"
i=0
for p in '\d{8}' '\b(\w\w)\b' '([.!?])\s' '([[:upper:]]{2})\b' '\b(\d{4})\b' '[A-Za-z0-9]'; do
  i=$((i+1))
  for cap in cap nocap; do
    for t in default x86-64 x86-64-v3 armv8-a; do
      set -- -p rx --features all -o "$O/p$i-$cap-$t.c"
      [ $t = default ] || set -- "$@" -fmemfn-simd=$t
      [ $cap = nocap ] && set -- "$@" --no-captures
      timeout 60 "$W/build/pcrec" "$@" --pattern "$p" 2>&1 | head -2
      printf '%-20s %-5s %-10s %s %s\n' "$p" $cap $t \
        "$(grep -o 'MEMFN_FORMS "[^"]*"' "$O/p$i-$cap-$t.c" | head -1)" \
        "$(grep -c 'pcrec_mf\|mf_' "$O/p$i-$cap-$t.c")"
    done
  done
done
