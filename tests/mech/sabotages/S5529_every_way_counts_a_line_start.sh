#!/usr/bin/env bash
# S5529 (lane caretua1, unit U-A1; docs/design/caret_scan_design.md) -- the "every way passes a start anchor" walk counts a multiline `^`.
# Witness: tests/codegen/run_facts_checks.sh, [facts-scan]: `(?m)^abc` ends in the driver's internal error, which holds this walk alone to the machine built.
SAB_ID="S5529-every-way-counts-a-line-start"
SAB_FILE="src/facts/startanch.c"
SAB_SUITES="facts"
SAB_DESC='the "every way passes a start anchor" walk counts a multiline `^`'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5529."
SAB_REACH_POP='tests/codegen/run_facts_checks.sh|^echo "REACH: .nsc .facts-scan. pattern|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            case CTX_PIN_END:
            case CTX_CONTEXT:
                return acc;'
SAB_AFTER='            case CTX_PIN_END:
            case CTX_CONTEXT:
                if (ctxfn_reads_absent_prev(a->u.ctx.fn)) acc.bits |= SA_ANY;   /* SABOTAGE S5529 */
                return acc;'
