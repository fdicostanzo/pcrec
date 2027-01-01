#!/usr/bin/env bash
# S3974 -- K172 (lane k172fix, 2026-12-04): the `.rxt` compile's emit-input gate names ONE harness lever by hand again (the old silent drop: every other lever compiles without it, exit 0, no diagnostic).
SAB_ID="S3974-rxt-lever-gate-walk-arms-only"
SAB_FILE="cli/main.c"
SAB_SUITES="compound"
SAB_GROUPS="compound:shell"
SAB_DESC="harness_any reads only walk_arms: a .rxt compile drops every other harness lever silently (K172)"
SAB_DOC_FIGURE="Exact re-run: bash tests/mech/run_sabotage_matrix.sh S3974. lane k172fix 2026-12-04."
# RE-AIMED 2026-12-14 (u3mech): floor 9 -> 8; the retired --harness=product row (341a75586) left 8 k172row cells.
SAB_EXPECT=DETECTED
SAB_REACH_POP="tests/compound/run_shell_checks.sh|^k172row [a-z0-9=-]+ '|8"
SAB_COUNT=1
SAB_BEFORE='    return memcmp(h, &zero, sizeof zero) != 0;'
SAB_AFTER='    (void)zero; return h->walk_arms != 0;   /* SABOTAGE S3974 */'
