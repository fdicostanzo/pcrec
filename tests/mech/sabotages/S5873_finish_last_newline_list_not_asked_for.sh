# S5873 ([ENG-TDFA] step T1, lane tagt1fix, 2026-12-29) -- The question whether a machine has operation lists leaves the step over the last newline out (r416 F1).
# Red on `(?:a$(\n)|b$\n)` (tests/captures/finish_pops.py).
SAB_ID="S5873-finish-last-newline-list-not-asked-for"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="finish"
SAB_DESC='the question whether a machine has operation lists leaves the step over the last newline out (r416 F1)'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5873"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o - --pattern "(?:a\$(\\n)|b\$\\n)" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='c < pcrec_dfa_ncell(d); c++)'
SAB_AFTER='c < d->ncls; c++)   /* SABOTAGE S5873 */'
