/* src/core/frame.c — [CHECKERS] U2c-2 THE RECOVERY FRAME: one mechanism for
 * every landing of a non-local exit inside a compile ATTEMPT
 * (docs/design/checkers/checkers.md §3.11, "The ONE decline exit"; decisions.md D109
 * addendum 2026-12-03, which records the owner's frame-unwind direction in
 * full: "Can we standardize the policy like (illustrative not proscribed)
 * the target knows to unwrap the arenas to that point. I'd rather not have
 * custom gotos everywhere").
 *
 * A frame (`PcrecFrame`, internal.h) is armed with the MARK of every
 * per-attempt registry a jump to it can skip, and a landing unwinds each
 * registry to that mark through the table below: no landing site carries
 * cleanup code of its own. A registry is a row (a mark, an unwind-to-mark
 * and the frame kinds it applies to); a new one is a row here, never a line
 * at a landing. Which frame an exit lands in is the second table below
 * (`frame_receives[]`, r160 U1): there is no other jump.
 *
 * A SAVE/RESTORE PAIR AROUND CODE THAT A RESUMING LANDING CAN REACH IS A ROW
 * (r163 R-6), whose mark is the saved value: the pair's own restore stays
 * the normal exit, the row is the jump's. The resuming landings are two: a
 * DECLINE frame (`pcrec_decline_framed`, src/ir/dfa.c, around either body an
 * optional build runs) and the FAIL
 * frame `--emit-facts` arms PER FORCED ASK (src/facts/facts.c, r163 R-7);
 * every other landing tears its attempt down. Because a frame is armed
 * where its window opens, mark-at-arm is right for a window value AND for an
 * accumulator (the force loop's frame marks the record at the ask's entry,
 * so its landing erases only what the failed ask added). The census of pairs
 * that are NOT rows (r163 R-6, 22 sites at the review; re-judged here):
 *   - reached only inside a sub-parse (parse.c's `cx->depth`, the nine
 *     `cx->pos` lookaheads in parse.c and the mod_*.c ports, `cx->mods`
 *     around body-carrying groups, mod_lookaround.c's `lb_open`,
 *     mod_named_groups.c's list): fields of the parse context, which the
 *     `parse-context` row restores whole for the sub-parse a forced ask
 *     reaches (`pcrec_eol_tail`); the main parse runs before any resuming
 *     frame is armed;
 *   - pipeline-only, before or outside every resuming window (compile.c's
 *     two `subset_elems` pairs around the revend/lmwalk builds, which also
 *     accumulate the spend on purpose; emit_dfa.c's `anchored_ok` shrink;
 *     possessify.c's totals; the lent pair, arena.c/compound.c): not rows;
 *   - the two sub-parse swaps themselves (definitions.c, rxt_compose.c):
 *     ONE push/pop (`pcrec_parse_sub_enter`/`_leave`, src/parse/parse.c)
 *     and the `parse-context` row.
 * A pair a resuming landing comes to reach moves from the list to a row.
 *
 * Out of the mechanism BY CONSTRUCTION: landings outside an attempt whose
 * whole Ctx dies at the landing (the three `syntax_dump.c` doorways, the
 * unit-test drivers; carried row FRAME-DOORWAYS), and heap a jump can skip:
 * every block a construction allocates is arena-backed, Dfa/Job-owned (freed
 * by `job_cleanup` on both exits) or a scope entry, coding.md §1.6; the
 * `make alloc` sweep and LSan/valgrind are the run-time controls.
 *
 * Tier: BASE (src/core). The trace build's rows name two functions and two
 * objects of src/gen/emit_dfa.c, a call-level back-edge that exists only
 * under -DPCREC_CAND_TRACE (the state they unwind is that file's). */
#include "core/internal.h"

typedef struct {
    const char *name;
    unsigned    kinds;   /* the frame kinds it applies to (KIND_BIT) */
    PcrecMark (*mark)(Ctx *cx);
    void      (*unwind)(Ctx *cx, PcrecMark m);
} UnwindRow;

