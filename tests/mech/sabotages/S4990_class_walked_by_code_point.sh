#!/usr/bin/env bash
# S4990 (lane bool7bfix, 2026-12-22; review r298) -- THE RESOLVER STEPS THROUGH EVERY CODE POINT OF A CLASS: `.` under utf8 is a million steps (F1). No answer moves.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, resolver_check.c, the counted cost of dots in utf8.
SAB_ID="S4990-class-walked-by-code-point"
SAB_FILE="src/opt/span.c"
SAB_SUITES="boolops"
SAB_DESC='a class range past 255 is walked to its end'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7bfix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4990."
SAB_REACH_POP='tests/bool_ops/resolver_check.c|dots\(100, PCREC_ENC_UTF8\)|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        const unsigned top = iv.hi < 256 ? iv.hi : 255;
        if (iv.hi > 255) r |= EDGE_OTHER;
        for (unsigned c = iv.lo; c <= top && r != (EDGE_NL | EDGE_OTHER); c++)
            r |= cls_has(nl, c) ? EDGE_NL : EDGE_OTHER;'
SAB_AFTER='        const unsigned top = iv.hi;
        for (unsigned c = iv.lo; c <= top && r != (EDGE_NL | EDGE_OTHER); c++)
            r |= c < 256 && cls_has(nl, c) ? EDGE_NL : EDGE_OTHER;'
