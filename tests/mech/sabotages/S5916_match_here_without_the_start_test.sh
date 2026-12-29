# S5916 ([ENG-TDFA] step T2, lane tagt2, 2026-12-29) -- Match-here of a pattern with moving groups takes a match that starts later.
# Meant for `(?m)^(.*),(.*)$` (tests/captures/finish_pops.py).
SAB_ID="S5916-match-here-without-the-start-test"
SAB_FILE="src/gen/emit_comb.c"
SAB_SUITES="moving"
SAB_DESC=$'match-here of a pattern with moving groups takes a match that starts later'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5916"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(?m)^(.*),(.*)$\' | grep -F "__groups(const" >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'        "    if (found < 0) return (ptrdiff_t)found;\\n"\n        "    if (found != 1 || (size_t)capture_spans[0][0] != ctx->pos) return -1;\\n"\n        "    return capture_spans[0][1] - capture_spans[0][0];\\n"\n        "}\\n", cx->opt->prefix);\n'
SAB_AFTER=$'        "    if (found != 1) return -1;\\n"   /* SABOTAGE S5916 */\n        "    return capture_spans[0][1] - capture_spans[0][0];\\n"\n        "}\\n", cx->opt->prefix);\n'