#define KIND_BIT(k) (1u << (k))
#define ALL_KINDS   (KIND_BIT(PCREC_FRAME_FAIL) | KIND_BIT(PCREC_FRAME_DECLINE))

/* The arena's TOP (newest block, its fill): a DECLINE landing releases
 * everything the declined build allocated. DECLINE frames ONLY: a FAIL
 * landing either tears the attempt down (`job_cleanup` frees the arena) or
 * resumes a forced-ask loop whose record may point at bytes the failed ask
 * allocated (a sub-fact it derived and cached).
 *
 * THE PRECONDITION, AND WHY IT HOLDS (r160 F-14, r163 R-1). Releasing is
 * safe only if nothing that outlives the declined build points above the
 * mark. The one DECLINE frame is `pcrec_decline_framed`'s (src/ir/dfa.c), armed
 * for an OPTIONAL machine around the first TWO bodies its callers
 * run (r161 IDENTITY-1, r165 R-1): `build_dfa_body` (`pcrec_build_dfa`) and
 * the NFA's priming walk `prime_walk_body` (`pcrec_prime_walk`, which runs
 * under its HOST machine's frame). The claim below is about both. [ENG-TDFA]
 * THE THIRD BODY is a finish whole, `finish_body` (src/opt/mark_finish.c): its NFA,
 * its machine (whose own frame nests in this one) and its slot analysis. It
 * writes `Job.fnfa`, `Job.fdfa` and the caller's record alone, all three
 * unread after a decline; every fact it needs is asked before the arm; its
 * scopes are the `arena-scopes` row's. A fourth caller of
 * `pcrec_decline_framed` is a fourth body this paragraph must name:
 *   (1) WRITERS. Between the arm and any `dfa_decline` a body stores its
 *       arena results only into its own locals and arena objects above the
 *       mark: the machine build into `*d`; the priming walk into its table
 *       `pt` (`near_table` included), which reaches `nfa->prime` only when
 *       `prime_call` assigns the body's RETURN value, so a decline leaves
 *       `nfa->prime` unwritten. The only Ctx fields a body writes are
 *       scalars: `subset_elems` and the counters `chk_reads`, `pay_cells`,
 *       `pay_inserts` and `pay_kept` (and the
 *       [SEL-1] overflow record, on the MANDATORY arm only, which arms no
 *       frame; the NFA state cap, K179, is one more arrival of that table
 *       and builds before any machine, so it arms no frame at all). Neither body opens a scope, hold or scratch StrBuf, asks a
 *       fact or touches a memo: the memo lookup precedes the arm and the
 *       store follows the overflowed return (src/opt/dfamemo.c). No optional
 *       build nests in another, but for a finish's machine in its finish.
 *   (2) CHECKERS. A host's checker machines (`nfa->chks[i].m`, arena) are
 *       built by `pcrec_build_min_dfa` BEFORE the host's arm, below the mark.
 *   (3) READERS. After the landing only the declined `d` held above-mark
 *       pointers, and the landing empties its state view (`d->n` = 0, the
 *       start states -1; r163 R-3) and drops every pointer it held into
 *       the arena (K284), so no reader can follow one; every reader of an optional machine reads `overflowed` (or
 *       its owner's flag: `anchored_ok`, `revend_fit`, `lm_built`) first, and
 *       `job_cleanup` frees only `d->st`/`d->tab`, which are heap.
 * A new writer inside either body that stores an arena pointer anywhere
 * but its own result (`d`, or the walk's returned table) breaks (1). The CONTROL is the POISON variant (`-DPCREC_ARENA_POISON`,
 * src/core/arena.c, on in every `make asan` tree): taking this mark fills
 * the arena's current block, so every byte the build allocates lives in a
 * block the release FREES rather than cuts back for reuse, and ASan reports
 * any later read through a stranded pointer (docs/testing.md "The
 * setjmp-memory gate"). product_check's optional decline rows (and its
 * priming-decline row, the walk's body; `product_check optdecline` runs
 * both) pin that the release happens (the arena held across the declined
 * build). */
