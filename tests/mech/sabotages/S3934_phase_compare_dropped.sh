# S3934 -- [CHECKERS] r162 CHECKS-2 (lane u2dfix, 2026-12-04): intern's key COMPARE drops the phase (the hash still mixes it): an ADMIT and a RESOLVE state of equal content merge whenever their probe runs meet; caught by product_check's COLLIDE pass (every product state hashed to one slot), invisible to the ordinary pass
#
# [r165 R-8] SAB_REACH_POP aims at the witness itself (its case text or runner line), never a message or comment.
# Witness: tests/core/product_check.c run as `product_check collide` (run_core_tests.sh's
# second product_check pass; src/ir/dfa.c's test-only `Dfa.hash_collide`). The ordinary
# pass stays green under this plant (measured 704/0): the hash keeps the phases apart
# except on a probe collision. S3870 plants this edit WITH the hash edit; the hash
# edit alone is not a defect (answer- and size-identical, measured 704/0), so it has
# no row of its own.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3934
SAB_ID="S3934-phase-compare-dropped"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='intern key compare drops the phase (the hash still mixes it): equal-content ADMIT and RESOLVE states merge when their probe runs meet; caught by the product_check collide pass only'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3934."
# RE-POINTED 2026-12-10 (lane unreachtri): s44tri c741df733 wall-bounded the call
# (`exec "$TIMEOUT_BIN" 900 "$BINX" collide`), so the `$`-anchored POP held 0.
SAB_REACH_POP='tests/core/run_core_tests.sh|^ +exec "\$TIMEOUT_BIN" [0-9]+ "\$BINX" collide$|1'
SAB_COUNT=1
SAB_BEFORE='        if (s->eolvar == eolvar && s->endvar == endvar && s->gchk == gchk &&
            s->phase == phase) {'
SAB_AFTER='        if (s->eolvar == eolvar && s->endvar == endvar && s->gchk == gchk) { /* SABOTAGE S3934 */'
