#!/usr/bin/env bash
# S5244 (lane bool7efix, 2026-12-23; docs/dev/reviews/2026-12-23-r316-bool7e-pages.md, R7) -- THE SPEC PAGE QUOTES AN ANSWER THAT pages.rxt DOES NOT HOLD.
#
# Detector: tests/bool_ops/pages_check.py through tests/bool_ops/run_bool_ops_tests.sh, the `spec table` lines.
SAB_ID="S5244-bool-pages-spec-answer"
SAB_FILE="docs/spec/pattern_language.md"
SAB_SUITES="boolops"
SAB_DESC="the example table of 7.13 quotes a different span for its first row"
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7efix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5244."
SAB_REACH_POP='tests/bool_ops/pages.rxt|^pattern a[+]&aa$|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='| `aaaa` | `[0, 2)` | the filter fixes the length |'
SAB_AFTER='| `aaaa` | `[0, 3)` | the filter fixes the length |'
