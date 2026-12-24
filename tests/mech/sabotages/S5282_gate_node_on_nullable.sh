#!/usr/bin/env bash
# S5282 (lane utfmemchr, K237) -- the machine's start gate is built for every
# nullable pattern again, so under utf8 `$|a` steps byte by byte.
#
# Detector: tests/codegen/enc_hot_loop.py, DD12a(i) of run_encoding_checks.sh:
# `$|a` and `$|\n` have other stamps under utf8 than under byte.
SAB_ID="S5282-gate-node-on-nullable"
SAB_FILE="src/core/internal.h"
SAB_SUITES="encoding"
SAB_DESC="the gate node is asked of nullability again, so under utf8 a pattern whose empty match holds only before an ASCII byte or at the end loses its start prefilter"
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5282. First run: docs/dev/lanes/utfmemchr_report.md.'
SAB_REACH='"$PCREC" -p rx -e utf8 -o "$REACH_TMP/o.c" --pattern '\''$|a'\'' && grep -q '\''DFA_PREFILTER "memchr-bounded"'\'' "$REACH_TMP/o.c" && echo REACH-SITE'
SAB_REACH_EXPECT='REACH-SITE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return pcrec_fact_nullable_before_high(cx);'
SAB_AFTER='    return pcrec_fact_nullable(cx);   /* SABOTAGE S5282 */'
