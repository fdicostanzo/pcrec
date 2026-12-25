/* tests/core/scope_check.c — [ARENA-SCOPES] F1: the registry's LIFO rules on a
 * DETACHED arena (cx NULL), below any compile (docs/design/arena_scopes.md D-2,
 * "THE DRILLS"; Discipline rows L1, L5, L6, L7).
 *
 * A refusal on a detached arena ABORTS, so every refusing step runs in its OWN
 * forked child, which must end through the code's own abort() (tagged, see REFUSED_RC); the parent keeps the state from
 * before the step (fork copies it), so the drill continues past refusing steps
 * exactly as the design's tables read. A step that must NOT refuse runs in the
 * parent and its registry is checked through the handles and `a.top`/`a.open`.
 *
 * The stale-handle drill does not rely on `calloc` handing a closed mark's
 * address to the next open (under ASan it does not): step 6 FORGES the stale
 * handle with the live mark's address and the old stamp, so the stamp compare
 * is the only thing that can refuse it (sabotage S3597, the stamp compare
 * dropped, must turn this drill into a FAIL). When the allocator does
 * reuse the address, the real stale handle is checked too. */
#include <setjmp.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

#include "core/internal.h"

static int pass_n, fail_n;

static void ok(const char *what) { printf("PASS: %s\n", what); pass_n++; }
static void bad(const char *what) { fprintf(stderr, "FAIL: %s\n", what); fail_n++; }
static void expect(int cond, const char *what) { if (cond) ok(what); else bad(what); }

/* The refusal's TAG (r104 CHECKS-4). A detached refusal reaches `abort()` in src/core, and a bare "died by
 * SIGABRT" also reads true when glibc aborts for a bogus `free` (a plant that drops a refusal and frees an arena
 * pointer passed the D-6 check that way). This binary defines `abort`, so every call the code under test makes
 * (arena.c, sb.c: static-linked into this exe) lands here and ends the child with REFUSED_RC; glibc's own internal
 * abort never does, so it cannot read as a refusal. */
#define REFUSED_RC 77
void abort(void)
{
    _exit(REFUSED_RC);
}

/* Runs `step` in a forked child: true iff the child ended through the code under test's own abort(). */
#define REFUSES(what, step) do {                                              \
        fflush(stdout); fflush(stderr);                                       \
        pid_t pid_ = fork();                                                  \
        if (pid_ == 0) { step; _exit(0); }                                    \
        int st_ = 0;                                                          \
        waitpid(pid_, &st_, 0);                                               \
        expect(WIFEXITED(st_) && WEXITSTATUS(st_) == REFUSED_RC, what);       \
    } while (0)

static void stale_handle_drill(void)
{
    Arena a = { 0 };
    Scope s1 = pcrec_scope_open(&a);                       /* step 1 */
    void *p = pcrec_scope_malloc(&s1, 8);                  /* step 2 */
    expect(p && a.open == s1.mark && s1.gen == 1, "stale drill 1-2: S1 open at g1, e(p) registered");
    pcrec_scope_close(&s1);                                /* step 3 */
    expect(!a.top && !a.open && a.gen == 1, "stale drill 3: close(S1) empties the registry, gen stays 1");
    Scope s2 = pcrec_scope_open(&a);                       /* step 4 */
    void *q = pcrec_scope_malloc(&s2, 8);                  /* step 5 */
    expect(q && s2.gen == 2 && a.open == s2.mark, "stale drill 4-5: S2 open at g2, e(q) registered");
    /* step 6, forged: the LIVE mark's address with S1's old stamp */
    Scope forged = { &a, s2.mark, s1.gen };
    REFUSES("stale drill 6 (forged handle: live mark address, old stamp): close REFUSED",
            pcrec_scope_close(&forged));
    REFUSES("stale drill 6 (forged handle): a registering call REFUSED",
            pcrec_scope_malloc(&forged, 8));
    if (s1.mark == s2.mark)
        REFUSES("stale drill 6 (the real stale handle, calloc reused the address): close REFUSED",
                pcrec_scope_close(&s1));
    else
        printf("NOTE: stale drill 6: calloc did not reuse the closed mark's address; the forged handle carries the check\n");
    expect(a.open == s2.mark && a.top && a.top != s2.mark, "stale drill 6: e(q) still S2's after the refusals");
    pcrec_scope_close(&s2);
    expect(!a.top && !a.open, "stale drill: close(S2) releases e(q) and m2");
    pcrec_arena_free(&a);
}

