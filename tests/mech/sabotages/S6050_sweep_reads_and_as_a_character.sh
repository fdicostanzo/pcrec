#!/usr/bin/env bash
# S6050 (lane featmix, 2026-12-31) -- [FEATURE-MIX] what the sweep did before the set. Detector: mixed_check.py's sweep line, by the module stamp.
SAB_ID="S6050-sweep-reads-and-as-a-character"
SAB_FILE="scripts/emit_sweep.py"
SAB_SUITES="mixed"
SAB_DESC='the sweep'"'"'s argv streams compile every row under `all`, where `&` is a plain character'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/featmix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6050."
SAB_REACH_POP='tests/mixed/filters.rxt|^features all,bool-ops$|20'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return getattr(pattern, "features", "all")'
SAB_AFTER='    return "all"'
