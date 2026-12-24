#!/usr/bin/env bash
# S5270 (lane k50fix, 2026-12-23) -- utf8 declines the DFA handoff wherever no byte rates answer, so every shipped utf8 artifact loses it.
#
# Detector: the strict bar: the retry without a handoff excuses only NONE's direction
# (tests/codegen/enc_hot_loop.py, DD12a(i) of run_encoding_checks.sh; review r319).
SAB_ID="S5270-handoff-declined-unrated"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="encoding"
SAB_DESC='utf8 declines the DFA handoff wherever no byte rates answer, so every shipped utf8 artifact loses it'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5270. First run: docs/dev/lanes/k50fix_report.md.'
SAB_REACH='"$PCREC" --features all -p rx -e utf8 -o "$REACH_TMP/o.c" --pattern '\''needle|haystack'\'' && grep -q '\''handoff_position'\'' "$REACH_TMP/o.c" && echo REACH-SITE'
SAB_REACH_EXPECT='REACH-SITE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    Ctx *cx = s->cx;
    PfBound k;
    ReqAdmit adm = req_walk_admit(s);'
SAB_AFTER='    Ctx *cx = s->cx;
    PfBound k;
    ReqAdmit adm = req_walk_admit(s);
    if (pcrec_enc_by_id(cx->opt->encoding)->start_cls && !pcrec_startgate_needed(cx) &&
        !pcrec_find_byte_rate_answers(cx)) return false;   /* SABOTAGE S5270 */'
