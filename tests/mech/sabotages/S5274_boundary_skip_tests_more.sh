#!/usr/bin/env bash
# S5274 (lane k50fix, 2026-12-23) -- the attempt loop's boundary skip also tests something else.
#
# Detector: the start gate's vocabulary: a guard goes only if it is exactly the boundary test
# (tests/codegen/enc_hot_loop.py, DD12a(i) of run_encoding_checks.sh; review r319).
SAB_ID="S5274-boundary-skip-tests-more"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="encoding"
SAB_DESC='the attempt loop'\''s boundary skip also tests something else'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5274. First run: docs/dev/lanes/k50fix_report.md.'
SAB_REACH='"$PCREC" --features all -fno-one-pass-caret -p rx -e utf8 -o "$REACH_TMP/o.c" --pattern '\''(?m)^a|\B'\'' && grep -q '\''start > search_from \&\& !('\'' "$REACH_TMP/o.c" && echo REACH-SITE'
SAB_REACH_EXPECT='REACH-SITE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                "        if (start > search_from && !(%s)) continue;\n", sbnd);'
SAB_AFTER='                "        if (start > search_from && !(%s || start == (size_t)-2)) continue;\n", sbnd);   /* SABOTAGE S5274 */'
