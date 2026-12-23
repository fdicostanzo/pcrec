# Verification by the coordinator, round vmreach r310 (inline, no verifier agent)
Tools: `kit.py instr/steps/ans`, the plant trees, the critics' own generators. All on 2026-12-23.
- COMPLEXITY-1 HOLDS: re-run, comb_after 177 -> 253, 455 -> 756, 1,361 -> 2,550, 4,586 -> 9,295 M at 1,000 / 2,000 / 4,000 / 8,000. comb_before 1,306 -> 394 M.
- COMPLEXITY-2 HOLDS: any3rec1 1,060 -> 1,147 M; with the first pass limited to what an inlined target reaches, 969 M.
- COMPLEXITY-3 HOLDS for the rows re-run (head_leaf 1,110 -> 1,426, alt2 1,221 -> 1,326, comb_caps 291 -> 418, any3 737 -> 786, near3 2,416 -> 1,732 M); the rest not re-run.
- COMPLEXITY-4 (a) built and measured, see the draft. (b) not built.
- CHECKS-1 HOLDS: RX_NSLOTS under S4784: 26 and 91; under C9: 17 and 95; S5130: 26 and 107; S5131: 26 and 108.
- CHECKS-2 HOLDS: helper chain, 4,812 / 9,612 steps, plant C7 644,808 / 2,569,608. The instruction figure at 3,000 not re-run.
- CHECKS-3 HOLDS: ring + one inlined target, D2 162,804 / 645,604 against 3,204 / 6,404; ring, D3 161,200 / 642,400 against 1,600 / 3,200.
- CHECKS-4 HOLDS: head shape, D1 242,800 / 965,600 against 3,204 / 6,404; D1 unmoved on the ring.
- CHECKS-5 HOLDS: plant C1 on `down` 400 exits 1 with "internal error: the spliced callee ... reserved 1155 save slots and needs 0"; its walk.out has 5 OK.
- CHECKS-6, ANSWERS-1 HOLD by reading: vm_splice_w calls vm_reach (three callers).
- CHECKS-7 HOLDS: S5131 on the CHECKS-9 pattern exits 1 and the count read is the earlier file's.
- CHECKS-8 HOLDS: the harness failure lists of S4784 and S5130 are identical (16 lines, 13 cases); S5130's recursion_diff rc 0.
- CHECKS-9 HOLDS: S5131 refuses `^(a(b|c)(?2)(?3)(?1)?)(d)(?1)$` with an internal error; the subject agrees with libpcre2 on both subjects; plant C9 differs on both.

VERIFY COMPLETE
Addendum, the coordinator's own shape `comb_h2` (each link's helper calls a helper, helpers written last): before / lane / both fixes 376 / 576 / 569, 1,056 / 1,843 / 1,795, 2,063 / 3,814 / 2,233, 3,377 / 6,486 / 3,675 M at 2,000 / 4,000 / 6,000 / 8,000. Steps with both fixes: 3.9 M, 15.4 M, 18.0 M, 32.0 M.
