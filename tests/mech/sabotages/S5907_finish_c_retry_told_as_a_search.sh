# S5907 ([ENG-TDFA] step T2, lane tagt2, 2026-12-29) -- The retry after an empty match enters the finish at the ordinary start.
# Meant for `(a)??` (tests/captures/finish_pops.py).
SAB_ID="S5907-finish-c-retry-told-as-a-search"
SAB_FILE="src/gen/emit_finish.c"
SAB_SUITES="moving"
SAB_DESC=$'the retry after an empty match enters the finish at the ordinary start'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5907"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(a)??\' | grep -F "__groups(const" >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'s->retry ? ", 1" : ", 0"'
SAB_AFTER=$'s->retry ? ", 0" : ", 0"   /* SABOTAGE S5907 */'
