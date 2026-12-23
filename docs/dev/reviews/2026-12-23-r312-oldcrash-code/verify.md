# Coordinator verification (inline), r312

- F1: `DRV=checks/drv.c kit/plant.sh` with no plant: 30 passed, 3 failed, all `rxt_source.c:2934 ... NULL with no message` (find_list_file; find_list_name and find_list_view through an -I bundle). With parse_src filling err at that calloc: 33 passed, 0 failed.
- F2: read, docs/spec/match_api.md 8.1p1 last sentences against src/core/sb.c and K226.
- F3: three plants re-run. Each SURVIVES the shipped W5+W10 (rc 0) and fails with the richer rows of checks/drv.c (the ks_analysis and emit_subst plants as SHORT text; the facts plparts plant raises the failure count from 3 to 4).
- F4: re-run at N = 1566508, 1566509, 1566599, 1566600 on base and subject. For 1566509..1566599 the `-o FILE` compile is vm, `-o -` is dfa, --emit-ir refuses.
- F5: inj3 rows 12 and 13, third allocation failed: both messages end (got '').
- F6: inj3 row 0 (`^\w+|\w+$`): allocation 300 or 700 failed, rc 0, RX_COMPOUND "none", 27,233 bytes, against "split", 36,980 bytes.
- F7, F8, F9: by reading the cited code; the keep-next_n run and the counts are the critic's.
- Identity: scripts/emit_sweep.py, 8,195 patterns, self-check passed. 0 movers in the default C, VM C, forced-VM listing, facts, stderr, composition (40 of 496 files producing) and dumps streams. --emit-ir at the default engine moves 2 rows, both in tests/size/size_decline_dfa.rxt, both refusal to listing: the K180 fix.
- make alloc on the subject: 38 passed, 0 failed. Cloud population: all kinds hold. Sabotage anchor audit: rc 0.
- Not run: the full suite, the sabotage matrix, any suite on a merged tree.

VERIFY COMPLETE
