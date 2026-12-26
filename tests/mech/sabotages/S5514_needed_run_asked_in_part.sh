#!/usr/bin/env bash
# S5514 ([K262], lane k262late; docs/dev/lanes/k262late_report.md) -- needed run asked in part
# Detector: the 13-byte runs of tests/lookaround/k262_needed_proof.rxt, whose last byte is missing.
SAB_ID='S5514-needed-run-asked-in-part'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/lookaround/k262_needed_proof.rxt'
SAB_DESC='the question is content with the needed run less its last position, so a text that holds that part and not the run gives up'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5514.'
SAB_REACH='"$PCREC" -p rx --features all -o "$REACH_TMP/o.c" --pattern '\''^(?=([a-z]+)+@)a(?=(@))'\'' && grep -q "return rx__gave_up(subject" "$REACH_TMP/o.c" && echo REACH-ASKS'
SAB_REACH_EXPECT='REACH-ASKS'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='nwide ? "at[k] < 256 ? i == at[k] : (set[at[k] - 256][i >> 3] >> (i & 7)) & 1"
                  : "i == at[k]", first, len - 1);'
SAB_AFTER='nwide ? "at[k] < 256 ? i == at[k] : (set[at[k] - 256][i >> 3] >> (i & 7)) & 1"
                  : "i == at[k]", first, len - 2);   /* SABOTAGE S5514 */'
