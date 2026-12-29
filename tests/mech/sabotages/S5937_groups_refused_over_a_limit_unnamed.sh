# S5937 ([ENG-TDFA] step T2, lane tagt2fix, 2026-12-29; review r418) -- The refusal for a machine over a limit names neither the limit nor its option.
# Meant for `((a)|ab){0,20}c` (tests/captures/finish_pops.py, or the check the suite word names).
SAB_ID="S5937-groups-refused-over-a-limit-unnamed"
SAB_FILE="src/opt/mark_finish.c"
SAB_SUITES="moving"
SAB_DESC=$'the refusal for a machine over a limit names neither the limit nor its option'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5937"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'((a)|ab){0,4000}c\' 2>&1 | grep -E \'cannot report\' >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'"%s is over a limit (%s)", what,\n                          pcrec_decline_limit_text(cx));'
SAB_AFTER=$'"%s is over a limit", what);   /* SABOTAGE S5937 */'
