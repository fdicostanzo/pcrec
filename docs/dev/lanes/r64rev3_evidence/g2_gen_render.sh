#!/bin/bash
# r64rev3 (walk_vector.md rev 3 §9.1, r395 R3): renders the kit TEXT that U1's
# members write, for a parent-against-U1 byte diff. No x86 host is needed:
# rendering is text only, so the Mac renders the w16/w32 helpers too.
#   - vany:  memfn/tests/g2/g2_any_gen.c   (seed 20261029, 40 sets)
#   - vrun:  memfn/tests/g2/g2_simd_gen.c  (seed 20261009, 400 sites)
#   - mfind: memfn/tests/g2/g2_mfind_gen.c (seed 20261114, 160 sites; lever 1 and 0)
#   each at x86-64-v3, x86-64 and generic (the run scripts' own seeds and sizes);
#   - V:     TREE/build/pcrec on V's four witnesses (simd_floor_check.py's span
#     rows) at the default, x86-64, x86-64-v3 and armv8-a.
# Usage: bash g2_gen_render.sh TREE OUTDIR      (TREE built: build/libpcrec.a, build/pcrec)
#        then: diff -r OUTDIR_PARENT OUTDIR_U1 (no output = 0 bytes moved)
set -u
tree="$1"; out="$2"
CC="${CC:-gcc-16}"
mkdir -p "$out/bin"
lib="$tree/build/libpcrec.a"
for g in any simd mfind; do
    "$CC" -O2 -Wall -Wextra -Werror -I "$tree/memfn/include" -o "$out/bin/g2_${g}_gen" \
        "$tree/memfn/tests/g2/g2_${g}_gen.c" "$lib" || { echo "build g2_${g}_gen failed"; exit 2; }
done
for tg in x86-64-v3 x86-64 generic; do
    d="$out/any-$tg"; mkdir -p "$d"
    timeout 300 "$out/bin/g2_any_gen" 20261029 40 "$d" "$tg" > "$d/stdout" 2> "$d/stderr" || echo "any $tg rc=$?"
    d="$out/simd-$tg"; mkdir -p "$d"
    timeout 300 "$out/bin/g2_simd_gen" 20261009 400 "$d" "$tg" > "$d/stdout" 2> "$d/stderr" || echo "simd $tg rc=$?"
    for lever in 1 0; do
        d="$out/mfind-$tg-$lever"; mkdir -p "$d"
        timeout 300 "$out/bin/g2_mfind_gen" 20261114 160 "$d" "$tg" "$lever" > "$d/stdout" 2> "$d/stderr" \
            || echo "mfind $tg $lever rc=$?"
    done
done
mkdir -p "$out/v"
i=0
while IFS='|' read -r pat extra; do
    i=$((i + 1))
    for tg in default x86-64 x86-64-v3 armv8-a; do
        simd=(); [ "$tg" = default ] || simd=("-fmemfn-simd=$tg")
        # shellcheck disable=SC2086
        timeout 120 "$tree/build/pcrec" -p rx --features all --no-captures "${simd[@]}" $extra \
            -o "$out/v/w$i-$tg.c" --pattern "$pat" 2> "$out/v/w$i-$tg.err" || echo "pcrec w$i $tg rc=$?"
    done
done <<'EOF'
\d{30}|
[0-9a-f]{17}|
[0-9]{25}|
[0-9a-f]{41}|--window-search-width=4095
EOF
find "$out" -type f ! -path "$out/bin/*" | wc -l | sed 's/^ */files /'
du -sk "$out" | cut -f1 | sed 's/^/kb /'
