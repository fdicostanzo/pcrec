#!/usr/bin/env bash
# S6056 (lane featmix, 2026-12-31) -- [FACT-PROOF] a filter that says too much. Detector: WRONG lines whose judge finds the fact true of the text (`the claim is written wrongly`).
SAB_ID="S6056-length-claim-one-too-long"
SAB_FILE="tests/factproof/fact_proof.py"
SAB_SUITES="factproof"
SAB_DESC='the claim of a length asks for one byte more than the fact states'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/featmix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6056."
SAB_REACH_POP='tests/factproof/floors.tsv|width|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='yield ('"'"'width'"'"', length(lo, hi),'
SAB_AFTER='yield ('"'"'width'"'"', length(lo + 1, hi and hi + 1),'
