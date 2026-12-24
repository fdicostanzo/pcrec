# S5338 -- lane readfix, 2026-12-24. K254: a file's own text reaches the terminal raw.
# Witness: tests/cli/message_check.py, through tests/cli/run_cli_tests.sh.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5338
SAB_ID="S5338-message-prints-control-bytes"
SAB_FILE="shared/message.c"
SAB_SUITES="cli"
SAB_DESC='a message prints the control bytes of the text it quotes'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5338."
SAB_REACH_POP='tests/cli/run_cli_tests.sh|message_check\.py|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (s[0] < 0x80) return s[0] >= 0x20 && s[0] != 0x7F;'
SAB_AFTER='    if (s[0] < 0x80) return 1;   /* SABOTAGE S5338 */'
