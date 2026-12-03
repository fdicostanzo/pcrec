#!/usr/bin/env bash
# S3675 (lane l2build, 2026-12-01; span_arms L2, docs/design/span_arms.md §14.4 L2 Tests, review r131/r132) --
# AHEAD's `displaces` cell passed over (always true; S3455's analogue, review r131 DISPLACES-1): an
# UNBOUNDED AHEAD run displaces a consumed run at a bounded K, so `qz\w*x(?=yz)` lists `xyz` at unbounded K
# for `qz` at 0 and the K-0 handoff is lost. NO ANSWER MOVES.
# Detector: tests/codegen/run_facts_checks.sh [facts-look], the default-route `qz\w*x(?=yz)` / `xyz\d*(?=abcd)` cells.
SAB_ID="S3675-ahead-always-displaces"
SAB_FILE="src/facts/req.c"
SAB_SUITES="facts"
SAB_DESC='TOP'\''s AHEAD row displaces a consumed run at a bounded K by an unbounded run, losing the K-0 re-entry'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/l2build_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3675."
SAB_REACH='"$PCREC" --features all --emit-facts --pattern '\''qz\w*x(?=yz)'\'' | grep -qP '\''^byte\treq_whole_run\t([^\t]*\t){4}717a\t'\'' && echo REACH-AHEAD-DISP'
SAB_REACH_EXPECT="REACH-AHEAD-DISP"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return c->run.off < PCREC_W_UNBOUNDED || rb_top_landmark_free(best, set, c);'
SAB_AFTER='    return true || rb_top_landmark_free(best, set, c);   /* SABOTAGE S3675 */'
