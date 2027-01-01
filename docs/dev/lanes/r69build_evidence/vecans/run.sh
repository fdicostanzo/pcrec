#!/usr/bin/env bash
# r69build vecans/run.sh (R-8 (b)), remade by lane r448fix (review r448 EMIT-1, EMIT-2, HOUSE-6): per walk-loop
# witness and per LEG (a vector level and a compiler), BUILD the artifact at that level (vec), at -fno-memfn-simd (off)
# and at -fno-memfn-simd --memfn=no-walk-loop (old, today's loop), each under AddressSanitizer with libpcre2 linked,
# RUN all three under drv.c (exact-size heap subjects, every start, each answer against libpcre2) and require:
# 0 libpcre2 differences on each side, 0 ASan reports, and the three outputs byte-equal. Cells run in parallel.
#
# THE x86 COMMAND (Linux, gcc 15.2; from the worktree root, after `make`; OUT must not exist):
#   bash docs/dev/lanes/r69build_evidence/vecans/run.sh build/pcrec /var/tmp/pcrec-$(id -un)/scratch/r448fix/vecans_x86 x86-64=gcc x86-64-v3=gcc
#
#   bash run.sh PCREC OUTDIR LEG..     LEG = LEVEL=CC[:WORD..][@RUNNER[:WORD..]]   e.g. armv8-a=gcc-16  armv8-a=clang
# Env: VECANS_JOBS (default: the cores), P2_CFLAGS / P2_LIBS (default: pkg-config libpcre2-8, else -lpcre2-8).
# WHICH ARM EACH SIDE RUNS (printed per cell): vec = the PLACE CLAUSE's one-arm WL (the #else line) under EVERY
# compiler, over the level's walk; off = the gcc arm (the mended loop: LIM from d, the stop-path bound) under gcc,
# the #else arm under clang; old = today's loop (no WL). So the mended gcc arm runs ONLY on a gcc leg's off side.
# Per cell: `vecans LEVEL CC PATTERN: same (lines L, matches M, p2 cases C) arms vec=.. off=.. old=..` or `RED (why)`;
# last line `vecans: COMPLETE cells N differ D red R` (exit 0 iff D = R = 0).
set -u
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
if [ "${1:-}" = --cell ]; then     # one cell: --cell PCREC OUTDIR INDEX FLAGS PATTERN LEG
    P=$2 OUT=$3 i=$4 fl=$5 pat=$6 leg=$7
    lv=${leg%%=*} rest=${leg#*=}; cc=${rest%%@*}; run=; [ "$rest" != "$cc" ] && run=${rest#*@}; run=${run//:/ }
    tag=$(echo "$lv.$cc" | tr -c 'A-Za-z0-9.\n-' '_'); d=$OUT/w$i/$tag
    mkdir -p "$d"; printf '%s' "$pat" > "$d/pat"
    p2c=${P2_CFLAGS-$(pkg-config --cflags libpcre2-8 2>/dev/null)}; p2l=${P2_LIBS-$(pkg-config --libs libpcre2-8 2>/dev/null || echo -lpcre2-8)}
    build() {  # SIDE FLAGS..  -> d/SIDE/x
        local k=$1; shift
        mkdir -p "$d/$k" && "$P" -p rx "$@" -o "$d/$k/rx.c" --pattern "$pat" 2> "$d/$k/pcrec.err" &&
            ${cc//:/ } -O1 -g -fsanitize=address -fno-omit-frame-pointer -w $p2c -I "$d/$k" -DPATFILE="\"$d/pat\"" \
                -o "$d/$k/x" "$H/drv.c" $p2l 2> "$d/$k/cc.err"
    }
    # shellcheck disable=SC2086
    if ! build vec $fl -fmemfn-simd="$lv" || ! build off $fl -fno-memfn-simd || ! build old $fl -fno-memfn-simd --memfn=no-walk-loop; then
        echo "vecans $lv $cc $pat: RED (build; $d/*/cc.err)"; exit 1
    fi
    grep -q '^#undef RX_MF1_WL$' "$d/vec/rx.c" || { echo "vecans $lv $cc $pat: RED (no one-arm WL pair at the level)"; exit 1; }
    grep -q '^#if defined(__GNUC__) && !defined(__clang__)$' "$d/off/rx.c" || { echo "vecans $lv $cc $pat: RED (no WL block at -fno-memfn-simd)"; exit 1; }
    if ${cc//:/ } -dM -E -x c /dev/null 2>/dev/null | grep -q '__clang__'; then offarm='#else-arm(clang)'; else offarm='GCC-ARM(mended)'; fi
    for k in vec off old; do
        ASAN_OPTIONS=detect_leaks=0:abort_on_error=0 $run "$d/$k/x" > "$d/$k.out" 2> "$d/$k.err"
        rc=$?
        if grep -q 'AddressSanitizer' "$d/$k.err"; then echo "vecans $lv $cc $pat: RED (ASan, $k: $(grep -m1 'ERROR: AddressSanitizer' "$d/$k.err"))"; exit 1; fi
        if [ $rc != 0 ]; then echo "vecans $lv $cc $pat: RED (run $k rc $rc: $(tail -1 "$d/$k.out"); $(head -1 "$d/$k.err"))"; exit 1; fi
    done
    if cmp -s "$d/vec.out" "$d/off.out" && cmp -s "$d/off.out" "$d/old.out"; then
        echo "vecans $lv $cc $pat: same (lines $(wc -l < "$d/vec.out" | tr -d ' '), matches $(awk '$4 == 1' "$d/vec.out" | wc -l | tr -d ' '), $(tail -1 "$d/vec.out")) arms vec=one-arm-#else off=$offarm old=today"
        exit 0
    fi
    echo "vecans $lv $cc $pat: DIFFER (vec/off/old outputs; $d)"; exit 3
fi
P=$1 OUT=$2; shift 2
[ -e "$OUT" ] && { echo "vecans: $OUT exists" >&2; exit 2; }
mkdir -p "$OUT"
# the eight witnesses of wrap_shape_check.py's walk-loop form, with their flags
W=( '\d{8}|--no-captures' '[a-z]{2}[A-Z]|--no-captures' '(?:[.!?])|--no-captures' '[^ac]|--no-captures'
    '[\xbe\xc3\xc8-\xff]|--no-captures' '\b[\xc7-\xff][A-Z]|--features all' '[a-z][QXZ][a-z][a-z]|--no-captures'
    '[ab]|[cd]|--no-captures' )
J=${VECANS_JOBS:-$(getconf _NPROCESSORS_ONLN 2>/dev/null || echo 4)}
i=0
for wf in "${W[@]}"; do
    i=$((i + 1))
    for leg in "$@"; do printf '%s\0%s\0%s\0%s\0' "$i" "${wf##*|}" "${wf%|*}" "$leg"; done
done | xargs -0 -n 4 -P "$J" bash "$H/run.sh" --cell "$P" "$OUT" > "$OUT/cells.txt"
sort "$OUT/cells.txt"
cells=$(grep -c ': same ' "$OUT/cells.txt"); differ=$(grep -c ': DIFFER ' "$OUT/cells.txt"); red=$(grep -c ': RED ' "$OUT/cells.txt")
want=$(( ${#W[@]} * $# ))
[ $((cells + differ + red)) = "$want" ] || { echo "vecans: $((cells + differ + red)) cell lines, $want expected"; red=$((red + 1)); }
echo "vecans: COMPLETE cells $cells differ $differ red $red"
[ "$differ" = 0 ] && [ "$red" = 0 ]
