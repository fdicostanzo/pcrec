#!/usr/bin/env bash
# S1048 ([SWFIX], lane swfix) -- the --engine=vm arm's composition artifacts floor (94, AT the measured value; re-pinned from 90 by [ESFLOOR] and from 88, job 695, by [U3-CHECKDEBT] 5) raised by one: the arm's own floor must be able to FAIL. The plain arm's floors are not applied to an --extra arm; this entry is the arm's only one, so nothing else can see the plant.
# Detector (arm emitsweep): scripts/tests/emit_sweep.py.test (its vm-arm composition sweep must read clean at the real floors, and its own sed plants of +1 must go red).
SAB_ID='S1048-composition-artifacts-floor-raised'
SAB_FILE='scripts/emit_sweep.py'
SAB_SUITES='emitsweep'
SAB_DESC='the --engine=vm arm'\''s composition artifacts floor (94, AT the measured value; re-pinned from 90 by [ESFLOOR] and from 88, job 695, by [U3-CHECKDEBT] 5) raised by one, so the arm'\''s clean ref-vs-ref sweep reads a COMPOSITION ARTIFACTS FLOOR VIOLATION'
SAB_DOC_FIGURE='Validated by plant at landing (lane swfix, scripts/tests/emit_sweep.py.test); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S1048.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                       "composition_artifacts_floor": 94},  # [U3-CHECKDEBT] 5 re-pin (was 38 / 88; job 695: 37 / 86)'
SAB_AFTER='                       "composition_artifacts_floor": 95},   # SABOTAGE S1048'