static PcrecMark arena_top_mark(Ctx *cx)
{
    ABlock *blk;
    size_t used;
    pcrec_arena_top(&cx->arena, &blk, &used);
    return (PcrecMark){ (uintptr_t)blk, used };
}

static void arena_top_unwind(Ctx *cx, PcrecMark m)
{
    pcrec_arena_release_to(&cx->arena, (ABlock *)m.a, m.b);
}

/* The arena's open scopes: the innermost mark, and closing every scope
 * above it (arena_scopes.md D-4's handler-top unwind, generalized from
 * "every scope" to "every scope opened since the frame was armed"). */
static PcrecMark scopes_mark(Ctx *cx)
{
    return (PcrecMark){ (uintptr_t)cx->arena.open, 0 };
}

static void scopes_unwind(Ctx *cx, PcrecMark m)
{
    pcrec_scope_unwind_to(&cx->arena, (const LEnt *)m.a);
}

/* The arena's landing (`pcrec_arena_run` over a compile's arena): a refusal
 * raised through the compile leaves the run's body by this jump, and its
 * landing is then in a dead C frame. No body raises one today. */
static PcrecMark land_mark(Ctx *cx)
{
    return (PcrecMark){ (uintptr_t)cx->arena.land, 0 };
}

static void land_unwind(Ctx *cx, PcrecMark m)
{
    cx->arena.land = (ArenaLand *)m.a;
}

/* `Ctx.opt`: a world's fill (emit_dfa.c `pcrec_cand_lmwalk_next_cf`) swaps
 * in its own option word and restores the compile's. Witness: the frame.c
 * unit (scope_check's drill (4)); no resuming landing reaches that window
 * today (r163 R-5). The sub-parses' swap of `Ctx.opt` is the
 * `parse-context` row's. */
static PcrecMark opt_mark(Ctx *cx)
{
    return (PcrecMark){ (uintptr_t)cx->opt, 0 };
}

static void opt_unwind(Ctx *cx, PcrecMark m)
{
    cx->opt = (const pcrec_options *)m.a;
}

/* `Ctx.build_site`: set by `pcrec_build_min_dfa` around its build. Witness:
 * the frame.c unit; no resuming landing reaches this window today (a
 * DECLINE frame is armed inside it, no forced ask enters it; r163 R-5). */
static PcrecMark site_mark(Ctx *cx)
{
    return (PcrecMark){ (uintptr_t)cx->build_site, 0 };
}

static void site_unwind(Ctx *cx, PcrecMark m)
{
    cx->build_site = (const char *)m.a;
}

/* `PatFacts.quiet`: the depth of the quiet walks whose fact asks mark no
 * `used` bit (emit_dfa.c's four check walks). No Job, no depth. Witness: the
 * frame.c unit; no resuming landing reaches these windows today (r163 R-5).
 * The depth (not a saved-and-restored `used`) stays the form under the
 * per-ask frame (r163 R-7 re-judged): a quiet walk's asks mark nothing, so
 * no record is written and erased, and the row is a window value whatever
 * frame lands. */
static PcrecMark fquiet_mark(Ctx *cx)
{
    return (PcrecMark){ cx->job ? cx->job->pf.quiet : 0, 0 };
}

static void fquiet_unwind(Ctx *cx, PcrecMark m)
{
    if (cx->job) cx->job->pf.quiet = (unsigned)m.a;
}

/* `PatFacts.arms_seen`: each derivation saves, zeroes and restores it
 * (`pf_derive`), and every ask ORs into it. A forced ask that fails mid
 * derivation leaves the partial value; the per-ask frame's mark is the
 * ask's entry value (r163 R-6, R-7). No Job, no record. */
