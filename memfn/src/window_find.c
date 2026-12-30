/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (memfn/PROVENANCE.md).
 *
 * memfn/src/window_find.c — E-FIND's TEXT (D172 S3): the B rows' functions, its contract and its arm wf_find_arm.
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"
#include "window.h"

/* ---- E-FIND's TEXT (D172 S3; window_site.md §2 phase 2) ---------------------
 *
 * The floor's candidate loop with the stop's FIND at its head, in the
 * floor's STMT frame (wf_frame; E-find's contract is STMT/ASSIGN), its
 * search one statement expression:
 *
 *   ({ S, N, LO[, FL]; size_t C = LO; int F = 0;[ B's state;][ RAISE;]
 *      for (;;) { B; if (!(BOUND)) break; if (TEST) { F = 1; break; } C++; }
 *      F ? C : miss; })
 *
 *   RAISE  where a core offset is < 0: C raised to the bound's lower half
 *          (`|clo|`, or F + |clo| under an expression floor), ONCE: every
 *          resume only moves C forward, so the TEST drops the lower half
 *          and a stop below the candidate reads at or past max(F, 0).
 *
 *   B      the FIND of the stop d*: Table B's pick, by its renderer row
 *          (ren_search), written inline in the loop, or, where THE FUNCTION
 *          SLOT's row holds over it (window_ren.c ren_fn[]: walk-fn, over a
 *          WALK whose stop reads no host-offered table; walk_vector.md §0,
 *          §3.4), as the use `<UP>_MF<h>_WV(S, N, C) ` of a file-scope
 *          macro whose body is the search row's own find, byte for byte
 *          (wf_fn_define). B-memchr (LIBC, D1; LIBC_BACK, D1c): one `memchr`
 *          for the stop's byte from C + d*, a miss leaving the loop.
 *          B-walk-table (WALK, R-62; above B-walk where the stop has no
 *          offered table and its test writes WF_WALK_TABLE_CMPS compares
 *          or more): B-walk's walk on its own cursor K over a 256-byte
 *          table of the stop's set at file scope. B-walk (WALK, R7w or
 *          D1w, everywhere else): C advanced while the byte at C + d*
 *          lies inside the subject and outside the stop's set (C-table or
 *          C-own). B-pair (PAIR): fn-pair's two `memchr` streams, one per
 *          byte of the stop's two-member set, each kept as its frontier
 *          (`ha`, `hb`, raised to C + d* once it passes them) and searched
 *          in bounded look-aheads, the lower frontier first (kit.h's
 *          ofs_pair); C becomes the nearer hit less d*, a miss on both
 *          leaving the loop. A stop below the candidate
 *          (d* < 0, a FAILS before-side; never PAIR's) is a core offset, so
 *          RAISE placed C + d* at or past max(F, 0). Each way C becomes the
 *          first candidate at or past C whose stop byte holds.
 *   BOUND  the floor's hoisted core bound, upper half (`C + chi < N`, or
 *          `C <= N` where no core offset is >= 0); the stop is a core
 *          position, so a find past the subject fails it too.
 *   TEST   the floor's test less the stop where C-stop dropped it (B proved
 *          it): wf_test_to, a C-run stretch as ONE run compare (runcmp.c's
 *          rows).
 *   C++    the resume, C + 1 (resume_next).
 * Under D-HORS (T-FIND's first row; B-hors) B is replaced: BOUND first, then
 * the window's last position `hl` probed into `b`; a byte outside its tested
 * set resumes at C + sh[b] at once, and so does a candidate whose TEST fails
 * (TEST less the probed position, which the probe proved). sh[] is a
 * file-scope table the define writes.
 * Under B-FN (PAIR, where the plan IS the offset-skip function's predicate)
 * B, C and the resume are that function's (ofsskip.c: fn-pair's body, and its
 * PREFIX SIMD rows under -fmemfn-simd), defined at file scope as
 * `<prefix>_mf<handle>_ofsskip` (pcrec's FUNC suffix for that function, the
 * one D155's routing rule reads); the expression is its call, `n` read as
 * the miss. Every name is `<prefix>_mf<handle>_*`, as the floor's.
 * Under THE LOOP SLOT (walk-loop, R-67: window_ren.c ren_loop[]) the whole
 * `for (;;) { .. }` is the use `<UP>_MF<h>_WL(S, N, C, F) ` of a file-scope
 * macro defined by wf_loop_define, after RAISE as before. */

