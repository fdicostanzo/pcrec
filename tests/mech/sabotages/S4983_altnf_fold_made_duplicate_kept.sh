#!/usr/bin/env bash
# S4983 (lane eqclassfix, 2026-12-22, review r297) -- a branch that a fold made equal to an earlier one is dropped only if it reaches it.
#
# WHAT IT BREAKS. F2: such a pair, kept apart by a branch between, is compared whole at every position in every sweep (118 s for a pattern of 62 KB). No answer moves.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1g (dup, `branchcmp`): the positions stepped over, against 4 for each letter.
SAB_ID="S4983-altnf-fold-made-duplicate-kept"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource"
SAB_GROUPS="resource:altnf"
SAB_DESC='a branch that a fold made equal to an earlier one is dropped only if it reaches it'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4983."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (anf_same_at(r, &b[h], &b[j], p)) { into = h; dup = true; break; }
'
SAB_AFTER='            /* SABOTAGE S4983 */
'
