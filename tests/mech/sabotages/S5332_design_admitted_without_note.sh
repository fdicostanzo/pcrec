#!/usr/bin/env bash
# S5332 (lane smallchecks, K241)
SAB_ID='S5332-design_admitted_without_note'
SAB_FILE='scripts/check_docs_subdir.sh'
SAB_SUITES='precommit'
SAB_DESC='docs/design/<topic>_design.md passes with no architecture note beside it'
SAB_REACH_POP='scripts/tests/pre_commit_gates.test|^commit (accept\|refuse) |10'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    [ -n "$(git -C "$root" ls-files -- "docs/design/${BASH_REMATCH[1]}_arch.md")" ]'
SAB_AFTER='    return 0   # SABOTAGE S5332'
