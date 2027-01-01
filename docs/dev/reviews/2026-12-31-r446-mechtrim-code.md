# r446 mechtrim-code (code): planted-bug rows run only the groups that catch them

Drafted by the coordinator. RULED by the manager 2026-12-31 18:38, as proposed: FIX-NOW F1 to F10 (F3 the summary line), PLAN F11, F12 and F3's per-row "which arms must be red". Fixes: a08adcee4 and 485d1d7df (lane mechtrimfix). Critic texts and row counts: 2026-12-31-r446-mechtrim-code/.

**Subject.** lane/mechtrim at 030ec0688 against 09b1e2398 (merge-base). Test infrastructure only. Main at the freeze 5a03bb68b, at hand-back 24e0eafbd: documents only between them; trial merge clean, and main has touched none of the subject's scripts or trimmed rows.

**Verdict.** Not ready to land. The runner cannot read a trimmed `compound` arm at all (53 rows ANOMALY), and five trimmed corpus targets catch nothing: one of those rows is now UNDETECTED, four keep a green-looking DETECTED on another arm. An ordinary `make test` is unchanged. The fixes are small; then all 117 rows need one run.

## Lenses
| lens | model | question | why |
|---|---|---|---|
| checks | opus | what state of the runner, a selector or a group gives DETECTED or green without the check's work | new selector, new guards |
| rows | opus | does each trimmed row still go red through the check written for its bug; what when that check moves | 117 hand-made selections |

The coordinator then ran every trimmed row with more than one arm that the critics had not (`row_runs.tsv`), because only there can an empty catch hide.

## Findings
| id | from | kind | what | ruled |
|---|---|---|---|---|
| F1 | CHECKS-1, ROWS-1, coordinator | power lost, today, loud | run_compound_unit.sh prints `test-compound: N group(s) run of ..` before `test-compound: PASS/FAIL`; the runner takes the first `test-compound: ` line, so the count is empty. All 58 rows with compound groups have no compound result: 53 have no other arm and read ANOMALY, 5 rest on another arm | FIX-NOW: read `^test-compound: (PASS\|FAIL)$`, last line; a self-test that sends a selected run's real output through the reader. Tried: the 14 compound rows run with it are DETECTED Fixed: a08adcee4. |
| F2 | ROWS-2, ROWS-3, coordinator | power lost, today | the trimmed corpus target catches nothing. S1175 (`tests/assertions`): `corpus:0fail/14948pass`, UNDETECTED; the catch is elsewhere (tests/revend/stage2_captures.rxt, tests/lookaround/d27/expansions.rxt, tests/atomic_groups/atomic_assert.rxt:168). S3613, S3615, S3643 (one target for three plants) and S264: 0 failures, DETECTED on the static arm alone, so `pcrec_scope_check_closed` and S264's lost matches go unwatched, silently | FIX-NOW: new targets. Measured: S3615 tests/utf8/fold.rxt with axis02_class_boundary.rxt (5), S3643 tests/uprops/size_ladder_prefilter_drop.rxt (38), S3613 tests/utf8/wide_share.rxt (15), S264 rev_end.rxt with multiline.rxt (1, thin: try kreset.rxt too) Fixed: a08adcee4. |
| F3 | ROWS-5 | power lost, today, silent | an arm with 0 failures is never reported while another arm catches; F2's four rows show it. The rule is older, but the arm's target is now a hand-made choice | FIX-NOW: the summary lists each arm that caught nothing. PLAN: a row states which arms must be red Fixed: a08adcee4, 485d1d7df. |
| F4 | CHECKS-2 | power lost, after an edit | a new `if group X` block without an entry in GROUPS_ALL never runs, in `make test` too, and groups_sum.sh passes (its header says it would not) | FIX-NOW: `group` fails for an undeclared name, before the selection test; correct the header Fixed: a08adcee4. |
| F5 | CHECKS-6, ROWS-4 | power lost, after a rename | a missing file in a target LIST is dropped (`file not found`, rc 0). Nothing before a mech run checks a group or file name: VALIDATE_ONLY says FIELDS OK, and the anchor tripwire in `make test` reads neither field | FIX-NOW: the runner's field check requires each file to exist and each group to be in its script's GROUPS_ALL; the tripwire does the same Fixed: a08adcee4. |
| F6 | CHECKS-4 | wrong verdict, after an edit | resource: a selection whose cases are all INCONCLUSIVE counts 1 failure. Load during the plant's arm that is gone at the clean control would read DETECTED. No row selects k67, minfast or vlookbehind today. The section's count was run; the verdict was read from the code | FIX-NOW: then print no count, so the arm is unmeasured Fixed: a08adcee4. |
| F7 | CHECKS-3 | check, today | groups_sum.sh says PASS with `PCREC=/bin/false`: it reads neither exit code nor FAIL lines | FIX-NOW Fixed: a08adcee4. |
| F8 | CHECKS-5 | check, low | an exported RESOURCE_ONLY narrows `make test`, and resource does not say so | FIX-NOW: both recipes set the selector empty; resource's Summary names the selection Fixed: a08adcee4. |
| F9 | ROWS-6, CHECKS-7 | doc | S5342's witness and reach probe name `walk-faults` (group k235), which it does not run and which passes under the plant; S5194 names check_entries.py (B0), not run; S5070 and four siblings say "Section 1f"; `SAB_COMPOUND_ONLY` does not exist | FIX-NOW, words, and S5342's probe Fixed: a08adcee4. |
| F10 | CHECKS-7, ROWS-7 | maintenance | with MECH_FAILS_OUT set the self-test prints `SAB_ID: unbound variable`; no verdict moves | FIX-NOW: the guard the next block has Fixed: a08adcee4. |
| F11 | ROWS-6 | check, older | S194's harness arm cannot fail (dropped expectations shrink the count, 14 pass) | PLAN Ruled PLAN: [SAB-WITNESS-LINE]. |
| F12 | CHECKS | general form | one sourced helper for group selection (list, unknown, undeclared, nothing ran, summary line) in place of a third private spelling. Unlocks trimming other slow arms and sharding a section by group; groups_sum.sh could run groups in a pool, the tight-CPU groups apart | PLAN. Trigger: the next section that wants groups Ruled PLAN: [SAB-WITNESS-LINE]. |

