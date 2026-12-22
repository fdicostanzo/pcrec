#!/usr/bin/env bash
# S3541 (K159, lane k159r81; review r81 CHECK-1, coordinator plant V1) -- a bounded width's maximum is wrong while the unbounded witnesses still read [lo,inf).
# RE-AIMED 2026-12-22 (lane quadwalk, [KSET-QUAD]): the repeat test it widened is gone; the same detector now guards the longest-path maximum. The plant keeps the FIRST accepting path of a component, not the longest: `(?:a|bb)c` [2,3] lists [2,2].
# Detector: run_facts_checks.sh [facts-width-bounded].
SAB_ID='S3541-width-walk-subset-stop'
SAB_FILE='src/facts/kset.c'
SAB_SUITES='facts'
SAB_DESC='width_max keeps the first accepting path out of a component instead of the longest, so bounded widths over arms of unequal length list a short maximum'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3541.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                } else if (best[t] >= 0 && best[t] + eats > best[c]) {'
SAB_AFTER='                } else if (best[t] >= 0 && best[c] < 0) {   /* SABOTAGE S3541 */'
