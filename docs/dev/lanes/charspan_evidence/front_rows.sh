#!/bin/bash
# which cand_rows[] rows fire today for each of the seven patterns: the LAST attempt's selections, from a -DPCREC_CAND_TRACE build
# usage: front_rows.sh TRACE_PCREC OUTDIR
while IFS=$'\t' read -r k p; do
  "$1" --features all --encoding=utf8 -p rx -o "$2/f$k.c" --pattern "$p" 2> "$2/f$k.tr"
  printf '%s  %s\n' "$k" "$p"
  grep -a '^CANDTRACE' "$2/f$k.tr" | awk -F'\t' '$2 ~ /^(LOCATE|WINDOW|PRESENCE|WIDTH|FIRST|NEXT|RETRY|BOUND|RECOVER|FINISH)$/{if($4 ~ /^path=/)next; s[$2]=$3"/"$4; if(!($2 in o)){o[$2]=++n;nm[n]=$2}} END{for(i=1;i<=n;i++)printf "   %-9s %s\n",nm[i],s[nm[i]]}'
  grep -hE '^#define RX_(ENGINE|ENGINE_SEL|DFA_PREFILTER|DFA_PREFILTER_OFFSETS|DFA_START|DFA_MATCH|REQ_BYTE|REQ_RUN|REQ_WHY|REQ_HANDOFF|DFA_SCAN_EDGE|DFA_TABLE|END_WINDOW) ' "$2/f$k.c" "$2/f$k.h" | sed 's/#define RX_/ /;s/  */ /g' | tr '\n' ';'; echo
done <<'P'
a	\p{L}+
b	\p{L}+@
c	(?:\p{L}+[ ,.]*){3,8}\?
d	\p{L}+[é.]
e	[à-ö]+@
f	\p{L}{2,30}@
g	\p{Lu}\p{L}+
P
