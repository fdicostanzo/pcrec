# Lane engcomp4: report

**THE WIDENED CENSUS FOUND ONE HOME OF THE FORM'S COLUMNS THAT r213 DOES NOT LIST.** It is the VM entry's FINISH asks, a HAND-OFF column home. It is declared by hand in two function-local lists in src/gen/emit_dfa.c: `hand[3]` in `pcrec_cand_finish_vm` and `vmh[]` in `cand_path_selfcheck`. By the r213 manager ruling, this triggers a one-lens aggregation re-check. In the note it is site S37 and proposed row PR-L (conditional).

## Summary

This is revision 3 of the [ENG-COMPOSE] architecture note, docs/design/eng_compose_arch.md.
- Commit 45613a3fd on lane/engcomp. It sits on WIP commits efc69a659, 328f384bd and 44b8fb115.
- T = 537d1af22 (unchanged). decisions.md and plan.md were read at main 2dee6ea3a. Since revision 2, main added a520a93b8 ([ROWCONJ] re-trigger) and 8b4bf4569 (D147 add. 8.1, no consequence).
- The note was written by a fresh architect from review r213 and its "Manager rulings (2026-12-10 18:35)".
- Text only: no code, no algorithm, no schedule.

Checks, all on the worktree:
- `make -s test-plan-lint`: PASS.
- `make -s test-spec-history`: PASS (11 checks).
- Staged commit hook: 52 of 52 passed on every commit.

Records re-run at T or at main by this lane, never copied from critic text:
- every new appendix command (C-7d, C-50..C-55, C-62..C-67);
- D109's addenda, D207, D156, D185 and D208 (1);
- the plan rows [SIZE-ISLANDS], [UCP-LOOKBUDGET], [ENG-ISL-S2], [ISL-PRICE] and [ROWCONJ];
- the roadmap trigger lines;
- register rows 2, 4, 6a, 10, 19, 24-26 and 46;
- "Judgement" (c)/(e).

One critic record did not reproduce. The H-ABI trigger line's blame at T is ae46a0628 (2026-11-01), not a65debe9d (2026-11-06). The conclusion is unchanged: the line predates D207. The note records the difference (C-67).

## Widened census

The appendix regexes were widened on the dimensions r213 named, and on one more that this lane found:
- names `[A-Za-z_]`, uppercase included (r213 AGG-1);
- non-static `const` function-local arrays (C-54b);
- file-scope `const` singleton objects (C-55; revision 2 counted only the 13 `PcrecBuildSite` and 5 `DfaDir`);
- NEW: types of more than one word. `unsigned char` and `unsigned long long` were missed even with uppercase names allowed. This caught `pcrec_ascii_fold`, `start_cls_utf8` and `pf_epoch`, which the r213 critic's own census listed, plus 34 data arrays (C-63).

Population at T is 719 items, up from 517 in revision 2:
- 575 array declaration lines (576 arrays);
- 106 singleton objects;
- 19 `.def` tables;
- 12 `DELEG_SITE` rows;
- 7 `MF_H_*` values.

The 202 new items are each classed in appendix A.4:
- 67 file-scope arrays;
- 47 initialised non-static const local lines. A further 28 uninitialised scratch buffers and 7 struct members matched the regex and were dropped by rule.
- 88 objects.

Cross-check: every file:line in the r213 critic's independent census (495 arrays) is in this census, or in revision 2's appendix by name. Anonymous tables are keyed by a different line in each census.

**Homes of the form's columns among the new items:**
- Named in r213 (the four the brief lists):
  - `TUNE_TABLE[5]`;
  - clskit.c's `ROWS`, `TAB_ROWS` and `DENY_FLAG`, with the cost model `TABLE_COST`, `LEAF` and `PLACE` as WITHIN;
  - `AXIS_DESC[]`;
  - the `mark_prio` probe. It is not a declared object. It is a driver-local optional build.
- Named in r213's AGG-1 list: `SIZE_TERM_LADDER[]` (ORDER + BUDGET), `ISLAND_WHY`/`ISLAND_ANCHOR_WHY`/`ISLAND_PRODUCT_WHY` (OBSERVABLE text) and `ENGINE_NAMES[]` (RESTRICTION input).
- **NOT in r213:** `hand[3]` (emit_dfa.c:15662) and `vmh[]` (emit_dfa.c:12986), the VM entry's FINISH asks. The VM route's asker is not a row of `cand_rows[]`, so its hands are declared twice: once in the path and once in the self-check. This is site S37 and PR-L (SHARED, conditional). The self-check's list is a control, so keeping two lists with that reason is an allowed design outcome (learnings.md §3).
- Also not in r213, but not a form column: `always_built[3]` (emit_dfa.c:12971). It is a second hand list of the `Job` machine set, by route, beside AGG-5's `machines[]`. It is added to S18.

Everything else is outside the form, with its group's reason given in A.4. The groups are text, syntax, presentation, kit-internal, data, encoding, fact derivation, memory, pass order, constants and local data. The `NfaLower` objects are WITHIN, and `lm_ungated` sits in S25.

## Fixes by finding

Every r213 id is covered. The full table, with locations, is in the note under "Revision 3: dispositions by finding".

Census and form homes:
- AGG-1: FIXED and widened further (see above).
- AGG-2: FIXED.
  - clskit is pcrec's own class-matcher kit. It includes only core/internal.h and gen/clskit.h.
  - The §3.4 test crosses no pcrec<->memfn seam. `$_decode` is `PCREC_ENCE_DECODE`, an encoding-seam entry.
  - DQ 4, the Seams emitting-face row, S34, S15, the scan-edge member row (third admission leg) and the §3.4 planned row are restated.
