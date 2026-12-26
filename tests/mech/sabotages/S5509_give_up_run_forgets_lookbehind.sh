#!/usr/bin/env bash
# S5509 ([K262], lane k262late; docs/dev/lanes/k262late_report.md) -- give up run forgets lookbehind
# Detector: the `gu` lines of `(?<=Zx)([a-z]+)+(?<=(b)aa)` and `(?<=Qj)([a-z]{1,2})+(?<=(x)yz)` in
# tests/lookaround/k262_needed_proof.rxt, texts libpcre2 matches.
SAB_ID='S5509-give-up-run-forgets-lookbehind'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/lookaround/k262_needed_proof.rxt'
SAB_DESC='the question looks for a needed run from the attempt on and not from where a run in a lookbehind begins, so the run is missed and a give-up on a text that matches becomes no match'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5509.'
SAB_REACH='"$PCREC" -p rx --features all -o "$REACH_TMP/o.c" --pattern '\''^(?=([a-z]+)+@)a(?=(@))'\'' && grep -q "return rx__gave_up(subject" "$REACH_TMP/o.c" && echo REACH-ASKS'
SAB_REACH_EXPECT='REACH-ASKS'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        const long long back = -pcrec_run_omin(run);'
SAB_AFTER='        const long long back = 0;   /* SABOTAGE S5509 */'
