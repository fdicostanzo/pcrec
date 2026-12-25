# S5417 ([ENG-TDFA] U4a, r359 REC-5, lane capu4a2, 2026-12-24) -- A SPAN WRITTEN BY `memcpy`.
#
# S5415's site and rule with a spelling the census did not read before r359:
# the walk's report keeps its writer call and adds a `memcpy` into the span
# array to its text.
SAB_ID='S5417-success-copied-by-memcpy'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='stmtwriter'
SAB_DESC='the cover walk'"'"'s report adds a memcpy into capture_spans to the emitted text; the one-writer census names the function'
SAB_DOC_FIGURE='docs/dev/lanes/capu4a2_report.md, "Checks run". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5417'
SAB_REACH='grep -q "^PASS: no span write" <(python3 -I "$TREE/tests/codegen/success_writer_scan.py" "$TREE") && echo REACH-CENSUS'
SAB_REACH_EXPECT='REACH-CENSUS'
SAB_EXPECT='DETECTED'
SAB_COUNT='1'
SAB_BEFORE='    emit_search_success(cx, c, "scan_position",
                        dfa_fragf(cx, "scan_position + %d", cv->end.k), "    ");'
SAB_AFTER='    pcrec_sb_puts(c, "    memcpy(capture_spans[0], capture_spans[0], 0);\n");   /* SABOTAGE S5417 */
    emit_search_success(cx, c, "scan_position",
                        dfa_fragf(cx, "scan_position + %d", cv->end.k), "    ");'
