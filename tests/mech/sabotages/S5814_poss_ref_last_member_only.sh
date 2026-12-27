#!/usr/bin/env bash
# S5814 (K265, lane k265) -- of a name with two groups only the last one is asked, not the one the reference reads first
SAB_ID='S5814-poss_ref_last_member_only'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness refempty'
SAB_HARNESS_TARGET='tests/possessify/refempty.rxt'
SAB_DESC='of a name with two groups only the last one is asked, not the one the reference reads first'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5814. Witness: (?J)b+(?<n>k)?+(?<n>)\k<n> on bbk'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            f->varies = f->varies || F->varies[g];'
SAB_AFTER='            f->varies = F->varies[g];   /* SABOTAGE S5814, first site */'
SAB_FILE2='src/opt/possessify.c'
SAB_COUNT2=1
SAB_BEFORE2='    q->stk[q->sp - 1].varies |= F->varies[f->g];'
SAB_AFTER2='    q->stk[q->sp - 1].varies = F->varies[f->g];   /* SABOTAGE S5814, second site */'
