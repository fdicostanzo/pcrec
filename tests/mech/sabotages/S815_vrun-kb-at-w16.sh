#!/usr/bin/env bash
# S815 ([MEMFN] R-16, lane r16b, 2026-10-11) -- KB re-enabled at w16 (D147 addendum 16 undone). G2's SIMD family (the per-level filter rule) and the cli (?i)cat case.
# Re-aimed at R-64 U1 step 2 (walk_vector.md §3.2 H2, §9.1; lane r64u1): vrun's `npos` cell moved from vrun.c's ops_of into vrun-w16's row in formlevels.def.
SAB_ID='S815-vrun-kb-at-w16'
SAB_FILE='memfn/src/formlevels.def'
SAB_SUITES='cli g2simd'
SAB_DESC='the w16 level reads two filter positions: its helper ANDs KB into the mask again'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S815. docs/dev/lanes/r16b_report.md carries the lane run.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='vrun_render, 1 /* KA alone, D147 addendum 16 */,'
SAB_AFTER='vrun_render, 2 /* KA alone, D147 addendum 16; SABOTAGE S815 */,'
