# docs/design/dfa_engine/ — dfa engine design notes

Design notes of this family, moved out of docs/design/ ([DESIGN-DIRS]); the living-note rules, the three
standing questions and the glob rules are in the parent docs/design/CLAUDE.md. A dead old path in a
dated record resolves through docs/design/MOVES.tsv.

## Files

- `xcall.md` — [OPT-HYB-RESEED-XCALL]; `hyb_reseed.md` — [OPT-HYB-RESEED] (built).
- `premultiplied_dfa_table.md` [OPT-3], `../offset_k_skip.md` [OPT-K], `../artifact_size_term.md` [ART-SIZE] (+ `../artsize_impl/`), `../prefilter_count_independence.md` [OPT-4] (+ `../opt4_impl/`), `../opt5_step2_twopass.md` [OPT-5], `../two_tier_entry.md` [OPT-1] step 2, `../emitter_form.md` [ENG-FORM] (D82).
- `anchored_match_unwrapped.md` — [ENG-ABS] second mechanism (unwrapped forward DFA).
- `dfa_captures_research.md` — [ENG-TDFA] captures without the VM.
- `tdfa_arch.md` — [ENG-TDFA] architecture note: tagged DFA registers (site map, remodels first, owner questions).
- `tdfa_eval.md` — [ENG-TDFA] evaluation of the shared-sentinel tagged finish (pipeline, Moore cost, top range, loop class, fixed-offset unit, prototype answers; lane tdfaeval).
- `fixcap_design.md` — [ENG-TDFA] stage 1 design: fixed-offset captures, no extra pass (owner's page, the per-group fact, the split: search ends at the DFA's span and match-here stays on the VM, gains and losses, the timing rule, units U4a-U4d, what group 0 and labels keep; lanes capdesign, capdesign2 to capdesign5; U4d is four units, U4d-i to U4d-iv).
- `capture_repairs.md` — ruled (r400), D241: two repairs before the captures timing night: span ends stored as unsigned so gcc does not join the pair (R1), and a constant start state where the skip has tested the bytes behind the landing (R2) (lane caprep).
- `one_writer_design.md` — [WALKER-RUNS] design (ACCEPTED, revision 3, D254, D255; units A and B built, code review r445; C built, its timing open): one writer for a DFA written as code; the `^` walker moves to the group step's writer; its speed marks failed on one class; what combined passes would ask of its records; evidence `docs/dev/lanes/onewriter2_evidence/`, `onewriter3_evidence/`.
- `tag_design.md` — [ENG-TDFA] design rev 3 (reviewed r412 and r413), steps T1 (lane tagt1) and T2 (lanes tagt2, tagt2fix, review r418) built: moving groups on the DFA (owner's page; marks outside the state's identity, origins beside each step, registers; what the model lacks; steps T1-T4; the timing rule) (lanes tagdesign, tagdesign2, tagdesign3).
- `finisher_design.md` — [STATE-CODE] unit R design: one table for who finishes a match (ten rows, asked for match-here and search, a struck row as the way back, the refusals as rows; tried on a scratch copy at 0 movers; revised after r427 and r433, build go D253); evidence `docs/dev/lanes/finisher_evidence/`, `finisher2_evidence/` (lanes finisher, finisher2).
- `min_fast.md` + `min_fast/` — [DFA-MIN-FAST] design (PR-1).
- `flipcand_arch.md` — [FLIP-LOSSES] architecture note: the candidate pre-verify (left-context facts on the kit's landmark site) and the skip from every fresh-start state (site map, remodels first, owner questions).
- `flipcand_design.md` — [FLIP-LOSSES] design: the landmark-context FILTER (b) (LC, a derived fact on the PRE site from the lookbehind-descriptions fact, branch B, positive members, gap union for K > 0) and pcrec's side of the seed-state skip (E) on R-54's STAY seam; census, refactors, answer-risk tests, kit request drafts.
