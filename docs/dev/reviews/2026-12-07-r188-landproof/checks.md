# r188 landproof, lens checks

## Findings
- CHECKS-1 (CONFIRMED, design/nit, effort small, blast: one assert read). plant:V1 (the new `pcrec_dfa_seed_rows(fd) > 1` read removed alone, decline kept) is SAME on both `landing` DECLINE cells (xa from 0 -> 1,2; zxacb from 0 -> 2,3; RX_DFA_START "reverse-pass"; compile rc=0) and no net catches it: the assert is unreachable while the decline stands. Not a gap in the answer (the decline is the guard) but the read itself has no discriminating witness: S4302 is red whether the read is present (compile error) or absent (S4412-like wrong answer), so any DETECTED verdict would hold either way. Acceptable as defence-in-depth, provided the header/doc keeps saying the read is unwitnessed alone. Repro: kit/run.sh plant:V1 '[ab](?:c(?<=xac)|)' xa 0.

## PROBED-AND-HELD
- Plants vs the two landing DECLINE cells (run, 5 trees x 2 cells = 10 compiles): base/subject/V1 SAME (1,2 and 2,3, reverse-pass); S4302 LOUD (compile rc=1, assert text, both cells); S4412 wrong answer (0,2 vs 1,2; 1,3 vs 2,3; RX_DFA_START "landing"). Classes as the row headers claim.
- SAB_REACH: the runner runs it on the CLEAN tree before the plant (run_sabotage_matrix.sh header), so printing on clean and not on plants is by design; checked clean prints (count 1), S4412 plant artifact has "landing" (count 0). Same REACH on S4302/S4412 is fine (same site).
- Multi-line SAB_BEFORE2: applied via tests/mech/lib/replace.py (raw literal, exact count, BEFORE!=AFTER, post-check), file written with printf '%s'; my plant.py (own applier) took it x1 and the real runner reuses the same literal path. m6read_check_sab_anchors.py -I: 1672 rows / 1746 sites resolve, 81 runner plants, all apply. S4412 is a second-site row so it is anchor-checked on both sites.
- run_product_emit.sh tie (read, mentally planted): deleted decline_rows[] cell -> `miss` red; invented site -> `extra` red; site in both cell and cost -> `dup` red; table grows to 10 or a digit-named site -> pinned-9 red. Two landing cells under one site are fine (sort -u). DECLINE_REACH has no remaining reader (grep: only history in S4301/S4302 headers + checkers.md prose).
- cloud_mech_shards.tsv: cloud_mech_check.sh PASS (1672 ids, 90 shards, each once); S4412 appears once (shard 46); base had 1672 rows, subject 1673 = files on disk 1673; header counts 435->436 unmeasured consistent. Whole-table reshuffle is the generator's rebalance, not a defect.
- Not pinned: ndecl (cell count) only needs >0; deletion of a landing cell is caught by the tie only if both are removed (one removal leaves the site covered, and each plant reds on both cells).

## End
CRITIC COMPLETE
