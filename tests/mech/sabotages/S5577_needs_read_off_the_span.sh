#!/usr/bin/env bash
# S5577 (lane joinphase1, 2026-12-26; docs/design/choice_join_plan.md phase 1) -- "DOES THE SCAN REFUSE A TEXT WITHOUT THE NEEDED TEXT" IS READ OFF THE
# SPAN: a scan wider than the pattern is said to refuse nothing, the two facts taken for one. Detector:
# tests/core/scan_asks_check.py, the witness `(?>ab|a)c`, whose hand-written answer is yes.
SAB_ID="S5577-needs-read-off-the-span"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="core"
SAB_DESC='the listing says of every scan wider than the pattern that it does not refuse a text without the needed text'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5577."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='           (scan_span_is_match(cx) ||
            pcrec_fact_search_needs_stated(cx) == PF_NEEDS_YES);'
SAB_AFTER='           scan_span_is_match(cx);   /* SABOTAGE S5577 */'
