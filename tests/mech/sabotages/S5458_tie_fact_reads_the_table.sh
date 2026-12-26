#!/usr/bin/env bash
# S5458 (K261, lane k261; docs/design/endmark.md §R.1.2; docs/dev/lanes/k261_report.md) -- the tie fact read off every state of the tagged reverse table, the interior starts' END views included
# Detector: `\w$|x\s\b$|\s$` holds a tie only behind an interior start's END view, so mark_prio's probe finds none and the
# compile ends in the internal error K261 names: tests/endmark/b3_rows.rxt's K261 blocks and run_b3_checks.sh's witnesses.
# Reach: the witness builds the tagged machine (form two-seed is reached only past the marked build).
SAB_ID='S5458-tie-fact-reads-the-table'
SAB_FILE='src/ir/dfa.c'
SAB_SUITES='endmark'
SAB_DESC='the tie fact read off every state of the tagged reverse table, run-reachable or not (K261)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5458.'
SAB_REACH='"$PCREC" --emit-facts --features all --pattern "\\w$|x\\s\\b$|\\s$" | grep -F "form=two-seed" >/dev/null && echo REACH-FORM'
SAB_REACH_EXPECT='REACH-FORM'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return dist_accept_walk(cx, d, NULL, true, false, dr_tie_read, NULL);'
SAB_AFTER='    for (int s = 0; s < d->n; s++)   /* SABOTAGE S5458 */
        for (int u = 0; u < d->natoms; u++) if (dr_tie_read(d, s, u)) return true;
    return dist_accept_walk(cx, d, NULL, true, false, dr_tie_read, NULL);'
