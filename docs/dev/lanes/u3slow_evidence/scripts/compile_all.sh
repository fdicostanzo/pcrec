#!/bin/bash
# Compile every slower cell's TWIN (pcrec) and LEVER (pcrec-harness --harness=product)
# with the bench's argv (adapter._compile_one): -p rx -fcomments --warn-emit-bytes=1 --features all [...]
# plain form, and the whole-subject form (?:P)\z for the syntax match cells.
set -u
S=/var/tmp/pcrec-pcrec/scratch/u3slow
P=${BIN:-$S/pin/build}
OUT=${OUT:-$S/art}
mkdir -p "$OUT"
# name|pattern|extra flags
CELLS=(
$'reach-dense\t(?<=(?s).{64})x\t'
$'grow-nlb-x300\t(?<!x{300})c+\t'
$'grow-lb-a300\t(?<=a{300})c+\t'
$'grow-lb-alnum36\t(?<=abcdefghijklmnopqrstuvwxyz0123456789)!\t'
$'grow-lb-ab64\t(?<=ab{64})b*\t'
$'end-lb-c-z\t(?<=ab)c*\\z\t'
$'layered-k4\t(?<=[a-z]{3})(?<!x[0-9])[a-z0-9]{2,6}(?=[a-z0-9]{4})(?![aeiou]{3})\t'
$'end-nlb-c-z\t(?<!ab)c*\\z\t'
$'lka-neg\titem(?! done)\t'
$'lka-pos\titem(?= done)\t'
$'lka-nonatomic\t(?*item)item\t'
$'lkb-neg\t(?<!item )done\t'
$'asr-lb-neg\t(?<!日)本\t-e utf8'
$'asr-lb-varwidth\t(?<=a|é)x\t-e utf8'
)
for c in "${CELLS[@]}"; do
  IFS=$'\t' read -r name pat extra <<<"$c"
  for form in plain whole; do
    if [ $form = whole ]; then text="(?:$pat)\\z"; else text="$pat"; fi
    $P/pcrec -p rx -fcomments --warn-emit-bytes=1 --features all $extra -o $OUT/twin_${name}_$form.c --pattern "$text" 2>$OUT/twin_${name}_$form.err || echo "TWIN FAIL $name $form"
    $P/pcrec-harness -p rx -fcomments --warn-emit-bytes=1 --features all $extra --harness=product -o $OUT/lever_${name}_$form.c --pattern "$text" 2>$OUT/lever_${name}_$form.err || echo "LEVER FAIL $name $form"
    $P/pcrec-harness -p rx -fcomments --warn-emit-bytes=1 --features all $extra -fno-rev-end --harness=product -o $OUT/levnr_${name}_$form.c --pattern "$text" 2>$OUT/levnr_${name}_$form.err || echo "LEVNR FAIL $name $form"
  done
done
for f in $OUT/*.c; do
  printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$(basename $f .c)" "$(stat -c %s $f)" \
    "$(grep -o 'define RX_ENGINE "[^"]*"' $f | head -1 | cut -d'"' -f2)" \
    "$(grep -o 'define RX_DFA_SCAN "[^"]*"' $f | head -1 | cut -d'"' -f2)" \
    "$(grep -o 'define RX_DFA_START "[^"]*"' $f | head -1 | cut -d'"' -f2)" \
    "$(grep -o 'define RX_ENGINE_WHY "[^"]*"' $f | head -1 | cut -d'"' -f2)"
done > $OUT/stamps.tsv
