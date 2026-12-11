#!/bin/bash
# mutants.sh CASES.bin SCRATCH -- the oracle test must be able to fail: each one-line
# mutant of classscan.h must turn mismatches > 0 or fault on a guard page.
# (NON-BINDING study; docs/design/memfn/classscan.md §Correctness.)
set -u
C=$(cd "$(dirname "$0")" && pwd); CASES=$1; S=$2; mkdir -p "$S/mut"
mut() {  # name, sed expression
  local d="$S/mut/$1"; mkdir -p "$d"; sed "$2" "$C/classscan.h" > "$d/classscan.h"
  if cmp -s "$d/classscan.h" "$C/classscan.h"; then echo "MUTANT $1: sed did not apply"; return; fi
  cp "$C/oracle_test.c" "$d/"   # a quoted include searches the SOURCE dir first: build the copy
  gcc-16 -O2 -march=armv8-a -o "$d/t" "$d/oracle_test.c" || { echo "MUTANT $1: no build"; return; }
  out=$(timeout 600 "$d/t" "$CASES" 2>/dev/null); rc=$?
  case $rc in 0) echo "MUTANT $1: SURVIVED ($out)";; 1) echo "MUTANT $1: killed ($(echo "$out" | sed 's/.*mismatches/mismatches/'))";; *) echo "MUTANT $1: killed (rc $rc, fault)";; esac
}
mut B_jump_K+1        's/if (!CS_IN(s\[e\])) { p = e + 1; g = p; continue; }/if (!CS_IN(s[e])) { p = e + 2; g = p; continue; }/'
mut B_no_known_reset  's/{ p = e + 1; g = p; continue; }/{ p = e + 1; continue; }/'
mut C_jump_K-14       's/if (!cs_blk(s + bk, t, b)) { p = bk + 1; continue; }/if (!cs_blk(s + bk, t, b)) { p = bk + 2; continue; }/'
mut C_back_past_p     's/while (r > p \&\& CS_IN(s\[r - 1\])) r--;/while (r > 0 \&\& CS_IN(s[r - 1])) r--;/'
mut C_no_tail_bound   's/if (r > last) return n;  /;/'
mut C_fwd_skip_scalar 's/while (e < end \&\& CS_IN(s\[e\])) e++;/e = end;/'
mut C2_lane_off_by_1  's/((63u - (unsigned)__builtin_clzll(m)) >> 2)/(((63u - (unsigned)__builtin_clzll(m)) >> 2) + 1)/'
mut C2_first_lane     's/((63u - (unsigned)__builtin_clzll(m)) >> 2)/((unsigned)__builtin_ctzll(m) >> 2)/'
mut B_known_overreach 's/        g = e + 1;                        \/\* s\[q-1\]/        g = e + 2;                        \/* s[q-1]/'
mut C2_known_overreach 's/                g = hi;/                g = hi + 1;/'
# B_no_known_reset is EQUIVALENT: after a miss jump g <= e < p, so lo = max(g, p) = p either way.