/* The declaration `const void *Q = P < N ? memchr(S + P, byte, N - P) : 0;`,
 * P = `p` (C + d). */
static void wf_b_search(const wf_rc *rc, kb *b, const char *p, int32_t d, int byte)
{
    kb_printf(b, "const void *%s = %s < %s ? memchr(%s + %s, %d, %s - %s%s%s) : 0; ",
              rc->Q, p, rc->N, rc->S, p, byte, rc->N, d ? "(" : "", p, d ? ")" : "");
}

/* B-memchr (LIBC, LIBC_BACK). */
int wf_b_memchr(wf_rc *rc, kb *b, const char *p, int32_t d)
{
    const struct wf_plan *w = rc->w;
    int a, x;
    kit_pos_shape(w->set[w->stop_ix], &a, &x);
    kb_puts(b, "{ ");
    wf_b_search(rc, b, p, d, a);
    kb_printf(b, "if (!%s) break; %s = (size_t)((const unsigned char *)%s - %s)",
              rc->Q, rc->C, rc->Q, rc->S);
    if (d > 0)      kb_printf(b, " - %d", d);
    else if (d < 0) kb_printf(b, " + %d", -d);
    kb_puts(b, "; } ");
    rc->art->includes |= MF_INC_STRING_H;
    return mf_art_note_libc(rc->art, "memchr");
}

/* B-walk (WALK). */
int wf_b_walk(wf_rc *rc, kb *b, const char *p, int32_t d)
{
    (void)d;
    kb_printf(b, "while (%s < %s && !(", p, rc->N);
    if (wf_member(rc, b, (unsigned)rc->w->stop_ix)) return -1;
    kb_printf(b, ")) %s++; ", rc->C);
    return 0;
}

/* B-walk-table (WALK, R-62; walk_table.md "The text"):
 * B-walk's find over the stop's table ST on its own cursor K,
 *   { size_t K = C; while (K + d < N && !ST[S[K + d]]) K++; C = K; }
 * The own cursor is the point: it keeps gcc from joining this step with the
 * resume after a failed window (the findwhy reading: three jumps a byte
 * where one is enough). The bound, the test and the resume are B-walk's. */
int wf_b_walk_table(wf_rc *rc, kb *b, const char *p, int32_t d)
{
    (void)p;
    kb at;
    kb_init(&at, rc->art->a);
    wf_at(&at, rc->K, d);
    if (at.oom || !at.p) return kit_fail(rc->art, WF_FIND_ID ": out of memory");
    kb_printf(b, "{ size_t %s = %s; while (%s < %s && !%s[%s[%s]]) %s++; %s = %s; } ", rc->K, rc->C,
              at.p, rc->N, rc->ST, rc->S, at.p, rc->K, rc->C, rc->K);
    rc->used |= PARAM_S;
    return 0;
}

/* B-walk-table's file-scope text (its search row's `define`): the stop's
 * table, 1 for a byte of its set, in the skip table's layout. */
int b_walk_table_define(mf_art *art, const wf_rc *rc, mf_sink *out)
{
    const struct wf_plan *w = rc->w;
    if (out->cmt_open && out->cmt_open(out->u, MF_CMT_NONESSENTIAL)) {
        out->puts(out->u, "The window search's stop table: 1 for a byte the search stops on.");
        if (out->cmt_close) out->cmt_close(out->u);
    }
    kb b;
    kb_init(&b, art->a);
    kb_printf(&b, "static const unsigned char %s[256] = {", rc->ST);
    for (unsigned x = 0; x < 256; x++)
        kb_printf(&b, "%s%d", x ? ", " : " ", kit_pos_in(w->set[w->stop_ix], x) ? 1 : 0);
    kb_puts(&b, " };\n");
    return kit_flush(art, &b, out, "mf_define");
}

/* B-pair (PAIR): the PAIR leapfrog (ofsskip.c's ofs_pair_text, fn-pair's
 * own text) over the stop's two bytes, on one line of the loop: a search
 * position past the subject leaves first (no candidate's stop lies there),
 * then C is the nearer hit less d*. */
