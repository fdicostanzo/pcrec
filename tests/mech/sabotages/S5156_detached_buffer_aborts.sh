# S5156 -- K99 (lane oldcrash, 2026-12-23): a DETACHED StrBuf's allocation failure
# aborts the caller's process again instead of going into the sticky failed
# state. Witness: tests/core/alloc_check.c W5's post-loop trials and every W10
# listing row, the two public ones (pcrec_limits_tsv, pcrec_cpu_targets_tsv)
# included. S256 is the attached half.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5156
SAB_ID="S5156-detached-buffer-aborts"
SAB_FILE="src/core/sb.c"
SAB_SUITES="resource"
SAB_DESC='a detached StrBuf that runs out of memory aborts the process (K99 re-opened): every listing, the two public ones included'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5156."
SAB_REACH='"$TREE/build/pcrec" --list-limits | cut -f1 | grep -m1 PCREC_MAX_DFA_STATES_TABLE'
SAB_REACH_EXPECT='PCREC_MAX_DFA_STATES_TABLE'
SAB_COUNT=1
SAB_BEFORE='    sb->oom = true;
    sb->cap = 0;'
SAB_AFTER='    abort();   /* SABOTAGE S5156 */'