- AGG-3: FIXED. `TUNE_TABLE` is now in BUDGET unit/threshold, in BUDGET lever, in S20, and in the size-term and premul member rows.
- AGG-4: FIXED as outside-with-reason. `applies` is "DELIBERATELY NOT CALLED". S21, S32, OBSERVABLE, unlock 1 and `adopt-shape` are updated.
- AGG-5: FIXED.
  - A probe member row is added. The probe sits inside `revend_build_marked`'s N1 window (C-7d).
  - S18 gains `xprio`, `chkdfa`, `machines[]` and `always_built[]`.
  - The S22 exception is noted, and DQ 5 is updated.
- AGG-6: FIXED per the ruling.
  - PR-D's policy is now columns of `DK_K7` and `DK_LOOK_CELLS`.
  - `mandatory_only` is the existing column (DK_LOOK_CELLS true, DK_AUTO true, DK_K7 false).
  - BUDGET counting sites, unlock 9 and the deletes list are updated.
- AGG-7: PLAN, recorded as unlock 10 (the LEVER's mapping half), with its triggers.

Owner questions and rulings:
- RULING-1: FIXED. A yes to `optional-spend-cap` meets BOTH R-3 shapes. The example is corrected: a declined default-admitted [SEL-1] collapse gives an artifact that is not today's.
- RULING-2: FIXED per the ruling. Each held row's real state is given:
  - [SIZE-ISLANDS] stays UNSCHEDULED (the owner, 2026-12-06).
  - [UCP-LOOKBUDGET] waits behind tagged-dfa-registers.
  - [ENG-ISL-S2] and [ISL-PRICE] go back to their unmet trigger lines.
  - An answer releases a HOLD, not a slot. The same applies to the budget table's timing, which is already met.
- RULING-3: FIXED. D208 (1) is quoted whole, with r213's run at T.
- RULING-4: FIXED. The text now reads "BACKGROUND (ruled; cited, not asked)", and the D208 (3) sentence is marked as a READING.
- RULING-5: FIXED. Both D109 addenda are RELIED ON, with the owner's directions as D109 records them. The U2c-2 revisit trigger is added to the D-row paragraph, and DQ 5 is updated.
- RULING-6: FIXED. D156's trigger is NOT met. The text is corrected in the D-row paragraph, the §3.4 planned row and DQ 3.
- RULING-7: FIXED. D207 is RELIED ON as the reading of H-ABI's stale line, in Rulings, the H-ABI row and the blocks row.
- RULING-8 (DOC): DONE. The RATCHET row states its reading as a reading. The question of the "must fall" clause is left to the owner.

Register:
- REGISTER-1: FIXED. PR-F cites [ROWCONJ]'s on-touch trigger (a520a93b8). "OVERDUE" is withdrawn.
- REGISTER-2: FIXED. Row 19 now includes entries.c:310. Row 46 was looked up.
- REGISTER-3: FIXED.
  - Row 2 adds compound.c:236-238 `a1_attempt_all`. The register cites it at the stale line 210.
  - Row 10's reason is corrected.
  - Rows 4 and 24 now give real reasons. Rows 25 and 26 are done.
- REGISTER-4: part (a) FIXED. Row 6a gains `Ctx.island_route`, and PR-K is proposed for S17's three spellings, with the §3.4 island's build as its event. Part (b) is unlock 10. Part (c) was not ruled FIX-NOW and is not done.
- REGISTER-5: FIXED.
  - A-PLAN: the real trigger line is quoted, and its "any R-n" clause is disposed.
  - H-SITES is quoted whole. The phantom "kit-site area" row is merged into it.
  - H-HEADER has no trigger line.
  - A-KIND and A-REC are added.
  - A-REV's S2 clause is un-elided.
  - Also added: A-FACTS, whose trigger line lists [BREF-SPAN], a planned member.
- REGISTER-6: FIXED by argument. The one-call kit crossing is NOT FINISHED (principle 9), not a noted deviation. Judgement (c) makes a noted deviation a small change, and (e) excludes seam changes from "small". Its correction is A-PLAN's planned remodel.
- REGISTER-7 (DOC): DONE. S4439 is moved to the cells group.

## STATE AT HANDOFF

- Branch lane/engcomp, with the note at 45613a3fd and this report on top. Nothing is merged.
- Nothing was written outside the worktree and /var/tmp/pcrec-pcrec/scratch/engcomp4/.
- No jobs were queued. No validation is owed beyond the doc checks named above, which passed.
- No rulings file is named in the brief.
- **Needs a ruling:** the new HAND-OFF home (S37, PR-L) is outside r213's list, which by the manager's ruling triggers a one-lens aggregation re-check. The manager decides whether to run it, or whether the manager's own diff check suffices.
- **Not settled:**
  - REGISTER-4 (c), S27's 50 `VM_ONLY` rows, was not ruled FIX-NOW.
  - The census is still a floor. Declarations split across lines, or built by macros other than the `.def` X-macros, would be missed. The standing questions section says so.
  - The probe's `-fno-rev-end` reachability was argued from `revend_choose_form`'s gate, not from a run.
- **Owner questions as now worded:**
  - `adopt-shape` (CONFIRM; lean: confirm). It releases HOLDs, not slots.
  - `optional-spend-cap` (lean: no for now). A yes meets both R-3 shapes and amends D206 (1).
  - `vm-guest-under-restriction` (lean: yes, replacement wherever proved, refusal last). The ruled half is background, and the D208 (3) link is marked as a reading.
