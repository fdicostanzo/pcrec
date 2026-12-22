#!/usr/bin/env bash
# S4707 (lane unit4, 2026-12-20; [FLIP-LOSSES] unit 4, flipcand_design.md
# "Sabotage rows") -- lbdesc-branch-path-ignored.
#
# WHAT IT BREAKS. a lookbehind's branch path is not extended at an alternation, so the listing loses which branch it stands on.
#
# A FACT-LISTING ROW (review r258 F4): LC finds each lookbehind's branch on
# its own line (an alignment forks at a lookbehind-bearing alternation) and
# never reads the listed path, so this plant moves no context; the LC class
# lc-branch-path-ignored is STRUCTURAL, planted on LC's line by S4699
# (lc-one-branch) and bound by landctx_answers.rxt's T-LC23/T-LC24 blocks.
#
# WHERE IT IS SEEN. `(?:(?<=b)|(?<=x))cd` lists `L1@A1.1=...;L2@A1.2=...`: tests/codegen/run_facts_checks.sh [facts-landctx] (tests/lookaround/landctx_fixtures.tsv, values written from the design).
SAB_ID="S4707-lbdesc-branch-path-ignored"
SAB_FILE="src/facts/landctx.c"
SAB_SUITES="facts"
SAB_DESC='a lookbehind'\''s branch path is not extended at an alternation, so the listing loses which branch it stands on'
SAB_DOC_FIGURE="Validated by plant at the lane (docs/dev/lanes/unit4_report.md \"Sabotage rows\"); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4707."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                lb_walk(w, el[i], at, &st);'
SAB_AFTER='                lb_walk(w, el[i], at, path);   /* SABOTAGE S4707 */'
