#!/usr/bin/env bash
# S3001 -- review 2026-11-08 r5 X-1 (lane u2rev), A LEVEL'S HEADER IS A FACT, NEVER TEXT IN ITS BLOCK.
#
# Plant: memfn/src/ofsskip.c's level block writes the level's `#include` line inside its bracket
# again (the pre-u2rev shape: the header parsed inside the host's target region, which breaks a
# consumer's later intrinsic use at gcc). The fact is still noted, so every compile still builds.
# Detector (matrix column g2simd): memfn/tests/run_g2_simd.py's per-target check that the kit's text holds
# no `#include`, and its consumer TU over the wider SIMD target's file.
# Re-aimed at R-64 U1 step 1 (walk_vector.md §3.2 H6, §9.1; lane r64u1): the OR line moved into levels.c's kit_level_block, ONE site for FUNC, V and vany; g2simd reaches it through FUNC as before.
SAB_ID="S3001-level-block-writes-include"
SAB_FILE="memfn/src/levels.c"
SAB_SUITES="g2simd"
SAB_DESC='the kit level block (FUNC, V, vany) writes its #include inside the target region again'
SAB_DOC_FIGURE='MEASURED by lane u2rev by hand (u2rev_report.md, Sabotage rows); exact re-run: bash tests/mech/run_sabotage_matrix.sh S3001.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    *includes |= kit_level(lv)->includes;'
SAB_AFTER='    *includes |= kit_level(lv)->includes; o->puts(o->u, mf_include_c(kit_level(lv)->includes));   /* SABOTAGE S3001 */'
