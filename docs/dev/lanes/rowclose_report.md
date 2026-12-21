# rowclose: close the finished plan rows (owner ruling `finished-rows`, 2026-12-21)

## Summary

- Seven of the eight rows are closed and moved to `docs/dev/plan_completed.md`: [DFA-MIN-FAST], [VLOOKBEHIND], [RUN-POS-SET], [REQ-EMPTYCAT], [LANDWALK], [GROWTH-SWEEP], [CLOUD-SUITE].
- [KIT-ARCH-STEP] is NOT closed (stop rule). Its ruled stage 3 is "the kit manager skill gains main's trigger-table row". `.claude/skills/pcrec-memfn-manager/SKILL.md` has no such row and no mention of the step, on this tree or any memfn branch. The step is stated only in main's `pcrec-manager` SKILL.md trigger table and in `pcrec-architect`. rowpass_report.md's "standing rule in the kit skill" is wrong. This lane did not edit a skill file. The row's status and next now say so; its children stay nested.
- 30 follow-up rows promoted or filed. [GROWTH-CLOUD] turned out to be already delivered and was archived, not promoted.

## Closed rows

| row | landed | what stands on its own now |
|---|---|---|
| [DFA-MIN-FAST] | 8abd4fb73, bcff1cb19 | 9 child rows |
| [VLOOKBEHIND] | bcff1cb19, 37690da08 | 4 VLB rows; K167, K168, K169 are bugs with no plan row |
| [RUN-POS-SET] | f77ed1130, 9cecc3caa | [RUN-POS-SET-REST] |
| [REQ-EMPTYCAT] | f7eb10528, e653378fc, 9bbe34428 | [REQRUN-TRIGGERS], [SWEEP-HASH-PATTERNS] |
| [LANDWALK] | dc6a40dfb | 9 LANDWALK rows and [SEL-WORLD] |
| [GROWTH-SWEEP] | aa75d837e | nothing new: [LM-SPINE-DEPTH], [K150-LMCAT-QUADRATIC], [K151-CALLCHAIN-MEM], [K154-ALT-1M-MEM], [K158-UNI-ASAN-SLOW] already exist |
| [CLOUD-SUITE] | scripts/cloudrun, tests/ci/cloud_kinds.tsv | four rows for unmet requirements |

### [CLOUD-SUITE] requirements against the tree

| # | requirement | verdict | evidence |
|---|---|---|---|
| 1 | CPU-aware shards, declared features, loud skip in the verdict | PARTLY | `cloud_gather.sh` records cpu_flags and a skip_lines COUNT; no skipped row is named and no row declares a feature |
| 2 | one command for make test on any branch | met | `scripts/cloudrun --owner O --kind test` |
| 3 | the kit dispatches and reads its own runs | met | owners column; verdict routed by owner |
| 4 | cloud/ branches pushed and deleted after the run | UNMET (deletion) | `--prune` is manual; dev_journal records it timing out; `git ls-remote` shows 548 cloud/ branches |
| 5 | no model polling | met | queuewatch emits CLOUD-DONE; cloudrun exits after the push |
| 6 | shard by length | met | cloud_plan.py floor shards; short kinds run as one shard (recidentity) |
| 7 | one declared kinds table, checked | met | cloud_kinds.tsv, cloud_check.sh |
| 8 | failure output, run URL, logs | met | errors.txt into the verdict, artifacts per shard, URL on the event line |
| 9 | casual target about 10 minutes | UNMET (target); floor listing met | cloud_test_shards.tsv header: estimated_wall=1216 s; floor test-memfn-g2 1146 s, test-corpus 683 s |
| 10 | full suite 20 shards by default, override to 40 | UNMET | each kind has its own max_parallel (20, 20, 20, 20, 30) and `--suite` dispatches them all; no override |
| 11 | shards and max_parallel as separate columns | met | cloud_kinds.tsv; setup_s is still the unmeasured default 70 |

## Promoted follow-ups

"Startable now" means nothing blocks it in the record; D212 add. 1 still holds new emitted-code optimizations, so none is marked ready.

