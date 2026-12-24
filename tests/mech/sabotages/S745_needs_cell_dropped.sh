#!/usr/bin/env bash
# S745 ([OPT-REVEND] L0, lane lfl0; docs/design/locate_finish.md rev 2.1 §5 L0; docs/dev/lanes/lfl0_report.md) -- a `.needs` declaration dropped: RECOVER's `reverse-pass` no longer declares the reverse machine, so the path's members lose R and the membership folds skip a machine the artifact carries.
# Detector TODAY (re-measured 2026-12-23, review r314 F12): the compiler itself. It refuses such a pattern ("RECOVER row 'reverse-pass' and the path's reverse-machine membership disagree"), 58 of 139 patterns tried, and the codegen arm (run_codegen_tests.sh alone) reads those refusals as 45 failures. None of the four scripts below is run by this row's arm.
# As landed, when the compiler did not check it, by plant: run_dfa_uniform_fold.sh (250 corpus disagreements), run_premul_table.sh (2), run_search_pinned.sh (480 sweep failures) and run_form_census.sh (the `mixed` witness) all fail. The census's C5-L0 (studies/locate_finish/analyze.py) reads 3,656 disagreements.
SAB_ID='S745-needs-cell-dropped'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='codegen'
SAB_DESC='reverse-pass loses its needs (R), so the membership folds skip the reverse machine and the compiler refuses the pattern: the RECOVER row and the membership disagree'
SAB_DOC_FIGURE='codegen 45 failures on 2026-12-23 (review r314), all by the refusal. Validated by plant at landing (docs/dev/lanes/lfl0_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S745.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
# RE-AIMED 2026-10-10 (lane revbuild, [OPT-REVEND] L2): reverse-pass gained its take cells after its needs; the plant still drops its needs. Intent
# unchanged.
SAB_BEFORE='      .needs = { [CAND_ROUTE_DFA] = { CAND_MR } },
      .take = { [CAND_ROUTE_DFA] = { CAND_HAND_EXISTS, CAND_HAND_WINDOW } },'
SAB_AFTER='      /* SABOTAGE S745: the reverse machine'\''s needs dropped */
      .take = { [CAND_ROUTE_DFA] = { CAND_HAND_EXISTS, CAND_HAND_WINDOW } },'
