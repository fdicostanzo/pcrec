#!/usr/bin/env bash
# S5017 (lane unrollfit, 2026-12-22, K207) -- a stopped default attempt keeps the sizes of the DFA that was declined before it.
#
# WHAT IT BREAKS. The tables of the declined DFA read as text no factor can shrink, so the ladder is asked only after a drop row, and the artifact ships without its alternation islands.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh 3d, "small counts, after a DFA declined for size".
SAB_ID="S5017-declined-dfa-sizes-read-as-the-vms"
SAB_FILE="src/core/compile.c"
SAB_SUITES="sizeterm"
SAB_DESC='a stopped default attempt keeps the sizes of the DFA that was declined before it'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5017."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            memset(st_code, 0, sizeof st_code);
            memset(st_total, 0, sizeof st_total);'
SAB_AFTER='            if (rung->sets.restart) memset(st_code, 0, sizeof st_code);   /* SABOTAGE S5017 */
            if (rung->sets.restart) memset(st_total, 0, sizeof st_total);'
