# S1985 ([VLOOKBEHIND] stage 1, design §7 W3; review r4 F10) -- THE END-CHECK
# BACKTRACKS INTO THE BODY. A candidate whose body's first path ends short of
# the cursor must retry the body's other paths before the next candidate.
# The plant wraps a one-branch body in an atomic group at the parse hook (one
# site; the count pass and the emitter both read the AST, so no slot drift),
# so the body's first success is its only one. vlbbuild found no one-edit
# EMITTER plant (the cut is the body's frame structure); the AST is the site.
#
# [VLOOKBEHIND] stage 2 (lane vlbbuild, vlookbehind.md §6.2.7 "Existing rows that move"): re-anchored: the parse hook's settle arm is gone; every lookbehind
# is settled at the end of its judging walk (lj_walk's JF_LOOK arm), at
# parse and at postresolve alike.
# DEFERRED TIMING (r156 F4, vlbtidy): the plant acts at BOTH timings of the walk, but
# the witness file lookbehind_variable_witness.rxt holds only parse-timing cases, so the
# deferred timing has NO witness here. At the deferred timing this plant is not the claimed fault but a LOUD internal error
# ([PATFACTS] kind mask 0x30 vs 0x38 on `(?<=(a|ab)(b|)(?&e))x(?<e>)`; clean matches 3 4).
# lbcount (K168, 2026-12-23): re-anchored; the raise is `lj_count`, same place, same plant.
SAB_ID="S1985-lb-body-never-backtracked"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/lookaround/lookbehind_variable_witness.rxt"
SAB_DESC='a one-branch lookbehind body is made atomic at the parse hook, so the end-check never backtracks into it'
SAB_DOC_FIGURE='HAND-MEASURED by lane vlbbuild 2026-12-01 at the stage-2 re-anchor (tools/review/plant.sh, then the harness target or the witness on the planted compiler): tests/lookaround/lookbehind_variable_witness.rxt 5 FAIL cases (49 pass). The matrix figure is owed at the slot.'
SAB_COUNT=1
SAB_BEFORE='                lj_count(j, x);
                j->nfr--;'
SAB_AFTER='                lj_count(j, x);
                j->nfr--;
                if (nbr == 1) {   /* SABOTAGE S1985: the body is never backtracked into */
                    Ast *g = pcrec_ast_node(j->cx, A_ATOMIC);
                    g->l = x->l;
                    x->l = g;
                }'
