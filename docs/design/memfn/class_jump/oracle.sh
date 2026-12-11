#!/bin/bash
# oracle.sh CASES.bin SCRATCH -- arm 4's variants (cj.h) against classscan's python3-`re` cases,
# both guard-page layouts, by classscan's own oracle_test.c with its version table swapped
# (the reading loop, guard layouts and class predicates unchanged). Then the mutants.
# DIRECTIONAL evidence (class_jump.md §8); not built by make.
set -u
D=$(cd "$(dirname "$0")" && pwd); C=$D/../classscan; CASES=$1; S=$2; mkdir -p "$S/oracle"
mk() {  # DIR HEADER-SOURCE
  local d=$1; mkdir -p "$d"; cp "$C/classscan.h" "$D/cj_comp.h" "$d/"; cp "$2" "$d/cj.h"
  sed -e 's/#include "classscan.h"/#include "cj.h"/' \
      -e 's/^static const struct { const char \*name; fn f; } V\[\] = {$/static size_t vB4(const unsigned char *s, size_t n, size_t p) { return cs_B4(s, n, p); }\nstatic size_t vB4b(const unsigned char *s, size_t n, size_t p) { return cs_B4b(s, n, p); }\nstatic size_t vB4f(const unsigned char *s, size_t n, size_t p) { return cs_B4f(s, n, p); }\nstatic size_t vB4h(const unsigned char *s, size_t n, size_t p) { return cs_B4h(s, n, p); }\nstatic size_t vC4a(const unsigned char *s, size_t n, size_t p) { return cs_C4a(s, n, p); }\nstatic size_t vC4b(const unsigned char *s, size_t n, size_t p) { return cs_C4b(s, n, p); }\nstatic size_t vC4c(const unsigned char *s, size_t n, size_t p) { return cs_C4c(s, n, p); }\nstatic size_t vC4av(const unsigned char *s, size_t n, size_t p) { return cs_C4av(s, n, p); }\nstatic size_t vC4cv(const unsigned char *s, size_t n, size_t p) { return cs_C4cv(s, n, p); }\n&/' \
      -e 's/    { "A", vA }, { "B", vB }, { "C", vC }, { "C2", vC2 }, { "REF", vR },/    { "B", vB }, { "B4", vB4 }, { "B4b", vB4b }, { "B4f", vB4f }, { "B4h", vB4h }, { "C4a", vC4a }, { "C4b", vC4b }, { "C4c", vC4c }, { "C4av", vC4av }, { "C4cv", vC4cv },/' \
      -e 's/(versions A B C C2 REF x 2/(versions B B4 B4b B4f B4h C4a C4b C4c C4av C4cv x 2/' \
      "$C/oracle_test.c" > "$d/cj_oracle.c"
  grep -q '"B4h", vB4h' "$d/cj_oracle.c" || { echo "oracle.sh: version table not swapped"; exit 2; }
  gcc-16 -O2 -march=armv8-a ${CJ_CFLAGS:-} -o "$d/t" "$d/cj_oracle.c"
}
mk "$S/oracle" "$D/cj.h"
timeout 900 "$S/oracle/t" "$CASES"; echo "oracle rc=$?"
for h in 0 1 4 7; do   # cs_B4h's head at other values (the default 2 ran above)
  CJ_CFLAGS="-DCJ_HEAD=$h" mk "$S/oracle_h$h" "$D/cj.h"; echo "CJ_HEAD=$h: $(timeout 900 "$S/oracle_h$h/t" "$CASES")"