static PcrecMark farms_mark(Ctx *cx)
{
    return (PcrecMark){ cx->job ? cx->job->pf.arms_seen : 0, 0 };
}

static void farms_unwind(Ctx *cx, PcrecMark m)
{
    if (cx->job) cx->job->pf.arms_seen = (unsigned)m.a;
}

/* The open SUB-PARSES (`Ctx.psave`, newest first): each record above the
 * mark is restored and popped, newest first, so the parse context is the
 * one outside the outermost sub-parse the jump skipped (r163 R-2: a forced
 * `end_mark` derivation re-enters the parser through `pcrec_eol_tail`). */
static PcrecMark parse_mark(Ctx *cx)
{
    return (PcrecMark){ (uintptr_t)cx->psave, 0 };
}

static void parse_unwind(Ctx *cx, PcrecMark m)
{
    while (cx->psave && cx->psave != (const ParseSave *)m.a) {
        pcrec_parse_ctx_restore(cx, cx->psave);
        cx->psave = cx->psave->outer;
    }
}

#ifdef PCREC_CAND_TRACE
/* The predicate stack (depth and walk base, packed) and the trace's quiet
 * depth, raised together by every check walk. */
static PcrecMark cand_mark(Ctx *cx)
{
    (void)cx;
    return (PcrecMark){ pcrec_cand_eval_mark(), (uintptr_t)pcrec_cand_trace_quiet };
}

static void cand_unwind(Ctx *cx, PcrecMark m)
{
    (void)cx;
    pcrec_cand_eval_unwind_to(m.a);
    pcrec_cand_trace_quiet = (int)m.b;
}
#endif

/* THE UNWINDABLE REGISTRIES, one row each. Unwound newest row first, so the
 * arena's top (row 0) is released after every other row is back. */
static const UnwindRow unwind_rows[PCREC_UNWIND_N] = {
    [PCREC_UNWIND_ARENA_TOP]   = { "arena-top", KIND_BIT(PCREC_FRAME_DECLINE),
                                   arena_top_mark, arena_top_unwind },
    [PCREC_UNWIND_SCOPES]      = { "arena-scopes", ALL_KINDS, scopes_mark, scopes_unwind },
    [PCREC_UNWIND_LAND]        = { "arena-landing", ALL_KINDS, land_mark,  land_unwind },
    [PCREC_UNWIND_OPT]         = { "opt",          ALL_KINDS, opt_mark,    opt_unwind },
    [PCREC_UNWIND_BUILD_SITE]  = { "build-site",   ALL_KINDS, site_mark,   site_unwind },
    [PCREC_UNWIND_FACTS_QUIET] = { "facts-quiet",  ALL_KINDS, fquiet_mark, fquiet_unwind },
    [PCREC_UNWIND_FACTS_ARMS]  = { "facts-arms",   ALL_KINDS, farms_mark,  farms_unwind },
    [PCREC_UNWIND_PARSE]       = { "parse-context", ALL_KINDS, parse_mark, parse_unwind },
#ifdef PCREC_CAND_TRACE
    [PCREC_UNWIND_CAND]        = { "cand-eval",    ALL_KINDS, cand_mark,   cand_unwind },
#endif
};

/* THE RECEIVE TABLE (r160 U1, r163 R-7): what a frame of each kind does with
 * each exit a raise carries. RECEIVE lands there; PASS lets the raise walk
 * on to the frame below (the landing that receives discards it); REFUSE is
 * an internal error. A failure inside an optional build passes its DECLINE
 * frame to the FAIL frame below (K60's class stays out); a decline never
 * crosses a FAIL frame (an optional build arms its own frame innermost). */
typedef enum { FR_UNSTATED, FR_RECEIVE, FR_PASS, FR_REFUSE } FrameAct;
static const FrameAct frame_receives[PCREC_EXIT_N][PCREC_FRAME_KINDS] = {
    [PCREC_EXIT_FAIL]    = { [PCREC_FRAME_FAIL] = FR_RECEIVE, [PCREC_FRAME_DECLINE] = FR_PASS },
    [PCREC_EXIT_DECLINE] = { [PCREC_FRAME_FAIL] = FR_REFUSE,  [PCREC_FRAME_DECLINE] = FR_RECEIVE },
};

