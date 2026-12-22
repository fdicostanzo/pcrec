#!/usr/bin/env bash
# S474 ([K82] (B), lane k82hbuild) -- THE RUN CHOICE PREFERS A BOUNDED RUN.
#
# The offset is an ANNOTATION (litscan_k82h.md §1.3): rn_better ranks by
# information alone. Detector: run_prechecks.sh §5.12d's req_whole_run pin.
SAB_ID="S474-run-choice-prefers-bounded"
SAB_FILE="src/facts/req.c"
SAB_SUITES="prechecks"
SAB_DESC='rn_better prefers a run at a BOUNDED offset over a more informative unbounded one, so the run choice moves with its annotation (ab.*xyzw keeps ab, not xyzw)'
SAB_DOC_FIGURE='Validated by plant at landing (docs/dev/lanes/k82hbuild_report.md §6); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S474.'
SAB_REACH='"$PCREC" --features all --emit-facts --pattern '\''ab.*xyzw'\'' | grep -q '\''78797a77'\'' && echo REACH-RUN-CHOICE'
SAB_REACH_EXPECT='REACH-RUN-CHOICE'
SAB_REACH_POP='tests/codegen/run_prechecks.sh|78797a77|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!PCREC_FIRST_ROW_OR_NONE(rn_choice_rows, r,'
SAB_AFTER='    if ((a->off < PCREC_W_UNBOUNDED) != (b->off < PCREC_W_UNBOUNDED)) /* SABOTAGE S474 */
        return a->off < PCREC_W_UNBOUNDED ? 1 : -1;
    if (!PCREC_FIRST_ROW_OR_NONE(rn_choice_rows, r,'
# RE-ANCHORED (lane lookrm, 2026-12-22, register row 19): `RB_ROW_SCAN` is gone; the scan is the shared first-row walker with the policy NONE. Intent unchanged.
# RE-ANCHORED (lane fixposts2d, 2026-11-15, review r4 fixposts2c RESPELL-2): the scan now captures the deciding row's answer and spans two lines; the anchor is its first line, the plant still sits just before the scan in `rn_better`.
# RE-ANCHORED (lane fixposts2, 2026-11-15, review r1 posts2 CONTRACT-1): the row scan is the shared `RB_ROW_SCAN` statement macro now (r3 fixposts2b: the catch-all is a default outside the table); the plant sits just before the scan in `rn_better`.
# RE-ANCHORED (lane sar1fix, 2026-11-09, review r5): `rn_better` is now the first-match
# `rn_choice_rows` loop; the plant puts the bounded preference before row 1.
# RE-AIMED 2026-11-20 (lane l3build, span_arms L3 remodel 5, D-4): the row scan moved into the
# comparator `rn_cmp` (pointers, a sign), which `rn_better` and TOP read; the plant answers the
# bounded run's sign there, just before the scan. Intent unchanged.
