# S5920 ([ENG-TDFA] step T2, lane tagt2, 2026-12-29) -- The two edges of a moving group are written into each other's place.
# Meant for `(\w+)=(\d+)` (tests/captures/finish_pops.py).
SAB_ID="S5920-finish-c-moving-edge-swapped"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="moving"
SAB_DESC=$'the two edges of a moving group are written into each other\'s place'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5920"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(\\\\w+)=(\\\\d+)\' | grep -F "__groups(const" >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'2 * (finish->marks[n] - 1) + j);'
SAB_AFTER=$'2 * (finish->marks[n] - 1) + 1 - j);   /* SABOTAGE S5920 */'
