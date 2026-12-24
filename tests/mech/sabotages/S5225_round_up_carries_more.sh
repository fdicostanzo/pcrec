#!/usr/bin/env bash
# S5225 (lane k50harvest, 2026-12-23) -- the round-up to a character start also tests something else under utf8.
#
# Detector: the strict bar: only the round-up statement itself is encoding-owned, not its neighbours
# (tests/codegen/enc_hot_loop.py, DD12a(i) of run_encoding_checks.sh).
SAB_ID="S5225-round-up-carries-more"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="encoding"
SAB_DESC='the round-up to a character start also tests something else under utf8'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5225. First run: docs/dev/lanes/k50harvest_report.md.'
SAB_REACH='"$PCREC" --features all -p rx -e utf8 -o "$REACH_TMP/o.c" --pattern '\''needle|haystack'\'' && grep -q '\''while (!('\'' "$REACH_TMP/o.c" && echo REACH-ROUNDUP'
SAB_REACH_EXPECT='REACH-ROUNDUP'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        pcrec_sb_printf(c, "%swhile (!(%s)) %s++;\n", indent, g, posvar);
        return;'
SAB_AFTER='        pcrec_sb_printf(c, "%swhile (!(%s)) %s++;\n", indent, g, posvar);
        pcrec_sb_printf(c, "%sif (%s == (size_t)-2) return 0;\n", indent, posvar);   /* SABOTAGE S5225 */
        return;'
