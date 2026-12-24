#!/usr/bin/env bash
# S5230 (lane k50harvest, 2026-12-23) -- under utf8 the forward scan edge of a pattern that can match empty tests another byte.
#
# Detector: the start gate's number rule (off_machine): only a machine's own numbers may move.
# The FORWARD edge alone: byte artifacts write no reverse edge of this shape, so there
# the vocabulary rule is red too and the number rule is not witnessed (review r319 F11).
# (tests/codegen/enc_hot_loop.py, DD12a(i) of run_encoding_checks.sh).
SAB_ID="S5230-gate-hides-number"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="encoding"
SAB_DESC='under utf8 the forward scan edge of a pattern that can match empty tests another byte'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5230. First run: docs/dev/lanes/k50harvest_report.md.'
SAB_REACH='"$PCREC" --features all -p rx -e utf8 -o "$REACH_TMP/o.c" --pattern '\''a*'\'' && grep -q '\''subject\[scan_position\] == 97'\'' "$REACH_TMP/o.c" && echo REACH-EDGE'
SAB_REACH_EXPECT='REACH-EDGE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_sb_puts(c, test);
    pcrec_sb_puts(c, ") {\n");
    PcrecAdvance ea'
SAB_AFTER='    if (pcrec_enc_by_id(f->cx->opt->encoding)->start_cls && pcrec_startgate_needed(f->cx) &&
        f->dir == &dfa_dir_forward && strstr(test, "] == "))   /* SABOTAGE S5230 */
        test = dfa_fragf(f->cx, "subject[%s] == 1", f->dir->posv);
    pcrec_sb_puts(c, test);
    pcrec_sb_puts(c, ") {\n");
    PcrecAdvance ea'
