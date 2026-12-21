# rowpass: true state of the started/ready plan rows and the old worktrees (2026-12-21)

## Summary

- Rows: 26 started + 4 ready (premise holds). Proposed: ACTIVE 4, FINISH 6, CLOSE 1, CLOSE + SPLIT 8, PARK 11.
- plan.md edits made: status/next/ready/trigger text of 11 rows, only where landed commits prove it stale. No STATE tag changed, no row moved.
- Worktrees: 87 assessed (97 kept by the wtprune dry run, minus the 10 excluded). Nothing was deleted, pruned or moved.
- `scripts/wtprune --apply --force NAME` removes a worktree but NOT its branch, so committed work survives. It saves `git diff HEAD` and the NAMES of untracked files only: unique untracked content must be copied out first (flagged COPY FIRST).
- Facts were collected by script (scratch `collect.py`, `wt2.py`, `added.py` under the lane scratch dir).

## Started rows

"Edited" = this lane changed the row text.

| row | landed | left / waits on | disposition |
|---|---|---|---|
| [CHECKERS] | U1-U3 and the lookaround default flip (0ee804f35). Edited next | U4+ to U7 (intersection, `&`); U4 needs re-sizing | ACTIVE (first priority, D212 add. 1) |
| [FLIP-LOSSES] | units 2 and 3 (kit R-55: f4fa224e6, LC-1a/1b) | unit 4 is built and reviewed on lane/unit4 to lane/u4tri3, not on main; retime job queued for 12-22 01:00; owner `filter-loss`, `filter-positions` | ACTIVE |
| [UTF8-RATE] | census and six analysis tables (d3746e4c4). Edited next | bench run of the tables: window granted 12-17 (I-194); I found no result in pcrec or in pcrec-bench outbox/journal/log. Ask the bench | ACTIVE (waits on bench) |
| [CLASS-RUN-SKIP] | kit request R-54 filed (2d552809d); kit spans U1 built on lane/memfn-spans, not on main | kit U1 review and Linux legs; pcrec half not started and has no build go | ACTIVE (kit side) |
| [REQ-PAST-LAST] | f6365477c (abi 105); re-measure 1acc4dbb1 says LOSS STILL SHOWN | RECORD CONTRADICTS ITSELF: the row still queues the dense-hit remedy; its body file has owner 2026-11-22 "dense-not-target: close ... CLOSED ... Nothing is built", which may cover only the block size N | CLOSE, after owner question 1 |
| [DFA-MIN-FAST] | 8abd4fb73; the owed cloud verdicts are met through bcff1cb19. Edited | 9 not-started child rows | CLOSE + SPLIT (promote children) |
| [VLOOKBEHIND] | stage 2 bcff1cb19; vlbtidy 37690da08. Edited next | children VLB-*; K168-K171 live in known_issues; K169 is "owned here" and needs a home | CLOSE + SPLIT |
| [RUN-POS-SET] | stages 1, 2p, 2b (f77ed1130), stage 3 + kit Part D (9cecc3caa) | 2a census, 3m, post-S2 measurement set: none started | CLOSE + SPLIT (one not-started row for those three) |
| [REQ-EMPTYCAT] | R1 f7eb10528; L1 e653378fc; L2 9bbe34428; L3. Edited | only triggered notes (all-empty alternation; K50 rate tie; emit_sweep drops `#` patterns) | CLOSE + SPLIT (file the notes) |
| [LANDWALK] | stage 1 dc6a40dfb. Edited: removed a build-go trigger already satisfied | 9 child rows (LANDWALK-*, SEL-WORLD) | CLOSE + SPLIT |
| [GROWTH-SWEEP] | runner + cloud kind aa75d837e. Edited | K148, K150, K151, K154, K158, each already has its own row | CLOSE + SPLIT (already split) |
| [CLOUD-SUITE] | kinds table and shards (2e972fcd6 and earlier), in daily use. Edited | the requirements list was not audited item by item | CLOSE + SPLIT, after a short requirement check |
| [KIT-ARCH-STEP] | stages 1-2; stage 3 is a standing rule in the kit skill | 11 ARV child rows | CLOSE + SPLIT (or STATE:ongoing) |
| [REQ-LOOKAROUND] | L1, L2, L3 (9bbe34428) | file three notes: OPT-HYB-RESEED-LANDMARK (exists nowhere but this row), the L3-BOUNDED-RUN-REFINE cell note, r144 FIXES-3; then close and keep the L3 children | FINISH (under 1 h admin) |
| [COVER-CAP] | stage 2 + span forms 77edff7ae (abi 109) | cover_cap.md section 11.4 part B timing sets the width (still 32; lane/covcap64 holds the 64 change); children | FINISH (one night window) |
| [U3-REBENCH] | window b159win ran, bench O-128/I-190; interleaved end-alt-z-lb arm RAN (x1.123) | decide: name that cell as it stands or bisect; re-read r232 F21(b)/F22 against O-128; the row text predates this and was not edited (no commit proves it) | FINISH (small: a read and a ruling) |
| [ARCH-STEP] | A1-A6, D200 (4241a9cf7) | the A6 blinded retro test; the body file records owner words on speed-gate and new-rules, so "open with the owner" looks stale | FINISH (one blinded lane) |
| [DOC-INDEX] | T1, 1.0, T1b (39da816d7) | T2: fold plan_lint into doc_lint; CITE-FORMS child | FINISH (one medium lane) |
| [DESIGN-DIRS] | batch B1 (8688d7872). Edited | B2-B4; code-mode design is on lane/movecode, unmerged | PARK: trigger = the next design round for the code move |
| [KIT-NEONV] | N0-N4 (08e8d2b4d, 53dd22467). Edited | C6-N timing and the Mac bench run (owner picks the day) | PARK: trigger = Mac bench day |
| [KIT-CLASSJUMP] | design rev on lane/memfn-classjump (not on main) | rev 3, queued by the kit behind R-54 | PARK: trigger = R-54 delivered |
| [UCP] | U0-U3 (9d2bb0011) | U4 parked by owner 2026-11-11 | PARK: trigger = a bench cell with Unicode `\b` losing |
| [DD-11.5] | part 1 overtaken (fff636eda); part (b) is CTX-FACTS-NEG | part (a) review only; no build go | PARK: trigger = build go or CTX-table work |
| [DATA-PLAN] | unit A (6c9342003) | unit B: measure the small class form on the utf8 bench | PARK: trigger = that measurement |
| [FEAT-FAMILIES] | design and the match-start-reset split (7ed856dde) | the family names are NOT built: enabled.c has `std1` only | PARK: trigger = owner build go after the close-out |
| [ENG-TDFA] | U1 7f3f7f591, U2 0fc9a6b73, U3 9d3f6fb0b | U4, needs re-sizing (bench O-129 is its input) | PARK: trigger = CHECKERS reaching U7 (D212 add. 1) |

