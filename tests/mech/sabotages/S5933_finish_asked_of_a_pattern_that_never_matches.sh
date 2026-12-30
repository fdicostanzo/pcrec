# S5933 ([ENG-TDFA] step T2, lane tagt2fix, 2026-12-29; review r418) -- A pattern no text matches is asked for a walk over its matches, and refused.
# Meant for `(a)?(?!)b` (tests/captures/finish_pops.py, or the check the suite word names).
SAB_ID="S5933-finish-asked-of-a-pattern-that-never-matches"
SAB_FILE="src/opt/mark_finish.c"
SAB_SUITES="fixedcaps"
SAB_DESC=$'a pattern no text matches is asked for a walk over its matches, and refused'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5933"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(a)?(?!)b\' 2>&1 | grep -E \'cannot report|RX_ENGINE "dfa"\' >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$' ||\n        pcrec_fact_never_matches(cx) == PF_NEVER_MACHINE)\n'
SAB_AFTER=$')   /* SABOTAGE S5933 */\n'
