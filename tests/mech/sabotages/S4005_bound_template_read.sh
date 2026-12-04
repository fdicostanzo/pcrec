# S4005 -- [CHECKERS] U2e-2 R9 (lane u2e2b1, 2026-12-04): a scan loop's bound test reads the direction's TEMPLATE, not the form's formatted string (the bound column bypassed)
#
# Witness: tests/lookaround/ (every DFA artifact's scan loop: the emitted
# `if (... %s) break;` does not compile).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4005
SAB_ID="S4005-bound-template-read"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness"
SAB_DESC='the scan loop break reads f->dir->at_bound (the template) instead of f->at_bound (R9)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4005."
SAB_REACH_POP='tests/lookaround/lookahead.rxt|^pattern|10'
SAB_COUNT=1
SAB_BEFORE='    pcrec_sb_printf(c, "%sif (%s) break;\n", f->dir->bind, f->at_bound);'
SAB_AFTER='    pcrec_sb_printf(c, "%sif (%s) break;\n", f->dir->bind, f->dir->at_bound);   /* SABOTAGE S4005 */'
