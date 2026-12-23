#!/usr/bin/env bash
# S5073 (lane bool7cmemo, 2026-12-23; review r305) -- A REMEMBERED STEP ANSWERS FOR EVERY BYTE (B7F-2).
#
# S5049 drops the kind of the edit; this drops its argument. Detector: wrong answers in edit_memo.rxt.
# Suite: tests/harness/run.sh over that file.
SAB_ID="S5073-edit-memo-key-drops-byte"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/lookaround/edit_memo.rxt"
SAB_DESC='the memo of payload edits leaves a step out of its key: two bytes share what the first one made of eight or more pending lookaheads'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5073."
SAB_REACH_POP='tests/lookaround/edit_memo.rxt|^pattern |3'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    const int key[2] = { pid, arg * PE_N + (int)op };'
SAB_AFTER='    const int key[2] = { pid, (op <= PE_AGE ? 0 : arg) * PE_N + (int)op };'
