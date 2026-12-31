# capu4d5: review r423's FIX-NOW items on the fixed-place switch
Branch lane/capu4d4, main 9aa0f2a04 merged in. Documents, tests and one `--help` string; no other source line. It waits for the owner's `byte-loop-gcc`.

## Fixed

| finding | what was done | shown by |
|---|---|---|
| F1 a to f | tuning.md 2.63 and 3.1, cli.md 1.13, ir_listing.md 1, README, CHANGELOG, the tuning guide, `--help`. Give-up handling may be dropped from a search only where `<PREFIX>_VM_SEARCH` or `<PREFIX>_ENGINE` reads `"dfa"`; `([a-z]*)` is the named exception, `((?=abc)z)` the named never-matching one | stamps of five patterns read again, default and denied |
| F2 | the `RX_VM_SEARCH "dfa"` exception in tuning.md 2.5, 2.12, 2.19, 2.21, 3.1; match_api.md 5.3, 6.3.8, 10.9; limits.md 3.2, 5 | `gcc -fstack-usage`: `rx_search` 8 bytes, no `rx_search_deep`, where the denied build has 98,432 |
| F3, F4 | the price of a dropped split (limits.md 8.4 para 1e); the counted lookbehind, 12.4 times (tuning.md 2.63 para 2, limits.md 3.3.4a para 4) | the review's figures, not measured again |
| F5 | the 16 probes grep `RX_VM_SEARCH "dfa"` | with the default denied, 0 of 21 probes print (these 16, S5955, the four new rows); on the clean tree all 21 do |
| F6 | `split_unasked.tsv`: the VM patterns the model calls fixed that `movers` does not ask, each with the stamp that kept it out; equal or red. MOST_UNREAD is gone: one unread pattern is red | the three-group plant: `run_split.sh` 0 failed before, now 6 FAIL lines in `movers` (25 patterns); S5974 |
| F7 | witness `plain-ab-utf8` | the critic's plant: `partlayout` 1 failed of 50, clean 50 of 50; S5957 |
| F8a | S5955 probes `(foo)[a-z]*(bar)` and asks for the plain entry shape; S5958 and S5959 for the two sibling predicates | all three caught by gcc, 125 failing checks each |
| F9 | `answers` asks the denied artifact too | 566 patterns, 40,737 matches, 0 wrong; 60.5 s before, 83.6 s now at 4 jobs (+23 s) |
| F10 | `-fno-vm-free-search` in `run_mrldiff.sh`'s second arm, with a floor of 60 on the patterns that clamp to the window (69 today), and on the cliff row of `run_vm_tests.sh`; `((a)\|b)b` in the m5 stamp manifest | all green |
| F15 | the check's own figure in fixcap_design.md section 9 and the captures summary: 566 corpus rows split (a pattern with its options; 513 distinct patterns), 10 never match | the check's PASS line |

Two things differ from the review's text:
- F6: 80 patterns, not 63. I read all 80: 39 can match the empty text; the other 41 have a call, an atomic group, a variable or a lookaround that needs the VM.
- F10: only one of the two `(a*)b` rows is in `run_vm_tests.sh`; the other is in `tests/codegen/run_vm_identity.sh` and got the option there.

## Checked on the merged tree

- Green: `make strict`, test-codegen, test-registry, test-doc-lint, test-spec-history, test-tiered-entry, test-cli, test-compound, test-rxtsource, test-plan-lint, test-claudemd-size; the specimen check 12 of 12 (without its throughput part).
- Scripts I touched: run_split.sh 7 of 7, run_partlayout_tests.sh 50 of 50, run_mrldiff.sh 0 diverged, run_vm_tests.sh 62 of 62, run_vm_identity.sh 11 of 11. run_cpset_structure.sh was red on the nine new manifest rows, then recorded; test-codegen is green with them.
- Rows S5955, S5957, S5958, S5959, S5974 run on the box: all as declared. The mech shard table is reweighed (four new rows) and `cloud_population.sh` passes.
- Not run on the box: the whole `make test`, and the 16 rows whose probe changed. Both are in the cloud runs.

## For later

- A new corpus pattern with fixed groups that can match the empty text (or needs the VM for something else) now needs its row in `split_unasked.tsv`; the red line prints it, `--unasked FILE` writes the list.
- capu4d4_report.md's landing list still holds; the shard tables are current for this tip only.
- `docs/summary/testing.md` drifts by main's own changes (full_suite_ledger.md, the sabotage matrix, landmark walk), not by this lane.

## STATE AT HANDOFF

- Rulings applied: none; capu4d5_rulings.md is empty.
- OWED: none
- Cloud runs at the tip, no verdict yet: `cloud/main/{test,recidentity}/capu4d5` and two `cloud/main/mechrows/capu4d5.rows.*` (44 rows: the 40 of capu4d4c and the four new). They replace capu4d4c's test, recidentity and both mechrows, which are cancelled; its axes, ubsan and asan stay.
