# S5339 -- lane readfix, 2026-12-24. K256: a file that could not be read is refused with no asking line.
# Witness: tests/cli/run_cli_tests.sh, the K256 rows.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5339
SAB_ID="S5339-unread-file-without-its-asker"
SAB_FILE="src/parse/rxt_source.c"
SAB_SUITES="cli"
SAB_DESC='the refusal of an unreadable file does not name the line that asks for it'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5339."
SAB_REACH_POP='tests/cli/run_cli_tests.sh|assert_eq "K256 |3'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (c->by) pcrec_message_add('
SAB_AFTER='    if (0) pcrec_message_add(   /* SABOTAGE S5339 */'