int wf_b_pair(wf_rc *rc, kb *b, const char *p, int32_t d)
{
    const struct wf_plan *w = rc->w;
    int m[2];
    kit_pos_two(w->set[w->stop_ix], m);
    const ofs_pair t = { rc->S, rc->N, rc->HA, rc->HB, rc->WA, rc->WB, rc->E, rc->Q, rc->C, p,
                         "break", "", "", " " };
    kb_printf(b, "if (%s >= %s) break; ", p, rc->N);
    ofs_pair_text(b, &t, m, d);
    rc->art->includes |= MF_INC_STRING_H;
    return mf_art_note_libc(rc->art, "memchr");
}

/* B-pair's LOOP STATE (its search renderer row's, before RAISE): the two
 * frontiers and their look-ahead widths (ofsskip.c's ofs_pair_decl). */
void b_pair_state(wf_rc *rc, kb *b)
{
    const ofs_pair t = { .ha = rc->HA, .hb = rc->HB, .wa = rc->WA, .wb = rc->WB };
    ofs_pair_decl(b, &t);
    kb_puts(b, " ");
}

/* The stop's FIND by its search renderer row (B-pair, B-memchr,
 * B-walk-table, B-walk) at P = C + d*: the text the loop's head writes
 * inline, and the body of the walk macro (wf_fn_define). */
static int wf_srch_find(wf_rc *rc, kb *b)
{
    const struct wf_plan *w = rc->w;
    int32_t d = w->off[w->stop_ix];
    kb at;
    kb_init(&at, rc->art->a);
    wf_at(&at, rc->C, d);
    return w->srch->find(rc, b, at.p ? at.p : rc->C, d);
}

/* B: the stop's FIND, the function slot's use where its row holds (the
 * plan's `fnslot`), else the search row's find, inline. */
static int wf_find_b(wf_rc *rc, kb *b)
{
    return rc->w->fnslot ? rc->w->fnslot->find(rc, b) : wf_srch_find(rc, b);
}

/* THE WALK MACRO's use (walk-fn's find, walk_vector.md §0, §3.4.1):
 * `<UP>_MF<h>_WV(S, N, C) ` in the loop's head, the same text at every
 * layer: the name and the site's own three names, which ARE the macro's
 * parameters (the identity substitution, §0.2), with no `;` (the body is the
 * find text whole, its own `;` or `}` included, §0.3). */
int wf_fn_call(wf_rc *rc, kb *b)
{
    kb_printf(b, "%s(%s, %s, %s) ", rc->WV, rc->S, rc->N, rc->C);
    return 0;
}

/* THE WALK MACRO (walk-fn's define, walk_vector.md §0, §0.6, §3.4.2), at
 * file scope after the search row's own file-scope text (B-walk-table's
 * stop table), one line: `#define <UP>_MF<h>_WV(S, N, C) T`, where T is the
 * chosen search row's find exactly as the loop would write it (B-walk's, or
 * B-walk-table's over its table), its own trailing space kept. Expanded,
 * the statement is the inline loop's token for token, so its machine code
 * is the loop's (§0.4). Never #undef'ed by the kit (§0.1); no level is
 * written at U2' (the function pair is U3's, under a vector level, §0.5).
 * THE PHASE MOVE (r415 F7): the find writer runs HERE, at DEFINE, on
 * wf_find_define's own rc, and the use (wf_fn_call) runs no writer, so a
 * writer's rc side effects (`rc->used |= PARAM_S`: wf_b_walk_table,
 * wf_member_of) never reach the statement's rc. Identity holds only because
 * E-find's open passes `s = 1` unconditionally (wf_find_expr); a change that
 * opens on `rc->used & PARAM_S` (the floor's idiom) must first carry those
 * effects to the use. */
int wf_fn_define(mf_art *art, wf_rc *rc, mf_sink *out)
{
    kb t;
    kb_init(&t, art->a);
    if (wf_srch_find(rc, &t)) return -1;
    if (t.oom || !t.p) return kit_fail(art, WF_FIND_ID ": out of memory");
    kit_out(out, "#define %s(%s, %s, %s) %s\n", rc->WV, rc->S, rc->N, rc->C, t.p);
    return 0;
}