| tag | plain sentence | kind | startable now, or waiting on |
|---|---|---|---|
| SUBSET-WIDE | wide literal alternations build slowly in subset construction | slow compile | now |
| REFUSE-EARLY | refusals do all the work first | slow compile | now |
| DFA-ATTEMPT-PLATEAU | the abandoned DFA attempt costs a flat 0.28 s | slow compile | now |
| FACTS-POSMASS | long literals are superlinear in two facts passes | slow compile | now |
| COVER-WALK-QUAD | two walks in known.c are quadratic on repeated `.*a` | slow compile | now |
| CLASS-UTF8-FLOOR | UTF-8 property classes have a 0.2 s compile floor | slow compile | now |
| KSET-QUAD | kset.c is quadratic on counted word alternations | slow compile | now |
| REFINE-BY-PRIM | move refine_by onto the shared partition primitive | slow compile | now (its own design check first) |
| CENSUS-BENCH-ROOT | cls_identity.py still points at the Mac bench path | check or harness | now |
| VLB-PERR-PIN | a perr block cannot pin a refusal offset | check or harness | now (design first) |
| VLB-WIDTH-EDGES | one width-edges step instead of three spellings | check or harness (structure) | waits: next node kind with a REFS or TARGET row |
| VLB-FOLLOWED-GENERAL | generalize the per-group followed-facts evaluator | slow compile | waits on the triggers in the row |
| VLB-REFUSE-WHY | compare each refusal label with the sentence printed | check or harness | waits: next refusal-row change, or VLB-PERR-PIN |
| RUN-POS-SET-REST (new) | the 2a census, mixed-width affixes and the post-S2 measurements | optimization | census now; builds held |
| REQRUN-TRIGGERS (new) | two required-run notes waiting on a measurement | optimization | waits on its triggers |
| SWEEP-HASH-PATTERNS (new) | identity sweeps silently drop patterns starting with `#` | check or harness | waits: next emit_sweep change (can be done any time) |
| LANDWALK-CARD | time-unit measurement card for the walk | check or harness (measurement) | now: trigger fired; needs a timing window and MEASURE-SET M3 |
| LANDWALK-CENSUS | compile-cost and route census of the walk | check or harness (measurement) | now: trigger fired |
| LANDWALK-ALLACC | walk returns every accepting start | optimization | waits: stage 2 or a `branches` bench mover |
| LANDWALK-WINDOW | seed the walk from the kit's window stream | optimization / kit | waits: R-21 stream |
| LANDWALK-FOLD | fold constant-width start rows into the walk | optimization | waits: the card's numbers |
| LANDWALK-FWD | forward machine replacing the anchored verify | optimization | waits: the card's numbers |
| LANDWALK-VM | the walk for the VM | optimization | waits: locate_finish L3 and a bench cell |
| LANDWALK-EDGEPRICE | priced one-state relaxation on the walk's loops | optimization | waits: a card showing it pays |
| LANDWALK-PRES | the walk drops a cheaper presence pre-check | optimization | waits: a bench cell |
| SEL-WORLD | pass the selection world down instead of mutating state | check or harness (structure) | waits: next counterfactual reader |
| CLOUD-SKIP-VERDICT (new) | the cloud verdict should name skipped rows | check or harness | now |
| CLOUD-PRUNE (new) | finished cloud branches should delete themselves | check or harness | now |
| CLOUD-SUITE-BUDGET (new) | cap the full cloud suite's runners | check or harness | now |
| CLOUD-WALL (new) | cloud make test takes 20 minutes, target 10 | check or harness | now (memfn-g2 half is the kit's) |

Placement: top-level not-started rows must sit in Backlog or Candidates. The optimization rows went to Candidates, the rest to Backlog. KIT-NEONV and KIT-CLASSJUMP stay started under KIT-ARCH-STEP.

## Notes filed

- known_issues: K167, K168, K169 no longer name an owning row (D203). K143's witness and its offset twin are now refused at libpcre2's offsets (main tree build of 2026-12-20); noted on the entry, title unchanged, needs triage.
- Triggers that have now fired: [LANDWALK-CARD] and [LANDWALK-CENSUS] (stage 1 landed); [KIND-FACT-GK] ("after [LANDWALK] (P1) lands"); [STACKDRIVER-ENC] (growth runner built). Each row says FIRED.
- architecture.md: register row 4's event ([VLOOKBEHIND] stage 2's architecture note) has passed with the row still open; no next event is named. Row 14 now rides [RUN-POS-SET-REST].
- Seen, not changed (kit rows under the unclosed parent): [ARV-10-ONE-DENY] waits on [FLAG-DEMOTE], which has landed (5a55e750e); [ARV-7-TEXTBUF-LEAF]'s trigger [KIT-WINSPLIT] is done (35e9ff4c0) and `memfn/src/CLAUDE.md` already calls kit_kb.c the leaf; [ARV-1-NONE-NOTED] only needs main to delete it.
- docs/summary/search_kit.md: the landwalk pointer updated, `verified:` bumped. Two drifts remain that this lane did not cause: checkers_lookaround ([UTF8-RATE], 5bd058388) and pred_mapping (from_main.md, 1b6dc65ca).

## Checks

- `make -s test-plan-lint`: 506 rows parsed, 0 violations; checks passed 2, failed 0.
- `make test-doc-lint`: checks passed 20, failed 0.
- `make -s test-spec-history`: checks passed 187, failed 0, and 11, failed 0 (its two parts).
- `python3 -I scripts/summary_lint.py`: checks passed 204, failed 0 (2 drift warnings, above).

## STATE AT HANDOFF

OWED: none
STATE: delivered on lane/rowclose; [KIT-ARCH-STEP] left open for the reason above. Rulings file: empty at every read, no entry applied. No build, no suite beyond the lint checks.