done
mut() {  # name, sed expression over cj.h
  local d="$S/mut/$1"; mkdir -p "$d"; sed "$2" "$D/cj.h" > "$d/cj.h.src"
  if cmp -s "$d/cj.h.src" "$D/cj.h"; then echo "MUTANT $1: sed did not apply"; return; fi
  mk "$d" "$d/cj.h.src" || { echo "MUTANT $1: no build"; return; }
  out=$(timeout 900 "$d/t" "$CASES" 2>/dev/null); rc=$?
  case $rc in 0) echo "MUTANT $1: SURVIVED ($out)";; 1) echo "MUTANT $1: killed (${out##*,})";; *) echo "MUTANT $1: killed (rc $rc, fault)";; esac
}
mut back_lane_lowest   's/if (m) return bs + CJ_LANE_HI(m);/if (m) return bs + CJ_LANE_LO(m);/'
mut back_clamp_below_p 's/const size_t bs = hi >= p + 16 ? hi - 16 : p;/const size_t bs = hi >= 16 ? hi - 16 : 0;/'
mut fwd_lane_lowest    's/if (m) return f + CJ_LANE_HI(m);/if (m) return f + CJ_LANE_LO(m);/'   # EQUIVALENT (sound, slower)
mut fwd_lane_plus1     's/if (m) return f + CJ_LANE_HI(m);/if (m) return f + CJ_LANE_HI(m) + 1;/'
mut fwd_no_tail        's/    if (f < end) {/    if (0) {/'
mut fwd_tail_past_end  's/const size_t bs = end - 16;/const size_t bs = end - 15;/'
mut b4_no_last_guard   '/cs_B4(const/,/^}/s/        if (r > last) return n;/        ;/'
mut b4_resume_m        '/cs_B4(const/,/^}/s/        p = m + 1;                        \/\* starts/        p = m;                        \/* starts/'   # EQUIVALENT (s[m] misses: sound, slower)
mut b4_resume_m+2      '/cs_B4(const/,/^}/s/        p = m + 1;                        \/\* starts/        p = m + 2;                        \/* starts/'
mut b4_fwd_from_e      '/cs_B4(const/,/^}/s/cj_fwd(s, e + 1, r + K, t, b)/cj_fwd(s, e + 2, r + K, t, b)/'
mut b4_jump_K+1        '/cs_B4(const/,/^}/s/{ p = e + 1; g = p; continue; }/{ p = e + 2; g = p; continue; }/'
mut b4h_head_resume_q-1 '/cs_B4h(const/,/^}/s/if (q > hl) { g = e + 1; p = q; continue; }/if (q > hl) { g = e + 1; p = q + 1; continue; }/'
mut b4h_simd_from_e    '/cs_B4h(const/,/^}/s/cj_back(s, p, lo, q, t, b)/cj_back(s, p, lo + 1, q, t, b)/'
# R-6's compositions (cj_comp.h): mutants over cj_comp.h, by the same harness
mutc() {  # name, sed expression over cj_comp.h
  local d="$S/mut/$1"; mkdir -p "$d"; sed "$2" "$D/cj_comp.h" > "$d/cj_comp.h.src"
  if cmp -s "$d/cj_comp.h.src" "$D/cj_comp.h"; then echo "MUTANT $1: sed did not apply"; return; fi
  mk "$d" "$D/cj.h" && cp "$d/cj_comp.h.src" "$d/cj_comp.h" && gcc-16 -O2 -march=armv8-a ${CJ_CFLAGS:-} -o "$d/t" "$d/cj_oracle.c" || { echo "MUTANT $1: no build"; return; }
  out=$(timeout 900 "$d/t" "$CASES" 2>/dev/null); rc=$?
  case $rc in 0) echo "MUTANT $1: SURVIVED ($out)";; 1) echo "MUTANT $1: killed (${out##*,})";; *) echo "MUTANT $1: killed (rc $rc, fault)";; esac
}
mutc c4b_resume_z         's/            if (x != CJ_NONE \&\& x >= wlo) { p = z + 1; g = p; continue; }/            if (x != CJ_NONE \&\& x >= wlo) { p = z + 2; g = p; continue; }/'
mutc c4b_window_from_zK1  's/const size_t wlo = z - K > lo ? z - K : lo;/const size_t wlo = z - K + 1 > lo ? z - K + 1 : lo;/'
mutc c4b_x_below_wlo_fail 's/x != CJ_NONE \&\& x >= wlo)/x != CJ_NONE)/'
mutc c4b_cap_K1           's/const size_t fend = e + 1 + K < n ? e + 1 + K : n;/const size_t fend = e + K < n ? e + K : n;/'   # EQUIVALENT (the no-end branch needs fend >= q + K, q <= e)
mutc c4b_cap_K2           's/const size_t fend = e + 1 + K < n ? e + 1 + K : n;/const size_t fend = e + K - 1 < n ? e + K - 1 : n;/'   # EQUIVALENT at head 2 (q <= e - 2): the minimum cap is q + K - e - 1 bytes past the probe
CJ_CFLAGS=-DCJ_HEAD=0 mutc c4b_cap_K2_head0 's/const size_t fend = e + 1 + K < n ? e + 1 + K : n;/const size_t fend = e + K - 1 < n ? e + K - 1 : n;/'
mutc first_no_clear       's/const uint64_t m = CJ_ABOVE(CJ_FAIL(s + bs, T), f - bs);/const uint64_t m = CJ_FAIL(s + bs, T);/'
mutc first_lane_high      's/if (m) return f + CJ_LO(m);/if (m) return f + CJ_HI(m);/'
mutc lastup_keep_first    's/if (m) x = bs + CJ_HI(m);/if (m \&\& x == CJ_NONE) x = bs + CJ_HI(m);/'
mutc lastup_no_tail       's/    if (bs < q) {/    if (0) {/'
mutc lastup_tail_below_p  's/const size_t ts = q >= p + CJ_W ? q - CJ_W : p;/const size_t ts = q >= CJ_W ? q - CJ_W : 0;/'
mut b4b_known_over     '/cs_B4b(const/,/^}/s/        g = e + 1;/        g = e + 2;/'
# rev 2 ([r216 F10]): the F-v rows (cs_C4av, cs_C4cv), whose default status rev 1 never oracle-ran
mutc fv_g_past_e          '/cs_C4av(const/,/^}/s/        g = e + 1;/        g = e + 2;/'
mutc fv_resume_r+2        '/cs_C4av(const/,/^}/s/        p = r + 1;/        p = r + 2;/'
mutc fv_no_last_guard     '/cs_C4cv(const/,/^}/s/        if (r > last) return n;/        ;/'
