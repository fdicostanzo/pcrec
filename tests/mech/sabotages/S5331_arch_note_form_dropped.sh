#!/usr/bin/env bash
# S5331 (lane smallchecks, K241)
SAB_ID='S5331-arch_note_form_dropped'
SAB_FILE='scripts/check_docs_subdir.sh'
SAB_SUITES='precommit'
SAB_DESC='an architecture note docs/design/<topic>_arch.md is refused'
SAB_REACH_POP='scripts/tests/pre_commit_gates.test|^commit (accept\|refuse) |10'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    [[ $1 =~ ^docs/design/[^/]+_arch\.md$ ]] && return 0'
SAB_AFTER='    :   # SABOTAGE S5331'
