#!/bin/bash
# Which rows today's compiler picks: probe.sh PCREC-BINARY SCRATCH-DIR  (tiearch, 2026-12-25)
B=$1; S=$2
while IFS=$'\t' read -r p o; do
  nice "$B" -p rx --features all $o -o "$S/o.c" --pattern "$p" >"$S/o.err" 2>&1 || { echo "$p $o => REFUSED: $(head -1 "$S/o.err")"; continue; }
  echo "$p $o => $(cat "$S/o.c" "$S/o.h" 2>/dev/null | grep -oE '#define RX_(ENGINE|DFA_SCAN|DFA_PREFILTER|DFA_START|DFA_SEARCH_START|DFA_MATCH|VM_PREFILTER|REQ_WHY|REQ_HANDOFF|VM_RESEED|VM_START) .*' | sed 's/#define RX_//; s/ *\/\*.*//' | sort -u | tr '\n' ';')"
done <<'P'
cat	
(cat)	
(cat)	--engine=dfa
(cat)	--no-captures
\d+-\d+	
(\d+)-(\d+)	
(\d+)-(\d+)	--engine=dfa
a{0,4}$	
(a{0,4})$	
(ab)$	
(?<p>\((?:[^()]|(?&p))*\))	
(a+)x\1	
(a+)x	
colou?r	
(colou?r)	
(?m)^ERROR	
^(a)b	
P
