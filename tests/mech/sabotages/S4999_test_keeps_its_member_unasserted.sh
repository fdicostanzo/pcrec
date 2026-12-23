#!/usr/bin/env bash
# S4999 (lane bool7c, 2026-12-22; docs/design/checkers/span_row.md, unit U7c) -- TEST KEEPS ITS MEMBERS AND THE ACCEPT ASSERTION IS GONE.
#
# What S4998's assertion protects from. The closure keeps such an accept as a tentative one that nothing resolves, so even `a&a` finds no
# match (the model's machine, which has no tentative accepts, needs text after the span). Detector: wrong answers, `a&a` among
# them, and for most other programs, both pins included, a refusal by a limit: the members kept make the machine grow without end.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S4999-test-keeps-its-member-unasserted"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="boolops"
SAB_DESC='pay_test copies every member through; clo_accept no longer looks for a span'"'"'s member'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7c_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4999."
SAB_REACH_POP='tests/bool_ops/span_check.c|"[(][?]:a[+]&[(][?]:aa[)][*][)]b"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (ci < c || ci >= c + k) {
            pr->tmp[PAY_OBL + 2 * n] = ci;
            pr->tmp[PAY_OBL + 2 * n++ + 1] = q;
            continue;
        }
'
SAB_AFTER='        pr->tmp[PAY_OBL + 2 * n] = ci;
        pr->tmp[PAY_OBL + 2 * n++ + 1] = q;
        if (ci < c || ci >= c + k) continue;
'
SAB_FILE2="src/ir/dfa.c"
SAB_COUNT2=1
SAB_BEFORE2='    DFA_INVARIANT(cl->cx, !cp->pr->spans || !pay_spans(cp->pr, pid),'
SAB_AFTER2='    DFA_INVARIANT(cl->cx, true || !cp->pr->spans || !pay_spans(cp->pr, pid),'
