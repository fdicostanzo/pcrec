# S5943 ([ENG-TDFA] step T2, lane tagt2fix, 2026-12-29; review r418) -- Each byte of a literal is a state of its own again.
# Meant for `(?:(a)bcd|k)*x` (tests/captures/finish_pops.py, or the check the suite word names).
SAB_ID="S5943-finish-c-a-state-for-every-byte"
SAB_FILE="src/gen/emit_finish.c"
SAB_SUITES="moving"
SAB_DESC=$'each byte of a literal is a state of its own again'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5943"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(?:(a)bcd|k)*x\' | grep -F $\'__groups(const\' >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    if (n < 2) return false;\n'
SAB_AFTER=$'    if (n < 100000) return false;   /* SABOTAGE S5943 */\n'
