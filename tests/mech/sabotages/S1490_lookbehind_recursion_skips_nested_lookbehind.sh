# S1490 — the re-entry walk stops at EVERY nested lookaround, a lookbehind
# too, so `((?<=(?2)))(a(?<=(?1)))` (group 2 re-enters group 1 through its
# own lookbehind; libpcre2 10.46 err 125) compiles again (K127's
# nested-lookbehind cells; S1455 cannot see this direction). Lane langfix3.
#
# [VLOOKBEHIND] stage 2 (lane vlbbuild, vlookbehind.md §6.2.7 "Existing rows that move"): re-anchored to the judging walk's nested-lookbehind arm: a met
# lookbehind is marked judged (zero widths) without being walked, so its own
# re-entry and width faults are never seen.
SAB_ID="S1490-lookbehind-recursion-skips-nested-lookbehind"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/recursion/inlookaround_self.rxt"
SAB_DESC='the judging walk accepts every lookbehind it meets nested in another unjudged (zero widths), so a nested lookbehind that re-enters a group containing it compiles'
SAB_DOC_FIGURE='HAND-MEASURED by lane vlbbuild 2026-12-01 at the stage-2 re-anchor (tools/review/plant.sh, then the harness target or the witness on the planted compiler): tests/recursion/inlookaround_self.rxt 5 FAIL cases (29 pass). The matrix figure is owed at the slot.'
SAB_COUNT=1
SAB_BEFORE='            } else if (pcrec_lookaround_width_pending(it)) {
                lj_push_look(j, (Ast *)it);
            }'
SAB_AFTER='            } else if (pcrec_lookaround_width_pending(it)) {   /* SABOTAGE S1490 */
                ((Ast *)it)->u.look.widths = pcrec_arena_alloc(&j->cx->arena, (size_t)it->u.look.nbranch * sizeof(LookWidth));
            }'
