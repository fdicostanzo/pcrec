#!/usr/bin/env bash
# S5845 -- a kit deny row's MEMFN_CLASS classification is deleted (the row stays in options.def).
# (Lane r62axfix, 2026-12-27; r62axestri's class fix: R-62's byte-table shipped with no classification.)
# Detector: tests/memfn/run_class_population.sh (make test-memfn-rows): list-axes memfn rows != MEMFN_CLASS keys.
SAB_ID="S5845-memfn-class-key-gone"
SAB_FILE="tests/axes/memfn_arm.py"
SAB_SUITES="mfclass"
SAB_DESC='the byte-table row'"'"'s MEMFN_CLASS classification is renamed away, so a kit deny row has no classification'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5845."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    **{("byte-table", ly): ("DIFFER",'
SAB_AFTER='    **{("byte-table-GONE", ly): ("DIFFER",   # SABOTAGE S5845'
