/* src/facts/facts_derive.h — THE FACTS-PRIVATE header: every pattern-fact
 * DERIVATION's declaration ([PATFACTS], docs/design/patfacts/design.md
 * §4.2.2 carve-out (a)).
 *
 * WHO MAY INCLUDE IT is a checked rule, not a convention: the files under
 * `src/facts/` plus each OWNER file `src/facts/facts.def` names, and no
 * other. A consumer reads a fact through `facts.h`'s accessor; calling a
 * derivation directly would be a second, unmemoized, undenied path to the
 * same answer — the parallel-mechanism shape the record exists to remove.
 * `tests/codegen/run_facts_checks.sh` compares the set of includers of this
 * header against the list generated from `facts.def`, and joins the link
 * symbols so a hand `extern` that bypasses the header fails too.
 *
 * Step 3.0a moves the E2 derivations' declarations here out of
 * `core/internal.h`, before anything else moves, so every later relocation
 * is checkable. */
#ifndef PCREC_FACTS_DERIVE_H
#define PCREC_FACTS_DERIVE_H

#include "core/internal.h"
#include "enc/enc.h"

/* THE E1 FACTS, derived on the STRUCTURAL tree at `pcrec_facts_seal_e1` and
 * re-derived on the lowered one at `pcrec_facts_seal_e2` as the invariance
 * cross-check (design §3). Pure functions of the tree. */
/* The kind mask; `live_capture` is the `group_offsets` record's answer
 * (`pcrec_group_offsets_live`), the bit DERIVED from it (fixcap_design.md
 * section 2.3). */
unsigned pcrec_pattern_kinds(const Ast *root, bool live_capture); /* src/facts/kinds.c */
/* [ENG-TDFA] the per-group offsets over `root` (src/facts/groups.c): `e` the
 * encoding descriptor for a STRUCTURAL tree's class widths, NULL on the
 * LOWERED tree, where every class is one byte (the E2 invariance's class
 * arm, section 2.3). The record is arena-owned; `ngroups` is `cx->ncap`. */
GroupOffsets pcrec_group_offsets(Ctx *cx, const Ast *root, const PcrecEnc *e);
/* Some group is not dead: the kind mask's `live_capture` bit. */
bool     pcrec_group_offsets_live(const GroupOffsets *go);
/* The two records are the same value, group for group. */
bool     pcrec_group_offsets_equal(const GroupOffsets *a, const GroupOffsets *b);
bool     pcrec_pattern_nullable(const Ast *root);    /* src/facts/widths.c */
bool     pcrec_pattern_nullable_before_high(const Ast *root); /* src/facts/widths.c */
/* [NULLABLE-ANCH] the set of empty-path anchor masks, and whether a set has
 * an empty path missing an absolute start or end anchor (src/facts/widths.c). */
unsigned pcrec_pattern_empty_masks(const Ast *root);
bool     pcrec_empty_masks_admit(unsigned set);
/* [FINDALL-NEXT] I0 the minimum reported width is 0 (src/facts/widths.c). */
bool     pcrec_pattern_reports_empty(const Ast *root);

/* [OPT-ANCHOR-VM] THE START ANCHOR — at which positions can a match BEGIN?
 * `PCREC_SANCH_*` and the renderer `pcrec_start_anchor_name` stay with the
 * consumers in `core/internal.h`. */
#include "facts/startanch.h"   /* the walks themselves, public */
/* [START-SET] the lowered tree's start set (src/facts/startset.c). */
void pcrec_start_set(Ctx *cx, const Ast *root, StartSet *out);

/* [OPT-ENDWIN] THE END-ANCHOR START WINDOW — a match may begin only in the
 * last `W` bytes of the subject, or `-1` where the analysis declines (the
 * four structural declines are in src/facts/endwin.c's own header, which also
 * carries the soundness argument every emitter site rests on). BYTES, and
 * the encoding decline is what makes that true. `e`, the encoding
 * DESCRIPTOR, is a declared input (design §4.2.2 carve-out (d)). `*why`
 * receives which decline answered (`PF_WHY_ENC_MULTIBYTE` and the three
 * structural ones), or `PF_WHY_NONE` with a window — the reason is the
 * derivation's to report, never the listing's to infer from `-1`. */
int       pcrec_end_pin(const Ast *root, PfWhyCode *why);
/* D164 B3 the end mark's tail walk (src/facts/endwin.c): fills `*out` (tails
 * in `ar`), or answers the decline reason with `out` empty. */
