#!/usr/bin/env bash
# S5460 (K261, lane k261; docs/design/endmark.md §R.1.2; docs/dev/lanes/k261_report.md) -- the tie fact reads each view under the no-context atom only
# Detector: `(?:x|\Bx\n)$` ties only where a word byte stands before the start: it takes the two-seed walk without tie code
# and ends `ax\n` at 3, not 2 (tests/endmark/b3_rows.rxt's S2 blocks, and the form witnesses).
# Reach: `(?:x|\Bx\n)$` is `tagged` on the clean tree.
SAB_ID='S5460-tie-read-under-one-context'
SAB_FILE='src/ir/dfa.c'
SAB_SUITES='endmark'
SAB_DESC='the tie fact read under the no-context atom only, so a tie that needs a word byte before the start is missed'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5460.'
SAB_REACH='"$PCREC" --emit-facts --features all --pattern "(?:x|\\Bx\\n)$" | grep -F "form=tagged" >/dev/null && echo REACH-FORM'
SAB_REACH_EXPECT='REACH-FORM'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    const unsigned a = d->st[v].up[u].accept;
    return (a & (a - 1)) != 0;'
SAB_AFTER='    const unsigned a = u == 0 ? d->st[v].up[u].accept : 0;   /* SABOTAGE S5460 */
    return (a & (a - 1)) != 0;'
