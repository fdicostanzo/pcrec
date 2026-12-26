#!/usr/bin/env bash
# S5512 ([K262], lane k262late; docs/dev/lanes/k262late_report.md) -- question asked in the loop
# Detector: tests/codegen/run_prechecks.sh [5.13], the guard that the normal path has nothing new.
SAB_ID='S5512-question-asked-in-the-loop'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='prechecks'
SAB_DESC='the question is asked inside the attempt loop, on the path of every failed attempt, so a search that ends normally runs new instructions'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5512.'
SAB_REACH='"$PCREC" -p rx --features all -o "$REACH_TMP/o.c" --pattern '\''^(?=([a-z]+)+@)a(?=(@))'\'' && grep -q "return rx__gave_up(subject" "$REACH_TMP/o.c" && echo REACH-ASKS'
SAB_REACH_EXPECT='REACH-ASKS'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        ? vm_rolef(v, "        if (result < -1) goto %s_gave_up;\n", v->p)'
SAB_AFTER='        ? vm_rolef(v, "        if (result < -1 || (result < 0 && %s__gave_up(subject, subject_length, attempt_position, -2) == 0)) goto %s_gave_up;\n", v->p, v->p)'
