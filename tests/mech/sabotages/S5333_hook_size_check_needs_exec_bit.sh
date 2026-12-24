#!/usr/bin/env bash
# S5333 (lane smallchecks, K241)
SAB_ID='S5333-hook_size_check_needs_exec_bit'
SAB_FILE='scripts/hooks/pre-commit'
SAB_SUITES='precommit'
SAB_DESC='the CLAUDE.md size check at mode 644 reads as missing and the commit passes'
SAB_REACH_POP='scripts/tests/pre_commit_gates.test|^commit (accept\|refuse) |10'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if [ ! -e scripts/check_claudemd_size.sh ]; then'
SAB_AFTER='    if [ ! -x scripts/check_claudemd_size.sh ]; then   # SABOTAGE S5333'
