# S3817 -- [GRAPH-FORM] U2c-1 INTERN-FAMILY (lane u2c1, 2026-12-03; r153 INTERN-FAMILY: "acc_effect's ZERO_AFTER row given its meaning in the table"): the `acc_admit` table's ZERO_AFTER row loses its `zero_after` column, so the notempty root's views keep their accepts.
#
# The row's meaning now lives in the table, read by `make_state_t`; S1307 plants that reader, this
# row plants the table cell itself (the same observable: the DFA retry accepts the empty match).
# Detector: tests/findall (findall), S1307's.
SAB_ID="S3817-acc-admit-zero-after-row"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="findall"
SAB_DESC='the acc_admit table'\''s ZERO_AFTER row says false in its zero_after column: the notempty root keeps its accepting start threads and the DFA retry accepts the empty match'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3817."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    [ACC_ZERO_AFTER] = { { { AE_CERTAIN_GO, AE_TENTATIVE }, { AE_CERTAIN_STOP, AE_TENTATIVE } }, true  },'
SAB_AFTER='    [ACC_ZERO_AFTER] = { { { AE_CERTAIN_GO, AE_TENTATIVE }, { AE_CERTAIN_STOP, AE_TENTATIVE } }, false }, /* SABOTAGE S3817 */'
