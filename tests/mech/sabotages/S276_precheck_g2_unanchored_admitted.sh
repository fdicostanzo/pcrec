# S276 ([chkgaps] check-design closure; RE-ANCHORED at the chkgaps/k64fix
# merge, 2026-09-25, since K64's own fix (lane k64fix, landed concurrently)
# rewrote this exact function) — G2 ADMITTED FOR AN UNANCHORED VM ROUTE: the
# generalized shape of K64's own defect, on a population K64's fix does not
# touch.
#
# WHAT IT BREAKS. `req_route_one_attempt`'s VM arm (src/gen/emit_dfa.c)
# declines the necessary-byte pre-check only when `Job.start_anchor !=
# PCREC_SANCH_NONE` AND the attempt is linear (K64's own fix A added the
# second conjunct: an exact hybrid in front, or a frameless program) -- an
# anchored-and-linear route, which can try at most one start position and
# cannot blow its step budget per attempt. This plant drops BOTH conjuncts
# entirely, so the VM arm admits ("one-attempt") EVERY VM route, anchored or
# not, linear or not. K64 itself (docs/dev/known_issues.md, CLOSED) is the
# narrower defect this generalizes: it was broken for FRAMED, ANCHORED,
# non-linear VM routes only, on the ANCHOR conjunct's own population --
# this plant is the same missing-conjunct SHAPE one level up, on the
# UNANCHORED population K64's fix does NOT touch, so it is answer-detectable
# independent of which of the two conjuncts a future change narrows.
#
# WHY THIS IS AN UNANCHORED WITNESS AND NOT K64's OWN PATTERN. An unanchored
# route may restart at every subject position, so admitting it as
# "one-attempt" removes the ONE mechanism (the whole-subject `memchr`) that
# used to prove NO-MATCH in a single bounded pass when the necessary byte is
# absent -- without it, the VM must try the nested-quantifier's own
# catastrophic cost at every start position, sharing one step budget across
# all of them (f3search_report.md's own finding: the counter is per-CALL,
# not per-attempt). `tests/codegen/run_prechecks.sh` §5.7 measured this
# exact pattern's UNANCHORED route as admission's positive control -- REQ_WHY
# reads "emitted" on the clean tree specifically BECAUSE it is unanchored --
# so this plant is that control's own failing direction. (§5.7, not §5.6:
# main's own K64 fix (lane k64fix) took §5.6 for its own narrower, ANCHORED
# witness while this lane was in flight; §5.6 and §5.7 are siblings, not a
# collision -- see the chkgaps/k64fix merge reconciliation report.)
SAB_ID="S276-precheck-g2-unanchored-admitted"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="prechecks"
SAB_DESC="req_route_one_attempt's VM arm drops BOTH the Job.start_anchor != PCREC_SANCH_NONE conjunct and K64's own linearity conjunct, admitting EVERY VM route as one-attempt, anchored or not, linear or not -- so an unanchored, forced-VM, necessary-byte-bearing pattern loses its whole-subject memchr pre-check and must instead try a catastrophic-backtracking nested quantifier at every start position under one shared step budget"
SAB_DOC_FIGURE="MEASURED 2026-09-25 (lane chkgaps, re-anchored at the chkgaps/k64fix merge against the post-fix-A source; solo single-row scratch run via tests/mech/run_sabotage_matrix.sh S276, tree 4106b318): DETECTED, reach:ok(1/1), prechecks:10fail/250pass. Section 5.7's own positive control flips from RX_REQ_WHY \"emitted\" to \"one-attempt\" and its no-'@' subject flips from exit 1 (nomatch, bounded) to a step give-up; the other failures are the same missing conjuncts reached through §5's other witnesses. S274 (main's own k64fix row, same file, disjoint anchor text after re-derivation) re-verified unaffected in the same tree: prechecks:2fail/260pass, corpus:4fail/5pass, DETECTED."
SAB_REACH='"$PCREC" -p rx --engine=vm -o "$REACH_TMP/o.c" --pattern "([a-zA-Z0-9._%+-]+)+@" && grep -q "^#define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && grep -q "memchr(subject + search_from," "$REACH_TMP/o.c" && echo REACH-UNANCHORED-VM-EMITS'
SAB_REACH_EXPECT="REACH-UNANCHORED-VM-EMITS"
SAB_COUNT=1
SAB_BEFORE='static bool req_route_one_attempt(Ctx *cx)
{
    if (cand_finish_of(cx, CAND_ASK_BODY) == CAND_ROUTE_VM) {
        CandSel v = { .cx = cx, .d = NULL, .us = NULL, .forward = true, .st = -1,
                      .route = CAND_ROUTE_VM };
        return CAND_BOUND_ONE(CAND_SLOT_PRESENCE, &v, "one-attempt-bound") &&
               ((!cx->job->fit.prefilter_collapsed && scan_proves_needed(cx)) ||
                cx->job->vm_frameless);
    }
    CandSel a = { .cx = cx, .d = &cx->job->dfa, .us = NULL, .forward = true, .st = -1,
                  .route = cand_route_of(cx) };
    return a.route == CAND_ROUTE_ATTEMPT &&
           CAND_BOUND_ONE(CAND_SLOT_PRESENCE, &a, "one-attempt-bound");
}'
SAB_AFTER='static bool req_route_one_attempt(Ctx *cx)
{
    /* SABOTAGE S276: the VM arm admits EVERY VM route as one-attempt,
     * dropping the BOUND read AND K64 fix A'"'"'s linearity conjunct
     * entirely -- an UNANCHORED route is no longer bounded to one start
     * position at all. */
    if (cand_finish_of(cx, CAND_ASK_BODY) == CAND_ROUTE_VM)
        return true;
    CandSel a = { .cx = cx, .d = &cx->job->dfa, .us = NULL, .forward = true, .st = -1,
                  .route = cand_route_of(cx) };
    return a.route == CAND_ROUTE_ATTEMPT &&
           CAND_BOUND_ONE(CAND_SLOT_PRESENCE, &a, "one-attempt-bound");
}'

# RE-AIMED 2026-09-29 BY [UCP] U2 (lane ucpu2), intent re-verified: signature only: `dfa_interior_dead(&cx->job->dfa, ...)`; the plant still admits every VM route.

# RE-AIMED 2026-10-08 BY [START-TABLE] C5b (lane stc5b), intent re-verified: the VM arm's anchor conjunct is BOUND(CR_VM) read through the walk; the plant still admits every VM route, the DFA arm unchanged.

# RE-AIMED 2026-12-25 (lane k262, K262), intent re-verified: the exactness conjunct is `scan_proves_needed` beside "not count-collapsed"; the plant is unchanged.
