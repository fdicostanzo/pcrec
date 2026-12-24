#!/usr/bin/env bash
# S5226 (lane k50harvest, 2026-12-23) -- a utf8-only test is emitted beside the offset-0 rule, so only patterns that carry the start gate have it.
#
# Detector: the start gate's vocabulary: no byte artifact emits the line
# (tests/codegen/enc_hot_loop.py, DD12a(i) of run_encoding_checks.sh).
SAB_ID="S5226-gate-hides-conditional"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="encoding"
SAB_DESC='a utf8-only test is emitted beside the offset-0 rule, so only patterns that carry the start gate have it'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5226. First run: docs/dev/lanes/k50harvest_report.md.'
SAB_REACH='"$PCREC" --features all -p rx -e utf8 -o "$REACH_TMP/o.c" --pattern '\''a*'\'' && grep -q '\''== 0 \&\& !('\'' "$REACH_TMP/o.c" && echo REACH-GATE'
SAB_REACH_EXPECT='REACH-GATE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            pcrec_sb_printf(c, "%sif (%s == 0 && !(%s)) do %s++; while (!(%s));\n",
                            indent, posvar, g, posvar, g);
            break;'
SAB_AFTER='            pcrec_sb_printf(c, "%sif (%s == 0 && !(%s)) do %s++; while (!(%s));\n",
                            indent, posvar, g, posvar, g);
            pcrec_sb_printf(c, "%sif (%s == (size_t)-2) return 0;\n", indent, posvar);   /* SABOTAGE S5226 */
            break;'
