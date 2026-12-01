#!/usr/bin/env bash
# S3673 (lane l2build, 2026-12-01; span_arms L2, docs/design/span_arms.md §14.4 L2 Tests, review r131/r132) --
# BACK's `++ rg` clause dropped: `(?<=foo)bar(?=baz)` under `--engine=vm` lists `foobar` at -3, not
# `foobarbaz`. NO ANSWER MOVES (both runs are sound): the listing is the detector.
# Detector: tests/codegen/run_facts_checks.sh [facts-look], the `--engine=vm` `(?<=foo)bar(?=baz)` run cell.
SAB_ID="S3673-back-drops-rg-clause"
SAB_FILE="src/facts/req.c"
SAB_SUITES="facts"
SAB_DESC='TOP'\''s BACK row never joins the right guard where the root is all, so a lookbehind run stops at the match end'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/l2build_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3673."
SAB_REACH='"$PCREC" --features all --engine=vm --emit-facts --pattern '\''(?<=foo)bar(?=baz)'\'' | grep -qP '\''^byte\treq_whole_run\t([^\t]*\t){4}666f6f62617262617a\t'\'' && echo REACH-BACK-RG'
SAB_REACH_EXPECT="REACH-BACK-RG"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (root->all && root->rg.n > 0) r = rn_app(r, root->rg);'
SAB_AFTER='    (void)rn_app;   /* SABOTAGE S3673 */'
