#!/usr/bin/env bash
# r69build vecans/run.sh (R-8 (b)): per walk-loop witness and per vector level, BUILD the artifact at that level and
# at -fno-memfn-simd (the scalar oracle), RUN both under drv.c, and compare their outputs byte for byte. Also the
# -fno-memfn-simd build with --memfn=no-walk-loop (today's loop) as a second oracle.
#   bash run.sh PCREC OUTDIR LEG..     LEG = LEVEL=CC[:WORD..][@RUNNER]  e.g. armv8-a=gcc-16  x86-64=clang:-target:x86_64-apple-macos@arch:-x86_64
# The Mac runs armv8-a under gcc-16 and clang, and x86-64 / x86-64-v3 as clang x86 binaries under Rosetta 2 (a
# DIRECTIONAL run: Rosetta is not an x86 CPU). Linux x86 with gcc 15.2 is OWED:
#   bash run.sh build/pcrec OUT x86-64=gcc x86-64-v3=gcc
# Prints `vecans LEVEL CC PATTERN: same|DIFFER (lines L)` and a last line `vecans: COMPLETE cells N differ D red R`.
set -u
P=$1 OUT=$2; shift 2
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
[ -e "$OUT" ] && { echo "vecans: $OUT exists" >&2; exit 2; }
mkdir -p "$OUT"
# the eight witnesses of wrap_shape_check.py's walk-loop form, with their flags
W=( '\d{8}|--no-captures' '[a-z]{2}[A-Z]|--no-captures' '(?:[.!?])|--no-captures' '[^ac]|--no-captures'
    '[\xbe\xc3\xc8-\xff]|--no-captures' '\b[\xc7-\xff][A-Z]|--features all' '[a-z][QXZ][a-z][a-z]|--no-captures'
    '[ab]|[cd]|--no-captures' )
cells=0 differ=0 red=0
build() {  # DIR CC FLAGS..  -> DIR/x (runs drv.c over DIR/rx.c)
    local d=$1 cc=$2; shift 2
    mkdir -p "$d" && "$P" -p rx "$@" -o "$d/rx.c" --pattern "$pat" 2> "$d/pcrec.err" &&
        ${cc//:/ } -O2 -w -I "$d" -o "$d/x" "$H/drv.c" 2> "$d/cc.err"
}
i=0
for wf in "${W[@]}"; do
    pat=${wf%|*} fl=${wf##*|}; i=$((i + 1))
    for leg in "$@"; do
        lv=${leg%%=*} rest=${leg#*=}; cc=${rest%%@*}; run=; [ "$rest" != "$cc" ] && run=${rest#*@}; run=${run//:/ }
        tag=$(echo "$lv.$cc" | tr -c 'A-Za-z0-9.\n-' '_'); d=$OUT/w$i/$tag
        # shellcheck disable=SC2086
        if ! build "$d/vec" "$cc" $fl -fmemfn-simd="$lv" || ! build "$d/off" "$cc" $fl -fno-memfn-simd ||
           ! build "$d/old" "$cc" $fl -fno-memfn-simd --memfn=no-walk-loop; then
            echo "vecans $lv $cc $pat: RED (build)"; red=$((red + 1)); continue
        fi
        grep -q '^#undef RX_MF1_WL$' "$d/vec/rx.c" || { echo "vecans $lv $cc $pat: RED (no one-arm WL pair at the level)"; red=$((red + 1)); continue; }
        for k in vec off old; do $run "$d/$k/x" > "$d/$k.out" || { echo "vecans $lv $cc $pat: RED (run $k)"; red=$((red + 1)); continue 2; }; done
        cells=$((cells + 1))
        if cmp -s "$d/vec.out" "$d/off.out" && cmp -s "$d/off.out" "$d/old.out"; then
            echo "vecans $lv $cc $pat: same (lines $(wc -l < "$d/vec.out" | tr -d ' '), matches $(awk '$4 == 1' "$d/vec.out" | wc -l | tr -d ' '))"
        else
            echo "vecans $lv $cc $pat: DIFFER"; differ=$((differ + 1))
        fi
    done
done
echo "vecans: COMPLETE cells $cells differ $differ red $red"
[ "$differ" = 0 ] && [ "$red" = 0 ]
