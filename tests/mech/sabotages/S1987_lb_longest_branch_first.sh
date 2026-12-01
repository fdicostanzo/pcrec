# S1987 ([VLOOKBEHIND] stage 1, design §7 W10; review r4 F10) -- WRITTEN
# BRANCH ORDER BEATS LENGTH. Planted at the parse hook: a two-branch body
# whose second branch is longer is swapped (AST and width table together), so
# the longer branch is tried first. vlbbuild judged reversing the emitter's
# walk too wide a plant; the spine at the hook is one site.
#
# [VLOOKBEHIND] stage 2 (lane vlbbuild, vlookbehind.md §6.2.7 "Existing rows that move"): re-anchored: the parse hook's settle arm is gone; every lookbehind
# is settled at the end of its judging walk (lj_walk's JF_LOOK arm).
SAB_ID="S1987-lb-longest-branch-first"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/lookaround/lookbehind_variable_witness.rxt"
SAB_DESC='a two-branch lookbehind body tries its longer branch first (the branches and their widths swapped at the parse hook)'
SAB_DOC_FIGURE='HAND-MEASURED by lane vlbbuild 2026-12-01 at the stage-2 re-anchor (tools/review/plant.sh, then the harness target or the witness on the planted compiler): tests/lookaround/lookbehind_variable_witness.rxt 2 FAIL cases (52 pass). The matrix figure is owed at the slot.'
SAB_COUNT=1
SAB_BEFORE='                x->u.look.widths = w;
                la_lb_raise(j->cx, w, nbr);
                j->nfr--;'
SAB_AFTER='                x->u.look.widths = w;
                la_lb_raise(j->cx, w, nbr);
                j->nfr--;
                if (nbr == 2 && w[1].hi > w[0].hi) {   /* SABOTAGE S1987: the longer branch first */
                    Ast *t = x->l->l; x->l->l = x->l->r; x->l->r = t;
                    LookWidth s = w[0]; w[0] = w[1]; w[1] = s;
                }'