/* ---- THE LOOP SLOT's text (walk-loop, R-67; walk_loop.md rev 2 §2) -------
 *
 * At file scope, directly after the walk macro's line, the window's TEST as
 * one macro and the whole LOOP as another, defined twice by one `#if`:
 *
 *   #define <UP>_MF<h>_WT(S, N, C) TEST
 *   #if defined(__GNUC__) && !defined(__clang__)
 *   #define <UP>_MF<h>_WL(S, N, C, F) { const unsigned char *P = START, *L = LIM;
 *       for (; P < L; P++) { if (__builtin_expect(!(STOP), 1)) continue;
 *       C = (size_t)(P - S); if <UP>_MF<h>_WT(S, N, C) { F = 1; break; } } }
 *   #else
 *   #define <UP>_MF<h>_WL(S, N, C, F) for (;;) { HEAD if <UP>_MF<h>_WT(S, N, C)
 *       { F = 1; break; } NEXT; }
 *   #endif
 *
 * (each `#define` one line). TEST is the check row's own text, rendered
 * here and nowhere else (the use names WT), so both arms test the window by
 * one text. The `#else` arm is today's loop token for token: HEAD is the
 * search row's head (the walk macro's use and the bound), NEXT the stream's
 * resume. The gcc arm runs P over the CANDIDATE, START = `S + C`, LIM =
 * `S + (N > w ? N - w : 0)` (`S + N` at w = 0), so `P < L` is today's bound
 * `C + w < N`, and reads the stop at `P[d]` (`*P` at d = 0, §2.2). START is
 * a pointer formed before its bound is known: it is in range only where
 * C <= N holds at the use. The start LO does hold it (E-find returns before
 * the search when the start is past the subject), but RAISE (wf_raises) sets
 * C to |clo| or F + |clo|, past N when N is shorter (R-12, r426 LOOP-1): at
 * such a site START is `S + (C < N ? C : N)`, and P = L (or past L) leaves
 * with F = 0, today's answer. So no pointer outside [S, S + N] is formed and
 * no byte today's walk does not read is read. A byte that is not a stop goes round under the hint; at a stop C is
 * set and the test asked, so F, and C where F = 1, are today's. STOP is the
 * stop's membership test over that byte, or at a BIT-TEST CANDIDATE
 * (wl_bits, §2.5) one branch-free bit test. The `#if` stands only here, in
 * the form's own macro (D252, R-D252b): which arm a compiler takes is the
 * preprocessor's, and no kit table or decision reads a compiler. */

/* 1 iff RAISE writes (wf_raise: a core offset below the candidate). The ONE
 * fact every reader of "C may exceed N before the loop" reads: RAISE itself,
 * the floor's F read, and the gcc arm's START (R-12). */
static int wf_raises(const struct wf_plan *w)
{
    return w->ncore && w->clo < 0;
}

/* The stop's byte at the gcc arm's pointer: `*P` at d = 0, `P[d]` else. */
static void wl_stop_byte(const wf_rc *rc, kb *b, int32_t d)
{
    if (d) kb_printf(b, "%s[%d]", rc->P, d);
    else   kb_printf(b, "*%s", rc->P);
}

/* THE BIT-TEST CANDIDATE (walk_loop.md rev 2.1 §2.5; R-9, the re-check's
 * RECHECK-1): a stop set whose test writes 3 compares or more
 * (kit_set_cmps) and whose MEMBERS (neg 0), or else whose NON-MEMBERS
 * (neg 1, written negated), lie in one span of 64 values. (Rev 2's test
 * of the COMPARED CONSTANTS was wrong: `[\xbe\xc3\xc8-\xff]` compares
 * 190, 195, 200 but its members span 190..255.) gcc may fold such a chain
 * into a bit test laid out with a forward jump; the gcc arm writes the bit
 * test itself. Decided from the SET, never from gcc's layout. 1 iff a
 * candidate: [lo, lo + span] holds that side, span <= 63, bit i of mask set
 * iff lo + i is on it; 0 (the compare chain) else. */