static void free_the_mark_drill(void)
{
    Arena a = { 0 };
    Scope s1 = pcrec_scope_open(&a);                       /* step 1 */
    void *p1 = pcrec_scope_malloc(&s1, 8);
    Scope s2 = pcrec_scope_open(&a);                       /* step 2 */
    void *p2 = pcrec_scope_malloc(&s2, 8);
    expect(a.open == s2.mark, "free-the-mark 1-2: S2 innermost");
    REFUSES("free-the-mark 3: scope_free(&S1, p1) while S2 is innermost REFUSED", pcrec_scope_free(&s1, p1));
    REFUSES("free-the-mark 3b: scope_malloc(&S1) while S2 is innermost REFUSED", pcrec_scope_malloc(&s1, 8));
    REFUSES("free-the-mark 3b: scope_sb(&S1) while S2 is innermost REFUSED", pcrec_scope_sb(&s1));
    REFUSES("free-the-mark 3b: scope_arena(&S1) while S2 is innermost REFUSED", pcrec_scope_arena(&s1));
    REFUSES("free-the-mark 3b: scope_calloc(&S1) while S2 is innermost REFUSED", pcrec_scope_calloc(&s1, 1, 8));
    REFUSES("free-the-mark 3b: close(&S1) while S2 is innermost REFUSED", pcrec_scope_close(&s1));
    {
        Arena b = { 0 };
        Scope z = { &b, NULL, 0 };
        REFUSES("free-the-mark 3c: a zero handle with no scope open REFUSED", pcrec_scope_malloc(&z, 8));
    }
    REFUSES("free-the-mark 4: scope_free(&S2, p1) (S1's entry, below S2's mark) REFUSED", pcrec_scope_free(&s2, p1));
    LEnt *m2 = s2.mark;
    pcrec_scope_free(&s2, p2);                             /* step 5 */
    expect(a.top == m2, "free-the-mark 5: scope_free(&S2, p2) unlinks e(p2); m2 is the top");
    pcrec_scope_close(&s2);                                /* step 6 */
    expect(a.open == s1.mark && a.top && a.top != s1.mark, "free-the-mark 6: close(S2) frees m2 only; S1 innermost, e(p1) on top");
    pcrec_scope_close(&s1);                                /* step 7 */
    expect(!a.top && !a.open, "free-the-mark 7: close(S1) frees e(p1) and m1");
    pcrec_arena_free(&a);
}

static void hold_rule(void)
{
    Arena a = { 0 };
    void **h = pcrec_arena_hold(&a);
    expect(h && !*h, "L7: a hold with no scope open is a NULL slot");
    *h = malloc(16);
    Scope s = pcrec_scope_open(&a);
    REFUSES("L7: pcrec_arena_hold while a scope is open REFUSED", pcrec_arena_hold(&a));
    pcrec_scope_close(&s);
    expect(a.top && !a.open, "L7: the hold survives the scope's close");
    pcrec_arena_free(&a);
    expect(!a.top && !a.head, "teardown: pcrec_arena_free releases the hold");
}

static void child_rule(void)
{
    Arena a = { 0 };
    Scope s = pcrec_scope_open(&a);
    Arena *c = pcrec_scope_arena(&s);
    expect(c && c->child && !c->head, "ARENA entry: a child, no block until first use");
    (void)pcrec_arena_alloc(c, 32);
    StrBuf *sb = pcrec_scope_sb(&s);
    pcrec_sb_puts(sb, "text");
    expect(sb->p && !sb->ar, "STRBUF entry: a heap StrBuf");
    REFUSES("L5: pcrec_scope_open on a child arena REFUSED", pcrec_scope_open(c));
    pcrec_scope_close(&s);
    expect(!a.top && !a.open, "close releases the child arena and the StrBuf");
    pcrec_arena_free(&a);
}

/* D-6: `pcrec_sb_adopt` moves HEAP storage only; arena storage handed to
 * `free` is refused (sabotage S3601 drops the check). */
static void adopt_rule(void)
{
    Arena a = { 0 };
    StrBuf ar = pcrec_sb_scratch(&a);
    pcrec_sb_puts(&ar, "arena");
    StrBuf h = { 0 };
    pcrec_sb_puts(&h, "heap");
    REFUSES("D-6: pcrec_sb_adopt of arena storage (src) REFUSED", pcrec_sb_adopt(&h, &ar));
    REFUSES("D-6: pcrec_sb_adopt into arena storage (dst) REFUSED", pcrec_sb_adopt(&ar, &h));
    StrBuf d = { 0 };
    pcrec_sb_puts(&d, "old");
    pcrec_sb_adopt(&d, &h);
    expect(d.len == 4 && !memcmp(d.p, "heap", 4) && !h.p && !h.len && !h.cap,
           "D-6: pcrec_sb_adopt moves heap storage and empties the source");
    pcrec_sb_free(&d);
    pcrec_arena_free(&a);
}

