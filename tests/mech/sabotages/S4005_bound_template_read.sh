# S4005 -- [CHECKERS] U2e-2 R9 (lane u2e2b1, 2026-12-04): a scan loop's bound test reads the direction's TEMPLATE, not the form's formatted string (the bound column bypassed)
#
# Witness: tests/lookaround/ (every DFA artifact's scan loop: the emitted
# `if (... %s) break;` does not compile).
# r170 CHECKSNEW-5 (lane u2e2b1fix): declared COMPILE-CATCH (20 of 28
# lookahead.rxt artifacts fail gcc on `%s`; undeclared, the matrix scored
# it ANOMALY) and the harness arm scoped to that file.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4005
SAB_ID="S4005-bound-template-read"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness"
SAB_DESC='the scan loop break reads f->dir->at_bound (the template) instead of f->at_bound (R9)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4005."
SAB_REACH_POP='tests/lookaround/lookahead.rxt|^pattern|10'
SAB_HARNESS_TARGET="tests/lookaround/lookahead.rxt"
SAB_EXPECT=COMPILE-CATCH   # [MECH-NOCOMPILE] designed: the header says the emitted scan-loop break does not compile (r170 CHECKSNEW-5)
SAB_COUNT=1
SAB_BEFORE='    pcrec_sb_printf(c, "%sif (%s) break;\n", f->dir->bind, f->at_bound);'
SAB_AFTER='    pcrec_sb_printf(c, "%sif (%s) break;\n", f->dir->bind, f->dir->at_bound);   /* SABOTAGE S4005 */'
