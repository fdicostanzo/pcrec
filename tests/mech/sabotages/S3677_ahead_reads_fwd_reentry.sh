#!/usr/bin/env bash
# S3677 (lane l2build, 2026-12-01; span_arms L2, docs/design/span_arms.md §14.4 L2 Tests, review r131/r132) --
# AHEAD's `displaces` cell gains BACK's `!fwd_reentry` disjunct (review r131 R-1 dropped it): under
# `--engine=vm` `qz\w*x(?=yz)` lists `xyz` at unbounded K for `qz` at 0, and the attempt loop's K-0
# handoff is lost (`RX_REQ_HANDOFF "0"` -> none). NO ANSWER MOVES.
# Detector: tests/codegen/run_facts_checks.sh [facts-look], the `--engine=vm` `qz\w*x(?=yz)` / `xyz\d*(?=abcd)` cells.
SAB_ID="S3677-ahead-reads-fwd-reentry"
SAB_FILE="src/facts/req.c"
SAB_SUITES="facts"
SAB_DESC='TOP'\''s AHEAD row displaces on every compile with no forward re-entry, losing the attempt loop'\''s K-0 handoff'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/l2build_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3677."
SAB_REACH='"$PCREC" --features all --engine=vm --emit-facts --pattern '\''qz\w*x(?=yz)'\'' | grep -qP '\''^byte\treq_whole_run\t([^\t]*\t){4}717a\t'\'' && echo REACH-AHEAD-VM'
SAB_REACH_EXPECT="REACH-AHEAD-VM"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return c->run.off < PCREC_W_UNBOUNDED || rb_top_landmark_free(best, set, c);'
SAB_AFTER='    return !w->fwd_reentry || c->run.off < PCREC_W_UNBOUNDED || rb_top_landmark_free(best, set, c);   /* SABOTAGE S3677 */'
