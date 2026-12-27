#!/usr/bin/env bash
# SPDX-License-Identifier: 0BSD
# Provenance: original pcrec-memory-functions text; adopted at R-64 U1 (lane
#   r64u1) from docs/dev/lanes/r64rev3_evidence/g2_gen_render.sh (lane
#   r64rev3, walk_vector.md rev 3 §9.1, review r395 R3), CC through
#   tests/lib/cc_resolve.sh.
#
# memfn/tests/g2_gen_render.sh -- THE RENDER DIFF's renderer: the kit TEXT
# the SIMD forms' members write, for a byte diff of one tree against another
# (walk_vector.md §9.1's Check: "0 bytes"). No x86 host is needed: rendering
# is text only, so any box renders the w16/w32 helpers too.
#   - vany:  g2/g2_any_gen.c   (seed 20261029, 40 sets)
#   - vrun:  g2/g2_simd_gen.c  (seed 20261009, 400 sites)
#   - mfind: g2/g2_mfind_gen.c (seed 20261114, 160 sites; lever 1 and 0)
#   each at x86-64-v3, x86-64 and generic (the run scripts' own seeds and
#   sizes);
#   - V:     TREE/build/pcrec on V's four witnesses (simd_floor_check.py's
#     span rows) at the default, x86-64, x86-64-v3 and armv8-a.
# Usage: bash g2_gen_render.sh TREE OUTDIR   (TREE built: build/libpcrec.a,
#        build/pcrec). The runner is run_g2_render.sh (`make test-memfn-render`).
# Exit: 0 every unit rendered; 1 a unit failed (its line `<unit> rc=N` and a
# closing `units failed: ...` line name it); 2 a generator did not build.
# The runner reads this rc (r391 CHECKS-1): a failure on both trees is not
# an empty diff.
set -u
tree="$1"; out="$2"
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
. "$ROOT/tests/lib/cc_resolve.sh"
. "$ROOT/tests/lib/timeout_bin.sh"
mkdir -p "$out/bin"
failed=()
lib="$tree/build/libpcrec.a"
for g in any simd mfind; do
    "$CC" -O2 -Wall -Wextra -Werror -I "$tree/memfn/include" -o "$out/bin/g2_${g}_gen" \
        "$tree/memfn/tests/g2/g2_${g}_gen.c" "$lib" || { echo "build g2_${g}_gen failed"; exit 2; }
done
for tg in x86-64-v3 x86-64 generic; do
    d="$out/any-$tg"; mkdir -p "$d"
    "$TIMEOUT_BIN" 300 "$out/bin/g2_any_gen" 20261029 40 "$d" "$tg" > "$d/stdout" 2> "$d/stderr" || { echo "any $tg rc=$?"; failed+=("any-$tg"); }
    d="$out/simd-$tg"; mkdir -p "$d"
    "$TIMEOUT_BIN" 300 "$out/bin/g2_simd_gen" 20261009 400 "$d" "$tg" > "$d/stdout" 2> "$d/stderr" || { echo "simd $tg rc=$?"; failed+=("simd-$tg"); }
    for lever in 1 0; do
        d="$out/mfind-$tg-$lever"; mkdir -p "$d"
        "$TIMEOUT_BIN" 300 "$out/bin/g2_mfind_gen" 20261114 160 "$d" "$tg" "$lever" > "$d/stdout" 2> "$d/stderr" \
            || { echo "mfind $tg $lever rc=$?"; failed+=("mfind-$tg-$lever"); }
    done
done
mkdir -p "$out/v"
i=0
while IFS='|' read -r pat extra; do
    i=$((i + 1))
    for tg in default x86-64 x86-64-v3 armv8-a; do
        simd=(); [ "$tg" = default ] || simd=("-fmemfn-simd=$tg")
        # shellcheck disable=SC2086
        "$TIMEOUT_BIN" 120 "$tree/build/pcrec" -p rx --features all --no-captures "${simd[@]}" $extra \
            -o "$out/v/w$i-$tg.c" --pattern "$pat" 2> "$out/v/w$i-$tg.err" || { echo "pcrec w$i $tg rc=$?"; failed+=("v/w$i-$tg"); }
    done
done <<'EOF'
\d{30}|
[0-9a-f]{17}|
[0-9]{25}|
[0-9a-f]{41}|--window-search-width=4095
EOF
find "$out" -type f ! -path "$out/bin/*" | wc -l | sed 's/^ */files /'
du -sk "$out" | cut -f1 | sed 's/^/kb /'
if [ ${#failed[@]} -gt 0 ]; then echo "units failed: ${failed[*]}"; exit 1; fi
exit 0
