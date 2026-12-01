#!/usr/bin/env bash
# S3674 (lane l2build, 2026-12-01; span_arms L2, docs/design/span_arms.md §14.4 L2 Tests, review r131/r132) --
# BACK's `++ rg` candidate keeps `hi = r.n` (review r131 EXTENT-3, r132 EXTENT-1): the consumed extent
# of `foobarbaz` at -3 becomes `[3,9)`, so `req_byte` may name `z` (122), outside req_set {97,98,114}.
# NO ANSWER MOVES. `run_pin` is NOT a detector (the pin claims only what the k-set walk proves).
# Detector: tests/codegen/run_facts_checks.sh [facts-look], the `--engine=vm` `req_byte` cell (l2fix2 R-3: `-fno-req-handoff` joins no `rg` now) of `(?<=foo)bar(?=baz)`.
SAB_ID="S3674-back-extent-whole-run"
SAB_FILE="src/facts/req.c"
SAB_SUITES="facts"
SAB_DESC='TOP'\''s BACK row states its lookahead bytes as consumed, so req_byte may name a byte no match consumes'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/l2build_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3674."
SAB_REACH='"$PCREC" --features all --engine=vm --emit-facts --pattern '\''(?<=foo)bar(?=baz)'\'' | grep -qP '\''^byte\treq_byte\t([^\t]*\t){4}98\t'\'' && echo REACH-BACK-HI'
SAB_REACH_EXPECT="REACH-BACK-HI"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return (RbCand){ r, root->lg.n, hi };'
SAB_AFTER='    return (RbCand){ r, root->lg.n, r.n };   /* SABOTAGE S3674 */'
