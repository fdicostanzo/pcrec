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
 * survives it); (3) a decline with no decline frame armed is an internal
 * error (a refusal, never a jump into a dead frame). The scope entries'
 * heap is released by the closes; `make asan` (LSan) and valgrind see a leak
 * as a leak. */
static Ctx fx;
static pcrec_error fx_err;
static PcrecFrame fx_top, fx_f;
static jmp_buf fx_jb, fx_jb2;
static int fx_absorbed;
static Scope fx_outer;

static void frame_rules(void)
{
    memset(&fx, 0, sizeof fx);
    fx.arena.cx = &fx;
    fx.err = &fx_err;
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

    /* (2) an allocation failure through an armed decline frame: the stale
     * arm, and the K60 twin (a decline frame that RECEIVES a failure absorbs
     * it, whatever the cap: the frame's own landing sets `fx_absorbed`) */
    if (!setjmp(fx.jb)) {
        pcrec_frame_arm(&fx, &fx_f, &fx_jb2, PCREC_FRAME_DECLINE);
        if (!setjmp(fx_jb2)) {
            Scope in3 = pcrec_scope_open(&fx.arena);
            (void)pcrec_scope_malloc(&in3, 16);
            pcrec_ctx_nomem(&fx);
        }
        fx_absorbed = 1;
    }
    pcrec_frame_land(&fx, &fx_top);
    expect(!fx_absorbed, "frame (2): a failure inside a decline frame is NEVER received by it (the K60 twin)");
    expect(fx.frame == &fx_top && !fx.arena.open,
           "frame (2): a refusal lands in the FAIL frame, every scope closed, the decline frame discarded");

    /* (3) a decline with no decline frame armed refuses */
    REFUSES("frame (3): a decline with no decline frame armed REFUSED",
            ({ if (setjmp(fx.jb)) _exit(REFUSED_RC); pcrec_frame_decline(&fx); }));
    pcrec_frame_pop(&fx, &fx_top);
    expect(fx.frame == NULL, "frame: the FAIL frame popped, the stack empty");
    pcrec_arena_free(&fx.arena);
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
    printf("\nchecks passed: %d\nchecks failed: %d\n", pass_n, fail_n);
    return fail_n ? 1 : 0;
}
