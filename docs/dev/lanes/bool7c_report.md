# bool7c: unit U7c, the machines that run `A & B` and `A & ~B`

Lane bool7c (opus), 2026-12-22, branch lane/bool7c, cut from lane/bool7bfix 0a1ce4af2. Design: `docs/design/checkers/span_row.md`.

## Summary

The checker product runs an exact span: START adds one member per filter, TEST judges them and drops them. Every compile of a program with an `&` is
still refused (row 14), so only tests reach the machines. `span_check`, full run: 26,781 programs, 1,064,926 cases, 0 wrong. With the package off, no byte,
status or message moved. Both pins of the design came out as written. Owed: the cloud `test`, `recidentity` and `mechrows` runs. The rows were
planted by hand, not run by the mech runner.

## What was built

- `nfa.c`: `nfa_span` puts the left operand between START and TEST; one node covers all filters of an `A_BOOL`. A build that is not PRODUCT lowers the left
  operand alone and records it as erased. `chk_entry` asserts body, side and polarity on a hit (r296 F7).
- `dfa.c`: a span line in `chk_resolve` with its end-of-subject row; `pay_add` for k members, `pay_test`; the two assertions; one more in the entry scan, that a
  node's role says START or TEST exactly when its entry is a span's.
- `dfamemo.c`: `checker_build` takes a filter body. The accessor `pcrec_checker_bearing` counts a span; the budgeted one is left for U7d.
- `tests/bool_ops/`: `span_check.c`, `span_answers.py`, `run_span_check.sh`, `span_counts.tsv`; `make test-span-check` (opt-in), a slice of one program in 13 in
  `test-bool-ops`. The machine simulators of `product_check.c` moved unchanged to `tests/core/product_sim.h`, so both checks use one copy.
- `docs/spec/`: no change, since a caller sees nothing new.

**Complexity.** One payload edit is one walk over the pending members plus the node's filters. k filters on one node: linear, 13.0, 24.8 and 48.4 million
instructions at 60, 120 and 240. k spans in a row: 27.8, 68.7 and 194.9 million, x2.8 at the last doubling: state j of the search for
`aaa..b` holds j threads, so this is quadratic in the end, as I would expect of the plain letters too (not measured). Loops nested d deep, each with an `&`: cubic in d, 0.15, 0.97 and
6.9 billion at 60, 120 and 240. The nesting limit of 250 binds first; at 249 all builds of the program take 0.81 s.

**Design text corrected** (marked [U7c]):
- "TEST keeps its member is invisible unless text follows" holds for the model only. The C takes such an accept for a tentative one that nothing resolves, so
  even `a&a` finds no match.
- The end-of-subject row moves no answer, so no family can guard it. It has a pin of its own, `(?:[ab]+&~.*ab)\z`: 15/4, and 10/8 without the row.
- `span_check` builds search, reverse, match-here and attempt. The find-all retry machine uses the same lowering and has no family of its own.

## Checks run

Direct exit codes, at most 3 processes under `nice`.

| check | result |
|---|---|
| package off against 0a1ce4af2: 6,272 distinct corpus patterns, `--features all`, C, stderr and status, byte and utf8, each auto, dfa, vm | 0 moved in 37,632 |
| package on: 6,000 generated patterns with `&` against 0a1ce4af2 | 6,000 the same, 0 accepted, 0 internal errors |
| compile cost, 11 everyday and 10 lookaround patterns, byte and utf8, instructions, median of 5 | x0.99986 to x1.00090 |
| `product_check`, and with every state in one hash slot | 896 passed, 106 notes; 872 passed, 106 notes; both unchanged |
| `make strict`, test-core, test-bool-ops, test-registry, test-cpset-structure, test-cloud-population, test-spec-history, test-claudemd-size, test-ci-shards, test-doc-lint, test-plan-lint | rc 0 |
| test-lookaround, test-checkers-d27 | rc 0 |
| test-lookaround-identity | rc 2, ran 0 checks: the gate says RETIRED on every tree since [DD-14] wave A; the identity row above stands in for it |
| anchors, AFTER-text and reach checks over the whole ledger | rc 0 |

