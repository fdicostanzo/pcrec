#!/usr/bin/env bash
# S6052 (lane featmix, 2026-12-31) -- [FEATURE-MIX] the ordinary run and every axis drop the set while each named file still passes. Detector: the population check.
SAB_ID="S6052-corpus-run-leaves-the-set-out"
SAB_FILE="tests/harness/run.sh"
SAB_SUITES="mixed"
SAB_DESC='the harness'"'"'s default population excludes tests/mixed/'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/featmix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6052."
SAB_REACH_POP='tests/mixed/mixed_check.py|RXT_LIST_POPULATION|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    while IFS= read -r f; do files+=("$f"); done \
        < <(find "$ROOT_DIR/tests" -name '"'"'*.rxt'"'"' \
'
SAB_AFTER='    while IFS= read -r f; do files+=("$f"); done \
        < <(find "$ROOT_DIR/tests" -name '"'"'*.rxt'"'"' -not -path "*/mixed/*" \
'