static void teardown_unwind(void)
{
    Arena a = { 0 };
    void **h = pcrec_arena_hold(&a);
    *h = malloc(8);
    Scope s1 = pcrec_scope_open(&a);
    (void)pcrec_scope_malloc(&s1, 64);
    Scope s2 = pcrec_scope_open(&a);
    (void)pcrec_scope_sb(&s2);
    (void)s2;
    pcrec_scope_unwind_to(&a, NULL);
    expect(!a.open && a.top, "unwind: every open scope closed, the hold kept");
    REFUSES("L2: check_closed with a scope open REFUSED",
            ({ Scope t_ = pcrec_scope_open(&a); (void)t_; pcrec_scope_check_closed(&a); }));
    pcrec_scope_check_closed(&a);
    ok("L2: check_closed with no scope open passes");
    Scope s3 = pcrec_scope_open(&a);
    (void)pcrec_scope_malloc(&s3, 8);
    pcrec_arena_free(&a);   /* the longjmp shape: teardown with a scope open */
    expect(!a.top && !a.open && !a.gen, "teardown: pcrec_arena_free releases open scopes, entries and holds");
}

/* [CHECKERS] U2c-2 THE RECOVERY FRAME (src/core/frame.c; checkers.md §3.11
 * "The ONE decline exit"; the owner's setjmp-memory and frame-unwind
 * directions, 2026-12-03), on an ATTACHED arena (a refusal longjmps to
 * `cx.jb`): (1) a DECLINE landing closes every scope opened inside the frame
 * and keeps the one opened outside it; (2) a refusal from inside an armed
 * decline frame lands in the FAIL frame, which closes the frame's scopes and
 * discards the decline frame (the STALE ARM: no frame above the landing
 * survives it); (3) a decline with no decline frame armed, or with no frame
 * at all, is an internal error, READ BY ITS MESSAGE (a refusal, never a jump
 * into a dead frame: a defect that jumps to the FAIL frame lands where a
 * refusal does, so only the message tells them apart, r160 F-3); (4) a
 * DECLINE landing restores every window row (`Ctx.opt`, the build site, the
 * facts' quiet depth) and releases the arena above its mark: the blocks
 * opened inside the frame freed, the mark's block cut back to its fill
 * (r160 F-10, F-14), and in the POISON variant (`make asan`) every byte
 * allocated above the mark lives in a block the release frees (r163 R-1);
 * (5) a FAIL landing does NOT release the arena (the `arena-top` row is
 * DECLINE-only: a forced ask's FAIL landing RESUMES the force loop); (6) THE
 * RECEIVE TABLE (r160 U1, r163 R-7): a FAIL frame armed on its own jmp_buf
 * (the force loop's per-ask frame) RECEIVES a failure raised inside it, even
 * through a DECLINE frame above it, and the attempt's frame below never sees
 * it; (7) that landing restores the open sub-parses' parse context and the
 * facts' `arms_seen` to the frame's marks (the `parse-context` and
 * `facts-arms` rows, r163 R-2/R-6). The scope entries' heap is released by
 * the closes; `make asan` (LSan) and valgrind see a leak as a leak.
 *
 * A drill that leaves a frame above the FAIL frame STOPS the drills (r160
 * F-2): a later decline would jump into its dead `jmp_buf` and re-run the
 * drills from there, a fork chain rather than a FAIL. */
static Ctx fx;
static Job fx_job;
static pcrec_error fx_err;
static PcrecFrame fx_top, fx_f;
static jmp_buf fx_jb, fx_jb2, fx_jb4, fx_jb6, fx_jb6d;
static PcrecFrame fx_ask, fx_d6;
static int fx_absorbed, fx_bottom_hit;
static char *volatile fx_above;
static Scope fx_outer;
static const pcrec_options fx_opt_a, fx_opt_b;
static void fx_decline_body(void *cx) { pcrec_frame_decline(cx); }

/* The bytes the arena holds in blocks. */
static size_t held(const Arena *a)
{
    size_t n = 0;
    for (const ABlock *b = a->head; b; b = b->next) n += b->cap;
    return n;
}

