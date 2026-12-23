# Critic ANSWERS: vmreach r310

## Read
Invariant (by reading): for a target c in reach_q with reach_end[c]=(n,ng), n>0, the first n targets / ng groups are reach(c), closed under calls and fully processed. Taking back to a stretch n of d keeps only targets of reach(d), whose own ends are <= n, so no stale end survives; removed targets lose in_rgn, and re-adding resets the end. cg->coff aliases the condensation, written nowhere after. pend_of is fixed before vm_plan_regions, so add/remove slot sums agree; the vm_reach_back(0,0) in vm_build_region_saves runs before rgn_own changes. No break found by reading; generation follows.

## Findings

`ANSWERS-1` | CONFIRMED (by reading) | doc | effort: one sentence | blast radius: none | src/gen/emit_vm.c, header of `vm_reach`: "Asked callees first, as both callers do". There are THREE callers: `vm_plan_regions` and `vm_build_region_saves` ask callees first, `vm_splice_w` asks in emission order. Correctness does not depend on the order (the kept stretch is right for any order, see Read), only cost does, so the sentence should say that. Same gap in K219: an inlined target can be walked a third time, by `vm_splice_w`, not only "once for their save blocks and once for the save lists". No cost measured here (COMPLEXITY's question).

No answer, byte, listing or diagnostic finding.

## PROBED-AND-HELD

Generator `ANSWERS/gen.py` (seeded; `make(i)`); drivers `bytes.py` (in-process, libpcrec.a of each tree; compares .c hash, .h hash, length, or the refusal's position and text) and `ans.py` (all groups against libpcre2-8).
1. BYTES, seeds 0..9999, 2 to 14 groups: base = subject = dual on all 10,000 (9,950 compile, 50 refuse alike); no dual abort. 1,837 rows are --emit-ir listings, the rest .c/.h, over: default, engine vm, -fno-splice-calls, --no-captures, byte and utf8. Shape census (patterns): cycle of two or more 1,628 (four or more 271), two or more separate cycles 1,405, cycle with calls leaving it 3,237, shared callee 5,248, (?R) 2,098, duplicate names 1,181, counted repeats 6,408, atomic 5,701, lookahead over a call 3,833, lookbehind 3,866, back references 8,013, bodies past the inline budget 4,102. 6 or more targets 3,706, 10 or more only 258.
2. BYTES, 500 larger graphs of 15 to 60 groups (seeds 100000..100499): no mover, no abort; 465 compile, 35 refused as too large alike. A 2,000-pattern run of this pool was cut off by my time limit and is not counted.
3. ANSWERS, subject against libpcre2, seeds 0..1119: 1,077 patterns, 10,360 pattern x subject cells, 9,059 of them matching (1,059 patterns match at least once), 0 disagreements. Not compared: 167 cells where either side gave up, 36 patterns with no sampled subject, 2 too large, 3 whose matcher ran past 60 s (seeds 733, 801, 969; bytes equal to base, so not this subject's), 2 refused by libpcre2.
4. CAN IT SEE THE DEFECT? Bytes, seeds 0..1999: C1 moves 1,507, C2 601, S5130 341, S5131 418. Answers, the 113 -fno-splice-calls patterns of seeds 0..249: C1 is wrong on 41, S5130 on 18, C2 and S5131 on 0. C2 keeps too many groups, and saving a slot the callee never writes restores the same value, so by reading libpcre2 cannot see it; for S5131 (stale end) I only observed the 0. Both are caught by bytes, and on inlined targets by the "reserved N save slots" check.
5. BY READING: a stretch end is read only after membership; `reach_end[].ng` is written with `.n`; sums stay int as in base; a cyclic target is never inlined (`cg_eligibility`, and the delivering-call refusal), so the order of the `rgn_emit` test and the same-cycle copy does not matter; the listing's `a >= 0 && a < 2 * npair` with a/2 is the old test for groups 0..ngroups.
Not probed: composed .rxt definitions and delivering calls (the coordinator's corpus sweep covers the corpus ones), --engine=dfa, conditionals.

## End
CRITIC COMPLETE