static int wl_bits(const uint8_t set[32], unsigned long long *mask, int *lo, int *span, int *neg)
{
    if (kit_set_cmps(set) < 3) return 0;
    for (int side = 0; side < 2; side++) {
        int a = -1, z = -1;
        for (int x = 0; x < 256; x++)
            if ((!kit_pos_in(set, (unsigned)x)) == side) { if (a < 0) a = x; z = x; }
        if (a < 0 || z - a > 63) continue;
        *mask = 0;
        for (int x = a; x <= z; x++)
            if ((!kit_pos_in(set, (unsigned)x)) == side) *mask |= 1ull << (x - a);
        *lo = a;
        *span = z - a;
        *neg = side;
        return 1;
    }
    return 0;
}

/* The gcc arm's STOP: the bit test at a candidate, else the stop's
 * membership test of its byte (C-own: walk-fn's predicate refused an
 * offered table). */
static int wl_stop(wf_rc *rc, kb *b)
{
    const struct wf_plan *w = rc->w;
    const int i = w->stop_ix;
    kb byte;
    kb_init(&byte, rc->art->a);
    wl_stop_byte(rc, &byte, w->off[i]);
    if (byte.oom || !byte.p) return kit_fail(rc->art, WF_FIND_ID ": out of memory");
    unsigned long long mask;
    int lo, span, neg;
    if (!wl_bits(w->set[i], &mask, &lo, &span, &neg)) return wf_member_of(rc, b, (unsigned)i, byte.p);
    kb_printf(b, "%s((0x%llxull >> ((unsigned)(%s - %d) & 63u)) & ((unsigned)(%s - %d) <= %du))",
              neg ? "!" : "", mask, byte.p, lo, byte.p, lo, span);
    return 0;
}

/* THE LOOP MACRO's use (walk-loop's find): `<UP>_MF<h>_WL(S, N, C, F) ` in
 * place of the whole `for (;;) { .. }`, the site's own four names as its
 * arguments (the identity substitution, walk_loop.md §2.4). */
int wf_loop_call(wf_rc *rc, kb *b)
{
    kb_printf(b, "%s(%s, %s, %s, %s) ", rc->WL, rc->S, rc->N, rc->C, rc->F);
    return 0;
}

/* THE LOOP MACROS (walk-loop's define, after the walk macro's line): WT,
 * then the one `#if` block defining WL twice (the header above). */
int wf_loop_define(mf_art *art, wf_rc *rc, mf_sink *out)
{
    static const char gnuc_if[] = "#if defined(__GNUC__) && !defined(__clang__)\n";
    const struct wf_plan *w = rc->w;
    kb t, bound, lim, start, st, g, o;
    kit_out(out, "#define %s(%s, %s, %s) ", rc->WT, rc->S, rc->N, rc->C);
    kb_init(&t, art->a);
    if (w->chk->test(rc, &t, NULL, out) || wf_put(art, out, &t)) return -1;
    out->puts(out->u, "\n");
    kb_init(&bound, art->a);
    wf_bound(rc, &bound);
    kb_init(&lim, art->a);              /* LIM: P < L is today's bound C + w < N */
    if (w->chi) kb_printf(&lim, "%s + (%s > %d ? %s - %d : 0)", rc->S, rc->N, w->chi, rc->N, w->chi);
    else        kb_printf(&lim, "%s + %s", rc->S, rc->N);
    kb_init(&start, art->a);            /* START: in [S, S + N] where RAISE may pass N */
    if (wf_raises(w)) kb_printf(&start, "%s + (%s < %s ? %s : %s)", rc->S, rc->C, rc->N, rc->C, rc->N);
    else              kb_printf(&start, "%s + %s", rc->S, rc->C);
    kb_init(&st, art->a);
    if (wl_stop(rc, &st)) return -1;
    if (lim.oom || !lim.p || start.oom || !start.p || st.oom || !st.p)
        return kit_fail(art, WF_FIND_ID ": out of memory");
    kb_init(&g, art->a);
    kb_printf(&g, "{ const unsigned char *%s = %s, *%s = %s; ", rc->P, start.p, rc->L, lim.p);
    kb_printf(&g, "for (; %s < %s; %s++) { if (__builtin_expect(!(%s), 1)) continue; ", rc->P, rc->L, rc->P, st.p);
    kb_printf(&g, "%s = (size_t)(%s - %s); if %s(%s, %s, %s) { %s = 1; break; } } } ",
              rc->C, rc->P, rc->S, rc->WT, rc->S, rc->N, rc->C, rc->F);
    kb_init(&o, art->a);
    kb_puts(&o, "for (;;) { ");
    if (bound.oom || !bound.p || w->srch->head(rc, &o, bound.p)) return -1;
    kb_printf(&o, "if %s(%s, %s, %s) { %s = 1; break; } ", rc->WT, rc->S, rc->N, rc->C, rc->F);
    w->strm->next(rc, &o);
    kb_puts(&o, "; } ");
    if (g.oom || !g.p || o.oom || !o.p) return kit_fail(art, WF_FIND_ID ": out of memory");
    kit_out(out, "%s#define %s(%s, %s, %s, %s) %s\n#else\n#define %s(%s, %s, %s, %s) %s\n#endif\n",
            gnuc_if, rc->WL, rc->S, rc->N, rc->C, rc->F, g.p, rc->WL, rc->S, rc->N, rc->C, rc->F, o.p);
    return 0;
}