## Ready rows

| row | landed | left / waits on | disposition |
|---|---|---|---|
| [VAR] | pattern half 809aab12; gate M4-SUBST 9ae59f5d4 | M9, variables in the replacement; a new feature start | PARK: trigger = close-out freeze lifts |
| [INLINE-C] | stages 0-3 (b156d8f18) | stage 4 (census brief first), stage 5 | PARK: trigger = close-out freeze lifts |
| [ANCH-AT] | filed only (adb2d44b7) | the AT choice row: a new optimization, held by D212 add. 1 | PARK: trigger = the hold lifts |
| [LINT-FRAME] | nothing built; its blockers K146, K147 landed. Edited ready line | one `make lint` row (frame ceiling per call-graph cycle); it is a check, not a feature | FINISH (one small lane) |

## Worktrees

87 worktrees. Commands are proposals, none was run. Run from the main tree.

| worktree | state | note | command |
|---|---|---|---|
| ucgate | on main | only report, deliver or history-index text differs | `scripts/wtprune --apply --force ucgate` |
| r39gate | on main | only report, deliver or history-index text differs | `scripts/wtprune --apply --force r39gate` |
| qtri1120 | on main | only report, deliver or history-index text differs | `scripts/wtprune --apply --force qtri1120` |
| trailgen | on main | only report, deliver or history-index text differs | `scripts/wtprune --apply --force trailgen` |
| engcomp | on main | only report, deliver or history-index text differs | `scripts/wtprune --apply --force engcomp` |
| l3build | on main | only report, deliver or history-index text differs | `scripts/wtprune --apply --force l3build` |
| reqpast | superseded | landed via lane/rpport (f6365477c) | `scripts/wtprune --apply --force reqpast` |
| undetfix | superseded | S-U6 flipped by mechtri3 (fff73f129) | `scripts/wtprune --apply --force undetfix` |
| k177fix2 | superseded | population pins, re-pinned since | `scripts/wtprune --apply --force k177fix2` |
| mechtri | superseded | main has a later report at the same path | `scripts/wtprune --apply --force mechtri` |
| mechtri2 | superseded | main has a later report at the same path | `scripts/wtprune --apply --force mechtri2` |
| u3mech | on main | dirty: a deliver or rulings file only | `scripts/wtprune --apply --force u3mech` |
| mscomp2 | on main | dirty: a deliver or rulings file only | `scripts/wtprune --apply --force mscomp2` |
| crit-u3s2 | on main | dirty: a tracked report deleted in the tree; nothing to keep | `scripts/wtprune --apply --force crit-u3s2` |
| crit-u3s3 | on main | dirty: a tracked report deleted in the tree; nothing to keep | `scripts/wtprune --apply --force crit-u3s3` |
| l1feat | on main | dirty: deliver file edit only | `scripts/wtprune --apply --force l1feat` |
| arfresh | on main | dirty: one EMPTY untracked src/core/axes.c | `scripts/wtprune --apply --force arfresh` |
| wsc1 | superseded | merged e1230c88d; uncommitted: size log, a WIP report/journal/test-script text | `scripts/wtprune --apply --force wsc1` |
| fdb2drop | superseded | uncommitted: an unlanded experiment deleting the reach counter (S1080/81/84, run_arm_reach.sh); main keeps them; fdb2 landed | `scripts/wtprune --apply --force fdb2drop` |
| k178fix | superseded | uncommitted: old population pins; K178 landed and was re-pinned | `scripts/wtprune --apply --force k178fix` |
| mptime | on main | uncommitted: sabotage-matrix edit whose added lines are all on main | `scripts/wtprune --apply --force mptime` |
| wingame2 | on main | an unfinished merge left in the tree (conflict markers); branch tip merged f9250a4e4 | `scripts/wtprune --apply --force wingame2` |
| vlbland | on main | dirty: a deliver file edit only | `scripts/wtprune --apply --force vlbland` |
| pinfix | on main | dirty: a deliver file edit only | `scripts/wtprune --apply --force pinfix` |
| engcompose4 | superseded | uncommitted revision-4 draft header of eng_compose_arch.md; owner ruled no rev 4 (rev4-or-capture (a)) | `scripts/wtprune --apply --force engcompose4` |
| r28 | UNIQUE (untracked) | COPY FIRST: an untracked box-job script (e8min also e8min_rulings.md). e8min and r28 tips are on main; findbench commits are not | `scripts/wtprune --apply --force r28` |
| e8min | UNIQUE (untracked) | COPY FIRST: an untracked box-job script (e8min also e8min_rulings.md). e8min and r28 tips are on main; findbench commits are not | `scripts/wtprune --apply --force e8min` |
| findbench | UNIQUE (untracked) | COPY FIRST: an untracked box-job script (e8min also e8min_rulings.md). e8min and r28 tips are on main; findbench commits are not | `scripts/wtprune --apply --force findbench` |
| vb-9950aa672 | UNIQUE (untracked) | COPY FIRST only if the kit wants `vbisect-job` (a 577-kit-vbisect script) | `scripts/wtprune --apply --force vb-9950aa672` |
| growleak | UNIQUE (untracked) | COPY FIRST: the lane report is uncommitted and not on main (K155 evidence); detached HEAD, so commit it on main, not there | `scripts/wtprune --apply --force growleak` |
| growtri | UNIQUE (untracked) | COPY FIRST: the lane report is uncommitted and not on main (K155 evidence); detached HEAD, so commit it on main, not there | `scripts/wtprune --apply --force growtri` |
| predref | UNIQUE (uncommitted) | about 48 added lines in predicates core.md, library.md, predref_model.py, not on main or lane/pred-rev28. The predicate manager claimed it as theirs: do not touch until they say | ask the predicate manager, then `scripts/wtprune --apply --force predref` |
| streamdes | UNIQUE | streaming design and evidence not on main; untracked census.tsv (593 KB) COPY FIRST or regenerate | `scripts/wtprune --apply --force streamdes` |
| tdfadesign | UNIQUE (WIP) | pre-ruling TDFA design; main has tdfa_arch.md instead. Uncommitted 103-line edit to tag_census.py is in the saved diff | `scripts/wtprune --apply --force tdfadesign` |
| bakeoff | UNIQUE | pricing bake-off design rev 0-2 and checker; pricing is deferred | `scripts/wtprune --apply --force bakeoff` |
| p10build | UNIQUE | opt-in -fdeferred-req-check build (bit 58), never landed | `scripts/wtprune --apply --force p10build` |
| p4entry | UNIQUE | entry-jump build, delivered and never landed (no trace in src/) | `scripts/wtprune --apply --force p4entry` |
| covcap64 | UNIQUE (held) | width 32 to 64, waits for COVER-CAP part B; keep until that timing | keep |
| cjl0out | UNIQUE (live) | class-jump design and L0 data; also on origin/lane/memfn-classjump | `scripts/wtprune --apply --force cjl0out` |
| classjump | duplicate of cjl0out | detached; its commits are all inside cjl0out / origin/lane/memfn-classjump | `scripts/wtprune --apply --force classjump` |
| movecode | UNIQUE (live) | code-move design after r221; wanted by DESIGN-DIRS | `scripts/wtprune --apply --force movecode` |
| k182rows | UNIQUE | tests/offsetskip/k182_class.rxt and generator never landed: D203 add. 1 bug rows. Consider landing before removing | `scripts/wtprune --apply --force k182rows` |
| qsplit | UNIQUE | scripts/qshard and shard combiners, never landed | `scripts/wtprune --apply --force qsplit` |
| t588 | UNIQUE | job-588 timing scripts, staged, never queued | `scripts/wtprune --apply --force t588` |
| memfn-r17 | mostly on main | 539 files, 421 blobs on main; kit docs synced (2514f8074); some kit source/test files of R-17 are not on main. Kit decides | `scripts/wtprune --apply --force memfn-r17` |
| bcfix | UNIQUE (evidence) | lane reports, measurement scripts and data not on main | `scripts/wtprune --apply --force bcfix` |
| rampchunk | UNIQUE (evidence) | lane reports, measurement scripts and data not on main | `scripts/wtprune --apply --force rampchunk` |
| rampfix | UNIQUE (evidence) | lane reports, measurement scripts and data not on main | `scripts/wtprune --apply --force rampfix` |
| rq4prep | UNIQUE (evidence) | lane reports, measurement scripts and data not on main | `scripts/wtprune --apply --force rq4prep` |
| spancensus | UNIQUE (evidence) | lane reports, measurement scripts and data not on main | `scripts/wtprune --apply --force spancensus` |
| spancensus2 | UNIQUE (evidence) | lane reports, measurement scripts and data not on main | `scripts/wtprune --apply --force spancensus2` |
| nightprep | UNIQUE (evidence) | lane reports, measurement scripts and data not on main | `scripts/wtprune --apply --force nightprep` |
| u3enc | UNIQUE (evidence) | lane reports, measurement scripts and data not on main | `scripts/wtprune --apply --force u3enc` |
| mfcal | UNIQUE (small) | report and/or a slot/run.py variant not on main | `scripts/wtprune --apply --force mfcal` |
| mfind | UNIQUE (small) | report and/or a slot/run.py variant not on main | `scripts/wtprune --apply --force mfind` |
| gatebudget | UNIQUE (small) | report and/or a slot/run.py variant not on main | `scripts/wtprune --apply --force gatebudget` |
| bcq | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force bcq` |
| citri1111 | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force citri1111` |
| closurv | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force closurv` |
| cloudpop | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force cloudpop` |
| cofix | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force cofix` |
| covs2tri | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force covs2tri` |
| epcard | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force epcard` |
| f4tri | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force f4tri` |
| g2tri | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force g2tri` |
| k177tri | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force k177tri` |
| k178tri2 | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force k178tri2` |
| k178tri3 | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force k178tri3` |
| l1axtri | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force l1axtri` |
| l1cltri | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force l1cltri` |
| l3tri5 | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force l3tri5` |
| l3ttri | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force l3ttri` |
| lc1btri | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force lc1btri` |
| pflost | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force pflost` |
| r30scope | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force r30scope` |
| rectri | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force rectri` |
| s1owed | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force s1owed` |
| s3tri | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force s3tri` |
| santri | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force santri` |
| smpdec | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force smpdec` |
| splitstudy | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force splitstudy` |
| tgctri2 | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force tgctri2` |
| u2stacktri | report only | only the lane report/deliver (cloudpop: also a mech shard table) is off main; it stays on the branch | `scripts/wtprune --apply --force u2stacktri` |
| bsu3 | on main | pinned in worktrees/.wtprune.keep; dirty: size log and deliver files | remove the name from .wtprune.keep, then `scripts/wtprune --apply --force bsu3` |
| bsu3fix | on main | pinned in worktrees/.wtprune.keep; dirty: size log and deliver files | remove the name from .wtprune.keep, then `scripts/wtprune --apply --force bsu3fix` |
| memfn-r27 | on main | dirty: r27_rulings.md (kit ruling note) | `scripts/wtprune --apply --force memfn-r27` |
| memfn-slot/b3b/reach/wt | on main | nested, detached, clean | `scripts/wtprune --apply --force memfn-slot/b3b/reach/wt` |

