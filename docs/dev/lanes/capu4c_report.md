# capu4c: [ENG-TDFA] U4c, a full DFA artifact with groups at fixed places

## Summary
Where every group is at a fixed place (or can never be set), `--engine=dfa` now compiles the pattern to a DFA artifact
that reports the groups, and so does the default engine where no VM can run the pattern (an `&`; a UCP word boundary in
utf8). `foo(bar)`, `(a)+b`, `(a+)b&a*b` are such patterns. Built as fixcap_design.md section 9's U4c row says:
- `select_engine.c`: the captures verdict FIXED; the override, the island row and `sr_captures` read it. The refusal beside
  `&` names the first tracked group: `(a)b&(c|a)b` points at offset 5.
- `emit_dfa.c`: one first-match table for what a success writes above group 0 (`none`, `unset-loop`, `per-group`), called
  from the one success writer. No row is an internal error.
- `compile.c`: the fourth `--emit-ir` text, for `--engine=dfa`.
- No artifact that compiled before changed; no abi event. A pattern with a tracked group is refused as before.

## Decisions
- "Whole match" has no entry of its own in pcrec: the check asks match-here at 0 of a second artifact, `(?:P)\z`, and
  libpcre2 for P anchored at both ends.
- `(a)&a` under `--engine=vm` is now told about `--engine=vm`, not about captures (the captures row no longer applies).
- A group inside a filter stays refused, also where it spans the whole filter (`a&(a)`): the fact gives a filter's groups
  no place. Not widened here.
- `--emit-facts`: the `used` column of `group_offsets` goes no -> yes on patterns with a group (1,780 of 4,532 with a `(`),
  since the captures row now reads the fact. A listing, not an artifact; nothing else in it moved.
- Sabotage rows S439, S788 and S4538 were re-anchored to the renamed call; their plants are the same.
- Tests that held "`--engine=dfa` refuses captures" with a fixed group now use a group at no fixed place: core, reject,
  bool_ops, run_prechecks 2.3, run_vm_identity. bool_ops also gained 2 refusal rows and 1 run row.
- D42 item 2 and D44 item 6 have addenda. plan.md and docs/summary/captures_tdfa.md are left for the landing.

## Checks run
New: `tests/captures/run_fixed_captures.sh` (17 s at 4 jobs; in `make test-anchored-match`, in the sanitizer list), 7 of 7:
- 46 hand-written patterns in 27 arms, 6,900 subjects: search at every start, match-here at every start, find-all by one
  and by three, whole text, every group, against libpcre2; nothing written where nothing matched.
- 495 corpus patterns (32 utf8), 74,250 subjects, 44,488 matches, the same way.
- 10 `&` programs, 4,931 subjects, against a brute-force definition; 6 `&` and 10 other refusals, whole messages.
- 40 of the hand-written patterns stay on the VM by default.
The same under gcc's address, undefined and leak sanitizers on the artifacts: 7 of 7.
Once, by hand (`capu4c_evidence/`): the design's 503 patterns, 1,461,379 subjects, 477,023 matches: 0 wrong. 29 of the 503
match none of those subjects.
- `emit_sweep.py` against c8a165069, whole corpus (8,353 patterns, 506 composition files; default, `--engine=vm`,
  `--emit-ir`, stderr): 0 movers. No sweep is owed.
- Sabotage S5436-S5445 through the matrix: 10 of 10 DETECTED (S5443 at 5485dee23, the others at 8cd5489eb). The first run
  read 9 as unreached: their probes looked for RX_NCAPS in the wrong file. S174, S190, S439, S510, S788, S4538, S4942 and
  S4952, whose files or anchors this touches: DETECTED.
- `--engine=dfa` axis over tests/captures and tests/base: 4,383 cases, 0 mismatches, 0 undocumented refusals. The run ends
  FAILED only because the floors are for the whole corpus; the documented-refusal count will fall there too.
- 35 suites run one by one (list: core, codegen, reject, registry, rxtsource, cli, bool_ops, anchored, findall, recursion,
  vm, prefilter, lookaround and others): green after the test changes above.
- `make strict`, anchors, reach arms, cloud population, doc, plan, spec-history, CLAUDE.md and summary lints: green.

## State at handoff
- OWED: `make test` (not run here, by the brief), and the cloud runs test, asan, ubsan and mechrows (S5436-S5445),
  dispatched at this report's commit; verdicts reach main.
- OWED: the whole-corpus axes run; its floor for `--engine=dfa` refusals (12,370) was half of 24,740 measured before.
- Rulings file: no entries. S-ids all used. Nothing of U4d is here. Not merged; the code round is next.