PfWhyCode pcrec_end_mark(Ctx *cx, const Ast *root, EndMark *out);
long long pcrec_end_window(const PcrecEnc *e, const Ast *root, int pin,
                           PfWhyCode pinwhy, PfWhyCode *why);
                                                     /* src/facts/endwin.c */

/* ---- [OPT-REQBYTE] + [OPT-REQPOS] tier 2b: the necessary set and run ------
 *
 * The WALK's output vocabulary, shared by the walk (`src/facts/req.c`, the
 * CORE facts `req_set`/`req_whole_run`) and the pick readers
 * (`src/core/findings.c`, read by the DERIVED facts `req_run`/`req_byte`
 * below). The lattice
 * that builds them stays `static` in req.c. */

/* A set of necessary bytes plus the member the emitter will use. `pick` is
 * -1 exactly when the set is empty, and is always a member of the set when it
 * is not — an invariant every operation below restores rather than assumes.
 *
 * [REQ-HANDOFF-L1] `off[b]`, for a member `b`: the largest byte offset from
 * the subtree's start at which SOME guaranteed occurrence of `b` begins, the
 * run walk's own offset rules applied to the set (src/facts/req.c's
 * `rb_union`). 32 bits saturating at `RB_OFF_UNBOUNDED` rather than the
 * `long long` the run's single offset uses: the set carries 256 of them per
 * walk frame, and the walk recurses once per paren level
 * (`PCREC_MAX_GROUP_DEPTH`). Unread for a non-member. */
typedef struct { unsigned char bits[32]; int pick; uint32_t off[256]; } RbSet;
/* `RbSet.off`'s "no static bound": an offset at or above it reads as
 * `PCREC_W_UNBOUNDED` when the fact is published (the safe direction). */
#define RB_OFF_UNBOUNDED UINT32_MAX

/* A necessary CONTIGUOUS run of POSITIONS, bounded so the walk's per-frame
 * state cannot grow with the pattern (`PCREC_MAX_REQ_RUN_SCAN`'s limits.def
 * row says why).
 *
 * [RUN-POS-SET] stage 3 (D187): a position is the BYTE SET every match
 * carries there, `pos[i]` (32 bytes, `rb_has`'s layout, arena-owned and
 * shared, never written after the walk builds it), one member for an exact
 * byte. A position is admitted by the walk's DOMAIN (`ReqWalkParams`), and
 * its information is `8 - ceil(log2 |S|)` (src/facts/req.c `pcrec_req_info`).
 * A covering cube is a READER's private spelling, rebuilt from the set (D187
 * addendum 1), never a second shape stored here.
 *
 * `trunc` means the real run is LONGER than the `n` bytes stored, and every
 * truncation is sound in the only direction that matters: a contiguous
 * substring of a necessary contiguous run is itself one. What differs by ROLE
 * is which END is kept, and the two append helpers below carry that as a
 * stated precondition rather than as a convention — a HEAD keeps its first
 * bytes (so its first byte is still the match's first), a TAIL keeps its last
 * (so its last byte is still the match's last), and `best` keeps whichever
 * the operation that built it produced. */
typedef struct {
    const unsigned char *pos[PCREC_MAX_REQ_RUN_SCAN];   /* each position's member set */
    int n;
    bool trunc;
    /* [K82] the run's MAXIMUM BYTE OFFSET from the start of the subtree that
     * produced it, `PCREC_W_UNBOUNDED` where no static bound exists. Read on
     * the walk's answer (`best`) alone; a head's is 0 and a tail's is its
     * subtree's maximum width minus `n` by construction, so the walk sets
     * both where it builds them rather than carrying them as state. BYTES on
     * the LOWERED tree, never characters (docs/design/literal_scan/litscan_k82h.md §1.3). */
    long long off;
} RbRun;

/* A RUN CANDIDATE: a run with its CONSUMED EXTENT, the positions `[lo, hi)`
 * of `run` every match consumes (`[0, run.n)` for a run that lies wholly
 * inside every match; possibly empty). The one record TOP's rows build, its
 * `displaces` cells read and the walk returns ([REQ-CAND-STRUCT], span_arms
 * §14.3 D-5), so a run never travels apart from its extent. */
typedef struct {
    RbRun run;
    int lo, hi;
} RbCand;

/* THE WALK's TOP ANSWER: the run of the whole pattern, chosen twice. Which of
 * the two the artifact states depends on the machine the driver builds, so
 * the walk returns both and `pf_choose_req_run` (src/facts/facts.c) takes one. */
