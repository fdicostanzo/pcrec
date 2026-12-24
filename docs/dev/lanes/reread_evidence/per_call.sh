#!/usr/bin/env bash
# per_call.sh PCREC -- how far the scan memory goes with NO state between calls: instructions of a find-all at 16 and 64 KiB,
# with the memory kept through the loop (an iterator could) and emptied at every call (all a plain search entry can hold).
# OK when the in-call shapes are linear either way, and the between-call shapes only when kept.
set -u
P=$1; H=$(dirname "$(readlink -f "$0")"); bad=0
one() { # WHAT PATTERN UNIT SUFFIX (hex)
  D=$(mktemp -d -p "${PCREC_TMPDIR:-/var/tmp/pcrec-$(id -un)}")
  bash "$H/mkcmp.sh" "$D" "$P" "$2" || { bad=1; return; }
  g() { awk '{for (i = 1; i < NF; i++) if ($i == "after") v[NR] = $(i + 1)} END {printf "%.0f %.1f", v[2] / 65536, v[2] / v[1]}'; }
  k=$("$D/cmp" find - "$3" "$4" 16384 65536) || bad=1; c=$(MEM_PER_CALL=1 "$D/cmp" find - "$3" "$4" 16384 65536) || bad=1
  set -- "$1" "$2" $(echo "$k" | g) $(echo "$c" | g)
  printf '%-8s %-24s kept %6s instr/byte, x%-5s emptied %8s instr/byte, x%s\n' "$1" "$2" "$3" "$4" "$5" "$6"
  awk -v w="$1" -v k="$4" -v c="$6" 'BEGIN {exit !(k < 6 && (w == "in-call" ? c < 6 : c > 10))}' || bad=1
}
one in-call '(?>a|ab)*c' 6162 63
one in-call '(?>a*?)b' 61 62
one in-call '(?:^|x)[a-z]+\d' 7861 -
one in-call '(?m)^a[^q]*q$' 610a 7178
one between 'a(?:[^q]*q)?' 61 -
[ $bad = 0 ] && echo "per_call: OK" || { echo "per_call: FAIL"; exit 1; }
