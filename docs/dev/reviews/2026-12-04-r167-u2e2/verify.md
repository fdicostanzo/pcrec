# verify (coordinator inline, 2026-12-04; every call recorded in .coord/process.md)
- PREMISE-4 / IDENTITY-2 HOLDS: identity/r1/pcrec-harness (nfa.c diff = 6-line lookup by chks[k].look == a) vs nodecline, k=13 R=250: rep 2 search interned 6515 -> 6515 (checker builds 26 -> 13); rep 10 REFUSED both, WHY "subset construction exceeds 30000000 elements (N1 auto budget)".
- PREMISE-2 HOLDS (same run: the refusal is the N1 element budget, not the 32,000-state cap).
- CHECKS-9 HOLDS: checks/w/tw/s/drv '(?<=a\d{5})c+' a1c 8 -> 21 bad of 177,147 (critic said 27 with its extra subjects), e.g. a11111c1 from 2 nomatch vs 6,7; read the splice: mid-chain stop at reverse_floor leaves state 44 (head), twin[44] = the one-digit RESOLVE state.
- IDENTITY-1 HOLDS: identity/r5/pcrec (compile.c +`if (job->xnfa.erased != 0) goto out;`) vs main build/pcrec, default flags: `(?<=ab)c\s*$` 149 diff lines, `(?>a\n|a)$` 83, both RX_ENGINE "vm", ctz(revend_dist) 2 -> 0.
- PREMISE-7 HOLDS: nodeclinep `ab(?=cd)[cd\n]+$` on abdd\n -> 0 5 vs nomatch; revend_dist x4.
- PREMISE-5 HOLDS: nodeclinep `^(?:abcd\b|ab(?=cd))` on abcde -> 0 4 vs 0 2, computed goto present.
- CHECKS-2 / CHECKS-6 HOLD: `(?<!ab)c`, `(?<=ab)\z`, `bar(?=baz)` RX_DFA_START "end-minus-width"; `(?<!ab)c+`, `(?=ab)|a` "reverse-pass".
- CHECKS-1 HOLDS: `(?<=ab)c+` emits `rx_reverse_next_state[28]` with `transitions[s + cl]` (premultiplied, 7 states x 4 classes).
- AGGREGATION-1 / CHECKS-7 / IDENTITY-5 / UNLOCKS-1 HOLD: cli/main.c:1542 measures=, :1562 span-head=, :1578 restore=.
- PREMISE-6 HOLDS: pcrec_tbl_emit's one call site emit_dfa.c:14958 (isl_helpers); pcrec_tbl_ref's one asker :14792.
- Not re-run (quote/reading claims, accepted on the critic's cited lines): AGGREGATION-2..12, PREMISE-8, IDENTITY-3/4, CHECKS-3/4/5/8.
VERIFY COMPLETE
