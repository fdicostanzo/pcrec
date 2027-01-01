# One start is no loop: gcc unrolls a loop of one round, and `^(?:[a-f]\d){500}$` takes it over a minute instead of half a second.
# run_assertions_tests.sh bounds that compile.
SAB_ID="S6100-walker-loop-over-one-start"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="assertions"
SAB_DESC=$'the `^` walker writes a loop over its one start'
SAB_DOC_FIGURE="docs/dev/lanes/walkerc_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6100"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern $\'^(?:[a-f]\\\\d){500}$\' | grep -F $\'    } while (0);\' >/dev/null && echo REACH-ONE-START'
SAB_REACH_EXPECT="REACH-ONE-START"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    if (a_bot)\n        pcrec_sb_printf(c, "    start = %s;'
SAB_AFTER=$'    a_bot = false;   /* SABOTAGE S6100 */\n    if (a_bot)\n        pcrec_sb_printf(c, "    start = %s;'