enum {
    RB_TOP_CONSUMED,   /* TOP's BACK row refused: the run begins in the match */
    RB_TOP_WIDE,       /* BACK admitted: it may begin inside a lookbehind */
    RB_TOP_NCAND
};
typedef struct {
    RbCand cand[RB_TOP_NCAND];
    /* does the consumed side state a landmark a forward scan's re-entry keeps
     * and BACK's candidate would take away (`rb_top_landmark_free`, negated)?
     * False where BACK offers none: the two candidates are then the same */
    bool   keeps;
} RbTops;

static inline bool rb_has(const RbSet *s, int b)
{
    return b >= 0 && (s->bits[b >> 3] & (unsigned char)(1u << (b & 7))) != 0;
}

/* THE WALK PARAMETERS (docs/design/span_arms.md §3.7, T7): everything the
 * walk reads besides the tree, filled ONCE by its one caller
 * (`pf_derive_req_walk`, src/facts/facts.c) from the option word and the
 * harness lever, so the walk itself reads no option. One field per row of
 * the table; a later unit adds its row. The run's REACH is
 * not a row: TOP's candidate rows carry the `look` arm instead (span_arms
 * §14.1 item 8, §14.3 D-4). */
typedef struct {
    /* the run's position DOMAIN ([RUN-POS-SET] stage 3): the largest member
     * set one run position may have (`PCREC_MAX_REQ_RUN_POS_SET`, or 1 under
     * `-fno-req-run-fold`) */
    int pos_set;
    /* the piece description's group bound, `PCREC_MAX_REQ_PIECES` */
    int max_pieces;
    /* the arms run in their form before the unit that changed them
     * (`PCREC_WALK_ARM` bits, src/facts/walk_arms.def); 0 but under the
     * harness lever */
    unsigned restored;
    /* the byte-rate (`pcrec_find_byte_rate`, NULL under NONE) that breaks the
     * run choice's ties at equal information (req.c `rn_choice_rows`) */
    const uint32_t *rate;
    /* span_arms L1 (§5.1, the `A_CTX` item): the encoding's ONE-BYTE
     * REPERTOIRE (`PcrecEnc.onebyte_max`), the bound under which a context
     * node's code-point set reads exactly as a byte set; an `A_CTX` set
     * with a member above it states no item */
    unsigned onebyte_max;
    /* span_arms L3 (§14.3 D-11): the BACK row's cap in BYTES, the declared
     * lookbehind length (`pcrec_lb_max`, PCRE2's max_lookbehind, characters)
     * times the encoding's widest character (`PcrecEnc.max_char_bytes`);
     * read only by TOP's BACK row, whose candidate begins `lg.n` bytes
     * before the attempt and is offered only at `lg.n <= lb_bytes`. A
     * nested lookbehind's guard may reach further (the declared length is a
     * max over nesting, the walk's guard a sum), and is then declined
     * (review r65 I). A cost cap, not a soundness bound (§5.5). */
    long long lb_bytes;
    /* l2fix R-3 (span_arms §14.4 L2): are the `handoff` rows not denied
     * (`-fno-req-handoff` absent)? The route flag, not a per-artifact fact:
     * TOP joins the right guard only where this holds (`rb_top_rg`). */
    bool handoff;
} ReqWalkParams;

/* THE CORE FACTS from ONE walk of the lowered tree: the whole necessary set
 * (with its threaded rightmost member) and the most informative guaranteed
 * contiguous run, under the parameters `p`. src/facts/req.c's header carries
 * the whole account: why the whole window and not PCRE2's "other than at its
 * start", why a SET and a RUN, and why a lookaround's body is a correctness
 * decline. [RUN-POS-SET] stage 2p: the same walk builds the whole pattern's
 * byte-level piece description into `*pieces` (src/facts/desc.h), at most
 * `p->max_pieces` width groups. span_arms L1: `*never` is the root's NEVER
 * bit (§14.3 D-9), true where the walk proved no attempt can match (an empty
 * meet of two necessary conditions, or an empty class), listed as
 * `req_whole_run`'s why `dead`. The run is `*top`, both of its candidates
 * (`RbTops`), the choice between them left to the caller. span_arms L3
 * (§14.3 D-5): each carries its CONSUMED EXTENT beside it (`RbCand`:
 * `[0, run.n)` but where a TOP row chose a run that begins inside a
 * lookbehind or ends inside a lookahead; possibly empty). */
