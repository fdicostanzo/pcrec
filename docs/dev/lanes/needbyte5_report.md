# needbyte5: the r357 fixes on the Unicode word search (2026-12-24, sonnet)

Branch `lane/needbyte`, from `0c0aa4a3f`. Two agents: the box restarted at 21:51; the first agent's commits (ff2e7c288, 55f6dc94e, ecad51f2f, d19e70b87) stand.
Last ruling applied: R-3 (and the BOX CRASH RULE note).

## Summary

- F2: a second witness row (two 4-byte letters in front of `foo`) is ADDED to `tests/utf8/start_moves.py`; sabotage S5418 is the reviewer's plant. Run 2026-12-24 at d19e70b87's sources: green on the branch (46 of 46 patterns, 0 bad); with `kisl.diff` applied, 1 bad, on the new row (`text=f09d92b3f09d92b3666f6f got=0(-1,-1) want=1(0,11)`).
- F6: the driver refuses a long token: `start_moves_driver: token 666f6f0af09d92b3c3 is longer than 8 bytes`, rc=2.
- F1 (text): K249 gives r357's figures as "worst found so far", and that the owner accepted them (D232 addendum 2). F3: match_api.md §6.3.2 "char-step". F4: comment at `req_handoff_applies`. F5: line in [WORD-EDGE-AT-HIT]. Two lens lines in `.claude/skills/pcrec-critic/lenses_code.md` (EMIT-4, CHECK-38).
- Main merged (ecad51f2f; no src conflict taken by hand). abi 119 -> 120; main is still at 119.

## Decisions

- No emitted byte moves from the r357 fix step: its only `src/` change (0c0aa4a3f..55f6dc94e) is a comment in `src/gen/emit_dfa.c`, shown by that diff. No sweep was run for it.
- d3 floor written with `--accept-loss` (d19e70b87): the loss is failed compiles (byte 580 -> 577, utf8/c-default 506 -> 503, utf8/c-vm 531 -> 530), and main alone gives the same byte/c-default refusals, pattern for pattern. Census members gained 4, lost 0.
- K249 cites D232 addendum 2, which is on main and not yet in this branch (main has moved in docs only since the merge).

## Checks run

On the box, one process at a time: `make`, `make strict`, start_moves.py (branch and plant), the S5418 reach pattern (`char-step`, hand-off "7"), m6read_check_sab_anchors, check_sab_reach_arms --selftest, cloud_population, plan lint, spec history, doc lint, doc_census --check, CLAUDE.md sizes: all rc=0.
`summary_lint --drift` names 4 summaries (D208, D221, [CLASS-RUN-SKIP] among the causes): main's moves, not this lane's.
NOT run on the box (R-1): any `make test-*` section, the S5418 row through the mech runner, emit_sweep after the merge. The cloud kinds below cover the suite and mech.

## State at handoff

VALIDATION OWED: five cloud runs at `49fef799a`, verdicts to main through queuewatch. The landing waits for them.

```
49fef799a56b5ca847cdd88ebe72098312f8fb40	refs/heads/cloud/main/asan/needbyte5
49fef799a56b5ca847cdd88ebe72098312f8fb40	refs/heads/cloud/main/mech/needbyte5
49fef799a56b5ca847cdd88ebe72098312f8fb40	refs/heads/cloud/main/recidentity/needbyte5
49fef799a56b5ca847cdd88ebe72098312f8fb40	refs/heads/cloud/main/test/needbyte5
49fef799a56b5ca847cdd88ebe72098312f8fb40	refs/heads/cloud/main/ubsan/needbyte5
```

At the landing the manager re-pins the recursion-identity FILEPIN (today `ecad51f2f`) to the landing merge.
