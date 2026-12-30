# S5914 ([ENG-TDFA] step T2, lane tagt2, 2026-12-29) -- An edge that lies k bytes before the match's end is given k bytes after it.
# Meant for `x(a+)(b+)(c)` (tests/captures/finish_pops.py).
SAB_ID="S5914-finish-c-end-constant-with-the-wrong-sign"
SAB_FILE="src/gen/emit_finish.c"
SAB_SUITES="moving"
SAB_DESC=$'an edge that lies k bytes before the match\'s end is given k bytes after it'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5914"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'x(a+)(b+)(c)\' | grep -F "__groups(const" >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'plus(w, "match_end", -c[PCREC_MV_K])'
SAB_AFTER=$'plus(w, "match_end", c[PCREC_MV_K])   /* SABOTAGE S5914 */\n                     '
