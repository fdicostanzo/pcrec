#!/usr/bin/env bash
# r62build cause check (D233, r387 condition 2): K, R, RC, RT (mkvar.py) of three bundle programs on one text each,
# with the bundle's driver, ROUNDS rounds in rotating order. bash cause.sh BUNDLE CAUSEDIR OUTDIR "id:text:compiler .."
set -u
B="$1" C="$2" O="$3" CELLS="$4" R="${ROUNDS:-21}"; mkdir -p "$O"; RES="$O/result.tsv"; : > "$RES"
for cell in $CELLS; do IFS=: read -r id t cc <<< "$cell"
  [ -x "$O/drv.$cc" ] || "$cc" -O2 -w -o "$O/drv.$cc" "$B/drv.c" || exit 1
  for a in K R RC RT; do f=""; [ $a = K ] || f="-DLM_$a"; [ $a = R ] && f="-DLM_ROW"
    "$cc" -O2 -w -shared -fPIC $f -o "$O/$id.$cc.$a.so" "$C/$id.c" || exit 1; done; done
for r in $(seq 0 $((R - 1))); do
  case $((r % 4)) in 0) A="K R RC RT" ;; 1) A="R RC RT K" ;; 2) A="RC RT K R" ;; 3) A="RT K R RC" ;; esac
  for cell in $CELLS; do IFS=: read -r id t cc <<< "$cell"
    case $t in t/*) tf="$B/$t" ;; *) tf="$B/b/$id/$t" ;; esac
    for a in $A; do "$O/drv.$cc" "$O/$id.$cc.$a.so" 5 1000000 "$tf" | while IFS= read -r line; do printf '%s\t%s\t%s\t%s\t%s\n' "$cc" "$r" "$id" "$a" "$line"; done >> "$RES"; done
  done; echo "round $((r + 1)) of $R $(date +%H:%M:%S) $(uptime | sed 's/.*load/load/')"; done
echo "cause.sh COMPLETE"
