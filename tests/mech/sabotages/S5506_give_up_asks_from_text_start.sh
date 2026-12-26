#!/usr/bin/env bash
# S5506 ([K262], lane k262late; docs/dev/lanes/k262late_report.md) -- give up asks from text start
# Detector: the `(?m)^` and `\G` blocks of tests/lookaround/k262_needed_proof.rxt whose text holds `a@` in front only.
SAB_ID='S5506-give-up-asks-from-text-start'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/lookaround/k262_needed_proof.rxt'
SAB_DESC='the question reads the text from its first byte and not from the attempt that gave up, so a needed byte that stands before it only hides its absence and the search gives up'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5506.'
SAB_REACH='"$PCREC" -p rx --features all -o "$REACH_TMP/o.c" --pattern '\''^(?=([a-z]+)+@)a(?=(@))'\'' && grep -q "return rx__gave_up(subject" "$REACH_TMP/o.c" && echo REACH-ASKS'
SAB_REACH_EXPECT='REACH-ASKS'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        "        return %s__gave_up(subject, subject_length, attempt_position, (int)result);\n"'
SAB_AFTER='        "        return %s__gave_up(subject, subject_length, 0, (int)result); /* SABOTAGE S5506 */\n"'