/* RAISE (the header's): C to the bound's lower half, before the loop, where
 * a core offset is < 0. */
static void wf_raise(wf_rc *rc, kb *b)
{
    const struct wf_plan *w = rc->w;
    if (!wf_raises(w)) return;
    if (w->wfloor == MF_WFLOOR_EXPR) {
        kb_printf(b, "if (%s < %s + %d) %s = %s + %d; ", rc->C, rc->FL, -w->clo, rc->C, rc->FL,
                  -w->clo);
        rc->used |= PARAM_FL;
    } else {
        kb_printf(b, "if (%s < %d) %s = %d; ", rc->C, -w->clo, rc->C, -w->clo);
    }
}

/* 1 iff E-find's text reads F (an expression floor's `floor` hook): RAISE
 * (a core offset below the candidate, the stop's included) or a non-core
 * position below it (its edge guard). The stop and the probe are core, so
 * no position the TEST skips reads F. */
static int wf_find_reads_fl(const struct wf_plan *w)
{
    if (w->wfloor != MF_WFLOOR_EXPR) return 0;
    if (wf_raises(w)) return 1;
    for (unsigned i = 0; i < w->n; i++)
        if (!w->core[i] && w->off[i] < 0) return 1;
    return 0;
}

/* B-fn's expression: the function's call, its `n` the miss. */
int wf_find_fn(wf_rc *rc, mf_sink *o)
{
    mf_hooks hh = *rc->h;
    kb b;
    kb_init(&b, rc->art->a);
    wf_open(rc, &b, 1, 0);
    kb_printf(&b, "size_t %s = ", rc->C);
    if (wf_put(rc->art, o, &b)) return -1;
    hh.s = rc->S;
    hh.n = rc->N;
    hh.lo = rc->LO;
    if (ofs_fn_call(rc->art, &hh, &rc->w->fsite->pred, rc->FN, o)) return -1;
    kb_init(&b, rc->art->a);
    kb_printf(&b, "; %s < %s ? %s : (%s); })", rc->C, rc->N, rc->C, kit_miss(rc->h));
    return wf_put(rc->art, o, &b);
}

/* D-hors's loop head (B-hors, its search renderer row): the bound (chi >=
 * hl >= 0: finder.c's hors_facts), then the probe of the window's last
 * position into B, a byte outside its tested set resuming at once by the
 * stream row's text (S-shift's). */
int d_hors_head(wf_rc *rc, kb *b, const char *bound)
{
    const struct wf_plan *w = rc->w;
    int ih = w->hix;
    kb_printf(b, "if (!(%s)) break; ", bound);
    kb_printf(b, "unsigned char %s = %s[", rc->B, rc->S);
    wf_at(b, rc->C, w->hl);
    kb_puts(b, "]; ");
    if (ih >= 0) {
        kb_puts(b, "if (!(");
        if (wf_member_of(rc, b, (unsigned)ih, rc->B)) return -1;
        kb_puts(b, ")) { ");
        w->strm->next(rc, b);
        kb_puts(b, "; continue; } ");
    }
    return 0;
}

/* B-hors's `skip`: the probed position where the test may drop it (a lone
 * position D-hors's probe proved), else -1. */
int hors_skip(const struct wf_plan *w)
{
    int ih = w->hix;
    return ih >= 0 && w->grp[ih] < 0 ? ih : -1;
}

/* The loop head of every renderer row that finds the stop: its find,
 * then the bound. */
