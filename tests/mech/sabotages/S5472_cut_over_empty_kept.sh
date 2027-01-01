#!/usr/bin/env bash
# S5472 (K263, lane k263 2026-12-25; src/opt/derive.c, the prune's atomic rule) -- a cut whose body the split derivation pruned to EMPTY stays in the part `q`, which then needs the VM: `(?:c\G)?+` is refused with an internal error.
# Detectors: tests/assertions/never_item.rxt (harness) and tests/compound/check_cut_parts.py (compound; its ALWAYS list holds the witness).
SAB_ID='S5472-cut-over-empty-kept'
SAB_FILE='src/opt/derive.c'
SAB_SUITES='compound harness'
SAB_GROUPS="compound:K263"
SAB_HARNESS_TARGET='tests/assertions/never_item.rxt'
SAB_DESC='a cut whose body the split derivation pruned to EMPTY stays in the part `q`, which then needs the VM: `(?:c\G)?+` is refused with an internal error'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5472.'
SAB_REACH='"$PCREC" -p rx --features all -o - --pattern "a*(?:c\G)?+\$" | grep -o "RX_COMPOUND \"[a-z]*\"" | head -1'
SAB_REACH_EXPECT='RX_COMPOUND "split"'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (is_never_leaf(b.a) || b.a->k == A_EMPTY)'
SAB_AFTER='        if (is_never_leaf(b.a))   /* SABOTAGE S5472 */'
