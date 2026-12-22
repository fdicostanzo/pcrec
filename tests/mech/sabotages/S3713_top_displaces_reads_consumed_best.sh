#!/usr/bin/env bash
# S3713 (lane l2fix, 2026-12-01; span_arms L2, review r140 MOVERS-1) -- TOP's `displaces` cells read the
# CONSUMED best again instead of the running best, so an UNBOUNDED AHEAD run displaces a bounded BACK run
# that already displaced an empty consumed best: `(?<=foo)\w*(?=bar)` lists `bar` at unbounded K for `foo`
# at -3 (the attempt loop's `c - K` move lost: x66 more instructions on `xyz-`x25000+`bar`, r140).
# NO ANSWER MOVES (both runs are sound).
# Detector: tests/codegen/run_facts_checks.sh [facts-look], the `(?<=foo)\w*(?=bar)` cells (both routes).
SAB_ID="S3713-top-displaces-reads-consumed-best"
SAB_FILE="src/facts/req.c"
SAB_SUITES="facts"
SAB_DESC='TOP'\''s displaces cells judge a candidate against the consumed best, not the best so far, so an unbounded AHEAD run displaces a bounded BACK run'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/l2fix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3713."
SAB_REACH='"$PCREC" --features all --emit-facts --pattern '\''(?<=foo)\w*(?=bar)'\'' | grep -qP '\''^byte\treq_landmark_maxoff\t([^\t]*\t){4}-3\t'\'' && echo REACH-BACK-THEN-AHEAD'
SAB_REACH_EXPECT="REACH-BACK-THEN-AHEAD"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return rn_info(w, run) >= PCREC_MIN_REQ_RUN_BITS ? run : &root->best;'
SAB_AFTER='    return &root->best;   /* SABOTAGE S3713 */'
# RE-ANCHORED 2026-12-01 (lane l2fix R-1, same change): the judged run is chosen by `rb_top_judged`. Intent unchanged.
