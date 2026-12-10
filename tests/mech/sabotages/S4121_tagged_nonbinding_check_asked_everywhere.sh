#!/usr/bin/env bash
# S4121 -- [CHECKERS] U2e-2 (c) fix lane u2e2b3cfix (r172 IDENTITY-2, 2026-12-04): the non-combined rule (3.1: a machine is never both `tagged` and `dist_accepts`) is asserted ONCE per machine in src/ir/dfa.c, where both facts are derived. The plant widens the assertion to fire on EVERY tagged machine, the critic's V1: the row proves the assertion is asked of the reverse-only tagged walks `(\s+)$` and `([^/]+)$` (before the fix only forward forms and ENG_ATTEMPT asked, so V1 compiled both rc 0).
# r172b NOTE-1: the row proves REACH only; the assertion it widens is implied by the cause-level
# `nfa->nchk == 0 || !d->tagged` (dfa.c's "§3.1's non-combinations"), so deleting it alone stays green.
# Detector: tests/endmark/run_b3_checks.sh (b3_rows.rxt compiles `(\s+)$` and `([^/]+)$`, tagged reverse walks): each now refuses with the internal error.
# REACH: both witnesses compile on the unplanted tree to a tagged REVERSE walk (`__builtin_ctz(revend_dist)`), the form no forward-only check asked.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4121
SAB_ID='S4121-tagged-nonbinding-check-asked-everywhere'
SAB_FILE='src/ir/dfa.c'
SAB_SUITES='endmark'
SAB_DESC='the 3.1 non-combined assertion fires on every tagged machine (reverse-only tagged walks included), so a tagged compile refuses'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4121.'
SAB_REACH='for p in "(\\s+)\$" "([^/]+)\$"; do "$TREE/build/pcrec" -p rx --features all -o r.c --pattern "$p" && grep -q "__builtin_ctz(revend_dist)" r.c && echo REACH-TAGGED-REVERSE; done'
SAB_REACH_EXPECT='REACH-TAGGED-REVERSE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    DFA_INVARIANT(cx, !(d->tagged && d->facts.dist_accepts),'
SAB_AFTER='    DFA_INVARIANT(cx, !(d->tagged && true),   /* SABOTAGE S4121 */'
