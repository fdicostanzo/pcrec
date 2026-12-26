#!/usr/bin/env bash
# S5475 (lane caretrm, RM-1; docs/design/caret_scan_design.md) -- THE SCAN-CHOICE
# TABLE'S FIRST ROW ANSWERS FOR EVERY PATTERN: a pattern with a start anchor is
# sent to the ordinary scan, whose machines meet a row they have no form for.
# The closure's invariant refuses the compile ("a reverse DFA met a context row
# that reads an absent previous character"), so `^` patterns stop compiling.
# The target is ONE file (ruling R-4): in other files of the directory a planted
# artifact fails -Werror (`window` may be used uninitialized), which the runner
# scores as an anomaly; here every red case is the refusal above.
SAB_ID="S5475-scan-choice-first-row-always"
SAB_FILE="src/opt/scan_choice.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/absolute.rxt"
SAB_DESC="the scan-choice table's no-anchor row answers for every pattern, so a pattern with a start anchor is sent to the ordinary scan"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5475."
# [MECH-REACH] a start-anchored pattern is on the attempt scan at base.
SAB_REACH='"$PCREC" -p rx -o "$REACH_TMP/o.c" --pattern "^abc" && grep -q "^#define RX_DFA_SCAN \"attempt\"" "$REACH_TMP/o.c" && echo REACH-ANY-ANCHOR'
SAB_REACH_EXPECT="REACH-ANY-ANCHOR"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return !pcrec_nfa_has_start_anchor(nfa);'
SAB_AFTER='    (void)nfa; return true;   /* SABOTAGE S5475 */'
