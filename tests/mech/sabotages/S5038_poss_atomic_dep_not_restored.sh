#!/usr/bin/env bash
# S5038 (lane possquadfix, review r299) -- what an atomic group cuts off stays cut off for its siblings, so a call beside it no longer reads the context around it (F6).
SAB_ID='S5038-poss_atomic_dep_not_restored'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/recursion/k210.rxt'
SAB_REACH_POP='tests/recursion/k210.rxt|^# An atomic group beside the site|1'
SAB_DESC='what an atomic group cuts off stays cut off for its siblings, so a call beside it no longer reads the context around it (F6)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5038.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        pss_walk(P, body, none, true, encl, P->atomic_end);
    }
    P->dep = dep;'
SAB_AFTER='        pss_walk(P, body, none, true, encl, P->atomic_end);
    }
    (void)dep;   /* SABOTAGE S5038 */'
