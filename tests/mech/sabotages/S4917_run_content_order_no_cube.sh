#!/usr/bin/env bash
# S4917 ([FACTS-POSMASS], lane landfix, r291 F1) -- the run choice's content row no longer orders by the position's cube.
SAB_ID='S4917-run_content_order_no_cube'
SAB_FILE='src/facts/req.c'
SAB_SUITES='codegen'
SAB_DESC='rn_content skips the cube test-count order, so equal-information runs fall to raw set bytes; the facts row .*87.*78 (run 3738) reads 3837'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4917.'
SAB_REACH_POP='tests/codegen/run_facts_checks.sh|[.]\*87[.]\*78|2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (ta != tb) return ta < tb ? 1 : -1;
        if (ka != kb) return ka > kb ? 1 : -1;'
SAB_AFTER='        (void)ta; (void)tb; (void)ka; (void)kb;   /* SABOTAGE S4917 */'
