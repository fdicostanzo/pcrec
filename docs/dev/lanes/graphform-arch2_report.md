# Lane graphform-arch2 (opus): report

## STATE AT HANDOFF

- STATE: done. The note `docs/design/graph_form_arch.md` is revised to rev 1 ("DRAFT rev 1 (lane graphform-arch2), for a light re-check") and committed on lane/graphform-arch2.
- TREE T = f90cb23b7 (the lane branch head at start: main through 15b2e04aa (r120 filed) and 262406950 (r121 merged)). `git diff --stat 4af8b6a77 f90cb23b7 -- src cli lib memfn/src` is empty: no code moved since rev 0's T, so every `src/` line the reviews cite holds; all were re-run at T anyway (scratch script `$PCREC_TMPDIR/scratch/graphform-arch2/cmds.sh` and `probes.sh`, outputs `cmds.out`, `probes.out`; never committed).
- Build: `timeout 900 nice make -j4` in the worktree at T, rc 0 (log `$PCREC_TMPDIR/scratch/graphform-arch2/build.log`); `build/pcrec` from it is the only binary the note's "today" lines use.
- Rulings file: `docs/dev/lanes/graphform-arch2_rulings.md` empty at launch and at every re-read (before each commit and this report). Last R-n applied: none.
- Doc checks: `timeout 300 make -s test-doc-lint` checks passed 18, failed 0; `timeout 300 make -s test-plan-lint` checks passed 2, failed 0.
- owed: none.
- Premise test: `git log --oneline -1 -- docs/dev/reviews/2026-11-30-r120-graph_form.md` printed 15b2e04aa; `grep -c 'Manager rulings'` printed 1.

## FINDINGS APPLIED

