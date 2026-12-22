# CRITIC checks, round bool7a-code (r296)

Scratch: R/checks/ (pc/ = product_check outputs per tree, pl/<plant>/ = my plants, plant.sh = the planter, anch.txt = anchor run).
No denylisted file was opened.

## Findings

### CHECKS-1 CONFIRMED: two REACHABLE island advice cells have no case; a wrong or missing cell stays green (severity: maintenance, test gap; effort: two cases and a pin; blast radius: refusal text only; tests/core/decline_refusal_check.c:38-47, src/ir/dfa.c:396-397, tests/core/run_core_tests.sh:384)
`context-sets` and `context-atoms` have per-route advice and are tested on the VM route only, labelled `vm`. A user can reach both on the island.
The file's header says "a row whose text depends on the route has a case per route": false for these two.
- Input (`-e utf8 --features all`, auto and dfa alike): `(*UCP)\b(?:` + the context-sets case's 33 alternatives + `)\b`; `(*UCP)\b(?:` + the context-atoms case's pattern + `)\b`.
- BASE and SUBJECT both print `... (more than 32 context sets on one machine; restrict the word set with (?aW))` and `... (more than 16 context atoms on one machine; restrict the word set with (?aW))`. So the shipped text is right; only the check is missing.
- Plant `isl_ctxsets` (the DK_CTX_SETS island cell says `try --engine=vm`): decline_refusal_check 11 PASS, rc 0. The user then reads "try --engine=vm" on the island, S4926's own defect.
- Plant `ctxatoms_isl` (the DK_CTX_ATOMS island cell left out): decline_refusal_check 11 PASS, rc 0. The user reads `(more than 16 context atoms on one machine; (null))`.
- S4926 does not cover it: it breaks the route choice for all rows at once, so the four existing island cases see it.
- Expected: add the two cases (texts above, same on BASE), pin 11 -> 13, S4926's header "four `island` cases" and its SAB_REACH_POP 4 -> 6. This matters for U7b-U7d, which add rows and cells to this column.

### CHECKS-2 CONFIRMED: the row audit compares row NAMES, not (row, route), and reads one source layout (severity: maintenance; effort: small; blast radius: the check; tests/core/run_core_tests.sh:382-384)
- Names only: this is why CHECKS-1 passes the "every one of the 9 decline rows" line. A later row with two advice cells and one case is green too.
- Layout: the `sed` needs `[DK_X] = { "name"` on one line. A tenth row written as `[DK_NEW] =` with the brace on the next line is not seen: the extraction returns 9, the floor is 9, green with no case. Written on one line it returns 10 and is red as intended. The table already wraps rows (DK_K7, DK_LOOK_CELLS), though after the name.
- Suggested: also compare the extracted count with the number of `DK_*` enumerators before `DK_N`, and require a `vm` and an `island` case for each row that is not `{ NULL }`, with an explicit exception for the VM cells of `island-sets`/`island-atoms` (from reading, not reachable: only an island build indexes those sets).

### CHECKS-3 CONFIRMED: `lookaround-cells` has two texts and one case (severity: maintenance, minor; effort: small; blast radius: a refusal no pattern is known to reach; src/ir/dfa.c:379-387)
`refuse_look_cells` prints "lower bound " for site A and nothing for site B (`what` NULL). The case makes site A's arrival only.
Plant `siteB_refusal` (`""` -> `"XX"`): 11 PASS, rc 0. The header's "THE REFUSAL TEXT OF EVERY ROW ... whole" is too wide. By the code's comment `decline-product` takes site B's arrival first, so one header sentence is enough. No site-B wrapper is exported, so a case would need a new hook.

