#!/bin/bash
# litskip.sh OLD CURED DRILL.tsv ENC DIR -- the moved patterns that hand a required text's place to the search today (RX_REQ_HANDOFF a number), and what
# the feature's artifact stamps there. DIR: an empty scratch directory. One line each: today's handoff, the new one, the run, today's DFA_START -> new, the pattern.
OLD=$1; NEW=$2; D=$5; st() { sed -nE "s/^#define RX_$2 \"?([^\"]*)\"?\$/\\1/p" "$1"; }
python3 -c 'import sys
for l in open(sys.argv[1],encoding="latin1"):
    x=l.rstrip("\n").split("\t")
    if x[0]=="ordinary" and x[1]=="moved" and "/split/" not in x[3]: sys.stdout.buffer.write((x[5]+"\n").encode("latin1"))' "$3" > "$D/moved.txt"
while IFS= read -r p; do
  for k in o n; do cc=$OLD; [ $k = n ] && cc=$NEW; "$cc" -p rx --features all -fno-comments -e "$4" -o "$D/$k.c" --pattern "$p"; done
  h=$(st "$D/o.c" REQ_HANDOFF); [ "$h" = none ] && continue
  printf '%s\t%s\t%s\t%s -> %s\t%s\n' "$h" "$(st "$D/n.c" REQ_HANDOFF)" "$(st "$D/o.c" REQ_RUN)" "$(st "$D/o.c" DFA_START)" "$(st "$D/n.c" DFA_START)" "$p"
done < "$D/moved.txt"
