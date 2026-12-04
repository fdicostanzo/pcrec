/* src/core/frame.c — [CHECKERS] U2c-2 THE RECOVERY FRAME: one mechanism for
 * every landing of a non-local exit (docs/design/checkers.md §3.11, "The ONE
 * decline exit"; decisions.md D109 addendum 2026-12-03; the owner's
 * frame-unwind direction, 2026-12-03: "the target knows to unwrap the arenas
 * to that point. I'd rather not have custom gotos everywhere").
 *
 * A frame (`PcrecFrame`, internal.h) is armed with the MARK of every
 * per-attempt registry a jump to it can skip, and a landing unwinds each
 * registry to that mark through the table below: no landing site carries
 * cleanup code of its own. A registry is a row (a mark and an
 * unwind-to-mark); a new one is a row here, never a line at a landing.
 *
 * What is NOT a row, by construction: heap a jump can skip. Every block a
 * construction allocates is arena-backed, Dfa/Job-owned (freed by
 * `job_cleanup` on both exits) or a scope entry (the row below), coding.md
 * §1.6; the `make alloc` sweep and LSan/valgrind are the run-time controls.
 *
 * Tier: BASE (src/core). The trace build's `cand-eval` row names two
 * functions of src/gen/emit_dfa.c, a call-level back-edge that exists only
 * under -DPCREC_CAND_TRACE (the stack it unwinds is that file's). */
#include "core/internal.h"

typedef struct {
    const char *name;
    uintptr_t (*mark)(Ctx *cx);
    void      (*unwind)(Ctx *cx, uintptr_t mark);
} UnwindRow;

/* The arena's open scopes: the innermost mark, and closing every scope
 * above it (arena_scopes.md D-4's handler-top unwind, generalized from
 * "every scope" to "every scope opened since the frame was armed"). */
static uintptr_t scopes_mark(Ctx *cx)
{
    return (uintptr_t)cx->arena.open;
}

static void scopes_unwind(Ctx *cx, uintptr_t mark)
{
    pcrec_scope_unwind_to(&cx->arena, (const LEnt *)mark);
}

#ifdef PCREC_CAND_TRACE
static uintptr_t cand_mark(Ctx *cx)
{
    (void)cx;
    return pcrec_cand_eval_mark();
}

static void cand_unwind(Ctx *cx, uintptr_t mark)
{
    (void)cx;
    pcrec_cand_eval_unwind_to(mark);
}
#endif

/* THE UNWINDABLE REGISTRIES, one row each. Unwound newest row first. */
static const UnwindRow unwind_rows[PCREC_UNWIND_N] = {
    [PCREC_UNWIND_SCOPES] = { "arena-scopes", scopes_mark, scopes_unwind },
#ifdef PCREC_CAND_TRACE
    [PCREC_UNWIND_CAND]   = { "cand-eval",    cand_mark,   cand_unwind },
#endif
};

void pcrec_frame_arm(Ctx *cx, PcrecFrame *f, jmp_buf *jb, PcrecFrameKind kind)
{
    f->jb = jb;
    f->kind = kind;
    f->outer = cx->frame;
    for (int r = 0; r < PCREC_UNWIND_N; r++) f->mark[r] = unwind_rows[r].mark(cx);
    cx->frame = f;
}

/* The ONE landing: every registry back to `f`'s marks, and `f` innermost
 * again. A frame above `f` that the jump skipped (its build was unwound past
 * its pop) is discarded here, so no stale frame survives a landing. */
void pcrec_frame_land(Ctx *cx, PcrecFrame *f)
{
    for (int r = PCREC_UNWIND_N - 1; r >= 0; r--) unwind_rows[r].unwind(cx, f->mark[r]);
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
