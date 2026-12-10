#!/usr/bin/env bash
# u3rev11: spot facts checkers.md REVISION 11 states beyond rev11_arms.tsv.
# CNT = the counter build dir (patch_counter.py), OUT = a scratch dir.
# Output: rev11_spot.txt beside this script (committed).
set -u
: "${CNT:?}" "${OUT:?}"
mkdir -p "$OUT"
C="$CNT/pcrec-harness"
echo "== site A's probe (PCREC_U3_STOP=1: exits after the FIRST body's lowering and width walk), instructions:u"
for P in '(?<=a{9000})x(?=y{9000})' '(?<=a{65535})x'; do
  PCREC_U3_STOP=1 nice -n 19 perf stat -x, -e instructions:u -o "$OUT/stop.perf" -- "$C" --harness=product --features all -p rx -o "$OUT/stop.c" --pattern "$P" 2>/dev/null
  echo "$P rc=$? one-body=$(grep instructions "$OUT/stop.perf" | cut -d, -f1)"
done
echo "== where the NFA cap fires on x(?=(?:y{1,50000}){3}) (gdb backtrace, frames 9-11)"
gdb -q -batch -ex 'break pcrec_nfa_cap_decline' -ex run -ex bt -ex quit --args "$C" --harness=product --features all -p rx -o "$OUT/nc.c" --pattern 'x(?=(?:y{1,50000}){3})' 2>&1 | grep -E '^#(9|10|11) ' | sed -E 's/0x[0-9a-f]+ in //; s/\(cx=.*//'
echo "== the same cap BEFORE any lookaround entry, (?:y{1,50000}){3}(?<=ab)c: default vs lever WHY"
"$CNT/pcrec" --features all -p rx -o "$OUT/d.c" --pattern '(?:y{1,50000}){3}(?<=ab)c'; grep -E '^#define RX_ENGINE_(SEL|WHY) ' "$OUT/d.c" | sed 's/^/default: /'
"$C" --harness=product --features all -p rx -o "$OUT/l.c" --pattern '(?:y{1,50000}){3}(?<=ab)c'; grep -E '^#define RX_ENGINE_(SEL|WHY) ' "$OUT/l.c" | sed 's/^/lever:   /'
