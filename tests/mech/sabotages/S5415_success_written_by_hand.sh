# S5415 ([ENG-TDFA] U4a, lane capu4a, 2026-12-24) -- A DFA SUCCESS SITE WRITES ITS OWN SPAN (S1135's shape).
#
# S1135 plants the same text and is caught by its answers, on the one pattern
# that reaches the `cover` walk with a group. This row holds the STATIC rule:
# the one-writer census sees the hand write whatever pattern reaches it.
SAB_ID='S5415-success-written-by-hand'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='stmtwriter'
SAB_DESC='the cover walk'"'"'s report writes capture_spans[0] by hand instead of through pcrec_emit_dfa_success; the one-writer census names the function'
SAB_DOC_FIGURE='docs/dev/lanes/capu4a_report.md, "Checks run". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5415'
SAB_REACH='grep -q "^PASS: every DFA success" <(python3 -I "$TREE/tests/codegen/success_writer_scan.py" "$TREE") && echo REACH-CENSUS'
SAB_REACH_EXPECT='REACH-CENSUS'
SAB_EXPECT='DETECTED'
SAB_COUNT='1'
SAB_BEFORE='    emit_search_success(cx, c, "scan_position",
                        dfa_fragf(cx, "scan_position + %d", cv->end.k), "    ");'
SAB_AFTER='    pcrec_sb_printf(c, "    if (capture_spans) { capture_spans[0][0] = (ptrdiff_t)scan_position;"
                    " capture_spans[0][1] = (ptrdiff_t)(scan_position + %d); }\n    return 1;\n",
                    cv->end.k);   /* SABOTAGE S5415 */'
