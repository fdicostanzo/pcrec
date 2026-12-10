#!/usr/bin/env bash
# u3rev10: the owner-question facts and the hand-measured figures checkers.md
# rev 10 quotes ("R10 spot"), re-runnable. W = this worktree (its build/),
# CNT = the counter build dir (patch_counter.py), OUT = a scratch dir.
# Output: rev10_spot.txt beside this script (committed).
set -u
: "${W:?}" "${CNT:?}" "${OUT:?}"
mkdir -p "$OUT"
D="$W/build/pcrec"; L="$W/build/pcrec-harness"
art() { grep -o 'RX_ENGINE "[a-z]*"' "$1" | tr '\n' ' '; wc -c < "$1"; }
ins() { nice -n 19 perf stat -x, -e instructions:u -- "$@" 2>&1 >/dev/null | grep instructions: | cut -d, -f1; }
echo "== island-wording: (?<=ab)\\bc -e utf8 --ucp (stderr, rc)"
"$D" --features all -p rx -e utf8 --ucp -o "$OUT/i.c" --pattern '(?<=ab)\bc' 2>&1; echo "default rc=$?"
"$L" --harness=product --features all -p rx -e utf8 --ucp -o "$OUT/i.c" --pattern '(?<=ab)\bc' 2>&1; echo "lever rc=$?"
echo "== deny-spelling: (?<=a)b default vs -fno-ctx-node (row 1 denied)"
"$D" --features all -p rx -o "$OUT/r1.c" --pattern '(?<=a)b'; echo "default: $(art "$OUT/r1.c")"
"$D" --features all -p rx -fno-ctx-node -o "$OUT/r1.c" --pattern '(?<=a)b'; echo "-fno-ctx-node: $(art "$OUT/r1.c")"
echo "== deny-spelling: (?<!日)本, byte mode and -e utf8, default vs lever"
for e in "" "-e utf8"; do
  "$D" --features all -p rx $e -o "$OUT/u.c" --pattern '(?<!日)本'; d="$(art "$OUT/u.c")"
  "$L" --harness=product --features all -p rx $e -o "$OUT/u.c" --pattern '(?<!日)本'; echo "[$e] default: $d lever: $(art "$OUT/u.c")"
done
echo "== deny-tier: public flag bits assigned in lib/pcrec.h (PCREC_BIT(n) uses, n = 50..63)"
for b in $(seq 50 63); do printf '%s:%s ' "$b" "$(grep -cE "PCREC_BIT\($b\)" "$W/lib/pcrec.h")"; done; echo
grep -n "Bit 55 is the kit's" "$W/lib/pcrec.h"
echo "== size-policy: today's DEFAULT on the shape without a lookaround (instructions:u, engine)"
for p in 'a{8000}x' 'a{2000}x'; do n=$(ins "$D" --features all -p rx -o "$OUT/q.c" --pattern "$p"); echo "$p: $n $(grep -o 'RX_ENGINE_SEL "[a-z-]*"' "$OUT/q.c")"; done
echo "== site C: (?<=a{8000})x, attempt 0 up to its N1 refusal (counter build, exit probe at 15,489 cells) vs default"
echo "probe: $(PCREC_U3_BUDGET=15489 ins "$CNT/pcrec-harness" --harness=product --features all -p rx -o "$OUT/a.c" --pattern '(?<=a{8000})x')"
echo "default: $(ins "$D" --features all -p rx -o "$OUT/a.c" --pattern '(?<=a{8000})x')"
echo "== the two-occurrence site-A pin (?<=a{9000})x(?=y{9000}): the counter's trace (attempt 0)"
PCREC_DFA_BUILD_TRACE=1 "$CNT/pcrec-harness" --harness=product --features all -p rx -o "$OUT/t.c" --pattern '(?<=a{9000})x(?=y{9000})' 2>&1 \
  | awk '/attempt=1/{exit} /DFA/'
echo "(the first checker refuses at N1 before the second entry's width is printed; site A sums both entries first: 9,001 + 9,001 = 18,002)"