int find_head(wf_rc *rc, kb *b, const char *bound)
{
    if (wf_find_b(rc, b)) return -1;
    kb_printf(b, "if (!(%s)) break; ", bound);
    return 0;
}

/* The find rows' `skip`: the stop where C-stop dropped it from the test (B
 * proved it), else -1. */
int stop_skip(const struct wf_plan *w)
{
    return w->stop_alone ? w->stop_ix : -1;
}

/* S-shift's text, D-hors's resume: C by the shift of the probed byte. */
void d_hors_next(const wf_rc *rc, kb *b)
{
    kb_printf(b, "%s += %s[%s]", rc->C, rc->SH, rc->B);
}

/* S-shift's file-scope text: D-hors's shift table. */
int d_hors_define(mf_art *art, const wf_rc *rc, mf_sink *out)
{
    if (out->cmt_open && out->cmt_open(out->u, MF_CMT_NONESSENTIAL)) {
        out->puts(out->u, "The window search's skip table: from a byte at the window's last\n"
                          " * position, the distance to the next candidate that can hold it.");
        if (out->cmt_close) out->cmt_close(out->u);
    }
    kb b;
    kb_init(&b, art->a);
    kb_printf(&b, "static const unsigned char %s[256] = {", rc->SH);
    for (unsigned x = 0; x < 256; x++) kb_printf(&b, "%s%u", x ? ", " : " ", rc->w->sh[x]);
    kb_puts(&b, " };\n");
    return kit_flush(art, &b, out, "mf_define");
}

/* E-find's search as one statement expression, its SKELETON row's text: the
 * candidate loop with the search row's loop state and head (B's find and the
 * bound, or D-hors's probe), the check row's test less the position the head
 * proved, and the stream row's resume; a fused row's is its own text (B-fn:
 * the function's call, wf_find_fn). Its frame is ASSIGN alone (its
 * contract), so the value is always wanted. */
int wf_find_expr(wf_rc *rc, mf_sink *o, int want_value)
{
    const struct wf_plan *w = rc->w;
    mf_art *art = rc->art;
    (void)want_value;
    if (w->fused) return w->fused->expr(rc, o);
    kb b, bound;
    kb_init(&b, art->a);
    kb_init(&bound, art->a);
    wf_bound(rc, &bound);
    if (bound.oom || !bound.p) return kit_fail(art, WF_FIND_ID ": out of memory");
    wf_open(rc, &b, 1, wf_find_reads_fl(w));
    wf_cand(rc, &b);
    if (w->srch->state) w->srch->state(rc, &b);
    if (w->strm->state) w->strm->state(rc, &b);
    wf_raise(rc, &b);
    if (w->loopslot) {                  /* the loop slot: the loop macro's use */
        if (w->loopslot->find(rc, &b)) return -1;
        wf_close(rc, &b, 1);
        return wf_put(art, o, &b);
    }
    kb_puts(&b, "for (;;) { ");
    if (w->srch->head(rc, &b, bound.p)) return -1;
    kb_puts(&b, "if ");
    if (w->chk->test(rc, &b, NULL, o) || wf_put(art, o, &b)) return -1;
    kb_init(&b, art->a);
    kb_printf(&b, " { %s = 1; break; } ", rc->F);
    w->strm->next(rc, &b);
    kb_puts(&b, "; } ");
    wf_close(rc, &b, 1);
    return wf_put(art, o, &b);
}

/* B-fn's define (its fused row's file-scope text): the offset-skip function,
 * its run compare's word loads first, as the offset-skip site's. */
int b_fn_define(mf_art *art, uint32_t handle, const mf_hooks *h, const wf_rc *rc,
                       mf_sink *out)
{
    const struct wf_plan *w = rc->w;
    return run_cmp_prepare(art, &w->fsite->pred, out) ||
           ofs_fn_define_at(art, handle, w->fsite, h, &w->fsite->pred, rc->FN, out) ? -1 : 0;
}


/* E-find's define: at file scope, a fused row's text (B-fn's function),
 * else the run compares' word loads (runcmp.c), the search row's own text
 * (B-walk-table's stop table), the function slot's (walk-fn: the walk
 * macro, whose body may read that table), the stream row's (S-shift: D-hors's
 * shift table) and the file-scope text of each stored
 * stretch whose span form row has one (its `define` column: V's). The rc
 * here is this define's own: the walk macro's find text is rendered on it,
 * and none of its effects reach the use's rc (wf_fn_define, r415 F7). */