/* Exits the child with REFUSED_RC iff the refusal's message holds `want`. */
static void exit_by_message(const char *want)
{
    _exit(strstr(fx_err.msg, want) ? REFUSED_RC : 1);
}

static void frame_rules(void)
{
    memset(&fx, 0, sizeof fx);
    fx.arena.cx = &fx;
    fx.err = &fx_err;
    fx.job = &fx_job;
    fx.opt = &fx_opt_a;
    pcrec_frame_arm(&fx, &fx_top, &fx.jb, PCREC_FRAME_FAIL);
    expect(fx.frame == &fx_top, "frame: the FAIL frame armed is the innermost");
    fx_outer = pcrec_scope_open(&fx.arena);
    (void)pcrec_scope_malloc(&fx_outer, 32);

    /* (1) a decline landing */
    pcrec_frame_arm(&fx, &fx_f, &fx_jb, PCREC_FRAME_DECLINE);
    if (!setjmp(fx_jb)) {
        Scope in1 = pcrec_scope_open(&fx.arena);
        (void)pcrec_scope_malloc(&in1, 64);
        Scope in2 = pcrec_scope_open(&fx.arena);
        (void)pcrec_scope_sb(&in2);
        pcrec_frame_decline(&fx);
    }
    pcrec_frame_land(&fx, &fx_f);
    expect(fx.arena.open == fx_outer.mark,
           "frame (1): a decline landing closes every scope opened inside the frame, the outer kept");
    pcrec_frame_pop(&fx, &fx_f);
    expect(fx.frame == &fx_top, "frame (1): the popped decline frame leaves the FAIL frame innermost");

    /* (4) the window rows and the arena's top at a decline landing */
    (void)pcrec_arena_alloc(&fx.arena, 100);
    ABlock *mblk = fx.arena.head;
    size_t mused = mblk->used, mcap = mblk->cap, mheld = held(&fx.arena);
    fx.build_site = "outer-site";
    pcrec_frame_arm(&fx, &fx_f, &fx_jb4, PCREC_FRAME_DECLINE);
    if (!setjmp(fx_jb4)) {
        fx_above = pcrec_arena_alloc(&fx.arena, 200);    /* the mark's block (default) or a new one (POISON) */
        (void)pcrec_arena_alloc(&fx.arena, 3u << 20);    /* a block of its own */
        (void)pcrec_arena_alloc(&fx.arena, 100);         /* and another */
        fx.opt = &fx_opt_b;
        fx.build_site = "inner-site";
        fx_job.pf.quiet = 3;
        (void)pcrec_arena_run(&fx.arena, fx_decline_body, &fx);
    }
    pcrec_frame_land(&fx, &fx_f);
    pcrec_frame_pop(&fx, &fx_f);
    expect(fx.opt == &fx_opt_a && fx.build_site && strcmp(fx.build_site, "outer-site") == 0 &&
           fx_job.pf.quiet == 0,
           "frame (4): a decline landing restores Ctx.opt, the build site and the facts' quiet depth");
    expect(!fx.arena.land,
           "frame (4): a decline raised inside pcrec_arena_run leaves no landing on the arena");
    expect(fx.arena.head == mblk && mblk->used == mused && held(&fx.arena) == mheld,
           "frame (4): a decline landing releases the arena above its mark (blocks freed, the mark's block cut back)");
    if (pcrec_arena_poison)
        expect(!((uintptr_t)fx_above >= (uintptr_t)mblk->mem &&
                 (uintptr_t)fx_above < (uintptr_t)mblk->mem + mcap),
               "frame (4p): POISON: the first allocation above the mark is in a block the release FREED, not the mark's block (r163 R-1)");
    else
        printf("NOTE: frame (4p): not a POISON build (-DPCREC_ARENA_POISON, `make asan`); the release cuts the mark's block back for reuse\n");
    fx.build_site = NULL;

    /* (2) an allocation failure through an armed decline frame: the stale
     * arm, and the K60 twin (a decline frame that RECEIVES a failure absorbs
     * it, whatever the cap: the frame's own landing sets `fx_absorbed`) */
    size_t fheld = held(&fx.arena);
    if (!setjmp(fx.jb)) {
        pcrec_frame_arm(&fx, &fx_f, &fx_jb2, PCREC_FRAME_DECLINE);
        if (!setjmp(fx_jb2)) {
            Scope in3 = pcrec_scope_open(&fx.arena);
            (void)pcrec_scope_malloc(&in3, 16);
            (void)pcrec_arena_alloc(&fx.arena, 2u << 20);
            pcrec_ctx_nomem(&fx);
        }
        fx_absorbed = 1;
    }
    pcrec_frame_land(&fx, &fx_top);
    expect(!fx_absorbed, "frame (2): a failure inside a decline frame is NEVER received by it (the K60 twin)");
    expect(fx.frame == &fx_top && !fx.arena.open,
           "frame (2): a refusal lands in the FAIL frame, every scope closed, the decline frame discarded");
    expect(held(&fx.arena) >= fheld + (2u << 20),
           "frame (5): a FAIL landing keeps the arena (the arena-top row is DECLINE-only: a FAIL landing may resume)");
    if (fx.frame != &fx_top) {
        bad("frame: a frame survived the FAIL landing; the drills below would jump into its dead jmp_buf, so they STOP here");
        pcrec_arena_free(&fx.arena);
        return;
    }

    /* (3) a decline with no decline frame armed, or with none at all,
     * refuses, read by its message */
    fx_err.msg[0] = 0;
    REFUSES("frame (3): a decline with no decline frame armed REFUSED (by its message)",
            ({ if (setjmp(fx.jb)) exit_by_message("no decline frame armed");
               pcrec_frame_decline(&fx); }));
    REFUSES("frame (3b): a decline with NO frame at all REFUSED (by its message)",
            ({ fx.frame = NULL;
               if (setjmp(fx.jb)) exit_by_message("no decline frame armed");
               pcrec_frame_decline(&fx); }));

    /* (6) the receive table: a per-ask FAIL frame on its own jmp_buf
     * receives a failure raised under a DECLINE frame above it; (7) its
     * landing restores the parse context and `arms_seen` */
    {
        static const char outer_pat[] = "outer-pattern";
        fx.pat = outer_pat; fx.patlen = sizeof outer_pat - 1; fx.pos = 5;
        fx.depth = 2; fx.ncap = 3; fx.enabled_features = 0x84001u;
        fx.opt = &fx_opt_a; fx.psave = NULL; fx_job.pf.arms_seen = 4;
        if (!setjmp(fx.jb)) {
            pcrec_frame_arm(&fx, &fx_ask, &fx_jb6, PCREC_FRAME_FAIL);
            if (!setjmp(fx_jb6)) {
                pcrec_parse_sub_enter(&fx, "(?=\\n?\\z)", 0);
                fx.enabled_features = ~0u; fx.ncap = 9; fx.depth = 1; fx.pos = 4;
                pcrec_parse_sub_enter(&fx, "inner", 0);
                fx_job.pf.arms_seen = 0;
                pcrec_frame_arm(&fx, &fx_d6, &fx_jb6d, PCREC_FRAME_DECLINE);
                if (!setjmp(fx_jb6d))
                    pcrec_ctx_nomem(&fx);
                fx_absorbed = 1;        /* the decline frame received a failure */
            }
            pcrec_frame_land(&fx, &fx_ask);
            pcrec_frame_pop(&fx, &fx_ask);
            expect(!fx_absorbed && fx.frame == &fx_top,
                   "frame (6): a failure under a decline frame lands in the per-ask FAIL frame on its own jmp_buf (the receive table)");
            expect(fx.pat == outer_pat && fx.pos == 5 && fx.depth == 2 && fx.ncap == 3 &&
                   fx.enabled_features == 0x84001u && fx.opt == &fx_opt_a && !fx.psave,
                   "frame (7): the per-ask landing restores the open sub-parses' parse context (the parse-context row)");
            expect(fx_job.pf.arms_seen == 4,
                   "frame (7b): the per-ask landing restores the facts' arms_seen to the ask's entry value (the facts-arms row)");
        } else {
            fx_bottom_hit = 1;
            pcrec_frame_land(&fx, &fx_top);
        }
        expect(!fx_bottom_hit, "frame (6b): the attempt's FAIL frame below never sees a failure the per-ask frame received");
        fx.cause = PCREC_CAUSE_NONE;
        fx_err.msg[0] = 0;
    }
    pcrec_frame_pop(&fx, &fx_top);
    expect(fx.frame == NULL, "frame: the FAIL frame popped, the stack empty");
    pcrec_arena_free(&fx.arena);
}

