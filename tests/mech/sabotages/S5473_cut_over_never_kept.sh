#!/usr/bin/env bash
# S5473 (K263, lane k263 2026-12-25; src/opt/derive.c, the prune's atomic rule) -- a cut whose body the split derivation pruned to the never node stays in the part `q`, which then needs the VM: `(?:c^|\Gb)++` is refused with an internal error.
# Detectors: tests/assertions/never_item.rxt (harness) and tests/compound/check_cut_parts.py (compound; its ALWAYS list holds the witnesses, `(?:c^|\Gb)++` and `(?>(?:c^|\Gb)+)`; the .rxt holds both).
SAB_ID='S5473-cut-over-never-kept'
SAB_FILE='src/opt/derive.c'
SAB_SUITES='compound harness'
SAB_GROUPS="compound:K263"
SAB_HARNESS_TARGET='tests/assertions/never_item.rxt'
SAB_DESC='a cut whose body the split derivation pruned to the never node stays in the part `q`, which then needs the VM: `(?:c^|\Gb)++` is refused with an internal error'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5473.'
SAB_REACH='"$PCREC" -p rx --features all -o - --pattern "(?:c^|\Gb)++" | grep -o "RX_COMPOUND \"[a-z]*\"" | head -1'
SAB_REACH_EXPECT='RX_COMPOUND "split"'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (is_never_leaf(b.a) || b.a->k == A_EMPTY)'
SAB_AFTER='        if (b.a->k == A_EMPTY)   /* SABOTAGE S5473 */'
