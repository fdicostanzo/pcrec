# S5940 ([ENG-TDFA] step T2, lane tagt2fix, 2026-12-29; review r418) -- An answer of the forced VM that is a budget spent counts as judged.
# Meant for `(\w+)=(\d+)` (tests/captures/finish_pops.py, or the check the suite word names).
SAB_ID="S5940-moving-check-counts-a-spent-budget-as-a-verdict"
SAB_FILE="tests/captures/moving_check.py"
SAB_SUITES="moving"
SAB_DESC=$'an answer of the forced VM that is a budget spent counts as judged'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5940"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(\\\\w+)=(\\\\d+)\' | grep -F $\'__groups(const\' >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'            if \'rc-\' in y:\n                continue\n            judged += 1\n'
SAB_AFTER=$'            judged += 1  # SABOTAGE S5940\n            if \'rc-\' in y:\n                continue\n'