/* (8) [r165 R-3] A LANDING NEVER RE-ENTERS ITSELF. A landing whose own
 * unwind row raises (here: the scope its frame marked was closed inside the
 * window, so the scopes row's check is an internal error) refuses ONCE:
 * (8) the attempt's frame, armed on `Ctx.jb` (the no-frame fallback's own
 * jmp_buf), sees the internal error come back to its handler once and its
 * rows are not re-run (the landing completes exactly once, the frame
 * innermost); (8b) a per-ask FAIL frame on its own jmp_buf: the row's raise
 * goes OUTWARD, to the attempt's frame below, and the per-ask landing never
 * completes. Each runs in a forked child under alarm(): the pre-fix landing
 * re-entered itself forever (the review's unit repro, landloop.c). */
static Ctx lr;
static Job lr_job;
static pcrec_error lr_err;
static PcrecFrame lr_top, lr_ask;
static jmp_buf lr_jb;
static volatile int lr_arrive, lr_landed, lr_ask_landed;

static void lr_fresh(void)
{
    memset(&lr, 0, sizeof lr);
    lr.arena.cx = &lr;
    lr.err = &lr_err;
    lr.job = &lr_job;
    lr.opt = &fx_opt_a;
    lr_err.msg[0] = 0;
    lr_arrive = lr_landed = lr_ask_landed = 0;
}