void pcrec_req_walk(Ctx *cx, const Ast *root, const ReqWalkParams *p,
                    RbSet *set, RbTops *top, PdDesc *pieces, bool *never);
                                                        /* src/facts/req.c */

/* THE DERIVED FACTS, speed choices over the core ones, composed in
 * src/facts/req.c from the rate readers in src/core/findings.c (whose header
 * says why each member choice is the argmin of a frequency prior under the
 * `byte` encoding and the rightmost elsewhere). `pcrec_req_pick`
 * answers the `req_byte` fact (pcrec's pick over the run's consumed
 * extent, else the set's; the `req_run` row and its window retired, review 2026-11-11 r1 k382
 * F5). Each asks
 * the byte-rate accessor (`pcrec_find_byte_rate`) once, first, and hands its
 * answer to the readers untested. `*why` receives the rate rule that answered —
 * `PF_WHY_RATE_BUILTIN` (the shipped prior) or `PF_WHY_RATE_NONE` (its NONE
 * answer, the rightmost member) — or `PF_WHY_NONE` where no member was
 * chosen (an empty set). */
int  pcrec_req_pick(Ctx *cx, const ReqSet *set, const ReqRun *run,
                    PfWhyCode *why);                    /* src/facts/req.c */
/* The rate rule a derived choice answered by: `PF_WHY_RATE_BUILTIN` or
 * `PF_WHY_RATE_NONE`, asked of the accessor's answer, never of a pointer. */
PfWhyCode pcrec_req_rate_why(Ctx *cx);                   /* src/facts/req.c */

/* [OPT-K] THE K-SET WALK over the wrapped forward NFA from its anchored start
 * (src/facts/kset.c's header: why the anchored start, why it is sound). Reads
 * the NFA alone; scratch from `cx`'s arena. */
void pcrec_kset_walk(Ctx *cx, const Nfa *nfa, KsetWalk *o);
                                                        /* src/facts/kset.c */

/* [OPT-LITSCAN] S1 THE RUN PIN: the smallest offset at which the walk's
 * singletons spell an EXACT stretch of the run's WINDOW `r->bytes` byte for
 * byte (the SAME bytes the run pre-check compares, litscan_s1.md R3-2) —
 * on an exact run the whole window, and on a masked one ([OPT-LITSCAN] S4
 * C3) the maximal exact stretch around its rarest exact position under
 * `rate` (the byte-rate, NULL for its NONE answer). Reads the two facts it is
 * handed and the rate, and nothing else. */
void pcrec_run_pin(const KsetWalk *o, const ReqRun *r, const uint32_t *rate,
                   RunPin *pin);
                                                        /* src/facts/kset.c */

/* [START-LANDING] the k-set walk's iterator's other consumers
 * (docs/design/start_landing.md §2.7, §3.1): the BYTE WIDTH INTERVAL
 * (`pcrec_width_walk`, NFA-grain, public: facts/nfa_width.h); and the
 * ONE-CHARACTER fact Λ over its exact closure, per byte, `PF_WHY_NONE` where it
 * holds and its decline otherwise. The encoding DESCRIPTOR is a declared
 * input (carve-out (d)). Over the wrapped `Job.nfa` from `anch_start`. */
#include "facts/nfa_width.h"
PfWhyCode pcrec_land_char(Ctx *cx, const Nfa *nfa, const PcrecEnc *e, bool *wide);
/* [NEVER-MATCH] the never-match proof over the compile's final machines
 * (src/facts/kset.c). */
PfNever   pcrec_never_matches(Ctx *cx);
/* `search_needs` over the forward machine's NFA, `*why` its decline. */
PfNeeds   pcrec_search_needs(Ctx *cx, const ReqSet *set, const ReqRun *run, PfWhyCode *why);
                                                        /* src/facts/kset.c */

/* [FLIP-LOSSES] unit 4 (src/facts/landctx.c): the positive lookbehinds'
 * placements and descriptions over the lowered tree (`onebyte_max` the
 * encoding descriptor's one-byte repertoire, carve-out (d)), and THE LANDMARK
 * CONTEXT per presence entry of the necessary set `set` (its `maxoff` the
 * members' windows) and the run `run`. */
LbDescs pcrec_lookbehind_descs(Ctx *cx, const Ast *root, unsigned onebyte_max);
LandCtx pcrec_landmark_ctx(Ctx *cx, const Ast *root, const LbDescs *lb, const ReqSet *set,
                           const ReqRun *run);

#endif /* PCREC_FACTS_DERIVE_H */
