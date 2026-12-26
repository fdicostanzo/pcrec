#!/usr/bin/env bash
# S5505 ([K262], lane k262late; docs/dev/lanes/k262late_report.md) -- give up not asked
# Detector: every block of tests/lookaround/k262_needed_proof.rxt whose scan accepts a text without the needed run.
SAB_ID='S5505-give-up-not-asked'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/lookaround/k262_needed_proof.rxt'
SAB_DESC='a search returns its give-up without asking whether a needed byte is absent, so a text without it gives up instead of answering no match'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5505.'
SAB_REACH='"$PCREC" -p rx --features all -o "$REACH_TMP/o.c" --pattern '\''^(?=([a-z]+)+@)a(?=(@))'\'' && grep -q "return rx__gave_up(subject" "$REACH_TMP/o.c" && echo REACH-ASKS'
SAB_REACH_EXPECT='REACH-ASKS'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        "        return %s__gave_up(subject, subject_length, attempt_position, (int)result);\n"'
SAB_AFTER='        "        (void)%s__gave_up; return (int)result; /* SABOTAGE S5505 */\n"'
