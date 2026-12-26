#!/usr/bin/env bash
# S5507 ([K262], lane k262late; docs/dev/lanes/k262late_report.md) -- give up asks from search start
# Detector: the `(?m)^` block of tests/lookaround/k262_needed_proof.rxt: `a@` on the first line, the give-up on the second.
SAB_ID='S5507-give-up-asks-from-search-start'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/lookaround/k262_needed_proof.rxt'
SAB_DESC='the question reads from where the search began and not from the attempt that gave up, so a needed byte that only earlier, failed attempts could use hides its absence'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5507.'
SAB_REACH='"$PCREC" -p rx --features all -o "$REACH_TMP/o.c" --pattern '\''^(?=([a-z]+)+@)a(?=(@))'\'' && grep -q "return rx__gave_up(subject" "$REACH_TMP/o.c" && echo REACH-ASKS'
SAB_REACH_EXPECT='REACH-ASKS'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        "        return %s__gave_up(subject, subject_length, attempt_position, (int)result);\n"'
SAB_AFTER='        "        return %s__gave_up(subject, subject_length, search_from, (int)result); /* SABOTAGE S5507 */\n"'
