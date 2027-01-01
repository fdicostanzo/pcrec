#!/usr/bin/env bash
# S6059 (lane featmixfix, 2026-12-31) -- [FACT-PROOF] (r449 F3) a filter written too weakly on one side. Detector: the twin of that bound stops reading `some`, under the floor of `twin width`.
SAB_ID="S6059-length-claim-without-upper-bound"
SAB_FILE="tests/factproof/fact_proof.py"
SAB_SUITES="factproof"
SAB_DESC='the claim of a length drops the upper bound, so a false upper bound is proved'
SAB_DOC_FIGURE="Validated at landing (docs/dev/lanes/featmixfix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6059."
SAB_REACH_POP='tests/factproof/floors.tsv|twin width|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='return '"'"'~(?s-i:.{%d,%s})'"'"' % (lo, '"'"''"'"' if hi is None else hi)'
SAB_AFTER='return '"'"'~(?s-i:.{%d,%s})'"'"' % (lo, '"'"''"'"')'
