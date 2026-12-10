# engcomp2 report: [ENG-COMPOSE] architecture note, REVISION 1 (review r210)

## Summary

Lane engcomp2 (opus) is a FRESH pcrec-architect. It revised docs/design/eng_compose_arch.md on lane/engcomp per review r210 (docs/dev/reviews/2026-12-10-r210-engcomp.md, NOT READY) and its manager rulings. T is unchanged (537d1af225d0b47a469b893ac2d296ba5c020960). D204 addendum 1 was read at main c4340a267. The note's header carries REVISION 1, and a by-finding disposition table covers every r210 id: A1-A6, B1-B8, C1-C2, D1-D7, E1-E4, and NOTED. Every record a finding cites was re-run or re-read at T. This includes the sabotage anchors: the round's anchor_map.py was re-run over the round's T export, which was checked blob-equal to T on the five touched files.

What changed in shape:
- **No remodel lands first.** RM-1..RM-4 became register rows, each with its carrying event: PR-C, PR-D, PR-H/PR-I, and row 19. tagged-dfa-registers is gated on none of them.
- **The general form is restated in D185's frame.** Stretches are admitted by rows and the engine is derived; host/guest is kept only as a reading of today's code. Four columns widen first (in-place vs retry decline, charged vs exempt budget, conjunct-list admission, `PcrecAdvance`/compound hand-off types). Unlocks u-a..u-f are added.
- **Existing families are added to the site map.** New sites S22-S29: build-site/DECLINE frame, `look_cells`, the kit's `DELEG_SITE` ADVANCE family, the three conjunct tables, the compound's typing, the registry's `VM_ONLY` rows, `iter_retry_rows[]`, and the existing restriction readers.
- **Register rows.** PR-A is withdrawn; PR-B is kept. PR-C..PR-J are proposed, and PR-F and PR-G point at the existing plan rows [ROWCONJ] and [DEC-RUNG].
- **Owner questions reshaped.** `one-attempt-budget` became `optional-spend-cap`, a form R-3/D206 did not decline. `vm-guest-under-restriction` is no longer asked: its refusal half is already ruled, and its remedy half is carried into size-policy and captures-in-DFA. `adopt-shape` is a CONFIRM in D185's frame and names A-VERDICT's open frame.

For the manager (drift and overdue items found, not acted on):
1. [ROWCONJ]'s trigger ("the stage-1 build of [LANDWALK], which writes the fourth member") fired at `lmwalk_conj[]`, but the row is still not-started.
2. The roadmap's area-table line for H-LADDER ("name the owner, declare the append shape") is stale: its section already writes the owner and the interim shape.
3. Register row 19's `pflw_walk` line has drifted. Row 3's `prefilter_decision` line has drifted.
4. owner.md was read from the main tree's working copy; `git show main:docs/dev/owner.md` fails, so the file is not committed at main.

## Fixes by finding

