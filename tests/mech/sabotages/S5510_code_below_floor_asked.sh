#!/usr/bin/env bash
# S5510 ([K262], lane k262late; docs/dev/lanes/k262late_report.md) -- code below floor asked
# Detector: tests/codegen/run_prechecks.sh [5.13c], which calls the emitted function with every code.
SAB_ID='S5510-code-below-floor-asked'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='prechecks'
SAB_DESC='an internal error or a refusal is asked like a give-up, so on a text without a needed byte it is reported as no match'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5510.'
SAB_REACH='"$PCREC" -p rx --features all -o "$REACH_TMP/o.c" --pattern '\''^(?=([a-z]+)+@)a(?=(@))'\'' && grep -q "return rx__gave_up(subject" "$REACH_TMP/o.c" && echo REACH-ASKS'
SAB_REACH_EXPECT='REACH-ASKS'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_sb_puts(c, "    if (code < PCREC_ERR_FLOOR) return code;\n");'
SAB_AFTER='    ;   /* SABOTAGE S5510 */'
