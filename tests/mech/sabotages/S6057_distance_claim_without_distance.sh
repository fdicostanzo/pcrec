#!/usr/bin/env bash
# S6057 (lane featmix, 2026-12-31) -- [FACT-PROOF] a filter that says too little. Detector: its twins stop reading `some`, under their floor.
SAB_ID="S6057-distance-claim-without-distance"
SAB_FILE="tests/factproof/fact_proof.py"
SAB_SUITES="factproof"
SAB_DESC='the claim of a distance accepts the byte anywhere, so it is always proved'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/featmix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6057."
SAB_REACH_POP='tests/factproof/floors.tsv|twin distance|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='return '"'"'~(?s-i:[^%s]{0,%d}%s.*)'"'"' % (X(b), k, X(b))'
SAB_AFTER='return '"'"'~(?s-i:[^%s]*%s.*)'"'"' % (X(b), X(b))'
