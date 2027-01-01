#!/usr/bin/env bash
# r69zwhy listings.sh EVID OUTDIR: every row's search function from gcc-16 -O2 -S (arm64) and clang -target x86_64-apple-macos -O2 -S,
# for O (c/O) and N (c/N), plus three one-change variants of N under gcc-16: Nelse (-D__clang__: N's text compiled through its
# #else branch = O's walk shape), Nnoexp (-D'__builtin_expect(a,b)=(a)'), and lons0 (--param logical-op-non-short-circuit=0, both
# arms: branchy ORs, the closest arm64 gets to a target with no ccmp). The search function is rx__search when gcc keeps it, else
# rx_search (gcc inlines rx__search into rx_search in some O texts; clang always does). Writes OUTDIR/ID.txt.
set -u
E=$1 OUT=$2; mkdir -p "$OUT/s"
fn() { awk -v f="^_$2:" '$0 ~ f { on = 1 } on { print } on && /^LFE|\.cfi_endproc/ { exit }' "$1" | grep -v -E '^\s*\.cfi|^LFB|^LFE|^LCFI'; }
pick() { grep -q '^_rx__search:' "$1" && fn "$1" rx__search || fn "$1" rx_search; }
for c in "$E"/c/O/*.c; do i=$(basename "$c" .c)
  for a in O N; do
    gcc-16 -O2 -w -fPIC -S -I "$E/c/$a" -o "$OUT/s/$i.$a.gcc.s" "$E/c/$a/$i.c"
    gcc-16 -O2 -w -fPIC -S --param logical-op-non-short-circuit=0 -I "$E/c/$a" -o "$OUT/s/$i.$a.lons0.s" "$E/c/$a/$i.c"
    clang -target x86_64-apple-macos -O2 -w -fPIC -S -I "$E/c/$a" -o "$OUT/s/$i.$a.clangx86.s" "$E/c/$a/$i.c"
  done
  gcc-16 -O2 -w -fPIC -S -D__clang__ -I "$E/c/N" -o "$OUT/s/$i.Nelse.gcc.s" "$E/c/N/$i.c"
  gcc-16 -O2 -w -fPIC -S '-D__builtin_expect(a,b)=(a)' -I "$E/c/N" -o "$OUT/s/$i.Nnoexp.gcc.s" "$E/c/N/$i.c"
  { for v in O.gcc N.gcc Nelse.gcc Nnoexp.gcc O.lons0 N.lons0; do echo "######## $i $v (gcc-16 -O2, arm64)"; pick "$OUT/s/$i.$v.s"; done
    echo "######## $i clang x86 -O2 (O; N is equal: see the md5 line)"; fn "$OUT/s/$i.O.clangx86.s" rx_search | grep -v '^\s*\.p2\|##'
    a=$(fn "$OUT/s/$i.O.clangx86.s" rx_search | md5 -q); b=$(fn "$OUT/s/$i.N.clangx86.s" rx_search | md5 -q)
    echo "######## $i clang x86 rx_search O==N: $([ "$a" = "$b" ] && echo yes || echo NO)"; } > "$OUT/$i.txt"
done
