# S1986 ([VLOOKBEHIND] stage 1, design §7 W3b; review r4 F10) -- THE BODY'S
# TRAILING GREEDY QUANTIFIER GIVES ONE BACK. Planted at the parse hook: a
# branch that is, or ends in, a quantifier gets it marked possessive (no
# frame inside it), the design's own sabotage wording. Narrower than S1985,
# which takes every backtrack; this takes only the tail's give-back.
#
# [VLOOKBEHIND] stage 2 (lane vlbbuild, vlookbehind.md §6.2.7 "Existing rows that move"): re-anchored: the parse hook's settle arm is gone; every lookbehind
# is settled at the end of its judging walk (lj_walk's JF_LOOK arm).
# DEFERRED TIMING (r156 F4, vlbtidy): the plant acts at BOTH timings of the walk, but
# the witness file lookbehind_variable_witness.rxt holds only parse-timing cases, so the
# deferred timing has NO witness here. The plant is effective there (`(?<=(?&e)a{1,2})a(?<e>)` on aaa: plant 2 3, clean 1 2)
# but unwitnessed.
# lbcount (K168, 2026-12-23): re-anchored; the raise is `lj_count`, same place, same plant.
SAB_ID="S1986-lb-tail-possessified"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/lookaround/lookbehind_variable_witness.rxt"
# RE-AIMED 2026-12 (the lookaround default flip; lane u3mech2): the DFA hosts these lookbehinds by default and does not read the
# possessive mark, so the plant is seen only on the VM route the deny restores.
SAB_HARNESS_RXTFLAGS="-fno-long-lookaround-dfa"
SAB_DESC='a lookbehind branch that is or ends in a quantifier gets it possessified, so the end-check cannot make it give one back'
SAB_DOC_FIGURE='HAND-MEASURED by lane vlbbuild 2026-12-01 at the stage-2 re-anchor (tools/review/plant.sh, then the harness target or the witness on the planted compiler): tests/lookaround/lookbehind_variable_witness.rxt 1 FAIL case (53 pass). The matrix figure is owed at the slot.'
SAB_COUNT=1
SAB_BEFORE='                lj_count(j, x);
                j->nfr--;'
SAB_AFTER='                lj_count(j, x);
                j->nfr--;
                for (const Ast *t = x->l; ; t = t->l) {   /* SABOTAGE S1986 */
                    const Ast *b = t->k == A_ALT ? t->r : t;
                    if (b->k == A_REP) ((Ast *)b)->u.rep.possessive = true;
                    if (b->k == A_CAT && b->r->k == A_REP) ((Ast *)b->r)->u.rep.possessive = true;
                    if (t->k != A_ALT) break;
                }'
