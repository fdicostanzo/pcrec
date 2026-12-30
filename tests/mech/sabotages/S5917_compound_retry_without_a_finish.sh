# S5917 ([ENG-TDFA] step T2, lane tagt2, 2026-12-29) -- A compound whose own retry reports groups is given no walk to find them.
# Meant for `a*(c^)?+$` (tests/captures/finish_pops.py).
SAB_ID="S5917-compound-retry-without-a-finish"
SAB_FILE="src/core/compile.c"
SAB_SUITES="moving"
SAB_DESC=$'a compound whose own retry reports groups is given no walk to find them'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5917"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'a*(c^)?+$\' | grep -F "__groups(const" >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'        if (!cx.job->comp_shell || pcrec_iter_retry_of(&cx)->needs)\n'
SAB_AFTER=$'        if (!cx.job->comp_shell)   /* SABOTAGE S5917 */\n'