r120 (as ruled 2026-12-01; every cited record re-run or re-read at T before it was written in):
- F1: APPLIED. RM-2 is now PR-2 (register row); its SHAPE states the window (after `pcrec_parse`'s resolution, before callout_sites :2914 / altcls :2916 / discharge :2932), what it lacks there (call graph :2951, linked-call widths), the engine move at "after the call graph" (re-run at T: `(?>a+)(?=b)` dfa; vm under `-fno-poss-ctx-follow` and `-fno-atomic-discharge`), the extra unit a later position needs, "before select_engine" (K110), the per-pass AGREE/DIFFER/SUSPECTED list; S18 corrected (postresolve runs after selection, not the home); S35 added (C-32).
- F2: APPLIED as ruled. "Remodels that land first" is EMPTY; RM-1 -> PR-1 riding [DFA-MIN-FAST] after its step (1) census; RM-2 -> PR-2 with trigger "the first lowering row that reads a post-resolution fact"; complete/complement/product listed as feature pieces; the automaton type, Hopcroft (cited to [AUTOMATON-KIT]), pruning-off determinization, the A&B width/required-run rules and the place-walk moved to "What the design step must decide" as options; R3 re-graded REFUTED as stated.
- F3: APPLIED in PR-1/PR-2's gate and check columns: gate = `scripts/emit_sweep.py` REF = base plus test-axes (identity scripts are reruns); S3599 the one minimize.c anchor, S3595 via SAB_REACH_POP which the anchor tool does not read (C-58: 0 REACH mentions; REACH_ONLY=1 run named); 0 mech rows in either refinement loop; the two path readers (scratch_builder_check.py, run_resource_tests.sh, grep at T); hazards = partial transition function (-1 signature, minimize.c:47) and resolved view columns (END omitted, :82), first-occurrence renumbering already canonical (:185/:192); PR-2's 7 `pcrec_laport_group` rows (S1668/S1669 stale) and the 3 ctxnode rows (C-53).
- F4: APPLIED. S6 WIDENs its action column and evidence type, chosen row recorded on the node (C-36, C-59); S7 CHAIN->TABLE retiring the `CALL_SPLICE` hand test (C-34); S14 ROW (erase as a row column; `pcrec_ast_row` keeps two branches, C-35); S8 lowers by the recorded row; the seam table names the overflow -> re-lowering back-flow.
- F5: APPLIED. S13 names the 6-field x-set and the swap (C-37), machine table per lowering variant; S26 SHARED; S21 lists all nine rungs (C-22), H-LADDER and row 6c with verdicts; add. 4's question in the design step. The KINDS OF ROW doc fix is already on main (architecture.md at T lists 6c).
- F6: APPLIED. Placing table and S26 say "`$`/`\Z` built; E2 RULED, designed, NOT built" (re-run at T: `bar(?=baz)`, `item(?= done)`, `foo(?=\d{1,3})`, `a\d+(?=px)` vm; `foo(?=(bar))` vm on its capture); add. 1's capture clause in the general form's limits; new owner question e2-placement with TODAY, a (hand-worked, marked) example, a leaning and D164 add. 1-4 / endmark.md §6 E2.
- F7: APPLIED. General form = truth function over checker-row verdicts (ctxfn.def the width-1 two-checker instance, C-47; `&`/difference/XOR the exact-span case); "A_CTX stays the context home; width-1 product rows lower into it or are proved byte-identical"; the A_CTX deletion unlock withdrawn; [CLASS-SETOPS] a parse-time caller of `PcrecCpSet`; D168 + add. 1, 3 cited (re-read at T).
- F8: APPLIED. New site rows S27 island, S28 `u.ctx.written`, S29 `A_VAR`, S30 compound parts, S31 case-mark origin + `u.bref.caseless`, S34 D168's producer; S10 lists the four refiners; S17 names `CALL_SPLICE` and the tree-copy hazard; S16 re-classed SHARED against the compound part seam; D193's ruled clients in the family and placing table.
- F9: APPLIED. S5 -> WIDEN (predicates read `cx->mods` and `ClsContrib`, C-38; the residual is the second consumer); under explicit-case-category its new callers are category 2.
- F10: APPLIED. S3 names the 13 unmapped `case A_LOOK` arms (C-6b); S32 `pcrec_ast_visit` (C-48); S12 lists three never-match layers and the every-state scan (C-46, C-55); C-27 corrected (3 lines in 2 files); emit_vm.c:11663 added to S14 as an emitted-text reader.
- F11: APPLIED. One verdict: checker machines follow H-FLAGS's declared interim shape, no new Job field; S1M stays on its own trigger; P3 dropped.
- F12: APPLIED. Verdict lines for A-FACTS (NOT CARRIED unless a reader changes; [KIND-FACT-GK] first; roadmap reader drift noted), rows 13, 14, 16, 19, 23, row 5's second event (`pcrec_ph_node`) and NEVER cells, row 8's hard trigger vs S23's bits (C-54: 6 free), row 15, row 1 conditional, A-VERDICT's D80 hunk in the dependency table, H-HEADER reworded to its Next-step line, H-ABI; PR-3 (rev 0's P1) re-evented with `cstart_check_omission` excluded; P2 dropped to a watched count.
- F13: APPLIED. D194 body + 2026-11-12 addendum in rulings crossed and a "Right time" line in the one-page answer; [FACT-READS] in requirements, S19 and the planned rows; D62 at S1 and the design item; [ENG-LOOK]'s three-way self-oracle in standing question 2 and the tests item; [DFA-MIN-FAST]'s step (1) in PR-1; D64's and D67's revisit triggers in the D-row paragraph and unlocks.
- F14: APPLIED. Dependency row "internal intersection-family node ... lands WITH or BEFORE [ENG-LOOK]"; [ENG-LOOK]'s row needs it; one line on the difference from M-4 (quoted from from_main.md at T).
- F15: APPLIED as ruled. Q1 lookaround-pause-lift a CONFIRM with L3's close-out, the 2026-11-06 GO, D194's S4 and stage 2's pending re-check round; Q2 restated as the ruled set tool plus an optional reported-match mode; unused-definition-error routed to the predicate manager; Q4 a CONFIRM of the regex-text half (slug vm-fallback-regex-text), the cap half routed to size-policy; Q5 dropped.
- F16: APPLIED. Goal 2 names `Dfa` with no accessor and proposes PR-4 (282 direct-read lines in emit_dfa.c, a floor; dfamemo copies); place-walk in the AST area; goal 3 and the seam table name the parse -> ir formability up-call (C-57), the shared `Ctx`, no contract document at T, the `Dfa` heap pointer (C-56), tags/labels/marks in facts down, the checker body as an `Ast *`.
- F17: APPLIED. Unlocks gain [NEVER-MATCH] on lookaround-dead patterns (re-run: `ab(?<=cb)`, `(?=ab)ac` never_matches no, vm), the `Nfa.erased` readers' exactness, and a separate trigger for `--compare`.
- F18: APPLIED (DOC). D196 add. 2 quoted with its closing parenthesis; "main orders" cited as D193 add. 6.

r121 (all dispositions accepted by the predicate manager):
- F1: APPLIED in R2 collision 1 (a), (b), (e): per-edge marks carried through the product; closure widens only open/file edges of the RESULT; and-edge-mark decides same-place answers too (REQ-OPEN list); S4 and S9 carry the marks.
- F2: APPLIED in R2 (c): closure does not commute with `&`, `~` or a negative lookaround, with the length-2 witness.
- F3: APPLIED in R2 (d) and the S1 design item: evaluation point a field set by ORIGIN; ahead-placement REQ-OPEN.
- F4: APPLIED in R2 (b) and the S5 design item: widen (`i`) or narrow (`-i`), explicit records mark edges decided; minus-i-over-result REQ-OPEN (category 2).
- F5: APPLIED: explicit-case-category recorded (requirements, REQ-OPEN closed); set 1 carries marks through the product; Q5 dropped; "timing is free provided the product carries per-edge marks".
- F6: APPLIED in the dependency table: the mechanism (no D77 gate) split from the engine move of pcrec's own lookarounds (D77 re-count, PR-2, identity/timing, D80 hunk); written `&` points at the mechanism.
- F7: APPLIED: tagged-checker row in the general form's limits and planned rows; dependency rows name tag-edges; R6 "share S9 and the first-path rule"; unlock for the 88 capture-bodied lookarounds.
- F8: APPLIED in the S9 design item and R6 (first-path status, tentative accept, shadow set, merge of pure duplicates, thread order).
- F9: APPLIED in R6 (accept-value vs transition-op distinction) and the S10/PR-1 design item (per-transition operation list).
- F10: APPLIED in R3, R7 and the general form (untagged checkers only).
- F11: APPLIED: Q4 keeps only the regex-text half; the predicate cap half is routed to size-policy.
- F12: APPLIED: S21's design item (one product / k lockstep / lazy / refuse) and R3's "while the product is one DFA".
- F13 (DOC): APPLIED in the general form's limits (negative LOOKAROUNDS bounded; a written `~` unbounded).
- F14 (DOC): APPLIED in the seam row and R2 collision 2 (both error sites).
- F15 (DOC): APPLIED in the planned rows (mode-driver AS-IS; label values S15/S9 payload; several/zero values at S17).
- F16 (NOTED): cited in the R-1 paragraph (24 differing cases, `xab`).

NOT APPLIED: refuted at T: none. Every cited code record re-ran as the findings state (C-1..C-60, probes).

## NOTE

- Path: `docs/design/graph_form_arch.md`, TREE T = f90cb23b7, STATUS "DRAFT rev 1 (lane graphform-arch2), for a light re-check". FORM full, at least 16 decision sites (a floor).
- Shape of the revision: a REVISION 1 block under the header; 35 site rows (S27-S35 new); 60 commands (C-30 now the probe battery, C-32..C-60 new); the "lands first" set empty; four proposed register rows PR-1 (refinement, rides [DFA-MIN-FAST]), PR-2 (lowering table after resolution, with its window), PR-3 (closure walks), PR-4 (`Dfa` through its owner); rev 0's P2 and P3 dropped.
- Small corrections beyond the findings, found on re-run: CALL_SPLICE is stated as 9 files by my own grep (C-41, comments included) rather than either critic's line count; `[ENG-LOOK]`'s DD-11 deletion sentence is called "overtaken" by D168 add. 1/3 in the built-or-superseded paragraph.
- For the light re-check: the three places where judgment, not a finding's text, chose the wording are (1) S13's verdict (H-FLAGS's interim shape over "S1+S1M first"), (2) PR-4's event (the S9 key widening), (3) e2-placement's leaning (a row of the table, not supersession).

## OPEN QUESTIONS

Owner (in the note, plain words, each with TODAY, an example, a leaning and records):
- lookaround-pause-lift (CONFIRM): lift the hold on stage 2, L2 (and L3's close-out) and A-REV S1-S2; keep S3 with the design.
- compare-means: the ruled tool proves set equivalence; do you also want a reported-match mode (a second, priority-aware construction)?
- e2-placement (NEW, r120 F6): D164's E2 forward trailing-lookahead lowering as a row of the one lowering table, or superseded by the product? Leaning: a row.
- vm-fallback-regex-text (CONFIRM): regex text keeps today's silent decline at the cap.
Routed, not asked: unused-definition-error and the predicate cap behaviour (size-policy) to the predicate manager.
For the manager: none beyond the re-check; nothing in the rulings file.

## SELF-CHECK

- Every site row has a command, a class and a goal/rule; the whole command list (scratch `cmds.sh`) and probe list (`probes.sh`) were re-run at T after the text was written, and the note's numbers match their output.
- Every record a finding cited was re-run or re-read at T before entry: compile.c driver order, possessify arms, select_engine :246, `pcrec_ast_row` branches, `PcrecLookRow`, the x-set and `drop-end-mark`, fold predicates, island, `refine_by` calls, `u.ctx.written`, mod_vars, compound/derive, `ns.caseless`, never layers, ctxfn rows, `pcrec_ast_visit`, emit_vm.c:11663, minimize.c lines, the 12 sabotage rows, the free-bit count, decisions D62/D64/D67/D164/D168/D193 add. 6/D194/D196 add. 2, the plan rows by `scripts/entry`, the record's 2026-11-30 OWNER RULING entries, BB's block table and GFF §4.3.
- No algorithm, layout, schedule or test design outside "What the design step must decide"; the R2 clauses state required answers.
- Counts from name lists are marked floors; plan rows by tag, spec by `§`, no "findings §N" spelling; GFF is called GFF.
- Writer and reviewer differ: this lane wrote rev 1 and reviews nothing of it.
