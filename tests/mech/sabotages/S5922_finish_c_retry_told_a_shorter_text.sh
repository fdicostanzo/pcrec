# S5922 ([ENG-TDFA] step T2, lane tagt2fix, 2026-12-29; review r418) -- The walk of a retry is told that the text ends where its match does.
# Meant for `(?:|(a)$|a)` (tests/captures/finish_pops.py, or the check the suite word names).
SAB_ID="S5922-finish-c-retry-told-a-shorter-text"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="moving"
SAB_DESC=$'the walk of a retry is told that the text ends where its match does'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5922"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(?:|(a)$|a)\' | grep -F $\'__groups(const\' >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'.ret = "(ptrdiff_t)(last_accept_position - search_from)", .ind = "    ",\n        .subject = "subject", .length = "subject_length"'
SAB_AFTER=$'.ret = "(ptrdiff_t)(last_accept_position - search_from)", .ind = "    ",\n        .subject = "subject", .length = "last_accept_position"   /* SABOTAGE S5922 */'