### CHECKS-4 CONFIRMED: stale names in two re-anchored headers and three comments (severity: doc; effort: words; blast radius: none)
The counting and the lookup moved from `nfa_chk` to `chk_entry`. SAB_DESC was updated; the prose above it was not.
- tests/mech/sabotages/S3789_nchk_not_counted.sh:1 "nfa_chk writes an N_CHK without counting it".
- tests/mech/sabotages/S4414_chk_node_lookup_skipped.sh:2 "`nfa_chk`'s node-keyed lookup skipped".
- tests/core/product_check.c:447 and :494 "`nfa_chk`'s node-keyed lookup"; src/opt/dfamemo.c:508 "nfa_chk writes it NULL at each NFA build" (now `chk_entry`'s compound literal).

### CHECKS-5 CONFIRMED: the check compares `err.msg`, not the offset the caller also sees (severity: maintenance, minor; effort: one comparison; blast radius: refusal text; tests/core/decline_refusal_check.c:107)
Header: "compares the caller's whole message". The CLI prints `(pattern offset 0)` after it. Plant `offset` (refuse_states passes 7): 11 PASS, rc 0. Compare the offset with 0 too, or say "message text".

## The nine rows

Unit runs on the planted trees, SUBJECT's check files. Unplanted SUBJECT: product_check 896 PASS / 106 NOTE / rc 0; decline_refusal_check 11 PASS.
SAB_REACH_POP is a grep of the check's source, so "reach" there means the witness is present; the red lines are the proof that the site is reached.

| row | plants its described defect | reach on the unplanted tree | red lines (detector) | credited detector | stale words |
|---|---|---|---|---|---|
| S3789 | yes | witness present; site reached | `N_CHK names no entry of its build's checker list` on case after case, then a hang; killed at 60 s (core bounds it at 900 s; the bound's comment is in BASE too) | yes, the index-range invariant | header line 1 (CHECKS-4) |
| S3861 | yes | witness present; `a{1,4200}` gives `dfa` / `search-filter` | that compile refused: `an optional machine met a mandatory-only cap (states)`, rc 1, which `ceil_case` reports as did NOT COMPILE. I ran the compile, not the suite | yes | none |
| S3897 | yes | witness present | product_check 102 FAIL: `a checker built for a lookaround whose lowering row does not host it` | yes | none |
| S3995 | yes | witness present | product_check 12 FAIL: reach agreement 7 of 172, `(?<=c\|zca)a*` window premise and `@from` | yes for the reach line | none from this change |
| S3996 | yes | witness present | product_check 97 FAIL; reach agreement `0 wider in bytes (floor 4)` as the header quotes | yes | none |
| S4414 | yes | SAB_REACH re-run: 1 checker build (plant: 2) | product_check 2 FAIL: K=512 count row 1,590,794; `{1000}` row 1,015,059, the header's figure. prodemit leg not run | yes | header line 2 (CHECKS-4) |
| S4924 | yes | 4 witnesses | decline_refusal_check 4 FAIL, all the `vm` cases; product_check green | yes | none |
| S4925 | yes | witness present | product_check 99 FAIL: `has a span role, which no closure row reads yet` | yes | none |
| S4926 | yes | 4 witnesses | decline_refusal_check 4 FAIL, all the `island` cases; product_check green | yes | "four" changes if CHECKS-1 is taken |

Other rows: `m6read_check_sab_anchors.py` in my git-indexed copy, rc 0: 1864 rows, 1948 anchor sites, all resolve; 117 runner plants apply.
Shards: all nine rows are in tests/ci/cloud_mech_shards.tsv (S4924 shard 6, S4925 shard 33, S4926 shard 34), with estimated weights.

## The design's five items: what catches a regression

| item | plant | result | standing check |
|---|---|---|---|
| 1 key, operand half | `chk_find` ignores `operand` | GREEN (896 and 11) | can wait: operand is always 0. U7c's gate "two filters of one node share an entry (read from the entry list)" is this plant. Without it, U7c would miss it |
| 1 key, owner half | S4414 | red | exists |
| 1 body / polarity | body = the owner; polarity always IN | red (102; 240 FAIL) | exists |
| 2 role | START written | red (S4925) | exists. Deleting the entry-scan test alone is GREEN (`rolecheck_gone`), as expected with no writer; S4925 would then report undetected |
| 3 side by name in `prod_open` | back to two-way (`!= CHK_CONSUMED`) | GREEN, equal today | can wait: U7c lists the plant "`prod_open` left two-way" |
| 3 side dropped | `upcoming` never set | red (148 FAIL) | exists |
| 3 `reach_agree` | `pcrec_nfa_side_reach` ignores the side; side swapped | red: 1 FAIL, the reach line alone (136 of 172); 226 FAIL | exists |
| 4 accessors | not planted (needs several objects) | one calls the other, so they cannot differ today | can wait for U7d, which lists "the accessors' use" |
| 5 advice column | S4924, S4926 | red | exists, less CHECKS-1 |

U7c note, not a finding: `reach_agree` skips a checker whose side is in neither row of `sides[]` in the fold but still counts it in `ra_chk`, and calls `pcrec_look_reach_chars` on its owner. When `CHK_SPAN` lands it needs a row or an explicit refusal there.

## PROBED-AND-HELD

- decline_refusal_check on BASE: 11 PASS, rc 0, so the literals are the old texts, as the header claims.
- product_check on BASE and SUBJECT: output identical line for line except the timings (896 PASS, 106 NOTE).
- Relink control (comment-only edit through my planter): 11 and 896 PASS, so the greens above are not a linking artefact; red plants through the same planter: 5.
- A new row on one line with no case: extracted (10 names against 9), red by the comparison.
- CHECK-19: decline_refusal_check.c adds no script and no section. The [TT-9] audit lists `run_*.sh`/`run_*.py`; its runner run_core_tests.sh is in tests/lib/san_scripts.txt:100, cloud_san_shards.tsv:46 and (as test-core) cloud_test_shards.tsv:55. The neighbouring run_asked_check.c is named by no manifest either, so no list needs a line. Read, not run: the audit itself is inside a suite.

Not run: the core, anchoredmatch and prodemit suites as suites, the mech runner, sanitizer builds of the new check.

## End
CRITIC COMPLETE
