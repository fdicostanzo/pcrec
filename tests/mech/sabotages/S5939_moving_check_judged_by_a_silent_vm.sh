# S5939 ([ENG-TDFA] step T2, lane tagt2fix, 2026-12-29; review r418) -- A forced VM that printed nothing passes as a witness.
# Meant for `(\w+)=(\d+)` (tests/captures/finish_pops.py, or the check the suite word names).
SAB_ID="S5939-moving-check-judged-by-a-silent-vm"
SAB_FILE="tests/captures/moving_check.py"
SAB_SUITES="moving"
SAB_DESC=$'a forced VM that printed nothing passes as a witness'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5939"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(\\\\w+)=(\\\\d+)\' | grep -F $\'__groups(const\' >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    if not len(subs) == len(got) == len(vm):\n'
SAB_AFTER=$'    if False:  # SABOTAGE S5939\n'
