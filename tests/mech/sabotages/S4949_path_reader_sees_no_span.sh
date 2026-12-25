#!/usr/bin/env bash
# S4949 (lane bool7b, 2026-12-22; docs/design/checkers/span_row.md, unit U7b) -- ONE PATH READER OF THREE SEES NOTHING WHERE THE `&` STANDS (`ps_node`; `item_first` and `first_eval` still answer).
# The cut is not dropped: the readers' tie answers with an internal error, so this row tests that tie.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, `(?>a+)(?:(?:a&a)\b|x)c`: an internal error instead of row 9.
# THE GATE IS THE REACH. The walk summarises an item holding no gate from its first set and never asks `ps_node` about it
# (`pss_cat_step`, since possquad met the `&` work at e94a7cc0b; the older witnesses `(?>a+)(?:a&a)b` went quiet there).
# So the witness needs a gate (`\b`) in the same item as the `&`. No stamp says `ps_node` was asked: the reach lines below
# hold the witness in the suite and on row 9; an UNDETECTED verdict is what says the walk stopped asking.
SAB_ID="S4949-path-reader-sees-no-span"
SAB_FILE="src/opt/possessify.c"
SAB_SUITES="boolops"
SAB_DESC='ps_node answers empty for an A_BOOL'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7b_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4949."
SAB_REACH='"$PCREC" --features all,bool-ops -p rx -o - --pattern '\''(?>a+)(?:(?:a&a)\b|x)c'\'' 2>&1 || :'
SAB_REACH_EXPECT="this atomic group needs the VM engine, which cannot run '&' (pattern offset 0)"
SAB_REACH_POP='tests/bool_ops/refusals.tsv|^9.-.*a&a[)]..[|]x|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    case A_CAP: case A_BOOL: case A_ATOMIC:
        return ps_node(P, a->l);'
SAB_AFTER='    case A_BOOL:
        r.nullable = true;
        return r;
    case A_CAP: case A_ATOMIC:
        return ps_node(P, a->l);'
