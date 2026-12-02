#!/usr/bin/env bash
# S3676 (lane l2build, 2026-12-01; span_arms L2, docs/design/span_arms.md §14.4 L2 Tests, review r131/r132) --
# AHEAD's `displaces` cell loses its bounded disjunct (reads BACK's clauses only): `bar(?=baz)` keeps
# `bar` for AHEAD's `barbaz` at 0 (L2's own mover). NO ANSWER MOVES. The narrowing direction.
# Detector: tests/codegen/run_facts_checks.sh [facts-look], W-L4's default-route `bar(?=baz)` cell.
SAB_ID="S3676-ahead-no-bounded-disjunct"
SAB_FILE="src/facts/req.c"
SAB_SUITES="facts"
SAB_DESC='TOP'\''s AHEAD row never displaces a bounded consumed run, so bar(?=baz) loses its lookahead bytes'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/l2build_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3676."
SAB_REACH='"$PCREC" --features all --emit-facts --pattern '\''bar(?=baz)'\'' | grep -qP '\''^byte\treq_whole_run\t([^\t]*\t){4}62617262617a\t'\'' && echo REACH-AHEAD-BOUNDED'
SAB_REACH_EXPECT="REACH-AHEAD-BOUNDED"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return c->run.off < PCREC_W_UNBOUNDED || rb_top_landmark_free(best, set, c);'
SAB_AFTER='    return rb_top_landmark_free(best, set, c);   /* SABOTAGE S3676 */'
