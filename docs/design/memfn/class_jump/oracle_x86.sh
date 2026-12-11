#!/bin/bash
# oracle_x86.sh CASES.bin SCRATCH [CC...] -- cj_avx2.h (arm 4 at AVX2: cs_B4, cs_B4h, rev 2's cs_B4b, R-6's cs_C4a/b/c, rev 2's F-v rows
# cs_C4av/cs_C4cv, at CJ_HEAD 0, 2, 4), then the x86 MUTANTS (rev 2, [r216 F36]: the 32-lane mask's lane reads can fail)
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
    -e 's/^static const struct { const char \*name; fn f; } V\[\] = {$/static size_t vB4(const unsigned char *s, size_t n, size_t p) { return cs_B4(s, n, p); }\nstatic size_t vB4h(const unsigned char *s, size_t n, size_t p) { return cs_B4h(s, n, p); }\nstatic size_t vB4b(const unsigned char *s, size_t n, size_t p) { return cs_B4b(s, n, p); }\nstatic size_t vC4a(const unsigned char *s, size_t n, size_t p) { return cs_C4a(s, n, p); }\nstatic size_t vC4b(const unsigned char *s, size_t n, size_t p) { return cs_C4b(s, n, p); }\nstatic size_t vC4c(const unsigned char *s, size_t n, size_t p) { return cs_C4c(s, n, p); }\nstatic size_t vC4av(const unsigned char *s, size_t n, size_t p) { return cs_C4av(s, n, p); }\nstatic size_t vC4cv(const unsigned char *s, size_t n, size_t p) { return cs_C4cv(s, n, p); }\n&/' \
    -e 's/    { "A", vA }, { "B", vB }, { "C", vC }, { "C2", vC2 }, { "REF", vR },/    { "A", vA }, { "B", vB }, { "B4", vB4 }, { "B4h", vB4h }, { "B4b", vB4b }, { "C4a", vC4a }, { "C4b", vC4b }, { "C4c", vC4c }, { "C4av", vC4av }, { "C4cv", vC4cv },/' \
    -e 's/(versions A B C C2 REF x 2/(versions A B B4x B4hx B4bx C4ax C4bx C4cx C4avx C4cvx x 2/' \
    "$C/oracle_test.c" > "$d/o.c"
grep -q '"B4h", vB4h' "$d/o.c" || { echo "oracle_x86.sh: version table not swapped"; exit 2; }
for h in 0 2 4; do
  "${CC[@]}" -O2 -DCJ_HEAD=$h -o "$d/t$h" "$d/o.c" || { echo "oracle_x86.sh: build failed"; exit 2; }
  echo "CJ_HEAD=$h: $(timeout 1800 "$d/t$h" "$CASES")"
done
# rev 2 ([r216 F36]): mutants over the AVX2 sources, by the same harness at CJ_HEAD 2 (each a lane read the 32-lane
# fail mask must get right; the NEON mutants do not transfer). A run that faults or mismatches is "killed".
xmut() {  # name, file (cj_avx2.h | cj_comp.h), sed expression
  local m=$S/oracle_x86_mut/$1; mkdir -p "$m"; cp "$d"/*.h "$d/o.c" "$m/"; sed "$3" "$D/$2" > "$m/$2"
  if cmp -s "$m/$2" "$D/$2"; then echo "MUTANT x86 $1: sed did not apply"; return; fi
  "${CC[@]}" -O2 -DCJ_HEAD=2 -o "$m/t" "$m/o.c" || { echo "MUTANT x86 $1: no build"; return; }
  out=$(timeout 1800 "$m/t" "$CASES" 2>/dev/null); rc=$?
  case $rc in 0) echo "MUTANT x86 $1: SURVIVED ($out)";; 1) echo "MUTANT x86 $1: killed (${out##*,})";; *) echo "MUTANT x86 $1: killed (rc $rc, fault)";; esac
}
xmut back_lane_lowest  cj_avx2.h '/cjx_back(const/,/^}/s/if (m) return bs + CJX_HI_LANE(m);/if (m) return bs + (unsigned)__builtin_ctz(m);/'
xmut fwd_lane_plus1    cj_avx2.h '/cjx_fwd(const/,/^}/s/if (m) return f + CJX_HI_LANE(m);/if (m) return f + CJX_HI_LANE(m) + 1;/'
xmut comp_hi_is_lo     cj_avx2.h 's/^#define CJ_HI(m) (63u - (unsigned)__builtin_clzll(m))/#define CJ_HI(m) CJ_LO(m)/'
xmut lastup_keep_first cj_comp.h 's/if (m) x = bs + CJ_HI(m);/if (m \&\& x == CJ_NONE) x = bs + CJ_HI(m);/'
xmut fv_g_past_e       cj_comp.h '/cs_C4av(const/,/^}/s/        g = e + 1;/        g = e + 2;/'
