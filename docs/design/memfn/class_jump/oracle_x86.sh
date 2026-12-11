#!/bin/bash
# oracle_x86.sh CASES.bin SCRATCH [CC...] -- cj_avx2.h (arm 4 at AVX2: cs_B4, cs_B4h and R-6's cs_C4a/b/c at CJ_HEAD 0, 2, 4)
# against classscan's python3-`re` cases, both guard layouts, by classscan's oracle_test.c with its
# include and version table swapped; cs_scalar.h is cs_A and cs_B cut VERBATIM from classscan.h.
# Default CC: `clang -arch x86_64 -mavx2` (on the Mac the binary runs under Rosetta 2: CORRECTNESS ONLY).
# On the Linux box: `oracle_x86.sh CASES SCRATCH gcc -mavx2`. DIRECTIONAL evidence (class_jump.md §8).
set -u
D=$(cd "$(dirname "$0")" && pwd); C=$D/../classscan; CASES=$1; S=$2; shift 2
CC=("$@"); [ ${#CC[@]} -eq 0 ] && CC=(clang -arch x86_64 -mavx2)
d=$S/oracle_x86; mkdir -p "$d"
mkscalar() {  # DIR: cs_scalar.h from classscan.h, the two functions verbatim
  { echo '#include <stddef.h>'; echo '#include <stdint.h>'
    echo '#define CS_INL static inline __attribute__((always_inline, unused))'
    sed -n '/^CS_INL size_t cs_A(/,/^}/p' "$C/classscan.h"; sed -n '/^CS_INL size_t cs_B(/,/^}/p' "$C/classscan.h"; } > "$1/cs_scalar.h"
  grep -q 'size_t cs_B(' "$1/cs_scalar.h" && grep -q 'size_t cs_A(' "$1/cs_scalar.h" || { echo "oracle_x86.sh: cut failed"; exit 2; }
}
mkscalar "$d"; cp "$D/cj.h" "$D/cj_avx2.h" "$D/cj_comp.h" "$d/"
sed -e 's/#include "classscan.h"/#include "cj.h"/' \
    -e '/^static size_t vC(/d' -e '/^static size_t vC2(/d' -e '/^static size_t vR(/d' \
    -e 's/^static const struct { const char \*name; fn f; } V\[\] = {$/static size_t vB4(const unsigned char *s, size_t n, size_t p) { return cs_B4(s, n, p); }\nstatic size_t vB4h(const unsigned char *s, size_t n, size_t p) { return cs_B4h(s, n, p); }\nstatic size_t vC4a(const unsigned char *s, size_t n, size_t p) { return cs_C4a(s, n, p); }\nstatic size_t vC4b(const unsigned char *s, size_t n, size_t p) { return cs_C4b(s, n, p); }\nstatic size_t vC4c(const unsigned char *s, size_t n, size_t p) { return cs_C4c(s, n, p); }\n&/' \
    -e 's/    { "A", vA }, { "B", vB }, { "C", vC }, { "C2", vC2 }, { "REF", vR },/    { "A", vA }, { "B", vB }, { "B4", vB4 }, { "B4h", vB4h }, { "C4a", vC4a }, { "C4b", vC4b }, { "C4c", vC4c },/' \
    -e 's/(versions A B C C2 REF x 2/(versions A B B4x B4hx C4ax C4bx C4cx x 2/' \
    "$C/oracle_test.c" > "$d/o.c"
grep -q '"B4h", vB4h' "$d/o.c" || { echo "oracle_x86.sh: version table not swapped"; exit 2; }
for h in 0 2 4; do
  "${CC[@]}" -O2 -DCJ_HEAD=$h -o "$d/t$h" "$d/o.c" || { echo "oracle_x86.sh: build failed"; exit 2; }
  echo "CJ_HEAD=$h: $(timeout 1800 "$d/t$h" "$CASES")"
done
