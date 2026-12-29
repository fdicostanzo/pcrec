# S5862 ([ENG-TDFA] step T1, lane tagt1, 2026-12-29) -- Every start is built as the one at offset 0, whatever byte stands before S (design plant `ctx`).
# Meant for `(?:(?<=a)(b)|(b))` (tests/captures/finish_pops.py).
SAB_ID="S5862-finish-entered-as-if-S-were-0"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="finish"
SAB_DESC='every start is built as the one at offset 0, whatever byte stands before S (design plant `ctx`)'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5862"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o /dev/null --pattern "(?:(?<=a)(b)|(b))" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'&root, NULL, 1, 0, k == 0, false,\n                                 k == 0 ? UPC_PLAIN : k - 1, sc);'
SAB_AFTER=$'&root, NULL, 1, 0, k >= 0, false,\n                                 UPC_PLAIN, sc);   /* SABOTAGE S5862 */'
