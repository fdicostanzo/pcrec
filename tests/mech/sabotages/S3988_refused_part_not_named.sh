#!/usr/bin/env bash
# S3988_refused_part_not_named -- K175 (lane rxtcomp2, 2026-12-04): a part compile that declines is not its own conjunct: A1b always holds, the decline reads as A2 (K175 F1)
SAB_ID="S3988-refused-part-not-named"
SAB_FILE="src/core/compound.c"
SAB_SUITES="compound"
SAB_GROUPS="compound:k175"
SAB_DESC="a part compile that declines is not its own conjunct: A1b always holds, the decline reads as A2 (K175 F1)"
SAB_DOC_FIGURE="Exact re-run: bash tests/mech/run_sabotage_matrix.sh S3988. lane rxtcomp2 2026-12-04."
SAB_EXPECT=DETECTED
SAB_REACH_POP="tests/compound/run_compound_unit.sh|^k175_hook decline |1"
SAB_COUNT=1
SAB_BEFORE='    return walk_part(w, SPLIT_Q) == 0 || w->rep[SPLIT_Q].decline;'
SAB_AFTER='    return (void)walk_part(w, SPLIT_Q), true;   /* SABOTAGE S3988 */'