**`span_check`, full run.** Every family 0 wrong and 0 unexplained refusals; 176 lines equal between two jobs and one job at a time. "Refused" are programs that rows 3 to 8
refuse, the model's own counts.

| family | programs | refused | cases | matches |
|---|---|---|---|---|
| core | 6,728 | 0 | 289,304 | 189,729 |
| ctx | 1,920 | 0 | 82,560 | 52,163 |
| anch | 5,120 | 1,176 | 169,592 | 72,698 |
| loop | 3,888 | 0 | 167,184 | 152,030 |
| nl | 1,280 | 200 | 130,680 | 43,223 |
| split | 1,428 | 0 | 61,404 | 45,390 |
| utf8 | 2,882 | 0 | 60,522 | 37,534 |
| outer (`^`, `\G`, `$`, `\z` outside; 432 on the attempt machine) | 672 | 0 | 21,504 | 10,842 |
| look (lookarounds beside the span) | 975 | 0 | 31,200 | 14,112 |
| alts | 1,120 | 0 | 30,240 | 20,046 |
| chain | 768 | 0 | 20,736 | 7,568 |

The first six equal the model's counts. Pins (search, reverse, built/minimized): `(?:a+&(?:aa)*)b` 5/4, 4/4; `a+&~a` 3/3, 3/3. The 15 named cells pass.

**Rows.** Each planted by hand in a copy, the slice run, the red lines read; the unplanted copy is green.

| row | plant | red by |
|---|---|---|
| S4995 | two filters share an entry | F7's assertion |
| S4996 | accepting decides early | TEST's assertion, pins |
| S4997 | dead rows swapped | pins, wrong answers |
| S4998 | TEST keeps its member | ACCEPT assertion by name |
| S4999 | the same, assertion removed | wrong answers |
| S5000 | reverse pair dropped | reverse pins |
| S5001 | `prod_open` two-way | "has a resolve phase"; no answer moves |
| S5002 | inexact filter body accepted | `pins`, body `(?>a\|ab)` put into the tree |
| S5003 | TEST asks the other polarity | F7's assertion |
| S5004 | node names the last entry | the entry list |
| S5005 | end-of-subject row dropped | pin 10/8 |
| S5006 | START adds one member | wrong answers |
| S5007 | a span asks for the end view | pin 6/5 |
| S5008 | erased left operand not recorded | `pins`, the ERASE case |
| S5009 | filter built as a suffix check | pins, wrong answers |
| S5010 | START drops other pending members | wrong answers in `look` |
| S5011 | TEST read as a START | ACCEPT assertion |
| S5012 | a worker writes nothing | the pinned count line |

S5010 was green at first: a longer pass of the loop hid the lost lookahead. The `look` family gained 15 programs of one letter a pass, and the row is red. A worker
that aborts was tried by hand too: red. Re-anchored: S3470, S3873, S3897, S4004, S4925.

## Found on the way, not mine

- `scripts/count_window_census.py` is red ("reaching 4 (floor 5)") on 0a1ce4af2 as well, with the same output. Not touched.
- The mech shard table on 0a1ce4af2 had 20 shards of about 2.5 hours, against 90 on main: the last regeneration left out `--slots 30 --waves 3`. This one has 90.

## STATE AT HANDOFF

- Built and committed; no rulings entry was written (`bool7c_rulings.md` holds its header only).
- OWED: none in the box queue. In the cloud, on the commit named in the handback: `cloud/main/test/bool7c`, `cloud/main/recidentity/bool7c`,
  `cloud/main/mechrows/bool7c.rows.*` (S4995 to S5012 and the five re-anchored rows).
- Next: U7d (size, emission, row 14 removed). `pcrec_look_product_bearing` stays the budgeted accessor for its ladder exclusion.