Not worktrees: the 17 UNMANAGED directories in the dry run (the `*-cell` copies, memfn-slot, streamcrit1-scratch) were not assessed; `scripts/wtprune --apply --dir NAME` removes one. Branch cleanup afterwards is `scripts/branchprune` (dry run first; `--archive` for unmerged, `--kit` for memfn-*).

## Owner questions

1. Dense-hit fix ([REQ-PAST-LAST]): when you said "dense-not-target: close" on 11-22, did you close the whole queued fix, or only the choice of a block size? If the whole fix, the row can close.
2. Some rows are finished but still hold unstarted follow-up items under them. May we close the parent and let each follow-up stand as its own item?
3. Finished work that never reached main (pricing bake-off, streaming design, deferred run check, entry jump, 64-byte window): keep them only as archived branches, or should any design document be landed?
4. The kit's architecture step is now a standing rule. May its row become "ongoing" with a review date, or close?

## Checks

- `make -s test-plan-lint`:
    plan_lint: 507 rows parsed, 0 violations
    checks passed: 2
    checks failed: 0
- `make test-doc-lint`:
    rc=0
    pred_doc_lint: checks passed 168, failed 0
    pred_doc_lint: checks passed 13374, failed 0
    summary_lint: checks passed 205, failed 0; drift 4 summaries, 0 fresh expired
    checks passed: 20
    checks failed: 0
- `python3 -I scripts/summary_lint.py --drift`: the plan edits drifted captures_tdfa, checkers_lookaround, pred_mapping and search_kit; each cited passage was re-read, is still true, and `verified:` was bumped. On main, pred_mapping also drifts on docs/dev/pred/from_main.md (commit 1b6dc65ca, after this branch was cut): not this lane's, and it will still show after the merge.

## STATE AT HANDOFF

OWED: none
STATE: delivered; nothing running. Branch lane/rowpass (plan.md text edits + this report). Rulings file: empty at every read, no entry applied. No build, no suite beyond the two lint checks, nothing deleted.
