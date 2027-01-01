#!/usr/bin/env bash
# S6051 (lane featmix, 2026-12-31) -- [FEATURE-MIX] a kind at 0. Detector: the floor table names the kind for each reader (the stale .rxt line is red too).
SAB_ID="S6051-from-start-kind-at-zero"
SAB_FILE="tests/mixed/mixed_set.py"
SAB_SUITES="mixed"
SAB_DESC='the set'"'"'s only `\G` beside an `&` loses its `\G`, so that kind stands at 0'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/featmix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6051."
SAB_REACH_POP='tests/mixed/floors.tsv|^from-start-G|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='('"'"'list-from-start'"'"', r'"'"'\G(?:\d+&~13),?'"'"''
SAB_AFTER='('"'"'list-from-start'"'"', r'"'"'(?:\d+&~13),?'"'"''
