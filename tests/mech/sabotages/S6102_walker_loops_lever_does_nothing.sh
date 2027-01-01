# The lever that writes the walker without loops has to move something, or its arm of the axis sweep compares a text with itself.
# state_code_check.py counts the texts it moves.
SAB_ID="S6102-walker-loops-lever-does-nothing"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="core"
SAB_DESC=$'the lever no-walker-loops changes no text'
SAB_DOC_FIGURE="docs/dev/lanes/walkerc_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6102"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'!pcrec_cx_xhas(cx, PCREC_XKEY(WALKER_LOOPS))'
SAB_AFTER=$'(!pcrec_cx_xhas(cx, PCREC_XKEY(WALKER_LOOPS)) || cx)   /* SABOTAGE S6102 */'
