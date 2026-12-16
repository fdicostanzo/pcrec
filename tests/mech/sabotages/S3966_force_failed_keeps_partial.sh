#!/usr/bin/env bash
# S3966 -- [CHECKERS] r165 R-2 (lane u2stackfix, 2026-12-04): the per-ask FAIL landing caches its fact `have` + `absent` WITHOUT storing the empty value, so the failed derivation's PARTIAL value stays in the record (a later forced dependent would read the fragment and list `derived`); the pre-fix landing's shape.
#
# Detector (arm resource): run_resource_tests.sh §2b runs tests/core/alloc_check.c, whose W5 `eol` row reads `end_mark` after the force loop (a facts hook on a second, identical run): under the plant it holds `ntails 1, complete true` and the row reads code 24, "kept the failed derivation's PARTIAL end_mark value".
SAB_ID='S3966-force-failed-keeps-partial'
SAB_FILE='src/facts/facts.c'
SAB_SUITES='resource'
SAB_DESC="the per-ask FAIL landing caches absent beside the failed derivation's partial value (no empty store)"
SAB_DOC_FIGURE='tests/core/alloc_check.c W5 eol (make alloc): code 24 under the plant. Re-run: bash tests/mech/run_sabotage_matrix.sh S3966.'
SAB_EXPECT=DETECTED
SAB_REACH_POP="tests/core/alloc_check.c|em_partial != 0|1"
SAB_COUNT=1
SAB_BEFORE='        pf_cache_empty(pf, f, (PfWhy){ PF_ST_ABSENT, PF_WHY_FORCE_FAILED, 0, 0, NULL });'
SAB_AFTER='        pf->have |= pf_bit(f); pf->why[f] = (PfWhy){ PF_ST_ABSENT, PF_WHY_FORCE_FAILED, 0, 0, NULL }; /* SABOTAGE S3966 */'
