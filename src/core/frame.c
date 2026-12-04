/* src/core/frame.c — [CHECKERS] U2c-2 THE RECOVERY FRAME: one mechanism for
 * every landing of a non-local exit inside a compile ATTEMPT
 * (docs/design/checkers.md §3.11, "The ONE decline exit"; decisions.md D109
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
 * at a landing. A save/restore pair around code that can jump is a row
 * whose mark is the saved value: the pair's own restore stays the normal
 * exit, the row is the jump's. Mark-at-arm is right for a WINDOW value (one
 * that is back at its outside value whenever no window is open), which is
 * why an accumulating record (the facts' `used` bits) is not a row: its
 * window is a quiet DEPTH that suppresses the marking instead (facts.c).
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
#include <stdlib.h>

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
 * RESUMES it (FIT_FORCE_NEXT), and the resumed attempt's Job points into
 * every byte above its frame's mark. The precondition (nothing outside the
 * build points above the mark at a decline) is proved by reading in
 * docs/dev/lanes/u2c2fix_report.md "Arena-top row" and pinned by
 * product_check's optional decline rows (the arena held across the build). */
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

/* `Ctx.opt`: a world's fill (emit_dfa.c `pcrec_cand_lmwalk_next_cf`) swaps
 * in its own option word and restores the compile's. */
static PcrecMark opt_mark(Ctx *cx)
{
    return (PcrecMark){ (uintptr_t)cx->opt, 0 };
}

static void opt_unwind(Ctx *cx, PcrecMark m)
{
    cx->opt = (const pcrec_options *)m.a;
}

/* `Ctx.build_site`: set by `pcrec_build_min_dfa` around its build. */
static PcrecMark site_mark(Ctx *cx)
{
    return (PcrecMark){ (uintptr_t)cx->build_site, 0 };
}

static void site_unwind(Ctx *cx, PcrecMark m)
{
    cx->build_site = (const char *)m.a;
}

/* `PatFacts.quiet`: the depth of the quiet walks whose fact asks mark no
 * `used` bit (emit_dfa.c's four check walks). No Job, no depth. */
static PcrecMark fquiet_mark(Ctx *cx)
{
    return (PcrecMark){ cx->job ? cx->job->pf.quiet : 0, 0 };
}

static void fquiet_unwind(Ctx *cx, PcrecMark m)
{
    if (cx->job) cx->job->pf.quiet = (unsigned)m.a;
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

/* The running conjunct (compound.c sets it around `holds`). */
static PcrecMark comp_mark(Ctx *cx)
{
    (void)cx;
    return (PcrecMark){ (uintptr_t)pcrec_comp_reading, 0 };
}

static void comp_unwind(Ctx *cx, PcrecMark m)
{
    (void)cx;
    pcrec_comp_reading = (const CompConj *)m.a;
}
#endif

/* THE UNWINDABLE REGISTRIES, one row each. Unwound newest row first, so the
 * arena's top (row 0) is released after every other row is back. */
static const UnwindRow unwind_rows[PCREC_UNWIND_N] = {
    [PCREC_UNWIND_ARENA_TOP]   = { "arena-top", KIND_BIT(PCREC_FRAME_DECLINE),
                                   arena_top_mark, arena_top_unwind },
    [PCREC_UNWIND_SCOPES]      = { "arena-scopes", ALL_KINDS, scopes_mark, scopes_unwind },
    [PCREC_UNWIND_OPT]         = { "opt",          ALL_KINDS, opt_mark,    opt_unwind },
    [PCREC_UNWIND_BUILD_SITE]  = { "build-site",   ALL_KINDS, site_mark,   site_unwind },
    [PCREC_UNWIND_FACTS_QUIET] = { "facts-quiet",  ALL_KINDS, fquiet_mark, fquiet_unwind },
#ifdef PCREC_CAND_TRACE
    [PCREC_UNWIND_CAND]        = { "cand-eval",    ALL_KINDS, cand_mark,   cand_unwind },
    [PCREC_UNWIND_COMP_READING] = { "comp-reading", ALL_KINDS, comp_mark,  comp_unwind },
#endif
};

/* Pushes frame `f` with the mark of every row that applies to `kind`. A
 * FAIL frame receives through `cx->jb` (`pcrec_ctx_fail` jumps there and
 * reads no frame), so one armed on another buffer would receive nothing:
 * refused through the outer frame, or an abort when there is none (no
 * channel is armed yet; `reg_fail`'s detached-arena rule). */
void pcrec_frame_arm(Ctx *cx, PcrecFrame *f, jmp_buf *jb, PcrecFrameKind kind)
{
    if (kind == PCREC_FRAME_FAIL && jb != &cx->jb) {
        if (!cx->frame) abort();
        pcrec_ctx_fail(cx, 0, "internal error: a FAIL recovery frame armed on a "
                       "jmp_buf other than the compile's (Ctx.jb)");
    }
    f->jb = jb;
    f->kind = kind;
    f->outer = cx->frame;
    for (int r = 0; r < PCREC_UNWIND_N; r++)
        f->mark[r] = unwind_rows[r].kinds & KIND_BIT(kind)
                   ? unwind_rows[r].mark(cx) : (PcrecMark){ 0, 0 };
    cx->frame = f;
}

/* The ONE landing: every row that applies to `f`'s kind back to its mark,
 * and `f` innermost again. A frame above `f` that the jump skipped (its build
 * was unwound past its pop) is discarded here, so no stale frame survives a
 * landing. */
void pcrec_frame_land(Ctx *cx, PcrecFrame *f)
{
    for (int r = PCREC_UNWIND_N - 1; r >= 0; r--)
        if (unwind_rows[r].kinds & KIND_BIT(f->kind)) unwind_rows[r].unwind(cx, f->mark[r]);
    cx->frame = f;
}

void pcrec_frame_pop(Ctx *cx, PcrecFrame *f)
{
    if (cx->frame != f)
        pcrec_ctx_fail(cx, 0, "internal error: a recovery frame popped while "
                       "it was not the innermost (an unbalanced arm)");
    cx->frame = f->outer;
}

void pcrec_frame_decline(Ctx *cx)
{
    PcrecFrame *f = cx->frame;
    if (!f || f->kind != PCREC_FRAME_DECLINE)
        pcrec_ctx_fail(cx, 0, "internal error: an optional construction "
                       "declined with no decline frame armed");
    longjmp(*f->jb, 1);
}
