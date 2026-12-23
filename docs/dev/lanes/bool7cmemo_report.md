# bool7cmemo: the fixes of review r305 on the memo of payload edits

Lane bool7cmemo (opus), 2026-12-23, on branch lane/bool7cfix from 5dccc6c19 ("tip" below; "base" is 802655ec4).
Review: `docs/dev/reviews/2026-12-23-r305-bool7cfix-code.md` (on main).

## Summary

The cliff of B7F-1 is gone: 160 different lookaheads in a counted loop cost 2.6 G instructions, for 12.7 G at the tip. Both memos now follow one size rule.
The rule as the brief words it (a share of `Dfa.stored`) did not help, because that field leaves out the payloads; the rule reads both now.
The price is memory where edits never repeat: at most x1.094 of the tip, under the brief's 10% but close to it. No artifact moved.

## What was built

**B7F-1** (`src/ir/dfa.c`). `idmap_room` is the one size rule: a memo's key pool may be a sixteenth of what its machine holds (`MEMO_SHARE`), and 65,536 cells in any case (`MEMO_FREE`), which is the 32,768 edits
of the old fixed cap. `PAY_EDITS_MAX` and `step_memo_room` are gone. What a machine holds is `machine_held`: its state lists (`Dfa.stored`) plus its payloads and `gchk` tuples. With `Dfa.stored` alone, K 160 stayed at 12.77 G:
that machine has 72 thousand list cells and 5.3 million payload cells. So the step memo of a machine with checkers may now be larger too. Pin: K 160 in `span_check pins`, 75,631 edits kept.

**B7F-2.** `tests/lookaround/edit_memo.rxt` (and its `.gen.py`): the three patterns, 79 cells, answers from libpcre2 10.46. The default route gives them a DFA. Row S5073 drops a step's byte from the key.

**The known gap.** `obl_insert` counts its calls (`Ctx.pay_inserts`) and the `edits` pins hold the count. Row S5074 puts the old line back: 7,860 insertions for 840. A return that copies member by member without calling `obl_insert` would still not be seen.

**B7F-3.** span_row.md "Cost of the payload edits" and the comment above `PAY_EDIT_MIN` say K * r^2 and point at K193.

**Rows.** New: S5073, S5074, S5075 (`machine_held` leaves out the payloads). S5076 is unused. Anchors moved: S4901, S4902, S5048, and S3816's replacement text. The shard table is regenerated.

## Checks run

Instructions of one compile in G (`perf stat -e instructions:u`) and peak memory in MB, `--features all --engine=dfa`. The programs' C was the same in the three builds.

| pattern | base | tip | now | now / tip |
|---|---|---|---|---|
| K different `(?!xyz)`, `[a-z]?`, {40}: K 80 | 39.5; 17 | 2.50; 18 | 2.51; 17 | x1.006; x0.99 |
| K 160 | 72.7; 74 | 12.7; 76 | 2.60; 77 | x0.20; x1.02 |
| K 320 | 328; 528 | 59.3; 531 | 6.85; 540 | x0.12; x1.02 |
| K 640 | 385; 537 | 64.5; 539 | 5.34; 549 | x0.08; x1.02 |
| `(?:a(?=a{1,N}b))*`: N 20 | 0.013; 18 | 0.013; 18 | 0.013; 17 | x1.001; x0.97 |
| N 40 | 0.024; 17 | 0.027; 18 | 0.027; 17 | x1.002; x0.99 |
| N 80 | 0.091; 17 | 0.100; 18 | 0.100; 18 | x1.003; x1.00 |
| N 160 | 0.552; 56 | 0.575; 63 | 0.576; 63 | x1.003; x1.00 |
| N 320 | 3.99; 398 | 3.94; 405 | 4.05; 439 | x1.028; x1.08 |

My K patterns are my own draw of words, so the figures differ from the review's; K 80 to 640 end in the same refusal in all builds, as there. Figures below 18 MB are the measuring tool's own floor.
Looked for the worst beyond the brief: ten more N from 180 to 400, `(?:a(?=(?:a{2}){0,N}b|(?:a{3}){0,N}c))*` at N 30 to 140, four mixed ones, and the earlier lane's witnesses.
**Worst memory: x1.094, N 360 (408 to 446 MB). Worst instructions: x1.042, the two-branch family at N 140.**

| check | result |
|---|---|
| .rxt corpus, 6,287 patterns, byte and utf8, auto and dfa: stdout, stderr, exit code against the tip | 0 moved in 25,148 |
| 2,000 generated patterns of 1 to 24 lookarounds, the same comparison | 0 moved in 8,000 |
| edit_memo.rxt, default and `--engine=dfa` | 79 of 79 |
| the same with the byte dropped from the key; its low bit; its high bit | 9, 8 and 1 wrong answers |
| rows through the mech runner: S5073, S5074, S5075, S5048, S3816, S4901, S4902 | 7 of 7 DETECTED |
| `make strict`, test-bool-ops (and its script run directly), test-resource, test-registry, test-cpset-structure, test-gentimeout, test-doc-lint, test-spec-history, test-cloud-population, test-core | rc 0 |
| `regen_pins.py --base main`, then test-rxtsource | +1 file, +3 blocks, +79 lines; census and floors lost 0; rc 0 |

regen_pins exits 1 with 11 "LOST pattern" names in tests/altcls/altnf_rules.rxt and tests/utf8/fold.rxt. None is a loss: main gained those patterns after this branch left it (merge base 0a1ce4af2) and this branch touches neither file.
The D3 pins lost no member, so nothing was accepted. At the landing the counts move again with main's own files.

## STATE AT HANDOFF

- Rulings file: empty at every step.
- OWED, in the cloud on the commit named in the handback: `test`, `recidentity`, and `mechrows` for S5073, S5074, S5075, S5048, S3816, S4901, S4902.
- Not done: no full `make test` here (the brief forbids it); `span_check full` was not run again, only its slice.
- For main to judge: the 1.094 in memory. An edit costs about eight cells for the two its key counts, which is where it comes from; counting them all would shrink the free part below the 32,768 edits of today.
- docs/summary/search_kit.md drifts, not by this lane.
