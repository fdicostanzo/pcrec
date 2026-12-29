# S5930 ([ENG-TDFA] step T2, lane tagt2fix, 2026-12-29; review r418) -- The walk no longer stops where no byte can change a group.
# Meant for `(\w+)=(?:ab|c)+` (tests/captures/finish_pops.py, or the check the suite word names).
SAB_ID="S5930-finish-c-walks-every-match-to-its-end"
SAB_FILE="src/gen/emit_finish.c"
SAB_SUITES="moving"
SAB_DESC=$'the walk no longer stops where no byte can change a group'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5930"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(\\\\w+)=(?:ab|c)+\' | grep -F $\'__groups(const\' >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    if (r->settled[s] >= 0) {\n        pcrec_sb_printf'
SAB_AFTER=$'    if (false && r->settled[s] >= 0) {   /* SABOTAGE S5930 */\n        pcrec_sb_printf'
SAB_FILE2="src/gen/emit_finish.c"
SAB_COUNT2=1
SAB_BEFORE2=$'        if (r->settled[q[i]] >= 0) {\n'
SAB_AFTER2=$'        if (false && r->settled[q[i]] >= 0) {   /* SABOTAGE S5930 */\n'
