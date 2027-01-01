#!/usr/bin/env bash
# S3975 -- K172 (lane k172fix, 2026-12-04): the gate is a hand list of two levers (a member added later is dropped by omission).
SAB_ID="S3975-rxt-lever-gate-two-levers"
SAB_FILE="cli/main.c"
SAB_SUITES="compound"
SAB_GROUPS="compound:shell"
SAB_DESC="harness_any names walk_arms and arm_reach only: the other levers are dropped by a .rxt compile (K172)"
SAB_DOC_FIGURE="Exact re-run: bash tests/mech/run_sabotage_matrix.sh S3975. lane k172fix 2026-12-04."
SAB_EXPECT=DETECTED
# RE-AIMED 2026-12-14 (u3mech): floor 9 -> 8; the retired --harness=product row (341a75586) left 8 k172row cells.
SAB_REACH_POP="tests/compound/run_shell_checks.sh|^k172row [a-z0-9=-]+ '|8"
SAB_COUNT=1
SAB_BEFORE='    return memcmp(h, &zero, sizeof zero) != 0;'
SAB_AFTER='    (void)zero; return h->walk_arms || h->arm_reach;   /* SABOTAGE S3975 */'
