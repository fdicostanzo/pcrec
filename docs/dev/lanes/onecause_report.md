# onecause: one cause for a failed compile (K235)

## Summary

Only a compound part that DECLINES falls back to the plain form. Any other failure of a part fails the whole compile with that part's own message. The three booleans and `PcrecBroke` are one value, `PcrecCause`, and every reader switches over it with no `default:`. No emitted byte moves.

**The premise was only half true at this base.** An internal error in a part already refused the compile: K228's fix did that. The premise test (`PLANT_MSG` in the evidence's wrapper) planted two failures in part f and in part q of `^abc|x+$`:

| planted in one part | base f5fd29092 | now |
|---|---|---|
| text "internal error: ..." | refused | refused |
| any other text (a refusal that is no decline) | compiled as the plain form, no word | refused, naming the part |

The second row was the remaining hole. K175's lost definition set would have been hidden by it.

How a part can fail, and its side:

| cause | raised by | a part that ends so |
|---|---|---|
| DECLINED | `pcrec_ctx_decline`: the emitted-size, node, product, slot and copy limits (`refuse_size`), the seven DFA-build limit texts (src/ir/dfa.c), the one-attempt bound on another route (emit_dfa.c, emit_vm.c), the derivation (derive.c) | ends the row; the plain form ships |
| REFUSED | `pcrec_ctx_fail`, any other text | refuses the compile: "internal error: compound part 'q' was refused where its whole pattern was not: ..." |
| NOMEM, UNREAD | `pcrec_ctx_nomem`, `pcrec_ctx_unread` | refuses the compile, same cause and text |
| INTERNAL | `pcrec_ctx_fail`, text "internal error" | refuses the compile, same cause and text |
| NONE | a failing return that states no cause | refuses the compile as an internal error |

A new refusal written with `pcrec_ctx_fail` therefore fails loudly in a part until its author chooses `pcrec_ctx_decline`.

No pattern is newly refused. Every part that failed in the census had declined: 365 at the default limits (6 option sets), 249 at low limits (4 option sets), 2,809 under 36 axis options in both encodings (`onecause_evidence/part_failures.tsv`). The size decline is reachable at default limits: `^abc|(?:a|b)*a(?:a|b){10}$`, part f.

## Decisions

- **`PcrecBroke` is renamed `PcrecCause`** (`PcrecEmitIn.cause`, `Ctx.cause`): it now also says declined and refused, which are not "broke".
- **A refused part is reported as an internal error.** The whole pattern was accepted under the same options, so the fault is the compiler's. Raised as a plain refusal it could be taken for a verdict by the size ladder's trial, and be hidden again.
- **`RunEnd` stays:** it separates refusals by the limit crossed (can another `--tune` position help?), which a cause does not say; its BROKEN is derived from the cause in one place.
- **src/dump/syntax_dump.c:** a registry row that raises an internal error now reads `defect`. Before, some row kinds read it as "unbuilt". No row does so today (the dumps do not move).
- **src/facts/facts.c** resets one field, not three.
- **Merge with lane/inputfix:** the C files merge without a conflict (`git merge-tree`), but one line then does not compile. In `ctx_raise` (src/core/compile.c) write `if (cx->user_prefix && cx->cause == PCREC_CAUSE_INTERNAL)` for `... && cx->failed_internal)`. tests/ci/cloud_mech_shards.tsv conflicts: regenerate it with `make cloud-reweight KIND=mech`.
- Spec: match_api.md §3.7¶4 said that any failing part declines the row; corrected.

## Checks run

| check | result |
|---|---|
| `make strict` | clean |
| test-core, test-registry, test-cli | rc 0 each |
| test-compound (EVERY=8) | PASS |
| `make alloc` (every allocation failed alone and with all later ones; the command line too) | rc 0; W6, the compound, absorbs none |
| test-resource | RED: 176 passed, 2 failed, neither from this change (below) |
| scripts/emit_sweep.py against f5fd29092, all streams | rc 0, 0 movers, 0 asymmetric, self-check at full reach (8,345 pattern lines) |
| test-cloud-population, the sabotage anchor check, the reach-arm lint | green |
| test-spec-history, test-plan-lint, test-doc-lint, test-claudemd-size | green |
| summary_lint --drift | one drift, search_kit.md, not from this lane |
| sabotage rows | S5340 to S5344 DETECTED (cloud run 51556801171), with S3985 to S3988, S4570, S5089 and S5212, which I re-aimed or whose meaning moved. S259, S3603, S5066, S5158 and S5279 read ANOMALY there, because their one suite, `resource`, is red on the clean tree (first red below). I planted those five, S3654, S5212 and S5213 by hand and ran alloc_check alone: all 8 detected, the unplanted control clean (`onecause_evidence/plant_alloc.sh`) |

New tests: `compound_drive walk-faults` raises each of the six causes in each part of each compound row (12 cells). A decline must give the `no-compound` lever's bytes, its stamp aside. It also has one unplanted size decline and 8 rows on the cause a compile hands its caller. `alloc_check` W9 internal has a row that spreads 60 internal errors over a compound's compile, both parts included.

The two reds of test-resource:

- **`(a|b){5,30000}` was ACCEPTED: this is lane/sizereturn's, and it needs a fix there.** K244's second run at min-size now fits the pattern that Section's pin expects to be refused. The base build accepts it too, with identical bytes.
- `[ALTNF] stair 600` went over 4 s of CPU at load 16. Timed by hand, three runs each: base 2.8 to 3.6 s, this lane 2.8 to 4.1 s, the best runs equal. The same red came up on two of the cloud shards whose clean-tree run I read (shards 4 and 9 each count 2 failures). A run on a quiet box is owed.

## State at handoff

- Branch lane/onecause, cut from lane/sizereturn, which lands first. Code commit 89f214c54; later commits hold only this report and its evidence.
- Rulings file: read, no entry.
- Owed: after sizereturn's pin is fixed, one `mechrows` run of S259, S3603, S3654, S5066, S5158, S5279. Shard 3 of the cloud run (S3654, S5213) was still running when I ended; the run's verdict will be RED for the reason above.
- The full suite is main's, in the cloud.
- Not covered: of the seven DFA-build limit texts, tests hold the cause of three (table states, goto states, NFA states). No pattern was found whose part crosses such a limit where its whole pattern does not, so no test sees a part decline that way.
