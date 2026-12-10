#!/bin/bash
# cells.sh BASE_HARNESS PLANT_HARNESS : the bench's Part A lookaround cells (u3slow compile_all.sh's list), plain and
# whole forms, lever arm (+ -fno-rev-end for the end-* cells): today's NEXT stamp, the plant's (3d-B's admission
# modelled, mkplant.sh), K, engine, and the s0-fresh fact of today's artifact (fresh_fact2.py).
E=$(dirname "$(readlink -f "$0")"); B=$1; P=$2; T=${TMPDIR:-/var/tmp}/cells.$$; mkdir -p $T
CELLS=(
$'reach-dense\t(?<=(?s).{64})x\t'
$'grow-nlb-x300\t(?<!x{300})c+\t'
$'grow-lb-a300\t(?<=a{300})c+\t'
$'grow-lb-alnum36\t(?<=abcdefghijklmnopqrstuvwxyz0123456789)!\t'
$'grow-lb-ab64\t(?<=ab{64})b*\t'
$'end-lb-c-z\t(?<=ab)c*\\z\t'
$'end-lb-c-z\t(?<=ab)c*\\z\t-fno-rev-end'
$'layered-k4\t(?<=[a-z]{3})(?<!x[0-9])[a-z0-9]{2,6}(?=[a-z0-9]{4})(?![aeiou]{3})\t'
$'end-nlb-c-z\t(?<!ab)c*\\z\t'
$'end-nlb-c-z\t(?<!ab)c*\\z\t-fno-rev-end'
$'lka-neg\titem(?! done)\t'
$'lka-pos\titem(?= done)\t'
$'lka-nonatomic\t(?*item)item\t'
$'lkb-neg\t(?<!item )done\t'
$'asr-lb-neg\t(?<!日)本\t-e utf8'
$'asr-lb-varwidth\t(?<=a|é)x\t-e utf8'
)
printf 'cell\tform\tflags\tengine\tK\tnext_today\tnext_3dB\tkind\ts0fresh\n'
for c in "${CELLS[@]}"; do
  IFS=$'\t' read -r name pat extra <<<"$c"
  for form in plain whole; do
    if [ $form = whole ]; then text="(?:$pat)\\z"; else text="$pat"; fi
    $B -p rx --features all $extra --harness=product -o $T/a.c --pattern "$text" 2>/dev/null || { printf '%s\t%s\t%s\tCOMPILEFAIL\n' "$name" $form "$extra"; continue; }
    $P -p rx --features all $extra --harness=product -o $T/b.c --pattern "$text" 2>/dev/null || echo > $T/b.c
    g() { grep -o "RX_$1 \"[^\"]*\"" $2 | cut -d'"' -f2; }
    k=none; grep -q rx_forward_primed_seed_state $T/a.c && k=primed
    f=-; [ $k = primed ] && f=$(python3 -I $E/fresh_fact2.py $T/a.c | cut -d: -f1)
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$name" $form "${extra:--}" "$(g ENGINE $T/a.c)" "$(g REQ_HANDOFF $T/a.c)" "$(g DFA_PREFILTER $T/a.c)" "$(g DFA_PREFILTER $T/b.c)" $k "$f"
  done
done
rm -rf $T
