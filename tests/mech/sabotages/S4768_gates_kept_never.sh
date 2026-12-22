#!/usr/bin/env bash
# S4768 ([K192], lane k192fix) -- NO GATE IS KEPT. The admission of the split answers
# false, so the composite pre-check is asked whole at every re-entry: the code
# before K192, quadratic on the `linear` cells.
SAB_ID='S4768-gates-kept-never'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='the pre-check of a re-entered handoff is never split, so its byte gate is rescanned at every run hit'
SAB_DOC_FIGURE='Validated by plant at landing (docs/dev/lanes/k192fix_report.md, Tests); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4768.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "(?<=ab)ab[a-z]*q" && grep -q "if (gate_113_position < scan_position)" "$REACH_TMP/o.c" && echo REACH-KEPT-GATE'
SAB_REACH_EXPECT='REACH-KEPT-GATE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return beside && req_scan_reentered(cx);'
SAB_AFTER='    return 0 && beside && req_scan_reentered(cx);   /* SABOTAGE S4768 */'
