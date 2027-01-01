#!/usr/bin/env bash
# S6070 (lane featmixfix, 2026-12-31) -- [FEATURE-MIX] (r449 F4) the fault of S6050 one call later, past every helper. Detector: mixed_check.py runs the program and finds no count.
SAB_ID="S6070-sweep-main-drops-the-features"
SAB_FILE="scripts/emit_sweep.py"
SAB_SUITES="mixed"
SAB_DESC='the sweep'"'"'s main() turns every row back to plain bytes'
SAB_DOC_FIGURE="Validated at landing (docs/dev/lanes/featmixfix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6070."
SAB_REACH_POP='tests/mixed/mixed_check.py|^def program[(]|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    patterns = with_known_features(patterns, (ref_bin, tree_bin), args.timeout)
'
SAB_AFTER='    patterns = [(f, k, bytes(p)) for f, k, p in patterns]
'