static int wf_find_define(mf_art *art, uint32_t handle, const mf_hooks *h, mf_sink *out)
{
    site_rec *r = &art->sites[handle - 1];
    const struct wf_plan *w = r->wplan;
    if (kit_sink_ok(art, out, WF_FIND_ID)) return -1;
    wf_rc rc;
    wf_rc_init(&rc, art, handle, h);
    if (w->fused) return w->fused->define(art, handle, h, &rc, out);
    if (w->runs->nterm && run_cmp_prepare(art, w->runs, out)) return -1;
    if (w->srch->define && w->srch->define(art, &rc, out)) return -1;
    if (w->fnslot && w->fnslot->define(art, &rc, out)) return -1;
    if (w->loopslot && w->loopslot->define(art, &rc, out)) return -1;
    if (w->strm->define && w->strm->define(art, &rc, out)) return -1;
    for (unsigned i = 0; i < w->nstr; i++)
        if (wf_span_define(&rc, &w->str[i], out))
            return -1;
    return 0;
}

/* E-find's use: its search in the floor's statement frame (wf_frame). */
static int wf_find_use(mf_art *art, uint32_t handle, const mf_hooks *h, mf_sink *out)
{
    site_rec *r = &art->sites[handle - 1];
    if (wf_need(art, h, r) || kit_sink_ok(art, out, WF_FIND_ID)) return -1;
    wf_rc rc;
    wf_rc_init(&rc, art, handle, h);
    return wf_frame(&rc, &r->site, WF_FIND_ID, rc.w->skel->expr, out);
}

/* The family rows' applicability: every site the family selected them for
 * (Table E chose; their contracts are the gate's). */
int wf_family_applies(const mf_site *s, const mf_hooks *def)
{
    (void)s;
    (void)def;
    return 1;
}
/* E-find's contract: what wf_find_use/define read, in the one frame it
 * renders (STMT/ASSIGN); a stated `moved` declines it as it does the floor
 * (neither can tell a moved candidate from an unmoved one). */
static const gate_use wf_find_uses[] = {
    { CM(STMT), CM(ASSIGN), MF_PH_USE, FM(s) | FM(n) | FM(lo) | FM(result) | FM(miss),
      GATE_ALWAYS },
    { MF_ANY, MF_ANY, MF_PH_USE, FM(floor), GATE_WHEN(CM(W_EXPR), wfloor) },
};
#define WF_FIND_SERVES(tbl, row) { tbl, row, NU(wf_find_uses), { \
    WF_SERVES_REST WF_SERVES_WINDOW \
    [FLD_form] = CM(STMT), [FLD_handoff] = CM(ASSIGN), \
    [FLD_entry] = MF_ANY, [FLD_core] = MF_ANY, \
    [FLD_moved] = 0, \
} }
const gate_contract wf_find_ct = WF_FIND_SERVES("wfE", "E-find");

/* The function slot's row's contract (walk-fn, table wfn): E-find's own by
 * construction (one initializer, WF_FIND_SERVES), so the slot cannot decline
 * where E-find was chosen (r411 SLOT-2). */
const gate_contract wf_fn_ct = WF_FIND_SERVES("wfn", "walk-fn");

/* The loop slot's row's contract (walk-loop, table wfl, R-67): E-find's own
 * by the same construction, for the same reason. */
const gate_contract wf_loop_ct = WF_FIND_SERVES("wfl", "walk-loop");

const arm wf_find_arm = {
    WF_FIND_ID,
    0,
    wf_family_applies,
    wf_find_define,
    wf_find_use,
    &wf_find_ct,
    WF_FIND_ID,     /* its deny is Table E's row's (wf_erows[E_FIND]) */
    1,              /* C-table: an offered table, named by `table_name` */
    MF_INC_STRING_H,    /* its widest text: memchr (B-memchr, B-pair, B-fn) and a run
                           compare's memcmp/memcpy; a plan's own bounds are its
                           (wf_find_prepare, wf_plan_class) */
    1,              /* likewise: B's memchr, runcmp's memcmp row */
    ARM_TESTS_EVERY,
};
