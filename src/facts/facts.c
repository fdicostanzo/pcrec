/* src/facts/facts.c — THE PATTERN-FACTS RECORD: the memo, the epoch guard,
 * the deny, and each accessor's call into its owner's derivation
 * ([PATFACTS], D120/D126; docs/design/patfacts/design.md §2, §7).
 *
 * EVERY ACCESSOR IS THE SAME FOUR STEPS (design §2), and `pf_enter` is them
 * minus the derivation, so no accessor can skip one:
 *   1. EPOCH GUARD — asked before its seal is an internal-error refusal. That
 *      turns step 1's implicit "only after `pcrec_lower_enc`" contract into a
 *      checked one.
 *   2. MEMO — a cached fact is a bit test.
 *   3. DENY — a fact deny stores the fact's EMPTY VALUE without deriving, and
 *      records which flag did it. A denied build is indistinguishable from a
 *      pattern with nothing to find, for every consumer at once: that is
 *      `src/opt/possessify.c`'s no-trace rule, which `compile_driver` applied
 *      inline before this file existed, now in one place (design §7.1).
 *   4. DERIVE — the owner's derivation, once.
 *
 * `used` is set by the PUBLIC accessors only: a pass asking. A derived fact's
 * own derivation reads its core facts through `pf_*` helpers that do not set
 * it, so `--emit-facts`' `used` column says which facts a PASS consumed
 * (design §11.4), not which ones fed another fact.
 *
 * The E1 facts (the kind mask, nullability, the empty-path masks) are the
 * exception to "on first ask": `pcrec_facts_seal_e1` FORCES them on the
 * structural tree, and `pcrec_facts_seal_e2` re-derives them on the lowered
 * one as the invariance cross-check (design §2-§3). After the seal their accessors are memo reads.
 *
 * The necessary SET and the pieces are core facts from ONE walk
 * (`src/facts/req.c`); asking either derives both, each under its own deny.
 * The WHOLE RUN is a choice between the two candidates that walk leaves,
 * made here on the run's own first ask (`pf_choose_req_run`).
 * The WINDOW and the BYTE are derived facts, speed choices over them
 * (`src/facts/req.c`, through the rate readers in `src/core/findings.c`),
 * reading their core facts through `pf_ask`, which is
 * the one path along the DEPENDS-ON edges `facts.def` declares. */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "core/internal.h"
#include "enc/enc.h"
#include "facts/facts_derive.h"

