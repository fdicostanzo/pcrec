#!/usr/bin/env bash
# S721 ([MEMFN] R-13, R4e' batch 1, lane r13, 2026-10-09) -- OVER widened to fn-memchr: answers stay right, so only a CLASS expectation sees it: G2's neg-exact class must render no SIMD text.
# Re-aimed at R-64 U1 step 2 (walk_vector.md §3.2 H2, §9.1; lane r64u1): vrun's shared `vrun_over[]` became each row's OVER cell in formlevels.def, so the plant widens both rows' cells (two pairs), as the shared array did.
SAB_ID='S721-vrun-over-fn-memchr'
SAB_FILE='memfn/src/formlevels.def'
SAB_SUITES='g2simd'
SAB_DESC='the vrun rows sit over fn-memchr too ([r9fu]'\''s filed form shipped unmeasured)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S721. docs/dev/lanes/r13_report.md carries the lane run.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='          MF_NAMES("fn-pair"), MF_NAMES("vrun-w16"), VRUN_INSN,'
SAB_AFTER='          MF_NAMES("fn-pair", "fn-memchr"), MF_NAMES("vrun-w16"), VRUN_INSN,   /* SABOTAGE S721 */'
SAB_FILE2='memfn/src/formlevels.def'
SAB_BEFORE2='          MF_NAMES("fn-pair"), NULL, VRUN_INSN,'
SAB_AFTER2='          MF_NAMES("fn-pair", "fn-memchr"), NULL, VRUN_INSN,   /* SABOTAGE S721 */'
SAB_COUNT2=1
