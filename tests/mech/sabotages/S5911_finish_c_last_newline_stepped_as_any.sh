# S5911 ([ENG-TDFA] step T2, lane tagt2, 2026-12-29) -- The step over the last newline is taken as over any other newline.
# Meant for `(?:(a)$|(a))(\n)?` (tests/captures/finish_pops.py).
SAB_ID="S5911-finish-c-last-newline-stepped-as-any"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="moving"
SAB_DESC=$'the step over the last newline is taken as over any other newline'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5911"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(?:(a)$|(a))(\\\\n)?\' | grep -F "__groups(const" >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    if (s->has_last_nl) write_if'
SAB_AFTER=$'    if (s->has_last_nl && false)   /* SABOTAGE S5911 */\n        write_if'
