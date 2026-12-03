# S1455 — the re-entry walk follows calls inside nested lookarounds, so the
# libpcre2-accepted controls (`(?<=a(?=(?R)))x`'s kin, `((?<=(?2))a)(b(?=(?1)))`)
# are refused (K127's other boundary). Lane langfix2; re-anchored by lane
# langfix3 (a nested lookbehind is now followed, a lookahead still not).
#
# [VLOOKBEHIND] stage 2 (lane vlbbuild, vlookbehind.md §6.2.7 "Existing rows that move"): re-anchored to the judging walk's lookahead arm (the K127 walk is
# the judging walk, and the table's edge walk changes no VALUE by following a
# lookahead: its width is 0): a lookahead met in a lookbehind's walk is walked
# for its references. SV8 joins it (R-1): (a(?<=b(?=\1)))x refused (re-entry
# @2) and (?J)(?<n>a)(?<n>b)?(?<=x(?=\k<n>))y moved to the walk's no-rule
# INTERNAL ERROR @19, not the duplicate-name refusal (review r146 SAB-6,
# re-measured by lane vlbfix 2026-12-02 with tools/review/plant.sh); both are
# libpcre2-accepted at lb 1.
#
# Lane vlbfix5: the plant's lj_push_alt lost its `zero` argument when vlbfix2
# deleted the walk's zero flag (the zero-count-width ruling), so the old AFTER
# text no longer compiled (ANOMALY BUILD-FAILED, cloud mech shard 87). The
# body is pushed as an item-less ALT: its references are followed and it adds
# no width to the outer's sum (a lookahead is width 0), the same defect.
SAB_ID="S1455-lookbehind-recursion-follows-lookaround"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="harness lookaround"
SAB_HARNESS_TARGET="tests/recursion/inlookaround_self.rxt"
SAB_DESC='the judging walk walks a lookahead'\''s body for its references and calls (K127'\''s other boundary), so libpcre2-accepted lookbehinds whose lookahead names an enclosing group or a duplicated name are refused'
SAB_DOC_FIGURE='HAND-MEASURED by lane vlbbuild 2026-12-01 at the stage-2 re-anchor (tools/review/plant.sh, then the harness target or the witness on the planted compiler): tests/recursion/inlookaround_self.rxt 9 FAIL cases (25 pass); SV8'\''s witnesses: (a(?<=b(?=\1)))x refused re-entry @2, and (?J)(?<n>a)(?<n>b)?(?<=x(?=\k<n>))y refused with an internal error @19 (the duplicate-name predicate keeps the lookahead off the path, so the stop finds no rule; design §6.2.7 predicted the duplicate-name sentence). Both compile on the clean tree (libpcre2 lb 1). The matrix figure is owed at the slot.'
SAB_COUNT=1
SAB_BEFORE='            if (!it->u.look.behind) {
                JFrame *s = lj_push(j, JF_SEARCH, blame);
                lj_vpush(j->cx, &s->v, &s->n, &s->cap, it->l);
            } else'
SAB_AFTER='            if (!it->u.look.behind) {   /* SABOTAGE S1455: a lookahead'\''s references are followed */
                lj_push_alt(j, it->l, blame);
            } else'
