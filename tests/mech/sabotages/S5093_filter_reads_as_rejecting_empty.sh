#!/usr/bin/env bash
# S5093 (lane bool7d, 2026-12-23; docs/design/checkers/span_row.md, unit U7d) -- A FILTER THAT LETS THE EMPTY STRETCH THROUGH IS READ AS TURNING IT AWAY, so find-all loses the match after an empty one.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the emitted C of the `core`, `loop` and `alts` families, and the check `retry`.
SAB_ID="S5093-filter-reads-as-rejecting-empty"
SAB_FILE="src/facts/widths.c"
SAB_SUITES="boolops"
SAB_DESC='rejects_empty compares the polarity the wrong way round'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7d_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5093."
SAB_REACH_POP='tests/bool_ops/run_bool_ops_tests.sh|^a[*]&~aa	1|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (pcrec_nullable(f->body) == f->neg) return true;'
SAB_AFTER='        if (pcrec_nullable(f->body) != f->neg) return true;'