| review item | critic ids | fix (section of the note) |
|---|---|---|
| A1 | FIRSTUNIT-1, -2, -3; RULING-3; AGG-3, -4 | RM-1 becomes PR-C: one outcome column with `PcrecBuildSite.next`, on u8's trigger. Checks by anchor location. H-LADDER's owner step is dropped as already written (Register; Remodels) |
| A2 | FIRSTUNIT-4, -5, -10; AGG-5; SITEMAP-2; RULING-11; REGISTER-8 | RM-2 becomes PR-D, covering both counts and every writer and reader: restores, memo key and replay, frame.c, tests. The type and accessor go at the base tier, `ctx-owner` is cited, and row 20's wrappers are named. S9 states the three policies (Site map S9, S23; PR-D) |
| A3 | FIRSTUNIT-6, -7, -8; REGISTER-1, -5 | RM-3 is split into PR-H (islands; feasible only if `vm_plan`'s verdict leaves the emitter; one reading is a mover) and PR-I (hand-off; writer A OR writer B plus the kit's ASSIGN; trace positions kept). The capwit ladder and three trace suites are named. Row 30 is NOT CARRIED (event A-POSDOM). The H-FLAGS conflict is design question 6 |
| A4 | FIRSTUNIT-9; REGISTER-2 | Row 19 has true binders S421/S259/S623/S624 and its unplanted policy is named. `dfa_select`, `pcrec_revend_form` and `iter_retry_rows` ride their files. The drift sentence is corrected |
| A5 | RULING-3; FIRSTUNIT-2 | "Remodels that land first: NONE", with a table of carrying events. tagged-dfa-registers is not gated |
| A6 | FIRSTUNIT-11; RULING-12 | The FORM line adds no table. Rows are shape-neutral. P-76 and lockstep-or-lazy go to design question 8 |
| B1 | AGG-1; SITEMAP-8 | Kit ADVANCE members and S24; PR-A withdrawn; [PRIME-SPAN] as a `DELEG_SITE` row; vocabulary split |
| B2 | AGG-2 | S25 and PR-F, which points at [ROWCONJ] (its trigger is overdue) |
| B3 | AGG-3 | S22. FALLBACK is in place or by retry, joined in PR-C |
| B4 | AGG-4; REGISTER-6; SITEMAP-1 | S6 re-classed ROW + CHAIN->TABLE (six chains). Size-term ladder and unroll-rescue are members. `fit_attempt_bound` is the derived source |
| B5 | AGG-6 | Product member row: three admission legs, two observables. S1/S3 re-classed |
| B6 | AGG-7 | S26 and PR-J |
| B7 | SITEMAP-4..7, -10; AGG-9, -10 | `decline_rows[]` = 10 (C-6b); char-step readers (C-30: 42 lines in 8 files); `VM_ONLY` 50 (C-36); island helpers 13 more declines (C-31); harness levers (S20); `iter_retry_rows[]` (S28) |
| B8 | AGG-11 | General form restated with four widenings; unlocks u-a..u-f |
| C1 | AGG-8; SITEMAP-3 | S29 is CHAIN->TABLE over the existing readers, with PR-E. The predicate front end is a second writer of an existing input. C-26 now greps "restriction" |
| C2 | RULING-10 | The Seams table names what crosses and whether it round-trips (per-node verdicts, the arrival + `FitSets`, plan-time hand-off half, `mf_sink` C text) |
| D1 | RULING-1; FIRSTUNIT-10 | `optional-spend-cap`, citing R-3 and D206 |
| D2 | RULING-2 | D124/D185 relied on. Design question 2 restated. A-VERDICT is named |
| D3 | RULING-8 | tagged-dfa-registers covered on LOCATE (D156 addendum 3, `landing` in place) and on FINISH. Captures-in-DFA carried |
| D4 | RULING-6, -7 | D129, D134 addendum 1 and D46 cited. Lever "none" cells are each a control or a D46 gap |
| D5 | RULING-9 | Refusal half cites vm-scope, vm-switch-in-set-one and §10.3. Remedy half folded into size-policy and captures-in-DFA |
| D6 | RULING-4, -5 | [PRIME-SPAN] owner words vs the manager's reading; `filed:`/"Held until" replace the T-only text; the [SIZE-ISLANDS] case is fixed |
| D7 | RULING-13 | Header and the blocks table read as "what each block needs" |
| E1 | REGISTER-3 | PR-G ([DEC-RUNG]) and PR-C |
| E2 | REGISTER-4 | PR-A withdrawn; §3.4 at the NFA builder (S17, design question 4) |
| E3 | REGISTER-7 | Sub-table of areas: A-SEAM, A-SKIP, A-POSDOM, A-READS, the kit-site area; sibling triggers disposed; A-ISL HOLD honoured |
| E4 | REGISTER-8, -9; SITEMAP-9 | Rows 1, 3, 8, 15, 20 and 6c facts 3-6 reasoned. K177 evidence is now f4aeae23c / 37f47e4aa (C-40) |

## STATE AT HANDOFF

- Branch lane/engcomp. The note is committed at 1467fd3be (docs/design/eng_compose_arch.md, REVISION 1). This report is committed after it.
- T = 537d1af225d0b47a469b893ac2d296ba5c020960. Requirements were read at T, plus main c4340a267 for the [ENG-COMPOSE] row and D204 addendum 1.
- Rulings file docs/dev/lanes/engcomp2_rulings.md was re-read before the commit and before this report: empty, no entry applied.
- Validation: doc-only. The pre-commit staged spec checks passed (52/0) after one false cite was reworded (the registry row named beside site S27 read as a numbered citation of the registry spec). No build, no make, no box use. Scratch is /var/tmp/pcrec-pcrec/scratch/engcomp2/ (copies of decisions, checkers.md, roadmap, the register, the block map, and the anchor-map re-run anchors_rerun.tsv). The manager may clean it.
- Owed: nothing from this lane. Next comes the second architecture critic round (the manager's). The owner questions are asked only after that round.
