# S5795 ([ENG-TDFA], D241, lane caprepb, 2026-12-27) -- THE PER-GROUP FILL SPELLS A CORRECT STORE BY ITSELF (r400 F2).
# The emitted text is the right one, so only the one-writer census can see that the store has two homes.
SAB_ID="S5795-fill-spells-the-end-itself"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="stmtwriter"
SAB_DESC='the fill writes the unsigned store by a format of its own instead of through span_store; the census counts the calls and refuses the format'
SAB_DOC_FIGURE="docs/dev/lanes/caprepb_report.md, Checks run. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5795"
SAB_REACH='grep -q "^PASS: no span write" <(python3 -I "$TREE/tests/codegen/success_writer_scan.py" "$TREE") && echo REACH-UNSIGNED-END'
SAB_REACH_EXPECT="REACH-UNSIGNED-END"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='span_store(cx, s->spans, n, j == 1, v));'
SAB_AFTER='pcrec_sb_fragf(&cx->arena, j ? "%s = (unsigned __PTRDIFF_TYPE__)(%s);" : "%s = %s;", pcrec_span_slot(cx, s->spans, n, j == 1), v));   /* SABOTAGE S5795 */'