/* Pushes frame `f` with the mark of every row that applies to `kind`. Any
 * kind may be armed on any `jmp_buf`: the raise reads the frame's own. */
void pcrec_frame_arm(Ctx *cx, PcrecFrame *f, jmp_buf *jb, PcrecFrameKind kind)
{
    f->jb = jb;
    f->kind = kind;
    f->outer = cx->frame;
    f->landing = false;
    for (int r = 0; r < PCREC_UNWIND_N; r++)
        f->mark[r] = unwind_rows[r].kinds & KIND_BIT(kind)
                   ? unwind_rows[r].mark(cx) : (PcrecMark){ 0, 0 };
    cx->frame = f;
}

/* The ONE landing: every row that applies to `f`'s kind back to its mark,
 * and `f` innermost again. A frame above `f` that the jump skipped (its
 * window was unwound past its pop) is discarded here, so no stale frame
 * survives a landing.
 *
 * A LANDING NEVER RE-ENTERS ITSELF (r165 R-3). Two rows can raise (the
 * scopes row and the arena-top row check their mark: an internal error, the
 * registry already wrong). The rows therefore run with `f` already POPPED
 * (`cx->frame` = `f->outer`): a raise from a row goes OUTWARD, to the frame
 * below (a per-ask or DECLINE landing's raise lands in the attempt's FAIL
 * frame, which tears the attempt down with the internal error), never back
 * into `f`, and never reads a skipped frame on a dead stack. The attempt's
 * frame shares `cx.jb` with the no-frame fallback, so its own raise comes
 * back HERE: `f->landing` says a landing of `f` is already under way, and
 * the re-entry skips the rows (the internal error, reported once, is the
 * attempt's refusal; the arena's teardown releases whatever the failed row
 * left). */
void pcrec_frame_land(Ctx *cx, PcrecFrame *f)
{
    if (!f->landing) {
        f->landing = true;
        cx->frame = f->outer;
        for (int r = PCREC_UNWIND_N - 1; r >= 0; r--)
            if (unwind_rows[r].kinds & KIND_BIT(f->kind)) unwind_rows[r].unwind(cx, f->mark[r]);
    }
    f->landing = false;
    cx->frame = f;
}

void pcrec_frame_pop(Ctx *cx, PcrecFrame *f)
{
    if (cx->frame != f)
        pcrec_ctx_fail(cx, 0, "internal error: a recovery frame popped while "
                       "it was not the innermost (an unbalanced arm)");
    cx->frame = f->outer;
}

/* THE ONE JUMP: from the innermost frame outward, the first frame whose
 * kind RECEIVES `e` (the receive table). A failure no frame receives goes
 * to `Ctx.jb` (no frame armed: a doorway's one-shot Ctx, FRAME-DOORWAYS). A
 * decline no frame receives (none armed, or a FAIL frame innermost) is an
 * internal error, raised as a failure. */
void pcrec_frame_raise(Ctx *cx, PcrecExit e)
{
    for (PcrecFrame *f = cx->frame; f; f = f->outer) {
        switch (frame_receives[e][f->kind]) {
        case FR_RECEIVE:
            longjmp(*f->jb, 1);
        case FR_PASS:
            continue;
        case FR_UNSTATED:
        case FR_REFUSE:
            break;
        }
        break;
    }
    if (e == PCREC_EXIT_FAIL) longjmp(cx->jb, 1);
    pcrec_ctx_fail(cx, 0, "internal error: an optional construction "
                   "declined with no decline frame armed");
}

void pcrec_frame_decline(Ctx *cx)
{
    pcrec_frame_raise(cx, PCREC_EXIT_DECLINE);
}
