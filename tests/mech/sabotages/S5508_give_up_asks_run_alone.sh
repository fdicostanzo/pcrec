#!/usr/bin/env bash
# S5508 ([K262], lane k262late; docs/dev/lanes/k262late_report.md) -- give up asks run alone
# Detector: the --engine=vm block of tests/lookaround/k262_needed_proof.rxt whose `#` is missing and whose run `@@@` is there (two needed bytes: the one-pass form).
SAB_ID='S5508-give-up-asks-run-alone'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/lookaround/k262_needed_proof.rxt'
SAB_DESC='the question tests the needed run and not the other needed bytes, so a text that holds the run and lacks a byte gives up'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5508.'
SAB_REACH='"$PCREC" -p rx --features all -o "$REACH_TMP/o.c" --pattern '\''^(?=([a-z]+)+@)a(?=(@))'\'' && grep -q "return rx__gave_up(subject" "$REACH_TMP/o.c" && echo REACH-ASKS'
SAB_REACH_EXPECT='REACH-ASKS'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            "        if (!seen[need[k]]) return 0;\n");'
SAB_AFTER='            "        if (!seen[need[k]]) break;   /* SABOTAGE S5508 */\n");'