**Acceptance for the fix lane.** All 117 rows through the real runner after F1, and in each the trimmed arm itself has a failure count above 0. A DETECTED alone does not show it (F2). At this commit the runner can have scored no compound arm, so earlier evidence for those rows came from another route.

## The four promises
1. No DETECTED for another reason: not broken for unknown groups or a dead dependency (clean-tree control). Open only through F6.
2. No row loses its power: broken, F1, F2, F3.
3. Ordinary `make test` unchanged: holds by a static diff of both scripts; the whole scripts were not run on both sides. F8 is the inherited variable.
4. A renamed, emptied or misplaced group is not silent: a renamed group is loud only when mech runs the row; F4 and F5 are silent.

A check moved to another group: a single-arm row reads UNDETECTED at the next mech run, which is loud. A row with several groups or arms can stay DETECTED (S3987 selects k175 and shell).

## Probed and held
- Guard names equal GROUPS_ALL, 14 of 14 and 18 of 18; no function or variable set in one group is needed by another.
- An unknown group (S5217 with `resource:nosuch`): the clean tree is red too, ANOMALY. A check outside every group: groups_sum.sh fails.
- With F1's fix, trimmed arm above 0: compound S892 S894 S896 S1189 S1190 S1292 S3984 S3986 S5212 S5213 S5342 S5472 S5473 S5479.
- Corpus arm above 0: S66 S196 S219 S1152 S1153 S1154 S1157 S1158 S1161 S1172 S1174 S1176 S1193 S1196 S1915 S1916 S1917 S4402 S4711 S4712 S4713 S4715 S4935 S4937.
- Resource: S4901, S5070 and S5180 with a count; S193, S421, S422 red on their own defect's FAIL lines (the row's other arms ran past the cap).
- S5212, S5213, S196 and S5180 were run on the trimmed arm alone.

## Not covered
- 63 rows were not run: 42 with compound and 21 with resource as only arm. An empty catch there is loud. S3985 and S3987 ran only before the fix; their logs show the right FAIL lines.
- S3856: core catches it; its alloc group ran past our 300 s cap, so that arm is unread.
- rxtsource is red on this round's CLEAN tree (`run.sh --dump failed`), so S194 read ANOMALY here. Cause not traced; the lane did not touch that arm.
- groups_sum.sh was not run on the real scripts.

## By id
CHECKS-1 F1, 2 F4, 3 F7, 4 F6, 5 F8, 6 F5, 7 F9 and F10. ROWS-1 F1, 2 and 3 F2, 4 F5, 5 F3, 6 F9 and F11, 7 F10. S1175: coordinator.

## Patterns for the suite
None: no pattern was found wrong.

## Lessons
- Narrowing what a row runs is proved by the count of the NARROWED arm, never by the row's verdict.
- A new output line under a prefix that a reader greps is a change to that reader.
- One selection given to a family of rows needs one run per row.

## Process changes, accepted
1. Narrowed rows: run every multi-arm row and read the narrowed arm's count (setup_code.md SC-63).
2. The kit's cap wrapper is `scripts/watchdog`, never `timeout` (SC-45).
