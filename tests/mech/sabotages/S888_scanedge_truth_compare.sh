#!/usr/bin/env bash
# S888 (D164 B3, lane b3build; docs/design/endmark.md §R.7.2 P8; docs/dev/lanes/b3build_report.md) -- the scan-edge pass compares accept TRUTH (S3), so a chain merges states whose distance sets differ
# Detector: tests/endmark/b3_rows.rxt (endmark arm): the cells of `\n{1,4}?$` and `\s?\S{0,3}\Z`.
# Reach: `\n{1,4}?$` takes form tagged (--emit-facts' end_mark: the form is internal bookkeeping with no
# stamp, D164 add. 2 Q4, and a DFA artifact has no --emit-ir listing).
SAB_ID='S888-scanedge-truth-compare'
SAB_FILE='src/opt/scanedge.c'
SAB_SUITES='endmark'
SAB_DESC='the scan-edge pass compares accept TRUTH (S3), so a chain merges states whose distance sets differ'
# Re-aimed three times. (1) lane suitefix (2026-12-04): U2e's ACCEPT-UNIFORM (b8bedb3a8) moved the chain compare from
# `acc_of` to `acc_same`; the old plant at `acc_of` was an equivalent mutant (its one caller is a truth test).
# (2) lane s888fix (2026-12-04): suitefix's plant (drop the distance/EDGE arm, keep the accept VALUE compare)
# was an equivalent mutant too: measured over 10.6k corpus/generated patterns x {default, --harness=no-anchored-dfa,
# --harness=no-rev-end-onewalk, -e utf8}, the census, and tests/core/product_check.c (792 checks), no chain pair ever has
# equal accept values and different distances, so the arm changes no emitted byte and no check. The live class is
# the one this header names: accept is a VALUE on a tagged machine (the distance set), so the plant compares the
# TRUTH (nonzero or not) of both accepts. That changes the emitted text of `\n{1,4}$`, `\s+$` and others, and
# endmark reds on it (2 checks failed of 46).
# (3) lane s888again (2026-12-26): the row went UNDETECTED at K261's 429425fa1. Its only reds were the FORM
# witnesses of run_b3_checks.sh: the tie fact was then read off the state table AFTER this pass, so a merged
# tied state made `\n{1,4}$` two-seed. 429425fa1 derives the fact before any pass, and on the greedy
# `\n{1,4}$` (mark_prio const0) the merged run still ends at n: emitted text moves, no answer does. The row
# now asks for ANSWERS: the lazy and the corpus witness end one byte late under the plant.
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S888.'
SAB_REACH='"$PCREC" --emit-facts --features all --pattern "\\n{1,4}?$" | grep -F "form=tagged" >/dev/null && echo REACH-FORM'
SAB_REACH_EXPECT='REACH-FORM'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return pcrec_dview_accept_cmp(a, b) == 0;'
SAB_AFTER='    return (a->accept != 0) == (b->accept != 0);   /* SABOTAGE S888 */'
