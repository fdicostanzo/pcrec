# pairland3: four small repairs from review r360 (branch lane/pairfix)

## Summary
Fix commit 65c171c90. F3: `MASS_FLOOR` 65 to 69. F4: tuning.md 2.60 paragraph 2 names a working example in each direction
(checked at default `-e byte`: `(?:(?<=y)|(?<=x))mu` "cover", denied "unanchored"; `(?<=[gG])[jkq]t` the reverse).
F5: 2.60 paragraph 4 and 2.61 paragraph 2 give x106 as an example (about x240 seen), x1.40 / x1.68 instructions beyond the 51 patterns,
and 2.60 paragraph 4 names F2's kind with the ruling's figures. F6: the `req-run` row of `--list-axes` and the emit_dfa.c comment.
No emitted C moves; no abi event; no pin moved.

## Decisions
The ruling's "on prose 2.12 to 1.30" names no pattern; the spec says "on prose the change of search was a gain" and names none.
docs/summary/search_kit.md: one clause on the dense-match loss and its `verified:` line (this lane's 2.60 edit drifted it).

## Checks run
- mass_check built and run directly: 69 passed, 0 failed.
- `make strict` rc=0; pre-commit staged checks 61/0.
- scripts/m6read_check_sab_anchors.py: all anchors apply.
- tests/spec_history, doc_lint, plan_lint, claudemd_size scripts run directly: rc=0; doc_census --check: 0 problems.
- summary_lint --drift: three other drifted summaries (captures_tdfa, checkers_lookaround, pred_mapping), not from this lane's edits.
- Not run: any make test-* section (owner's box), a cloud run (the landing sends them).

## State at handoff
Committed on lane/pairfix; main not merged; pairland_evidence/ untouched. Rulings file: no entry at last read.
