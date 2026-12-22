#!/usr/bin/env bash
# S3715 (lane l2fix, 2026-12-01; review r140 MOVERS-1, the lane's ruling R-1) -- `rb_top_judged` drops its run-floor
# test, so a `displaces` cell judges against a running best too short to be listed: `(?<=f)\w*(?=bar)`'s one-position
# BACK run `f` (never stated, keeping no re-entry) blocks AHEAD's `bar`, and the pattern lists NO run where L2 states
# `bar` at an unbounded K (handoff-attempts-unbounded lost). NO ANSWER MOVES.
# Detector: tests/codegen/run_facts_checks.sh [facts-look], the `(?<=f)\w*(?=bar)` cells.
SAB_ID="S3715-top-judges-unlisted-back-run"
SAB_FILE="src/facts/req.c"
SAB_SUITES="facts"
SAB_DESC='TOP'\''s displaces cells judge a candidate against a running best under the run floor, so an unlisted one-position BACK run blocks AHEAD'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/l2fix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3715."
SAB_REACH='"$PCREC" --features all --emit-facts --pattern '\''(?<=f)\w*(?=bar)'\'' | grep -qP '\''^byte\treq_whole_run\t([^\t]*\t){4}626172\t'\'' && echo REACH-FLOOR'
SAB_REACH_EXPECT="REACH-FLOOR"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return rn_info(w, run) >= PCREC_MIN_REQ_RUN_BITS ? run : &root->best;'
SAB_AFTER='    return run;   /* SABOTAGE S3715 */'
