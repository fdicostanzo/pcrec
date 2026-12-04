#!/usr/bin/env bash
# S888 (D164 B3, lane b3build; docs/design/endmark.md §R.7.2 P8; docs/dev/lanes/b3build_report.md) -- the scan-edge pass compares accept TRUTH (S3), so a chain merges states whose distance sets differ
# Detector: tests/endmark/b3_rows.rxt (endmark arm): `\n{1,4}$`'s newline cells.
# Reach: `\n{1,4}$` takes form tagged (--emit-facts' end_mark: the form is internal bookkeeping with no
# stamp, D164 add. 2 Q4, and a DFA artifact has no --emit-ir listing).
SAB_ID='S888-scanedge-truth-compare'
SAB_FILE='src/opt/scanedge.c'
SAB_SUITES='endmark'
SAB_DESC='the scan-edge pass compares accept TRUTH (S3), so a chain merges states whose distance sets differ'
# Re-aimed (lane suitefix, 2026-12-04): U2e's ACCEPT-UNIFORM (b8bedb3a8) moved the chain compare from the
# value `acc_of` to `acc_same` (pcrec_dview_accept_cmp: accept + distance + EDGE); the old plant at `acc_of`
# became an equivalent mutant (its one caller is a truth test). The plant now drops the distance/EDGE arm.
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S888.'
SAB_REACH='"$PCREC" --emit-facts --features all --pattern "\\n{1,4}$" | grep -F "form=tagged" >/dev/null && echo REACH-FORM'
SAB_REACH_EXPECT='REACH-FORM'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return pcrec_dview_accept_cmp(a, b) == 0;'
SAB_AFTER='    return a->accept == b->accept;   /* SABOTAGE S888 */'
