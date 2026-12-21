#!/usr/bin/env bash
# S4769 ([K192], lane k192fix) -- A BYTE OUTSIDE THE RUN READ AS HELD. The split's
# test takes any head byte for one the verified run holds; it keeps only the
# split with no run tested.
SAB_ID='S4769-gate-held-by-run-always'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='a gate byte the run does not hold counts as held, so its rescans are taken for bounded'
SAB_DOC_FIGURE='Validated by plant at landing (docs/dev/lanes/k192fix_report.md, Tests); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4769.'
SAB_REACH='TMPDIR="$REACH_TMP" python3 "$TREE/tests/litscan/gate_growth.py" "$TREE/build/pcrec" "$TREE"'
SAB_REACH_EXPECT='gate growth: 13 cells, 0 failed'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        out |= !held;'
SAB_AFTER='        out |= !held && i > nrest;   /* SABOTAGE S4769 */'
