#!/usr/bin/env bash
# S5269 (lane k50fix, 2026-12-23) -- under utf8 the VM rounds every retry up to a character start again, which moves nothing.
#
# Detector: the strict bar: a round-up goes only after a move of the same variable
# (tests/codegen/enc_hot_loop.py, DD12a(i) of run_encoding_checks.sh; review r319).
SAB_ID="S5269-round-up-every-retry"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="encoding"
SAB_DESC='under utf8 the VM rounds every retry up to a character start again, which moves nothing'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5269. First run: docs/dev/lanes/k50fix_report.md.'
SAB_REACH='"$PCREC" --features all -p rx -e utf8 -o "$REACH_TMP/o.c" --pattern '\''(\w+)foo\1'\'' && grep -q '\''attempt_position++;'\'' "$REACH_TMP/o.c" && echo REACH-SITE'
SAB_REACH_EXPECT='REACH-SITE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_sb_printf(c, "%s%s", retry_adv, retry_seed);'
SAB_AFTER='    pcrec_sb_printf(c, "%s%s", retry_adv, retry_seed);
    if (pcrec_enc_by_id(v->cx->opt->encoding)->start_cls)   /* SABOTAGE S5269 */
        pcrec_sb_puts(c, "        while (!(attempt_position >= subject_length || (subject[attempt_position] & 0xC0) != 0x80)) attempt_position++;\n");'
