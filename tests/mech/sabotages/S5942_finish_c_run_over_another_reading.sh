# S5942 ([ENG-TDFA] step T2, lane tagt2fix, 2026-12-29; review r418) -- A run of steps goes on into a state where the match may end otherwise.
# Meant for `(k*)(?:b(?:c(?:d(e*))?)?)?` (tests/captures/finish_pops.py, or the check the suite word names).
SAB_ID="S5942-finish-c-run-over-another-reading"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="moving"
SAB_DESC=$'a run of steps goes on into a state where the match may end otherwise'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5942"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(k*)(?:b(?:c(?:d(e*))?)?)?\' | grep -F $\'__groups(const\' >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$' && k->plain && k->end == end) {'
SAB_AFTER=$' && k->plain) {   /* SABOTAGE S5942 */'
