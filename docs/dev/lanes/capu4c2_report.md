# capu4c2: [ENG-TDFA] U4c, the fixes of review r364

## Summary
F1 to F7 are done as ruled. No artifact moved; no abi event. Only refusal words and offsets changed.
- F1: `make_cases.py` answers `(a)&a`, `(?<n>a)&a`, `(x)(?:a&a)`, `(a&a)` from its own judges; `(a)?&a`,
  `(x)?(?:a&a)`, `(a)b&(c|a)b`, `x(a+)(b+)&.*` hold the refusal. 306 patterns, 1,636 cases; D208 add. 7 is named.
- F2: `fixed_drv.c` repeats every call with a NULL array (`_search`, `_search_in`, `_match_caps`, `_match_caps_in`,
  `_next`, `_next_n`); sabotage S5446 removes the fill's NULL guard.
- F3, F4: rows `large-count` (`a{300}(b)[a-z]*(c)d{400}`, its long subjects kept) and `many-groups` (6 groups).
- F5: the UCP message says "reports a group only at a fixed place"; `first_tracked_group` serves both captures
  refusals. `RX_ENGINE_WHY` is untouched. F6: five comments. F7: a line under U1.

## Decisions
- `--engine=dfa`'s captures refusal now points at the first group at no fixed place (`(a)b(c)?`: offset 4, was 0) and,
  where that group is in a definition, names the definition as the `&` refusals do.
- The D27 set's `caps` sentence is unchanged; the four answered cases have their own (`fixed`).

## Checks run
- `bool_ops_d27` 306 patterns, 0 failed; `run_fixed_captures.sh` 7 of 7.
- test-bool-ops, test-core, test-reject, test-registry, test-rxtsource, test-cli, test-lookaround, test-resource: green.
- test-codegen: first run red on one cell, `small counts, after a DFA declined for size` (empty stderr, beside another
  tree's `make test`; the same compile alone refuses as expected in 11 s). Second run, box free: green.
- Plants A, Q and L in borrowed copies of d48f1e685: all red (A: the matcher ends with -11; Q and L: the new rows).
- Sabotage S5436-S5446: 11 of 11 DETECTED at d48f1e685.
- `emit_sweep.py` against c8a165069, 8,353 patterns, streams c-default, c-vm, stderr: 0 movers.
- `make strict`, anchors, reach arms, cloud population (table reweighted), doc, plan, spec-history, CLAUDE.md lints: green.
- Summary drift: checkers_lookaround, search_kit ([CLASS-RUN-SKIP], D221) are not this lane's; pred_mapping (D208,
  from_main.md) was not touched here.

## State at handoff
- OWED: `make test` and the axes run, on the merge (main's, by the ruling).
- Rulings file: no entries. S5446 used; S5447-S5449 free. Not merged.
