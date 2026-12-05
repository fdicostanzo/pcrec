# S4250 -- [CHECKERS] U2e-2 (lane u2e2b6, 2026-12-05, r174 GENERAL-4): the marked build's erasure conjunct removed ALONE
#
# Since u2e2b6 deleted rev-end's `resolves` member, a LOOKBEHIND product takes
# LOCATE `rev-end`, so `revend_choose_form` builds the ERASE marked machines
# beside the exact product ones and the conjunct in `revend_build_one` is what
# keeps them out (before, (1) declined every product `rdfa` and this plant was
# green: S3999's documented redundancy).
# Witness: tests/core/run_core_tests.sh's decline-set row `lever (?<=ab)c\s*$
# =rev-end 0`. ACTUAL red cell on the plant (lane u2e2b6, a planted harness):
# the compile REFUSES with an internal error ("a machine carries a
# start-index column (3 rows) that no machine role maps to a priming table",
# prime_pool_emit: the swapped-in erased machine), so the row reads
# "decline set: (?<=ab)c\s*$ did not compile". Also `(?<=ab)c+[c\n]*$` and
# `(?<=ab)c\n?$` refuse the same way under the levers (not rows).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4250
SAB_ID="S4250-marked-conjunct-alone"
SAB_FILE="src/core/compile.c"
SAB_SUITES="core"
SAB_DESC='the marked build erasure conjunct removed alone: a lookbehind product on rev-end swaps in the ERASE marked machines (red since u2e2b6, r174 GENERAL-4)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4250."
SAB_REACH_POP='tests/core/run_core_tests.sh|^lever [(][?]<=ab[)]c\\s[*][$] =rev-end 0|1'
SAB_COUNT=1
SAB_BEFORE='    if (nfa->erased & ~accepted) return false;'
SAB_AFTER='    (void)accepted;   /* SABOTAGE S4250 */'