/* Exits 0 iff the attempt's handler was reached at most twice, its landing
 * completed exactly once, the message is the registry's internal error and
 * the attempt frame is innermost (`ask_landed` must stay 0 in (8b)). */
static void lr_verdict(void)
{
    _exit(lr_arrive <= 2 && lr_landed == 1 && !lr_ask_landed && lr.frame == &lr_top &&
          strstr(lr_err.msg, "internal error: arena registry") ? 0 : 1);
}

static void land_raise_attempt(void)
{
    lr_fresh();
    Scope s = pcrec_scope_open(&lr.arena);
    pcrec_frame_arm(&lr, &lr_top, &lr.jb, PCREC_FRAME_FAIL);
    if (setjmp(lr.jb)) {
        if (++lr_arrive > 5) _exit(2);   /* re-entered: the pre-fix loop */
        pcrec_frame_land(&lr, &lr_top);
        lr_landed++;
        lr_verdict();
    }
    pcrec_scope_close(&s);   /* the scope the frame marked, closed inside its window */
    pcrec_ctx_fail(&lr, 0, "the original refusal");
}

static void land_raise_ask(void)
{
    lr_fresh();
    pcrec_frame_arm(&lr, &lr_top, &lr.jb, PCREC_FRAME_FAIL);
    if (setjmp(lr.jb)) {
        if (++lr_arrive > 5) _exit(2);
        pcrec_frame_land(&lr, &lr_top);
        lr_landed++;
        lr_verdict();
    }
    Scope s = pcrec_scope_open(&lr.arena);
    pcrec_frame_arm(&lr, &lr_ask, &lr_jb, PCREC_FRAME_FAIL);
    if (setjmp(lr_jb)) {
        if (++lr_arrive > 5) _exit(2);
        pcrec_frame_land(&lr, &lr_ask);
        lr_ask_landed++;   /* a resuming landing would carry on: never here */
        lr_verdict();
    }
    pcrec_scope_close(&s);
    pcrec_ctx_fail(&lr, 0, "the original refusal");
}

static void land_raise_drill(void)
{
    static const struct { const char *what; void (*run)(void); } d[] = {
        { "frame (8): a landing whose row raises refuses ONCE (the attempt's frame on Ctx.jb: "
          "its rows not re-run, the internal error reported; r165 R-3)", land_raise_attempt },
        { "frame (8b): a per-ask landing whose row raises goes OUTWARD to the attempt's frame, "
          "never back into itself (r165 R-3)", land_raise_ask },
    };
    for (size_t i = 0; i < sizeof d / sizeof d[0]; i++) {
        fflush(stdout); fflush(stderr);
        pid_t pid = fork();
        if (pid == 0) { alarm(10); d[i].run(); _exit(3); }
        int st = 0;
        waitpid(pid, &st, 0);
        expect(WIFEXITED(st) && WEXITSTATUS(st) == 0, d[i].what);
    }
}

int main(void)
{
    stale_handle_drill();
    free_the_mark_drill();
    hold_rule();
    child_rule();
    adopt_rule();
    teardown_unwind();
    frame_rules();
    land_raise_drill();
    printf("\nchecks passed: %d\nchecks failed: %d\n", pass_n, fail_n);
    return fail_n ? 1 : 0;
}
