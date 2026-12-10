#!/bin/bash
# tailcomp: emit every capability pattern (caps + nocaps) with the pinned
# pcrec and tabulate the selection stamps. Emission only, no gcc.
PC=/home/pcrec/projects/pcrec-bench/build/pcrec-6a59f8296/build/pcrec
D=/home/pcrec/projects/pcrec-bench/bench/capability/patterns
O=${1:?outdir}; mkdir -p "$O"
keys="ENGINE ENGINE_WHY DFA_SCAN DFA_START DFA_MATCH DFA_SCAN_EDGE DFA_PREFILTER REQ_WHY VM_START VM_START_SCAN VM_PREFILTER VM_PREFILTER_LANG END_WINDOW MEMFN_FORMS"
printf 'pattern\tarm'; for k in $keys; do printf '\t%s' $k; done; echo
for f in "$D"/*.rx; do n=$(basename "$f" .rx)
  for arm in caps nocaps; do
    fl=(--features all); [ $arm = nocaps ] && fl+=(--no-captures)
    if timeout 120 "$PC" -p rx -fcomments --warn-emit-bytes=1 "${fl[@]}" -o "$O/$n.$arm.c" --pattern "$(cat "$f")" 2>/dev/null; then
      printf '%s\t%s' "$n" $arm
      for k in $keys; do v=$(grep -m1 "^#define RX_$k " "$O/$n.$arm.c" | sed "s/^#define RX_$k //; s/\"//g"); printf '\t%s' "${v:--}"; done; echo
    else printf '%s\t%s\tREFUSED\n' "$n" $arm; fi
  done
done