/* The table's deny, epoch and name columns, indexed by `PfFactId`. */
static const uint64_t pf_deny[PF_NFACTS] = {
#define PF_FACT(ID, name, epoch, kind, deny, owner, depends, xdeny) \
    [PF_##ID] = (uint64_t)(deny),
#include "facts/facts.def"
};
static const unsigned char pf_epoch[PF_NFACTS] = {
#define PF_FACT(ID, name, epoch, kind, deny, owner, depends, xdeny) [PF_##ID] = (epoch),
#include "facts/facts.def"
};
static const char *const pf_name[PF_NFACTS] = {
#define PF_FACT(ID, name, epoch, kind, deny, owner, depends, xdeny) [PF_##ID] = name,
#include "facts/facts.def"
};
/* [FLAG-DEMOTE] the internal-key deny column (map 1.2 F). */
static const PcrecXKey pf_xdeny[PF_NFACTS] = {
#define PF_FACT(ID, name, epoch, kind, deny, owner, depends, xdeny) [PF_##ID] = (xdeny),
#include "facts/facts.def"
};
/* [FLAG-DEMOTE] map 1.0 item 1 (r243 G2): the public `deny` cell holds at
 * most two bits. The test depends on every bit of the cell, so an internal
 * key pasted there (an address) is not an integer constant expression and
 * the build stops; an internal key belongs in `xdeny`. */
#define PF_FACT(ID, name, epoch, kind, deny, owner, depends, xdeny)              \
    _Static_assert((((uint64_t)(deny) & ((uint64_t)(deny) - 1)) &                 \
                    (((uint64_t)(deny) & ((uint64_t)(deny) - 1)) - 1)) == 0,      \
                   "facts.def " #ID ": at most two public bits in `deny`");
#include "facts/facts.def"

static uint32_t pf_bit(PfFactId f) { return (uint32_t)1 << f; }

/* The restored-arm table's name and fact columns (src/facts/walk_arms.def),
 * indexed by arm bit. */
static const char *const walk_arm_name[PCREC_WALK_ARM_N] = {
#define WALK_ARM(ID, name, facts) [PCREC_WALK_ARM_BIT_##ID] = name,
#include "facts/walk_arms.def"
};
static const uint32_t walk_arm_facts[PCREC_WALK_ARM_N] = {
#define WALK_ARM(ID, name, facts) [PCREC_WALK_ARM_BIT_##ID] = (facts),
#include "facts/walk_arms.def"
};
_Static_assert(PCREC_WALK_ARM_N <= 8, "PfWhy.arms is one byte of arm bits");

/* The run record with NO run: no position, length 0, offset 0, an empty
 * consumed extent. THE STATED
 * VALUE both `ReqRun` writers (the deny's empty value and the derivation)
 * start from (span_arms RM-1), so a field added to `ReqRun` is defaulted
 * here once, never silently left unwritten by one of them. */
static ReqRun pf_req_run_none(void)
{
    return (ReqRun){ .pos = { NULL }, .whole_len = 0, .whole_maxoff = 0,
                     .cons_lo = 0, .cons_hi = 0 };
}

/* `pcrec_bound_of` (facts.h): the saturated `PCREC_W_UNBOUNDED` reading is
 * the unbounded state, and the value is kept so a printer prints it as
 * before (span_arms §14.3 D-7). */
PfBound pcrec_bound_of(long long off)
{
    return (PfBound){ .st = off >= PCREC_W_UNBOUNDED ? PF_OFF_UNBOUNDED : PF_OFF_BOUNDED,
                      .v = off };
}

/* Stores fact `f`'s EMPTY VALUE — the answer for a pattern with nothing to
 * find, which every consumer already handles because real patterns produce
 * it. The switch has no `default:` so a new row is a compile error here. */
static void pf_store_empty(PatFacts *pf, PfFactId f)
{
    switch (f) {
    case PF_KINDS:        pf->kinds = 0; break;
    case PF_NULLABLE:     pf->nullable = false; break;
    case PF_NULLABLE_BEFORE_HIGH: pf->nullable_before_high = true; break;
    case PF_EMPTY_ADMITS: pf->empty_masks = 0; break;
    case PF_REPORTS_EMPTY: pf->reports_empty = false; break;
    case PF_GROUP_OFFSETS: pf->group_offsets = (GroupOffsets){ 0, NULL }; break;
    case PF_START_ANCHOR: pf->start_anchor = PCREC_SANCH_NONE; break;
    case PF_START_SET:
        memset(pf->start_set.bits, 0xFF, sizeof pf->start_set.bits);
        pf->start_set.nullable = true;
        break;
    case PF_END_PIN:      pf->end_pin = PCREC_EPIN_NONE; break;
    case PF_END_WINDOW:   pf->end_window = -1; break;
    case PF_END_MARK:     pf->end_mark = (EndMark){ 0, false, NULL, NULL, 0, -1 }; break;
    case PF_REQ_SET:
        memset(pf->req_set.bits, 0, sizeof pf->req_set.bits);
        pf->req_set.rightmost = -1;
        break;
    case PF_REQ_SET_MAXOFF:
        memset(pf->req_set.maxoff, 0, sizeof pf->req_set.maxoff);
        break;
    case PF_REQ_WHOLE_RUN: pf->req_run = pf_req_run_none(); break;
    case PF_REQ_PIECES:
        pf->req_pieces = (PdDesc){ -1, PD_WALL, NULL };
        break;
    case PF_REQ_BYTE:     pf->req_byte = -1; break;
    case PF_REQ_LANDMARK_MAXOFF: pf->req_landmark_maxoff = pcrec_bound_none(); break;
    case PF_LOOKBEHIND_DESCS: pf->lookbehind_descs = (LbDescs){ 0, NULL, 0 }; break;
    case PF_LANDMARK_CTX: memset(&pf->landmark_ctx, 0, sizeof pf->landmark_ctx); break;
    case PF_KSET_WALK:    memset(&pf->kset_walk, 0, sizeof pf->kset_walk); break;
    case PF_RUN_PIN:      pf->run_pin = (RunPin){ false, 0, 0, 0, 0 }; break;
    case PF_LAND_CHAR:    pf->land_char = (LandChar){ false, false }; break;
    case PF_WIDTH:        pf->width = (WidthIv){ -1, -1 }; break;
    case PF_NEVER_MATCHES: pf->never_matches = PF_NEVER_NO; break;
    case PF_SEARCH_NEEDS: pf->search_needs = PF_NEEDS_NONE; break;
    case PF_NFACTS:       break;
    }
}

/* Caches `f` WITHOUT a derived value: its empty value, then its `why`
 * (absent or denied). THE ONE WRITER of a not-derived cache entry (r165
 * R-2): a writer that cached `have` + `absent` beside a derivation's
 * PARTIAL value (the per-ask landing did) would hand a later forced
 * dependent a fragment it lists `derived`. */
static void pf_cache_empty(PatFacts *pf, PfFactId f, PfWhy why)
{
    pf->have |= pf_bit(f);
    pf_store_empty(pf, f);
    pf->why[f] = why;
}

/* Has the attempt passed the seal `e`? */
static bool pf_sealed(const PatFacts *pf, PfEpoch e)
{
    return pf->sealed >> e & 1u;
}

/* True where `f` is an E3 fact and this route sealed E2 but never E3: the
 * one epoch gap that is a route's DECLINE rather than an asker's error. */
static bool pf_route_unsealed(const PatFacts *pf, PfFactId f)
{
    return pf_epoch[f] == PF_E3_MACHINE && pf_sealed(pf, PF_E2_LOWERED) &&
           !pf_sealed(pf, PF_E3_MACHINE);
}

/* Steps 1-3. Returns true when the caller must DERIVE `f` (step 4): it is
 * sealed, uncached and not denied. An E3 fact on a route that never sealed
 * E3 is answered here, `absent`, and never derived. `pass` is true on a public accessor. A
 * denied fact is cached with its empty value and the LOWEST denying bit, so
 * `-fno-req-byte -fno-req-run` names the byte flag on the whole run, the
 * order `--list-axes` prints a two-bit deny in. */
static bool pf_enter(Ctx *cx, PfFactId f, bool pass)
{
    PatFacts *pf = &cx->job->pf;
    uint64_t d;
    if (pass && !pf->quiet) pf->used |= pf_bit(f);
    if (pf_route_unsealed(pf, f)) {
        /* E3 IS PER BRANCH (design §3, r1 A3): not an internal error but the
         * route's decline. A forward NFA that exists here was never wrapped
         * (`ENG_ATTEMPT`); none at all means no DFA scan was built. The
         * reason is the machine's state, stored with the empty value. */
        pf_cache_empty(pf, f, (PfWhy){ PF_ST_ABSENT,
                                       cx->job->nfa.n > 0 ? PF_WHY_ATTEMPT_UNWRAPPED
                                                          : PF_WHY_NO_FORWARD_NFA, 0, 0, NULL });
        return false;
    }
    if (!pf_sealed(pf, (PfEpoch)pf_epoch[f]))
        pcrec_ctx_fail(cx, 0, "internal error: pattern fact '%s' asked before "
                       "its epoch (E%d) was sealed", pf_name[f], pf_epoch[f]);
    if (pf->have & pf_bit(f)) return false;
    d = pcrec_flags_masked(cx->opt->flags, pf_deny[f]);
    if (d || pcrec_cx_xhas(cx, pf_xdeny[f])) {
        /* the lowest public bit, else the internal key ([FLAG-DEMOTE]) */
        pf_cache_empty(pf, f, (PfWhy){ PF_ST_DENIED, PF_WHY_DENY, d & (~d + 1), 0,
                                       d ? NULL : pf_xdeny[f] });
        return false;
    }
    return true;
}

/* Marks `f` derived: cached, with a plain `why`. */
static void pf_done(PatFacts *pf, PfFactId f)
{
    pf->have |= pf_bit(f);
    pf->why[f] = (PfWhy){ PF_ST_DERIVED, PF_WHY_NONE, 0, 0, NULL };
}

/* Marks `f` derived with the reason its derivation REPORTED — a structural
 * decline (status `declined`) or the rate rule a pick answered by (status
 * `derived`). The reason is stored when the value is, never reconstructed
 * from the value afterwards (design §11.3 item 3). */
static void pf_done_why(PatFacts *pf, PfFactId f, PfWhyCode code)
{
    bool decl = code == PF_WHY_ENC_MULTIBYTE || code == PF_WHY_NOT_END_ANCHORED ||
                code == PF_WHY_GSTART || code == PF_WHY_UNBOUNDED ||
                code == PF_WHY_NULLABLE || code == PF_WHY_ASSERT_AT_START ||
                code == PF_WHY_DEAD_START || code == PF_WHY_ALIVE_NOT_ACCEPT ||
                code == PF_WHY_ASSERT_AFTER || code == PF_WHY_CALL ||
                code == PF_WHY_PIECES_WALL || code == PF_WHY_PIECES_OVER ||
                code == PF_WHY_PIECES_ONE || code == PF_WHY_ISLAND ||
                code == PF_WHY_NO_LOOKBEHIND || code == PF_WHY_NO_FORWARD_NFA;
    pf->have |= pf_bit(f);
    pf->why[f] = (PfWhy){ decl ? PF_ST_DECLINED : PF_ST_DERIVED,
                          (unsigned char)code, 0, 0, NULL };
}

static void pf_ask(Ctx *cx, PfFactId f, bool pass);

/* The restored arms of `restored` whose rows name fact `f` as one they can
 * change: the `arms` a walk fact is stored with. */
static unsigned char pf_walk_arms_of(unsigned restored, PfFactId f)
{
    unsigned char a = 0;
    for (int i = 0; i < PCREC_WALK_ARM_N; i++)
        if ((restored >> i & 1) && (walk_arm_facts[i] & pf_bit(f)))
            a |= (unsigned char)(1u << i);
    return a;
}

_Static_assert(sizeof ((PatFacts *)0)->req_top / sizeof (ReqRun) == RB_TOP_NCAND,
               "PatFacts.req_top holds one run per RB_TOP_* candidate");

/* The run candidate `c` as the record states it: `pf_req_run_none`'s value
 * where the run is under the admission floor below. */
static ReqRun pf_run_stated(const RbCand *c)
{
    ReqRun r = pf_req_run_none();
    int bits = 0;
    for (int i = 0; i < c->run.n; i++) bits += pcrec_req_info(c->run.pos[i]);
    if (bits < PCREC_MIN_REQ_RUN_BITS) return r;
    memcpy(r.pos, c->run.pos, (size_t)c->run.n * sizeof c->run.pos[0]);
    r.whole_len = c->run.n;
    /* [K82] the walk's bound on where this run begins (negative where it
     * begins inside a lookbehind, span_arms L3) */
    r.whole_maxoff = c->run.off;
    /* span_arms L3 (D-5): the positions every match consumes */
    r.cons_lo = c->lo;
    r.cons_hi = c->hi;
    return r;
}

/* The CORE necessary-byte facts from their one walk, and the run's two
 * candidates, kept in the record's private group for `pf_choose_req_run`.
 * Each fact is stored only if it is still unasked and not denied (`pf_enter`
 * caches a denied one), so the walk runs once per attempt whichever of them,
 * or the run, is asked first.
 *
 * THE RUN'S ADMISSION FLOOR IS IN BITS ([OPT-LITSCAN] S4 C3): a run ships
 * only where its information, `Σ popcount(K)`, reaches
 * `PCREC_MIN_REQ_RUN_BITS` (16). On an exact run that is "two bytes or more"
 * exactly, today's floor, and a shorter run is `[OPT-REQBYTE]`'s `L = 1`
 * case, carried by the set; three caseless letters (21) pass and two (14) do
 * not. A run that passes has at least two positions, so every reader's
 * `len >= 2` still means "a run shipped".
 *
 * THE WALK PARAMETERS ARE FILLED HERE, ONCE (span_arms §3.7, T7), one row
 * each: `-fno-req-run-fold` is read as the position bound (1, the single
 * byte), so the walk reads no option and the deny narrows the fact for every
 * consumer at once (D126 Q3); the harness lever's restored arms are read off
 * the emission input (NULL on every shipped path; a compound part is handed
 * the caller's whole record, [K172]). No second path reaches the
 * walk, and `facts.def`'s deny column keeps its one meaning (it EMPTIES a
 * fact, `pf_enter`); a parameter changes how the walk derives it. The
 * byte-rate is asked here, FIRST and whatever the pattern (findings design
 * §6.4 rule 1): the run comparison breaks its equal-information ties by it
 * (req.c `rn_choice_rows`), which makes `req_whole_run` a DERIVED fact
 * whose `why` names the rate rule. */
static void pf_derive_req_walk(Ctx *cx)
{
    PatFacts *pf = &cx->job->pf;
    const PcrecHarnessOptions *h = pcrec_harness_of(cx);
    const ReqWalkParams p = {
        .pos_set    = pcrec_opt_has(cx->opt, PCREC_NO_REQ_RUN_FOLD) ? 1
                    : PCREC_MAX_REQ_RUN_POS_SET,
        .max_pieces = PCREC_MAX_REQ_PIECES,
        .restored   = h ? h->walk_arms : 0,
        .rate       = pcrec_find_byte_rate(cx),
        /* the encoding descriptor, resolved here once (design §4.2.2
         * carve-out (d)), as `land_char`'s is */
        .onebyte_max = pcrec_enc_by_id(cx->opt->encoding)->onebyte_max,
        /* span_arms L3 (D-11): the declared lookbehind length, characters
         * (RM-5's accessor), in the encoding's widest-character bytes */
        .lb_bytes    = (long long)pcrec_lb_max(cx) *
                       pcrec_enc_by_id(cx->opt->encoding)->max_char_bytes,
        /* l2fix R-3: a handoff row exists to take a run past the match end */
        .handoff     = !pcrec_opt_has(cx->opt, PCREC_NO_REQ_HANDOFF),
    };
    RbSet set;
    RbTops top;
    PdDesc pieces;
    bool never;
    pcrec_req_walk(cx, pf->root, &p, &set, &top, &pieces, &never);
    for (int i = 0; i < RB_TOP_NCAND; i++)
        pf->req_top[i] = pf_run_stated(&top.cand[i]);
    pf->req_keeps = top.keeps;
    pf->req_never = never;
    pf->req_restored = p.restored;
    pf->req_walked = true;
    if (pf_enter(cx, PF_REQ_SET, false)) {
        memcpy(pf->req_set.bits, set.bits, sizeof set.bits);
        pf->req_set.rightmost = set.pick;
        pf_done(pf, PF_REQ_SET);
        /* span_arms L1: `rr_cat`'s CAT-SET moves the set where a guard
         * narrowed a run position, so the arms that can take the guard or
         * its neighbour away (`zero`, `look`, `rep`, `empty`) name it */
        pf->why[PF_REQ_SET].arms = pf_walk_arms_of(p.restored, PF_REQ_SET);
    }
    if (pf_enter(cx, PF_REQ_SET_MAXOFF, false)) {
        /* [REQ-HANDOFF-L1] the walk's 32-bit saturation reads as the one
         * "no static bound" every reader tests. */
        for (int b = 0; b < 256; b++)
            pf->req_set.maxoff[b] = set.off[b] >= RB_OFF_UNBOUNDED ? PCREC_W_UNBOUNDED
                                                                   : (long long)set.off[b];
        pf_done(pf, PF_REQ_SET_MAXOFF);
        pf->why[PF_REQ_SET_MAXOFF].arms = pf_walk_arms_of(p.restored, PF_REQ_SET_MAXOFF);
    }
    if (pf_enter(cx, PF_REQ_PIECES, false)) {
        /* [RUN-POS-SET] stage 2p: inert, no pass reads it. A piece SET is
         * two or more groups; one group is the single run's. */
        pf->req_pieces = pieces;
        pf_done_why(pf, PF_REQ_PIECES,
                    pieces.ng < 0 ? (pieces.why == PD_OVER ? PF_WHY_PIECES_OVER
                                                           : PF_WHY_PIECES_WALL)
                    : pieces.ng == 1 ? PF_WHY_PIECES_ONE : PF_WHY_NONE);
        pf->why[PF_REQ_PIECES].arms = pf_walk_arms_of(p.restored, PF_REQ_PIECES);
    }
}

/* THE CHOICE OF THE NECESSARY RUN: which of the walk's two candidates the
 * artifact states ([LOOK-LOCATE] RM, docs/design/memfn/look_locate.md). A
 * COST choice, never an answer: both runs are necessary. The wide run may
 * begin inside a lookbehind, at K < 0, where a forward scan declines its
 * re-entry (`req_k_reentry_sound`, src/gen/emit_dfa.c); taking it over a
 * landmark the re-entry keeps traded that re-entry for a start-byte scan, up
 * to x10 slower (review r65 A). A PRIMED forward machine whose `s0-fresh`
 * holds (U3 3d-B) does re-enter at K < 0; no row reads that yet (D77).
 * Trigger: a bench cell with that fact whose wide run was refused and that
 * loses for want of it. */
typedef struct {
    const Ctx *cx;
    bool       keeps;   /* the record's `req_keeps` */
} RunSel;

/* The OPTIONS rule a forward re-entry out whatever is built: no handoff row
 * (`-fno-req-handoff`), or the forced VM without the hybrid prefilter that
 * `-fprefilter` forces on it (review r66 EMIT-2). */
static bool rs_no_reentry(const RunSel *s)
{
    return pcrec_opt_has(s->cx->opt, PCREC_NO_REQ_HANDOFF) ||
           (s->cx->opt->engine == PCREC_ENGINE_VM &&
            !pcrec_opt_has(s->cx->opt, PCREC_FORCE_PREFILTER));
}

/* The consumed side states no landmark the wide run would take away. */
static bool rs_landmark_free(const RunSel *s)
{
    return !s->keeps;
}

/* First match (`PCREC_FIRST_ROW`); the last row is the fallback, never asked. */
static const struct RunChoiceRow {
    const char *name;
    bool      (*when)(const RunSel *s);
    int         takes;   /* RB_TOP_* */
} run_choice_rows[] = {
    { "no-reentry",    rs_no_reentry,    RB_TOP_WIDE },
    { "landmark-free", rs_landmark_free, RB_TOP_WIDE },
    { "consumed",      NULL,             RB_TOP_CONSUMED },
};

/* `req_whole_run` := the candidate the first row of `run_choice_rows` takes;
 * answers the fact's why: `dead` where the walk's root never bit is set
 * (span_arms L1, D-9; facts_listing.md §4.1.3¶1), ahead of the rate rule.
 *
 * ASKED ONLY WHERE THE MACHINE IS KNOWN: the fact's epoch is E4. No row reads
 * the machine today; a row that does owes the swap argument
 * (`pcrec_facts_seal_e4`). */
static PfWhyCode pf_choose_req_run(Ctx *cx)
{
    PatFacts *pf = &cx->job->pf;
    if (!pf->req_walked) pf_derive_req_walk(cx);
    const RunSel sel = { cx, pf->req_keeps };
    const struct RunChoiceRow *row = PCREC_FIRST_ROW(run_choice_rows, r, r->when(&sel));
    if (pcrec_harness_lever_on(pcrec_harness_of(cx), LEVER_RUN_CHOICE))
        fprintf(stderr, "RUNCHOICE\t%s\n", row->name);
    pf->req_run = pf->req_top[row->takes];
    /* the walk's restored arms that can change the run, listed as its own */
    pf->arms_seen |= pf_walk_arms_of(pf->req_restored, PF_REQ_WHOLE_RUN);
    return pf->req_never          ? PF_WHY_DEAD
         : pf->req_run.whole_len  ? pcrec_req_rate_why(cx)
                                  : PF_WHY_NONE;
}

/* Step 4: fact `f`'s derivation, reading other facts only through `pf_ask`
 * along the DEPENDS-ON edges `facts.def` declares. No `default:`, so a new
 * row is a compile error here. */
static void pf_derive(Ctx *cx, PfFactId f)
{
    PatFacts *pf = &cx->job->pf;
    PfWhyCode why = PF_WHY_NONE;
    unsigned seen = pf->arms_seen;
    pf->arms_seen = 0;
    switch (f) {
    case PF_KINDS:
        /* `live_capture` is DERIVED from the group record (fixcap_design.md
         * section 2.3), asked along the DEPENDS-ON edge. */
        pf_ask(cx, PF_GROUP_OFFSETS, false);
        pf->kinds = pcrec_pattern_kinds(pf->root,
                                        pcrec_group_offsets_live(&pf->group_offsets));
        break;
    case PF_NULLABLE:
        pf->nullable = pcrec_pattern_nullable(pf->root);
        break;
    case PF_NULLABLE_BEFORE_HIGH:
        pf->nullable_before_high = pcrec_pattern_nullable_before_high(pf->root);
        break;
    case PF_EMPTY_ADMITS:
        pf->empty_masks = pcrec_pattern_empty_masks(pf->root);
        break;
    case PF_REPORTS_EMPTY:
        pf->reports_empty = pcrec_pattern_reports_empty(pf->root);
        break;
    case PF_GROUP_OFFSETS:
        /* The STRUCTURAL tree's class widths read the encoding descriptor,
         * resolved here once (design §4.2.2 carve-out (d)). */
        pf->group_offsets = pcrec_group_offsets(cx, pf->root,
                                                pcrec_enc_by_id(cx->opt->encoding));
        break;
    case PF_START_ANCHOR:
        pf->start_anchor = pcrec_start_anchor(pf->root);
        break;
    case PF_START_SET:
        pcrec_start_set(cx, pf->root, &pf->start_set);
        break;
    case PF_END_PIN:
        pf->end_pin = pcrec_end_pin(pf->root, &why);
        break;
    case PF_END_WINDOW:
        /* The descriptor is resolved HERE, once, and handed in: the
         * derivation's one encoding input is declared, never looked up
         * (design §4.2.2 carve-out (d)). The pin is asked along the
         * DEPENDS-ON edge; its why becomes this fact's where it declines. */
        pf_ask(cx, PF_END_PIN, false);
        pf->end_window = pcrec_end_window(pcrec_enc_by_id(cx->opt->encoding),
                                          pf->root, pf->end_pin,
                                          (PfWhyCode)pf->why[PF_END_PIN].code, &why);
        break;
    case PF_END_MARK:
        /* The pin is asked along the DEPENDS-ON edge: only an `eol` pin has
         * `$`/`\Z` ends to mark, and its decline reason is this fact's. */
        pf_ask(cx, PF_END_PIN, false);
        if (pf->end_pin != PCREC_EPIN_EOL) {
            /* A `\z` pin has no `$` to mark (a plain empty answer); no pin
             * at all declines with the pin's own reason. */
            pf->end_mark = (EndMark){ 0, false, NULL, NULL, 0, -1 };
            if (pf->end_pin == PCREC_EPIN_NONE)
                why = (PfWhyCode)pf->why[PF_END_PIN].code;
            break;
        }
        why = pcrec_end_mark(cx, pf->root, &pf->end_mark);
        break;
    case PF_REQ_WHOLE_RUN:
        why = pf_choose_req_run(cx);
        break;
    case PF_REQ_SET:
    case PF_REQ_SET_MAXOFF:
    case PF_REQ_PIECES:
        pf_derive_req_walk(cx);
        pf->arms_seen = seen;
        return;
    case PF_REQ_BYTE:
        pf_ask(cx, PF_REQ_SET, false);
        pf_ask(cx, PF_REQ_WHOLE_RUN, false);
        pf->req_byte = pcrec_req_pick(cx, &pf->req_set, &pf->req_run, &why);
        break;
    case PF_REQ_LANDMARK_MAXOFF:
        /* [REQ-HANDOFF-L1] the gate's needle: the run where one shipped
         * (K is its position 0's, the whole run's own `whole_maxoff`, R-38
         * K38-2; the retired `req_run_maxoff` row's value, review
         * 2026-11-11 r1 k382 F5), else the one byte. */
        pf_ask(cx, PF_REQ_SET_MAXOFF, false);
        pf_ask(cx, PF_REQ_WHOLE_RUN, false);
        pf_ask(cx, PF_REQ_BYTE, false);
        pf->req_landmark_maxoff =
            pf->req_run.whole_len >= 2 ? pcrec_bound_of(pf->req_run.whole_maxoff)
            : pf->req_byte >= 0        ? pcrec_bound_of(pf->req_set.maxoff[pf->req_byte])
                                       : pcrec_bound_none();
        if (pcrec_bound_stated(pf->req_landmark_maxoff) &&
            !pcrec_bound_bounded(pf->req_landmark_maxoff))
            why = PF_WHY_UNBOUNDED;
        break;
    case PF_LOOKBEHIND_DESCS:
        /* [FLIP-LOSSES] unit 4: the lowered tree and the encoding
         * descriptor's one-byte repertoire, resolved here once (design
         * §4.2.2 carve-out (d)); no fact, option or walk parameter. */
        pf->lookbehind_descs =
            pcrec_lookbehind_descs(cx, pf->root,
                                   pcrec_enc_by_id(cx->opt->encoding)->onebyte_max);
        if (!pf->lookbehind_descs.n) why = PF_WHY_NO_LOOKBEHIND;
        break;
    case PF_LANDMARK_CTX:
        /* [FLIP-LOSSES] unit 4: the entries' facts and the lookbehind
         * descriptions, asked along the DEPENDS-ON edges as NON-PASS reads,
         * so no `used` bit moves (r244 F4). */
        pf_ask(cx, PF_REQ_SET, false);
        pf_ask(cx, PF_REQ_SET_MAXOFF, false);
        pf_ask(cx, PF_REQ_WHOLE_RUN, false);
        pf_ask(cx, PF_LOOKBEHIND_DESCS, false);
        pf->landmark_ctx = pcrec_landmark_ctx(cx, pf->root, &pf->lookbehind_descs,
                                              &pf->req_set, &pf->req_run);
        break;
    case PF_KSET_WALK:
        /* The machine E3 sealed: `Job.nfa`, wrapped, never rebuilt after. */
        pcrec_kset_walk(cx, &cx->job->nfa, &pf->kset_walk);
        break;
    case PF_RUN_PIN:
        pf_ask(cx, PF_KSET_WALK, false);
        pf_ask(cx, PF_REQ_WHOLE_RUN, false);
        pcrec_run_pin(&pf->kset_walk, &pf->req_run, pcrec_find_byte_rate(cx),
                      &pf->run_pin);
        break;
    case PF_LAND_CHAR:
        /* The machine E3 sealed, and the descriptor resolved here, once
         * (design §4.2.2 carve-out (d)). */
        why = pcrec_land_char(cx, &cx->job->nfa, pcrec_enc_by_id(cx->opt->encoding),
                              &pf->land_char.wide);
        pf->land_char.holds = why == PF_WHY_NONE;
        break;
    case PF_WIDTH:
        pcrec_width_walk(cx, &cx->job->nfa, &pf->width.bmin, &pf->width.bmax);
        break;
    case PF_NEVER_MATCHES:
        pf->never_matches = pcrec_never_matches(cx);
        break;
    case PF_SEARCH_NEEDS:
        pf_ask(cx, PF_REQ_SET, false);
        pf_ask(cx, PF_REQ_WHOLE_RUN, false);
        pf->search_needs = pcrec_search_needs(cx, &pf->req_set, &pf->req_run, &why);
        break;
    case PF_NFACTS:
        pf->arms_seen = seen;
        return;
    }
    pf_done_why(pf, f, why);
    /* A derived fact carries the restored arms of every fact it asked. */
    pf->why[f].arms = (unsigned char)pf->arms_seen;
    pf->arms_seen = seen;
}

/* The four steps: `pf_enter`'s three, then the derivation; then `f`'s
 * restored arms join the asking derivation's (`PatFacts.arms_seen`). */
static void pf_ask(Ctx *cx, PfFactId f, bool pass)
{
    if (pf_enter(cx, f, pass)) pf_derive(cx, f);
    cx->job->pf.arms_seen |= cx->job->pf.why[f].arms;
}

int pcrec_walk_arms_parse(const char *list, unsigned *arms)
{
    const char *p = list;
    *arms = 0;
    for (;;) {
        size_t n = strcspn(p, "+");
        int i = 0;
        while (i < PCREC_WALK_ARM_N &&
               !(strlen(walk_arm_name[i]) == n && !strncmp(walk_arm_name[i], p, n)))
            i++;
        if (i == PCREC_WALK_ARM_N) return (int)(p - list);
        *arms |= 1u << i;
        if (!p[n]) return -1;
        p += n + 1;
    }
}

const char *pcrec_walk_arms_text(Arena *a, unsigned arms)
{
    const char *t = "";
    for (int i = 0; i < PCREC_WALK_ARM_N; i++)
        if (arms >> i & 1)
            t = pcrec_sb_fragf(a, "%s%s%s", t, *t ? "+" : "", walk_arm_name[i]);
    return t;
}

/* Records the seal `e`, once an attempt and only after the seal `after`. */
static void pf_seal(Ctx *cx, PfEpoch e, PfEpoch after)
{
    PatFacts *pf = &cx->job->pf;
    if (pf_sealed(pf, e))
        pcrec_ctx_fail(cx, 0, "internal error: [PATFACTS] E%d sealed twice on "
                       "one attempt", (int)e);
    if (after != PF_E0 && !pf_sealed(pf, after))
        pcrec_ctx_fail(cx, 0, "internal error: [PATFACTS] E%d sealed on an "
                       "attempt that never sealed E%d", (int)e, (int)after);
    pf->sealed |= 1u << e;
}

/* E1 is FORCED, not lazy (design §2): every E1 fact is derived here, on the
 * structural tree, so their answer is a function of the seal and never of
 * which pass asked first. `pf_ask`'s `pass` is false: the seal is not a
 * consumer, and `used` stays the passes' record. */
void pcrec_facts_seal_e1(Ctx *cx, const struct Ast *root)
{
    cx->job->pf.root = root;
    pf_seal(cx, PF_E1_STRUCT, PF_E0);
    pf_ask(cx, PF_KINDS, false);
    pf_ask(cx, PF_NULLABLE, false);
    pf_ask(cx, PF_NULLABLE_BEFORE_HIGH, false);
    pf_ask(cx, PF_EMPTY_ADMITS, false);
    pf_ask(cx, PF_REPORTS_EMPTY, false);
    pf_ask(cx, PF_GROUP_OFFSETS, false);
}

/* THE E1 INVARIANCE CROSS-CHECK (design §3): the same two derivations over
 * the LOWERED tree must reproduce what E1 sealed on the structural one. The
 * proof is that every pass between the seals rewrites node flags or class
 * contents only; this is that proof checked on every compile, in the shape of
 * `src/ir/nfa.c`'s `cstart_check_omission` — a diagnosed internal error at
 * the point a disagreement would start to matter, never an `abort()`. */
static void pf_check_e1(Ctx *cx, const struct Ast *root)
{
    const PatFacts *pf = &cx->job->pf;
    /* [ENG-TDFA] the group record on the lowered tree, every class there
     * one byte (`e` NULL): the utf8 class-width arm checked against the
     * lowering (fixcap_design.md section 2.3); the kind mask's
     * `live_capture` bit is derived from THIS walk's record, as E1's was. */
    GroupOffsets go = pcrec_group_offsets(cx, root, NULL);
    unsigned kinds = pcrec_pattern_kinds(root, pcrec_group_offsets_live(&go));
    bool nullable = pcrec_pattern_nullable(root);
    bool before_high = pcrec_pattern_nullable_before_high(root);
    unsigned masks = pcrec_pattern_empty_masks(root);
    bool rep_empty = pcrec_pattern_reports_empty(root);
    if (!pcrec_group_offsets_equal(&go, &pf->group_offsets))
        pcrec_ctx_fail(cx, 0, "internal error: [PATFACTS] group_offsets sealed "
                       "at E1 (%s) disagrees with the lowered tree's",
                       pcrec_fact_render(cx, PF_GROUP_OFFSETS));
    if (kinds != pf->kinds)
        pcrec_ctx_fail(cx, 0, "internal error: [PATFACTS] the kind mask sealed "
                       "at E1 (0x%x) disagrees with the lowered tree's (0x%x)",
                       pf->kinds, kinds);
    if (nullable != pf->nullable)
        pcrec_ctx_fail(cx, 0, "internal error: [PATFACTS] nullability sealed "
                       "at E1 (%s) disagrees with the lowered tree's (%s)",
                       pf->nullable ? "yes" : "no", nullable ? "yes" : "no");
    if (before_high != pf->nullable_before_high)
        pcrec_ctx_fail(cx, 0, "internal error: [PATFACTS] nullable_before_high "
                       "sealed at E1 (%s) disagrees with the lowered tree's (%s)",
                       pf->nullable_before_high ? "yes" : "no",
                       before_high ? "yes" : "no");
    /* [NULLABLE-ANCH] the same invariance, and the masks held to bare
     * nullability: a nullable tree with NO empty-path mask would read
     * `empty_admits` false and admit a prefilter the decline exists to
     * refuse, so that disagreement is refused here, from the other walk. */
    if (masks != pf->empty_masks)
        pcrec_ctx_fail(cx, 0, "internal error: [PATFACTS] the empty-path "
                       "masks sealed at E1 (0x%x) disagree with the lowered "
                       "tree's (0x%x)", pf->empty_masks, masks);
    /* [FINDALL-NEXT] the same invariance, and the reported width held to
     * nullability in the one direction it must hold: an empty match reports
     * an empty span, so a nullable tree that read `reports_empty` false would
     * lose the iterator's retry. Not with an `&`, where nullability is the
     * left operand's and a filter may have turned the empty stretch away. */
    if (rep_empty != pf->reports_empty ||
        (pf->nullable && !pf->reports_empty && !cx->nbools))
        pcrec_ctx_fail(cx, 0, "internal error: [PATFACTS] reports_empty sealed "
                       "at E1 (%s) disagrees with the lowered tree's (%s) or "
                       "with nullability (%s)", pf->reports_empty ? "yes" : "no",
                       rep_empty ? "yes" : "no", pf->nullable ? "yes" : "no");
    if ((pf->empty_masks != 0) != pf->nullable)
        pcrec_ctx_fail(cx, 0, "internal error: [PATFACTS] the empty-path "
                       "masks (0x%x) disagree with nullability (%s)",
                       pf->empty_masks, pf->nullable ? "yes" : "no");
}

void pcrec_facts_seal_e2(Ctx *cx, const struct Ast *root)
{
    pf_seal(cx, PF_E2_LOWERED, PF_E1_STRUCT);
    pf_check_e1(cx, root);
    cx->job->pf.root = root;
}

void pcrec_facts_seal_e3(Ctx *cx)
{
    pf_seal(cx, PF_E3_MACHINE, PF_E2_LOWERED);
}

void pcrec_facts_seal_e4(Ctx *cx)
{
    pf_seal(cx, PF_E4_FORWARD, PF_E2_LOWERED);
}

void pcrec_facts_seal_e5(Ctx *cx)
{
    pf_seal(cx, PF_E5_FINAL, PF_E4_FORWARD);
}

bool pcrec_facts_final(const Ctx *cx)
{
    return pf_sealed(&cx->job->pf, PF_E5_FINAL);
}

unsigned pcrec_fact_kinds(Ctx *cx)
{
    pf_ask(cx, PF_KINDS, true);
    return cx->job->pf.kinds;
}

bool pcrec_fact_nullable_before_high(Ctx *cx)
{
    pf_ask(cx, PF_NULLABLE_BEFORE_HIGH, true);
    return cx->job->pf.nullable_before_high;
}

bool pcrec_fact_nullable(Ctx *cx)
{
    pf_ask(cx, PF_NULLABLE, true);
    return cx->job->pf.nullable;
}

bool pcrec_fact_empty_admits(Ctx *cx)
{
    pf_ask(cx, PF_EMPTY_ADMITS, true);
    return pcrec_empty_masks_admit(cx->job->pf.empty_masks);
}

bool pcrec_fact_reports_empty(Ctx *cx)
{
    pf_ask(cx, PF_REPORTS_EMPTY, true);
    return cx->job->pf.reports_empty;
}

const GroupOffsets *pcrec_fact_group_offsets(Ctx *cx)
{
    pf_ask(cx, PF_GROUP_OFFSETS, true);
    return &cx->job->pf.group_offsets;
}

int pcrec_fact_start_anchor(Ctx *cx)
{
    pf_ask(cx, PF_START_ANCHOR, true);
    return cx->job->pf.start_anchor;
}

const StartSet *pcrec_fact_start_set(Ctx *cx)
{
    pf_ask(cx, PF_START_SET, true);
    return &cx->job->pf.start_set;
}

int pcrec_fact_end_pin(Ctx *cx)
{
    pf_ask(cx, PF_END_PIN, true);
    return cx->job->pf.end_pin;
}

long long pcrec_fact_end_window(Ctx *cx)
{
    pf_ask(cx, PF_END_WINDOW, true);
    return cx->job->pf.end_window;
}

const EndMark *pcrec_fact_end_mark(Ctx *cx)
{
    pf_ask(cx, PF_END_MARK, true);
    return &cx->job->pf.end_mark;
}

const ReqSet *pcrec_fact_req_set(Ctx *cx)
{
    pf_ask(cx, PF_REQ_SET, true);
    return &cx->job->pf.req_set;
}

const ReqRun *pcrec_fact_req_whole_run(Ctx *cx)
{
    pf_ask(cx, PF_REQ_WHOLE_RUN, true);
    return &cx->job->pf.req_run;
}

const ReqSet *pcrec_fact_req_set_stated(Ctx *cx)
{
    pf_ask(cx, PF_REQ_SET, false);
    return &cx->job->pf.req_set;
}

const ReqRun *pcrec_fact_req_whole_run_stated(Ctx *cx)
{
    pf_ask(cx, PF_REQ_WHOLE_RUN, false);
    return &cx->job->pf.req_run;
}

int pcrec_fact_req_byte_stated(Ctx *cx)
{
    pf_ask(cx, PF_REQ_BYTE, false);
    return cx->job->pf.req_byte;
}

bool pcrec_states_needed(Ctx *cx)
{
    return pcrec_fact_req_byte_stated(cx) >= 0 ||
           pcrec_fact_req_whole_run_stated(cx)->whole_len >= 2;
}

int pcrec_fact_req_byte(Ctx *cx)
{
    pf_ask(cx, PF_REQ_BYTE, true);
    return cx->job->pf.req_byte;
}

const ReqSet *pcrec_fact_req_set_maxoff(Ctx *cx)
{
    pf_ask(cx, PF_REQ_SET_MAXOFF, true);
    return &cx->job->pf.req_set;
}

PfBound pcrec_fact_req_landmark_maxoff(Ctx *cx)
{
    pf_ask(cx, PF_REQ_LANDMARK_MAXOFF, true);
    return cx->job->pf.req_landmark_maxoff;
}

const LandCtx *pcrec_fact_landmark_ctx_stated(Ctx *cx)
{
    pf_ask(cx, PF_LANDMARK_CTX, false);
    return &cx->job->pf.landmark_ctx;
}

const KsetWalk *pcrec_fact_kset_walk(Ctx *cx)
{
    pf_ask(cx, PF_KSET_WALK, true);
    return &cx->job->pf.kset_walk;
}

const RunPin *pcrec_fact_run_pin_stated(Ctx *cx)
{
    pf_ask(cx, PF_RUN_PIN, false);
    return &cx->job->pf.run_pin;
}

const RunPin *pcrec_fact_run_pin(Ctx *cx)
{
    pf_ask(cx, PF_RUN_PIN, true);
    return &cx->job->pf.run_pin;
}

const LandChar *pcrec_fact_land_char(Ctx *cx)
{
    pf_ask(cx, PF_LAND_CHAR, true);
    return &cx->job->pf.land_char;
}

const WidthIv *pcrec_fact_width(Ctx *cx)
{
    pf_ask(cx, PF_WIDTH, true);
    return &cx->job->pf.width;
}

#ifdef PCREC_CAND_TRACE
void pcrec_facts_hull_check(Ctx *cx, const uint8_t (*sets)[32], int n)
{
    KsetWalk hull;
    pcrec_kset_walk(cx, &cx->job->nfa, &hull);
    for (int d = 0; d < n && d < hull.nwalk; d++)
        for (int b = 0; b < 256; b++)
            if ((sets[d][b >> 3] >> (b & 7) & 1) && !hull.k[d].set[b])
                pcrec_ctx_fail(cx, 0, "internal error: the cover's exact stretch states "
                               "byte 0x%02x at offset %d, outside the k-set walk's "
                               "hull there (cover_cap.md section 3.6)", b, d);
}
#endif

PfNever pcrec_fact_never_matches(Ctx *cx)
{
    pf_ask(cx, PF_NEVER_MATCHES, true);
    return cx->job->pf.never_matches;
}

PfNeeds pcrec_fact_search_needs_stated(Ctx *cx)
{
    pf_ask(cx, PF_SEARCH_NEEDS, false);
    return cx->job->pf.search_needs;
}

/* ONE FORCED ASK in its own FAIL frame (r163 R-7; src/core/frame.c): the
 * frame's marks are the ask's entry values, so a failure anywhere inside the
 * derivation (an allocation, anything that reaches `pcrec_ctx_fail`) lands
 * HERE with every registry the derivation raised put back (the sub-parse's
 * parse context, `arms_seen`, the scopes), and only that one fact becomes
 * `absent` (`decline:force-failed`): the listing never refuses a compile that
 * succeeded (facts_listing.md §5¶1). The landing consumes the arrival: its
 * message and its allocation label are spent here, not left for a later
 * arrival at the attempt's frame to misread. A thin function, so no local is
 * modified between the `setjmp` and the jump (coding.md §1.4). That an
 * out-of-memory arrival is spent here too (K228's rule is that it never reads
 * as an answer) is because this loop is `pcrec_emit_facts`' alone, no entry of
 * lib/pcrec.h, and its row says that the ask failed. */
static void pf_force_one(Ctx *cx, PfFactId f)
{
    jmp_buf jb;
    PcrecFrame fr;
    pcrec_frame_arm(cx, &fr, &jb, PCREC_FRAME_FAIL);
    if (setjmp(jb)) {
        PatFacts *pf = &cx->job->pf;
        pcrec_frame_land(cx, &fr);
        pcrec_frame_pop(cx, &fr);
        /* the failed derivation's partial value is never cached (r165 R-2) */
        pf_cache_empty(pf, f, (PfWhy){ PF_ST_ABSENT, PF_WHY_FORCE_FAILED, 0, 0, NULL });
        if (cx->err) cx->err->msg[0] = 0;
        cx->cause = PCREC_CAUSE_NONE;
        return;
    }
    pf_ask(cx, f, false);
    pcrec_frame_pop(cx, &fr);
}

void pcrec_facts_force_all(Ctx *cx)
{
    PatFacts *pf = &cx->job->pf;
    for (int i = 0; i < PF_NFACTS; i++) {
        PfFactId f = (PfFactId)i;
        /* Never past a seal this route did not write: forcing it would walk
         * a machine the compile never built, or one whose meaning is not the
         * fact's (design §3, §11.4). An E3 fact on a route that sealed E2 is
         * still ASKED — `pf_enter` answers it `absent` with the route's
         * decline without deriving — so its row names the reason. */
        if (!pf_sealed(pf, (PfEpoch)pf_epoch[f]) && !pf_route_unsealed(pf, f))
            continue;
        pf_force_one(cx, f);
    }
}

/* The run's `n` positions `pos` in the `REQ_RUN` spelling, arena text (hex
 * because a run is arbitrary bytes inside a `#define`'s string body — one
 * spelling for all 256 values). Where every position is a CUBE, its lower
 * members as hex, then `@idx` when `idx >= 0`, then — only where some
 * position has more than one member — `/` and the masks as hex
 * ([OPT-LITSCAN] S4 C3: `"53454c454354@4/dfdfdfdfdfdf"` is a masked run and
 * `"2e746172@0"` an exact one). [RUN-POS-SET] stage 3: where some position
 * is a set that is not one cube, every position that is not one byte is a
 * BRACKETED hex class at its place (its members ascending, a stretch of
 * three or more consecutive bytes as `lo-hi`), then `@idx`, and no mask:
 * `"[cecf][80-89b1-bf]666f6f@4"` (D187: no second shape; the cube spelling
 * is kept only so a cube run's text does not move). */
static const char *pf_hex(Ctx *cx, const unsigned char *const *pos, int n, int idx)
{
    StrBuf sb = pcrec_sb_scratch(&cx->arena);
    const char *t;
    bool masked = false, cubes = true;
    int tk[PCREC_MAX_REQ_RUN_SCAN][2];
    for (int k = 0; k < n; k++) {
        if (!pcrec_req_cube(pos[k], &tk[k][0], &tk[k][1])) cubes = false;
        if (tk[k][1] != 0xFF) masked = true;
    }
    for (int k = 0; k < n; k++) {
        if (cubes || tk[k][1] == 0xFF) {
            pcrec_sb_printf(&sb, "%02x", tk[k][0]);
            continue;
        }
        pcrec_sb_putc(&sb, '[');
        for (int b = 0; b < 256; b++) {
            int e = b;
            if (!((pos[k][b >> 3] >> (b & 7)) & 1)) continue;
            while (e < 255 && ((pos[k][(e + 1) >> 3] >> ((e + 1) & 7)) & 1)) e++;
            if (e - b >= 2) pcrec_sb_printf(&sb, "%02x-%02x", b, e);
            else for (int x = b; x <= e; x++) pcrec_sb_printf(&sb, "%02x", x);
            b = e;
        }
        pcrec_sb_putc(&sb, ']');
    }
    if (idx >= 0) pcrec_sb_printf(&sb, "@%d", idx);
    if (cubes && masked) {
        pcrec_sb_putc(&sb, '/');
        for (int k = 0; k < n; k++) pcrec_sb_printf(&sb, "%02x", tk[k][1]);
    }
    t = pcrec_sb_fragf(&cx->arena, "%s", sb.p ? sb.p : "");
    pcrec_sb_free(&sb);
    return t;
}

/* The `kinds` value's member names, indexed by `PF_KIND_*` bit position:
 * generated from the bits' own rows (`PF_KIND_ROWS`, facts.h). */
static const char *const pf_kind_name[PF_KIND_NBITS] = {
#define PF_KIND_NAME_(n, s) s,
    PF_KIND_ROWS(PF_KIND_NAME_)
#undef PF_KIND_NAME_
};

/* The anchor table's spelling and direction, indexed by `PfGoAnchor`
 * (`PF_GO_ANCHOR_ROWS`, facts.h). */
static const char pf_go_anchor_sp[] = {
    0,
#define PF_GO_ANCHOR_SP_(n, sp, dir) sp,
    PF_GO_ANCHOR_ROWS(PF_GO_ANCHOR_SP_)
#undef PF_GO_ANCHOR_SP_
};
static const char pf_go_anchor_dir[] = {
    0,
#define PF_GO_ANCHOR_DIR_(n, sp, dir) dir,
    PF_GO_ANCHOR_ROWS(PF_GO_ANCHOR_DIR_)
#undef PF_GO_ANCHOR_DIR_
};
/* The tracked reasons' names, indexed by `PfGoReason` (`PF_GO_REASON_ROWS`). */
static const char *const pf_go_reason_name[PF_GR_N] = {
    "",
#define PF_GO_REASON_NAME_(n, s) s,
    PF_GO_REASON_ROWS(PF_GO_REASON_NAME_)
#undef PF_GO_REASON_NAME_
};

/* `group_offsets`' value: one `g<n>=<value>` item per group, `;`-joined, in
 * group order: `dead`, `tracked(<reason>)`, or the two boundaries
 * `<A><d><k>..<A><d><k>` against their anchors (`S+3..S+6`, `S+1..E-0`; the
 * CANONICAL SPELLING, fixcap_design.md section 2.1: S where S-fixed, else
 * E); `none` for a pattern with no group. */
static const char *pf_render_groups(Ctx *cx, const GroupOffsets *go)
{
    StrBuf sb = pcrec_sb_scratch(&cx->arena);
    const char *t;
    if (go->ngroups == 0) return "none";
    for (int n = 1; n <= go->ngroups; n++) {
        const PfGroupOffset *g = &go->g[n];
        pcrec_sb_printf(&sb, "%sg%d=", n > 1 ? ";" : "", n);
        switch ((PfGoValue)g->value) {
        case PF_GV_DEAD:
            pcrec_sb_puts(&sb, "dead");
            break;
        case PF_GV_TRACKED:
            pcrec_sb_printf(&sb, "tracked(%s)", pf_go_reason_name[g->reason]);
            break;
        case PF_GV_FIXED:
            pcrec_sb_printf(&sb, "%c%c%lld..%c%c%lld",
                            pf_go_anchor_sp[g->start.anchor], pf_go_anchor_dir[g->start.anchor],
                            g->start.k,
                            pf_go_anchor_sp[g->end.anchor], pf_go_anchor_dir[g->end.anchor],
                            g->end.k);
            break;
        }
    }
    t = pcrec_sb_fragf(&cx->arena, "%s", sb.p);
    pcrec_sb_free(&sb);
    return t;
}

/* Fact `f`'s ONE renderer. Every fact with no answer to give renders
 * `"none"` — the stamps' own member for "declined", because 0 is a legal
 * byte and a legal window and no number is free to mean it. The switch has
 * no `default:`, so a `facts.def` row with no renderer does not compile. */
/* One width group in the `req_pieces` GROUP spelling (§4.1.2¶8c): `W:` or
 * `W@o:` and one bracketed ascending byte list per stored position. */
static void pf_group_text(StrBuf *sb, const PdGroup *g)
{
    pcrec_sb_printf(sb, "%lld", g->w);
    if (g->n < g->w) pcrec_sb_printf(sb, "@%lld", g->w - g->n);
    pcrec_sb_putc(sb, ':');
    for (int k = 0; k < g->n; k++) {
        const unsigned char *set = g->pos[k];
        int m = 0;
        pcrec_sb_putc(sb, '[');
        for (int b = 0; b < 256; b++)
            if ((set[b >> 3] >> (b & 7)) & 1) pcrec_sb_printf(sb, "%s%d", m++ ? "," : "", b);
        pcrec_sb_putc(sb, ']');
    }
}

/* [FLIP-LOSSES] unit 4 `lookbehind_descs`' value (facts_listing.md §4.1.2):
 * `L<k>@<path>=<description>` per item, `;`-joined in pre-order; the path the
 * `A<i>.<b>` pairs `/`-joined; the description `unplaced:<reason>`,
 * `none:<reason>` or the groups `|`-joined, each followed by `!` where exact. */
static const char *pf_render_lbdescs(Ctx *cx, const LbDescs *d)
{
    static const char *const place[] = {
        [LB_PLACED] = "", [LB_UNDER_NEGATIVE] = "under-negative",
        [LB_UNDER_OPTIONAL] = "under-optional", [LB_IN_LOOKAROUND] = "in-lookaround",
        [LB_ZERO_WIDTH_REPEAT] = "zero-width-repeat" };
    static const char *const none[] = {
        [LBD_DESCRIBED] = "", [LBD_NOT_FIXED] = "not-fixed-width",
        [LBD_OVER] = "over-bound", [LBD_NOT_ONE_BYTE] = "not-one-byte" };
    if (!d->n) return "none";
    StrBuf sb = pcrec_sb_scratch(&cx->arena);
    for (int i = 0; i < d->n; i++) {
        const LbItem *it = &d->it[i];
        pcrec_sb_printf(&sb, "%sL%d@", i ? ";" : "", i + 1);
        for (int j = 0; j < it->npath; j++)
            pcrec_sb_printf(&sb, "%sA%d.%d", j ? "/" : "", it->path[j].alt, it->path[j].branch);
        pcrec_sb_putc(&sb, '=');
        if (it->place != LB_PLACED) pcrec_sb_printf(&sb, "unplaced:%s", place[it->place]);
        else if (it->dwhy != LBD_DESCRIBED) pcrec_sb_printf(&sb, "none:%s", none[it->dwhy]);
        else
            for (int g = 0; g < it->desc.ng; g++) {
                if (g) pcrec_sb_putc(&sb, '|');
                pf_group_text(&sb, &it->desc.g[g]);
                if (it->desc.g[g].exact) pcrec_sb_putc(&sb, '!');
            }
    }
    const char *t = pcrec_sb_fragf(&cx->arena, "%s", sb.p);
    pcrec_sb_free(&sb);
    return t;
}

/* One LC entry: `W:` and its positions from -W to -1, each a bracketed
 * ascending byte list followed by `!` where EXACT, `+cut<n>` where positions
 * past PCREC_LC_MAX_BACK were dropped; or its bucket's word. */
static void pf_lc_text(StrBuf *sb, const LcEntry *e)
{
    static const char *const bucket[] = {
        [LC_UNSTATED] = "unstated", [LC_STATED] = "", [LC_EMPTY] = "empty",
        [LC_NOT_KNEG] = "not:k-neg", [LC_NOT_CAP] = "not:cap", [LC_NOT_GAP] = "not:gap",
        [LC_NEVER] = "never" };
    if (e->st != LC_STATED) { pcrec_sb_puts(sb, bucket[e->st]); return; }
    pcrec_sb_printf(sb, "%d:", e->w);
    for (int d = e->w - 1; d >= 0; d--) {
        int m = 0;
        pcrec_sb_putc(sb, '[');
        for (int b = 0; b < 256; b++)
            if ((e->set[d][b >> 3] >> (b & 7)) & 1) pcrec_sb_printf(sb, "%s%d", m++ ? "," : "", b);
        pcrec_sb_putc(sb, ']');
        if ((e->exact >> d) & 1) pcrec_sb_putc(sb, '!');
    }
    if (e->cut) pcrec_sb_printf(sb, "+cut%d", e->cut);
}

/* [FLIP-LOSSES] unit 4 `landmark_ctx`' value (facts_listing.md §4.1.2): one
 * `<entry>=<lc>` per presence entry, `;`-joined in the pre-check's statement
 * order (members by descending byte, then `run`); `none` with no entry. */
static const char *pf_render_landctx(Ctx *cx, const PatFacts *pf)
{
    const LandCtx *l = &pf->landmark_ctx;
    StrBuf sb = pcrec_sb_scratch(&cx->arena);
    for (int b = 255; b >= 0; b--) {
        if (!l->member[b]) continue;
        pcrec_sb_printf(&sb, "%s%d=", sb.len ? ";" : "", b);
        pf_lc_text(&sb, l->member[b]);
    }
    if (l->run) {
        pcrec_sb_printf(&sb, "%srun=", sb.len ? ";" : "");
        pf_lc_text(&sb, l->run);
    }
    const char *t = sb.len ? pcrec_sb_fragf(&cx->arena, "%s", sb.p) : "none";
    pcrec_sb_free(&sb);
    return t;
}

const char *pcrec_fact_render(Ctx *cx, PfFactId f)
{
    const PatFacts *pf = &cx->job->pf;
    switch (f) {
    case PF_KINDS: {
        StrBuf sb = pcrec_sb_scratch(&cx->arena);
        const char *t;
        for (unsigned b = 0; b < sizeof pf_kind_name / sizeof pf_kind_name[0]; b++)
            if (pf->kinds & (1u << b))
                pcrec_sb_printf(&sb, "%s%s", sb.len ? "," : "", pf_kind_name[b]);
        t = sb.len ? pcrec_sb_fragf(&cx->arena, "%s", sb.p) : "none";
        pcrec_sb_free(&sb);
        return t;
    }
    case PF_NULLABLE:
        return pf->nullable ? "yes" : "no";
    case PF_NULLABLE_BEFORE_HIGH:
        return pf->nullable_before_high ? "yes" : "no";
    case PF_EMPTY_ADMITS:
        return pcrec_empty_masks_admit(pf->empty_masks) ? "yes" : "no";
    case PF_REPORTS_EMPTY:
        return pf->reports_empty ? "yes" : "no";
    case PF_GROUP_OFFSETS:
        return pf_render_groups(cx, &pf->group_offsets);
    case PF_START_ANCHOR:
        return pcrec_start_anchor_name(pf->start_anchor);
    case PF_START_SET: {
        /* `nullable` where the erased language can match empty (no byte is
         * necessary); otherwise the member count, `:`, and the 32 bytes in
         * lowercase hex, byte 0 first, bit `b & 7` of byte `b >> 3`. */
        StrBuf sb = pcrec_sb_scratch(&cx->arena);
        const char *t;
        int n = 0;
        if (pf->start_set.nullable) return "nullable";
        for (int b = 0; b < 256; b++) n += (pf->start_set.bits[b >> 3] >> (b & 7)) & 1;
        pcrec_sb_printf(&sb, "%d:", n);
        for (int i = 0; i < 32; i++) pcrec_sb_printf(&sb, "%02x", pf->start_set.bits[i]);
        t = pcrec_sb_fragf(&cx->arena, "%s", sb.p);
        pcrec_sb_free(&sb);
        return t;
    }
    case PF_END_PIN:
        return pf->end_pin == PCREC_EPIN_Z ? "z" : pf->end_pin == PCREC_EPIN_EOL ? "eol"
             : "none";
    case PF_END_WINDOW:
        if (pf->end_window < 0) return "none";
        return pcrec_sb_fragf(&cx->arena, "%lld", pf->end_window);
    case PF_END_MARK: {
        /* `<n>:complete|partial`, then the walk FORM the compile chose from
         * it and, on `tagged`, `mark_prio` (D164 add. 2 Q4: the mark is
         * internal bookkeeping, visible in pcrec's own listings only). */
        const Job *job = cx->job;
        const char *t;
        if (pf->end_mark.ntails == 0) t = "none";
        else t = pcrec_sb_fragf(&cx->arena, "%d:%s", pf->end_mark.ntails,
                                pf->end_mark.complete ? "complete" : "partial");
        if (job->revend_form != RF_UNASKED)
            t = pcrec_sb_fragf(&cx->arena, "%s,form=%s", t,
                               pcrec_revend_form_name(job->revend_form));
        if (job->mark_prio != MP_UNASKED)
            t = pcrec_sb_fragf(&cx->arena, "%s,prio=%s", t, pcrec_mark_prio_name(cx));
        return t;
    }
    case PF_REQ_SET: {
        StrBuf sb = pcrec_sb_scratch(&cx->arena);
        const char *t;
        int n = 0;
        for (int b = 0; b < 256; b++)
            if ((pf->req_set.bits[b >> 3] >> (b & 7)) & 1)
                pcrec_sb_printf(&sb, "%s%d", n++ ? "," : "", b);
        t = n ? pcrec_sb_fragf(&cx->arena, "%s", sb.p) : "none";
        pcrec_sb_free(&sb);
        return t;
    }
    case PF_REQ_SET_MAXOFF: {
        /* [REQ-HANDOFF-L1] `byte:K` per member, byte order, as `req_set`
         * lists them; `byte:unbounded` where no static bound exists. */
        StrBuf sb = pcrec_sb_scratch(&cx->arena);
        const char *t;
        int n = 0;
        for (int b = 0; b < 256; b++) {
            if (!((pf->req_set.bits[b >> 3] >> (b & 7)) & 1)) continue;
            if (pf->req_set.maxoff[b] >= PCREC_W_UNBOUNDED)
                pcrec_sb_printf(&sb, "%s%d:unbounded", n++ ? "," : "", b);
            else
                pcrec_sb_printf(&sb, "%s%d:%lld", n++ ? "," : "", b, pf->req_set.maxoff[b]);
        }
        t = n ? pcrec_sb_fragf(&cx->arena, "%s", sb.p) : "none";
        pcrec_sb_free(&sb);
        return t;
    }
    case PF_REQ_WHOLE_RUN:
        if (pf->req_run.whole_len < 2) return "none";
        return pf_hex(cx, pf->req_run.pos, pf->req_run.whole_len, -1);
    case PF_REQ_PIECES: {
        /* [RUN-POS-SET] stage 2p: `W:` and one `[b,b,...]` byte list per
         * stored position, the pieces `|`-joined in ascending width; `W@o:`
         * where only the last positions are stored (the first at offset o). */
        const PdDesc *d = &pf->req_pieces;
        if (d->ng < 2) return "none";
        StrBuf sb = pcrec_sb_scratch(&cx->arena);
        for (int i = 0; i < d->ng; i++) {
            const PdGroup *g = &d->g[i];
            pcrec_sb_printf(&sb, "%s%lld", i ? "|" : "", g->w);
            if (g->n < g->w) pcrec_sb_printf(&sb, "@%lld", g->w - g->n);
            pcrec_sb_printf(&sb, ":");
            for (int k = 0; k < g->n; k++) {
                const unsigned char *set = g->pos[k];
                int m = 0;
                pcrec_sb_printf(&sb, "[");
                for (int b = 0; b < 256; b++)
                    if ((set[b >> 3] >> (b & 7)) & 1)
                        pcrec_sb_printf(&sb, "%s%d", m++ ? "," : "", b);
                pcrec_sb_printf(&sb, "]");
            }
        }
        const char *t = pcrec_sb_fragf(&cx->arena, "%s", sb.p);
        pcrec_sb_free(&sb);
        return t;
    }
    case PF_REQ_BYTE:
        if (pf->req_byte < 0) return "none";
        return pcrec_sb_fragf(&cx->arena, "%d", pf->req_byte);
    case PF_REQ_LANDMARK_MAXOFF:
        if (!pcrec_bound_stated(pf->req_landmark_maxoff)) return "none";
        if (!pcrec_bound_bounded(pf->req_landmark_maxoff)) return "unbounded";
        return pcrec_sb_fragf(&cx->arena, "%lld", pf->req_landmark_maxoff.v);
    case PF_LOOKBEHIND_DESCS:
        return pf_render_lbdescs(cx, &pf->lookbehind_descs);
    case PF_LANDMARK_CTX:
        return pf_render_landctx(cx, pf);
    case PF_KSET_WALK: {
        /* One item per offset, offset order: a singleton as its byte in
         * decimal, a wider set as `[N]`, its member count. */
        StrBuf sb = pcrec_sb_scratch(&cx->arena);
        const char *t;
        for (int j = 0; j < pf->kset_walk.nwalk; j++) {
            const PrefixK *k = &pf->kset_walk.k[j];
            if (k->count == 1) pcrec_sb_printf(&sb, "%s%d", j ? "," : "", k->byte);
            else pcrec_sb_printf(&sb, "%s[%d]", j ? "," : "", k->count);
        }
        t = sb.len ? pcrec_sb_fragf(&cx->arena, "%s", sb.p) : "none";
        pcrec_sb_free(&sb);
        return t;
    }
    case PF_RUN_PIN:
        /* `o` for a pin on the whole window (every exact run: the text
         * before [OPT-LITSCAN] S4 C3); `o:at+len` for a pin on an exact
         * stretch inside a masked window. */
        if (!pf->run_pin.pinned) return "none";
        if (pf->run_pin.at == 0 && pf->run_pin.len == pf->req_run.whole_len)
            return pcrec_sb_fragf(&cx->arena, "%d", pf->run_pin.o);
        return pcrec_sb_fragf(&cx->arena, "%d:%d+%d", pf->run_pin.o,
                              pf->run_pin.at, pf->run_pin.len);
    case PF_LAND_CHAR:
        /* `one-char`, with `+guard` where a first byte is above the
         * encoding's one-byte repertoire (§2.5's guard is owed). */
        if (!pf->land_char.holds) return "none";
        return pf->land_char.wide ? "one-char+guard" : "one-char";
    case PF_WIDTH:
        /* `[bmin,bmax]`, or `[bmin,inf)` where no bound exists. */
        if (pf->width.bmin < 0) return "none";
        if (pf->width.bmax >= PCREC_W_UNBOUNDED)
            return pcrec_sb_fragf(&cx->arena, "[%lld,inf)", pf->width.bmin);
        return pcrec_sb_fragf(&cx->arena, "[%lld,%lld]", pf->width.bmin, pf->width.bmax);
    case PF_NEVER_MATCHES:
        /* The proof's name, or `no` where there is none. */
        return pf->never_matches == PF_NEVER_MACHINE ? "empty-machine" : "no";
    case PF_SEARCH_NEEDS:
        return pf->search_needs == PF_NEEDS_YES ? "yes"
             : pf->search_needs == PF_NEEDS_NO  ? "no" : "none";
    case PF_NFACTS:
        break;
    }
    return "";
}

const char *pcrec_fact_stamp(Ctx *cx, PfFactId f)
{
    pf_ask(cx, f, true);
    return pcrec_fact_render(cx, f);
}

const char *pcrec_fact_stamp_req_run(Ctx *cx, int member)
{
    pf_ask(cx, PF_REQ_WHOLE_RUN, true);
    PatFacts *pf = &cx->job->pf;
    if (pf->req_run.whole_len < 2) return "none";
    return pf_hex(cx, pf->req_run.pos, pf->req_run.whole_len, member);
}
