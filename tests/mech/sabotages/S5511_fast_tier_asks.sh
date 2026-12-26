#!/usr/bin/env bash
# S5511 ([K262], lane k262late; docs/dev/lanes/k262late_report.md) -- fast tier asks
# Detector: tests/codegen/run_prechecks.sh [5.13]; a cost only, no answer moves.
SAB_ID='S5511-fast-tier-asks'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='prechecks'
SAB_DESC='the small first tier asks before it hands over to the full one, so a search that ends normally on the full tier pays a read of the text'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5511.'
SAB_REACH='"$PCREC" -p rx --features all -o "$REACH_TMP/o.c" --pattern '\''^(?=([a-z]+)+@)a(?=(@))'\'' && grep -q "return rx__gave_up(subject" "$REACH_TMP/o.c" && echo REACH-ASKS'
SAB_REACH_EXPECT='REACH-ASKS'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (pl->tiered)
        pcrec_sb_printf(c,
            "        if (result == %s_R_FRAMES'
SAB_AFTER='    if (0 && pl->tiered)   /* SABOTAGE S5511 */
        pcrec_sb_printf(c,
            "        if (result == %s_R_FRAMES'
