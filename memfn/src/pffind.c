/* SPDX-License-Identifier: 0BSD
 * Provenance: pcrec 5e9ec93c (relicensed 0BSD by its author, D145 addendum 1):
 *   src/gen/emit_dfa.c (pcrec_emit_find's two forms, pf_emit_memchr's NULL
 *   test and position store, pf_emit_memchr_bounded's clamped store),
 *   transcribed (memfn/PROVENANCE.md).
 *
 * memfn/src/pffind.c — THE PREFILTER FIND, a scalar arm born at R4g (M2;
 * integration.md §15.7, §22 R4g): the one statement that moves a scan
 * position to the next byte of a SET a match can begin with. pcrec's PF forms
 * (the DFA prefilter's `memchr`, `memchr-bounded`, `byte-class`,
 * `byte-class-bounded` and the DFA hat's `first-*-bounded`) and the VM hat's
 * attempt seek describe it as ONE site shape:
 *
 *   FIND / STMT / ASSIGN over ONE SET term at offset 0, forward, `result`
 *   the position written, the range [lo, n - end_back).
 *
 * Everything around the statement stays pcrec's text: the entry test and its
 * brace and the comments. Since MF_SITE_ABI 13 (R17-b' B2, KW-3) the guards
 * are the KIT's, from facts pcrec states (PR-2): an empty range that runs the
 * miss (`empty` MISS, a leaving `on_miss`) is the `lo >= n` test before a
 * memchr and after a walk; a bounded range whose empty is NOP is the
 * `lo + 1 < n` block around a bounded memchr (a bounded walk's own loop test
 * covers it); and a `moved` hook (the DFA hat's re-seed) is written after
 * the store, under `if (result > skip_from)`, `skip_from` being lo's value
 * at entry. The pre-B2 shape (pcrec's own guards, `empty` EXCLUDED or a
 * guard-free walk) is still served, so G2's sites keep their rows.
 * pcrec states the candidate set as a SET term at EVERY count, one member
 * included, with its table OFFERED (PR-1): a memchr row serves a one-member
 * set whether or not a table is named, and reads no table.
 *
 * TWO RENDERERS, FIVE ROWS (N3's split: a shape-dependent row is split, so
 * each row's contract names exactly the values its text is right for):
 *   pf_memchr          a one-byte set, end_back 0: `memchr`, then on a NULL
 *                      hit pcrec's `on_miss` (which must leave the site:
 *                      the row's `miss_leaves` column), then the store.
 *   pf_memchr_bounded  a one-byte set, end_back 1: `memchr` over [lo, n-1),
 *                      then ONE store of the hit or pcrec's `miss` (the
 *                      range's end, `n - 1`); no `on_miss`.
 *   pf_walk            a set named by pcrec's table (rule 7), end_back 0:
 *                      the in-place cursor walk `while (lo < n && !T[s[lo]])
 *                      lo++;`. In place means `result` IS `lo`; a miss leaves
 *                      the cursor at `n`, which is pcrec's `miss` (MISS_N).
 *   pf_walk_bounded    the same walk stopped at n-1; its miss is `n - 1`.
 *   pf_memchr_back     (M4, R-7) the one-byte set ONE BYTE BELOW the
 *                      candidate (offset -1: `(?m)^`'s skip, whose
 *                      candidates follow a newline): `memchr` from lo, then
 *                      on a NULL hit pcrec's `on_miss`, then the store of
 *                      the hit plus 1, the term's offset applied back. Its
 *                      range is read-bounded (Q-R7-1: c reaches n), its
 *                      `floor` must BE lo's text (no read below lo, so the
 *                      memchr's first byte is the first candidate's read),
 *                      its empty range is AT_N (Q-R7-2: lo == n over a
 *                      non-NULL subject, where a zero-length memchr is
 *                      defined and misses, so no empty test is written),
 *                      and its on_miss may be LOOP_EXIT (Q-R7-3: the text
 *                      opens no loop around it).
 * The memchr rows' local is `q` and the moved test's `skip_from`, pcrec's
 * pre-migration names (transcribed spellings, block-scoped by pcrec's brace
 * or the kit's bounded block).
 *
 * D149: nothing here is a tuning constant. There is no unroll, no block size
 * and no cut-over; the one-byte/table split is the SITE's (one member or a
 * table pcrec names), not a priced choice.
 */
#include <stdarg.h>
#include <stdio.h>
#include <string.h>

#include "kit.h"

/* ---- the site's shape ----------------------------------------------------- */

/* The members of SET term `t`, and the lowest in *b. */
static int set_size(const mf_term *t, int *b)
{
    *b = kit_pos_first(t->set);
    return (int)kit_pos_count(t->set);
}

/* The shape every row shares: FIND / STMT / ASSIGN, forward, one REQUIRED
 * SET term at offset `off` (0, or -1 for pf_memchr_back) of a whole REQUIRED
 * predicate, the caller not guarding (a STMT never is). */
static int pf_shape_at(const mf_site *s, int32_t off)
{
    const mf_pred *p = &s->pred;
    return s->form == MF_FORM_STMT && s->op == MF_OP_FIND &&
           s->handoff == MF_H_ASSIGN && !s->reverse && !s->guard_by_caller &&
           p->nterm == 1 && p->need == MF_REQUIRED &&
           p->term[0].kind == MF_T_SET && p->term[0].offset == off &&
           p->term[0].need == MF_REQUIRED;
}

static int pf_shape(const mf_site *s)
{
    return pf_shape_at(s, 0);
}

/* 1 iff the miss text is the range's end `n - end_back`: MF_MISS_N (or the
 * text of `n`) at end_back 0, exactly "<n> - 1" at end_back 1. The walk
 * leaves its cursor there, and the bounded memchr pastes it after `: `,
 * which only this text is known to suit. */
static int miss_is_end(const mf_site *s, const mf_hooks *h)
{
    if (!h || !h->n) return 0;
    const char *m = kit_miss(h);
    if (!m) return 0;
    if (s->end_back == 0) return !strcmp(m, h->n);
    size_t ln = strlen(h->n);
    return !strncmp(m, h->n, ln) && !strcmp(m + ln, " - 1");
}

/* A one-member set, its table offered or not (PR-1): the memchr rows. */
static int memchr_shape(const mf_site *s)
{
    int b;
    return pf_shape(s) && set_size(&s->pred.term[0], &b) == 1;
}

/* 1 iff `text` is ONE C statement with no brace: its one `;` last, no `{`/`}`
 * (the moved hook is pasted as an `if`'s one statement). A lexical check, as
 * gate.c's classes are; text a count cannot see through (a quote, a comment)
 * is not one. */
static int one_stmt(const char *text)
{
    size_t n = text ? strlen(text) : 0;
    while (n && (text[n - 1] == ' ' || text[n - 1] == '\t' || text[n - 1] == '\n')) n--;
    if (!n || text[n - 1] != ';') return 0;
    for (size_t i = 0; i < n; i++)
        if (text[i] == '{' || text[i] == '}' || text[i] == '"' || text[i] == '\'' ||
            (text[i] == ';' && i + 1 < n) ||
            (text[i] == '/' && i + 1 < n && (text[i + 1] == '*' || text[i + 1] == '/')))
            return 0;
    return 1;
}

/* The moved hook, where stated, is one statement (KW-3: the bounded rows). */
static int moved_ok(const mf_hooks *h)
{
    return !h || !h->moved || one_stmt(h->moved);
}

/* 1 iff the hooks state a `floor` whose text IS lo's: nothing below lo is
 * read, so a scan from s + lo visits exactly the reads of [lo, n]'s
 * candidates. */
static int floor_is_lo(const mf_hooks *h)
{
    return h && h->floor && h->lo && !strcmp(h->floor, h->lo);
}

/* pf_memchr_back: the one-member set at offset -1, end_back 0, empty AT_N
 * (Q-R7-2), the floor lo's text. */
static int pf_memchr_back_applies(const mf_site *s, const mf_hooks *def)
{
    int b;
    return pf_shape_at(s, -1) && s->empty == MF_EMPTY_AT_N && s->end_back == 0 &&
           s->pred.term[0].table_ref == 0 && set_size(&s->pred.term[0], &b) == 1 &&
           floor_is_lo(def);
}

/* The unbounded memchr: pcrec's guard precedes it (EXCLUDED), or the kit
 * writes it from the miss (MISS: `if (lo >= n) on_miss`). */
static int pf_memchr_applies(const mf_site *s, const mf_hooks *def)
{
    (void)def;
    return memchr_shape(s) && s->end_back == 0 &&
           (s->empty == MF_EMPTY_EXCLUDED || s->empty == MF_EMPTY_MISS);
}

/* The bounded memchr: pcrec's `lo + 1 < n` block encloses it (EXCLUDED), or
 * the kit writes that block (NOP: nothing runs on an empty range); a moved
 * hook is written after the store. */
static int pf_memchr_bounded_applies(const mf_site *s, const mf_hooks *def)
{
    return memchr_shape(s) && s->end_back == 1 && def && miss_is_end(s, def) &&
           (s->empty == MF_EMPTY_EXCLUDED || s->empty == MF_EMPTY_NOP) && moved_ok(def);
}

/* A set pcrec names by table, walked in place: `result` is `lo`'s text. Its
 * empty range is NOP (the loop test fails first), or, unbounded, MISS: the
 * kit's `lo >= n` test after the walk runs a leaving on_miss. */
static int walk_applies(const mf_site *s, const mf_hooks *def)
{
    return pf_shape(s) &&
           s->pred.term[0].table_ref != 0 && def && def->table_name &&
           def->lo && def->result && !strcmp(def->lo, def->result) &&
           miss_is_end(s, def);
}

static int pf_walk_applies(const mf_site *s, const mf_hooks *def)
{
    return s->end_back == 0 && walk_applies(s, def) &&
           ((s->empty == MF_EMPTY_NOP && !s->on_miss_leaves) ||
            (s->empty == MF_EMPTY_MISS && s->on_miss_leaves));
}

static int pf_walk_bounded_applies(const mf_site *s, const mf_hooks *def)
{
    return s->end_back == 1 && walk_applies(s, def) && s->empty == MF_EMPTY_NOP &&
           moved_ok(def);
}

/* ---- the text ------------------------------------------------------------- */

/* No file-scope part: the statement is the whole site. */
static int pf_define(mf_art *art, uint32_t handle, const mf_hooks *h,
                     mf_sink *file)
{
    (void)art; (void)handle; (void)h; (void)file;
    return 0;
}

/* The checks every use repeats (the gate re-checks classes; the shape a
 * predicate saw at define is re-read here, so a use with other hooks than
 * its define is refused rather than rendered). */
static int pf_use_ok(mf_art *art, const site_rec *r, const mf_hooks *h,
                     mf_sink *o, const char *who)
{
    if (kit_sink_ok(art, o, who)) return -1;
    if (!h || !h->s || !h->n || !h->lo || !h->result)
        return kit_fail(art, "%s: needs the s, n, lo and result hooks", who);
    if (r->site.end_back == 1 && !miss_is_end(&r->site, h))
        return kit_fail(art, "%s: the miss must be the range's end, `%s - 1`",
                        who, h->n);
    if (r->site.pred.term[0].offset < 0 && !floor_is_lo(h))
        return kit_fail(art, "%s: a term below the candidate needs `floor` to be lo's "
                        "text, `%s`", who, h->lo);
    if (r->site.empty == MF_EMPTY_MISS && r->site.end_back == 0 && !h->on_miss)
        return kit_fail(art, "%s: an empty range that runs the miss needs the on_miss "
                        "hook", who);
    if (!moved_ok(h))
        return kit_fail(art, "%s: the moved hook is not one statement", who);
    return 0;
}

/* The moved test's two halves (KW-3): `size_t skip_from = lo;` before the
 * search, `if (result > skip_from) moved` after the store, where the hook is
 * stated. */
static void moved_open(mf_sink *o, const char *ind, const mf_hooks *h)
{
    if (h->moved) kit_out(o, "%ssize_t skip_from = %s;\n", ind, h->lo);
}
static void moved_close(mf_sink *o, const char *ind, const mf_hooks *h)
{
    if (h->moved) kit_out(o, "%sif (%s > skip_from) %s\n", ind, h->result, h->moved);
}

/* `const void *q = memchr(s + lo, b, n[ - 1] - lo);` then the store: on the
 * unbounded rows a NULL `q` runs pcrec's on_miss and a hit is stored (plus
 * k on pf_memchr_back, whose term sits k = 1 byte below the candidate: the
 * found byte is the candidate's predecessor); on the bounded row the hit or
 * pcrec's miss (the range's end) is stored, its `:` aligned under the `?`. */
static int pf_memchr_use(mf_art *art, uint32_t handle, const mf_hooks *h,
                         mf_sink *o)
{
    site_rec *r = &art->sites[handle - 1];
    const char *ind = h && h->indent ? h->indent : "";
    int b;
    if (pf_use_ok(art, r, h, o, "pf_memchr")) return -1;
    set_size(&r->site.pred.term[0], &b);
    int32_t k = -r->site.pred.term[0].offset;   /* 0, or 1 on pf_memchr_back */
    const char *bind = ind;                     /* the bounded block's indent */
    if (r->site.empty == MF_EMPTY_MISS && r->site.end_back == 0 && k == 0)
        kit_out(o, "%sif (%s >= %s) %s\n", ind, h->lo, h->n, h->on_miss);
    if (r->site.empty == MF_EMPTY_NOP && r->site.end_back == 1) {
        kit_out(o, "%sif (%s + 1 < %s) {\n", ind, h->lo, h->n);
        size_t li = strlen(ind);
        char *in4 = art->a->alloc(art->a->u, li + 5);
        if (!in4) return kit_fail(art, "pf_memchr: out of memory");
        memcpy(in4, ind, li);
        memcpy(in4 + li, "    ", 5);
        ind = in4;
    }
    if (r->site.end_back == 1) moved_open(o, ind, h);
    kit_out(o, "%sconst void *q = memchr(%s + %s, %d, %s%s - %s);\n",
            ind, h->s, h->lo, b, h->n, r->site.end_back ? " - 1" : "", h->lo);
    if (r->site.end_back == 0) {
        if (!h->on_miss)
            return kit_fail(art, "pf_memchr: needs the on_miss hook");
        kit_out(o, "%sif (!q) %s\n"
                   "%s%s = (size_t)((const unsigned char *)q - %s)",
                ind, h->on_miss, ind, h->result, h->s);
        if (k) kit_out(o, " + %d", (int)k);
        kit_out(o, ";\n");
    } else {
        kit_out(o, "%s%s = q ? (size_t)((const unsigned char *)q - %s)\n"
                   "%s%*s: %s;\n",
                ind, h->result, h->s, ind, (int)strlen(h->result) + 5, "",
                kit_miss(h));
        moved_close(o, ind, h);
        if (ind != bind) kit_out(o, "%s}\n", bind);
    }
    art->includes |= MF_INC_STRING_H;
    return mf_art_note_libc(art, "memchr");
}

/* The default's walk macro, `<UP>_MF<h>_PFWALK` (the art's uppercased
 * prefix and the site's handle, the kit's macro family, walk_vector.md
 * §0.1), and its parameters: the site's s, n, lo and table name, in that
 * order. */
#define PF_WALK_MACRO "%s_MF%u_PFWALK"
static const mf_hooks pf_walk_params = { .s = "S", .n = "N", .lo = "LO" };

/* The walk's state at site `r`: 0 the default (both loops, in the macro's
 * two arms), 1 forced (the rotated loop alone), -1 denied or no stream
 * (the plain loop alone). */
static int pf_walk_state(const site_rec *r)
{
    return r->site.hit_stream && r->site.end_back == 0
           ? kit_opt_state(r->site.opts, "walk-rotated") : -1;
}

/* THE ONE SPELLING of the walk's two loops: the rotated one (`rot` 1) or
 * the plain one, over site `handle`'s texts `h` and table `t` at indent
 * `ind`. With `h` NULL it writes one arm of the default's macro instead:
 * the same loop over the macro's parameters, everything after
 * `#define <UP>_MF<h>_PFWALK(S, N, LO, T) ` (kit_compiler_block writes
 * that), so the use `<UP>_MF<h>_PFWALK(s, n, lo, t)` expands to the forced
 * or the denied line token for token (the macro's body is the loop whole,
 * its own `;` included; the use writes none). */
static void pf_walk_loop(mf_art *art, uint32_t handle, const mf_hooks *h,
                         const char *t, const char *ind, int rot, mf_sink *o)
{
    site_rec *r = &art->sites[handle - 1];
    if (!h) {
        h = &pf_walk_params;
        t = "T";
        ind = "";
    }
    if (rot)
        kit_out(o, "%sif (__builtin_expect(%s < %s && !%s[%s[%s]], 1)) do %s++; "
                "while (%s < %s && !%s[%s[%s]]);\n",
                ind, h->lo, h->n, t, h->s, h->lo, h->lo, h->lo, h->n, t, h->s, h->lo);
    else
        kit_out(o, "%swhile (%s%s < %s && !%s[%s[%s]]) %s++;\n",
                ind, h->lo, r->site.end_back ? " + 1" : "", h->n, t, h->s, h->lo,
                h->lo);
}

/* THE DEFAULT'S MACRO, at file scope (D155 addendum 1: a function that does
 * work holds no `#if`; D252 ruling 1: a macro's arms may differ by
 * compiler; main's r454 F1): where the site takes both loops, the one
 * macro `<UP>_MF<h>_PFWALK` defined once, ahead of the function that uses
 * it, by kit_compiler_block: gcc (a GNU C compiler that is not clang) reads
 * the rotated, hinted loop, the one R-71 timed; clang and every other
 * compiler read the plain loop, the text before R-70 (D258). Both arms are
 * built before the block is written (walk_bound.md §4.1). Nothing where the
 * site is forced, denied or states no stream: those texts hold no macro. */
static int pf_walk_define(mf_art *art, uint32_t handle, const mf_hooks *h,
                          mf_sink *file)
{
    (void)h;
    if (pf_walk_state(&art->sites[handle - 1]) != 0) return 0;
    if (kit_sink_ok(art, file, "pf_walk (the default walk's macro, at file scope)"))
        return -1;
    kb name, rot, plain;
    kb_init(&name, art->a);
    kb_init(&rot, art->a);
    kb_init(&plain, art->a);
    mf_sink rs = kb_sink(&rot), ps = kb_sink(&plain);
    kb_printf(&name, PF_WALK_MACRO, art->up, handle);
    pf_walk_loop(art, handle, NULL, NULL, NULL, 1, &rs);
    pf_walk_loop(art, handle, NULL, NULL, NULL, 0, &ps);
    if (name.oom || !name.p || rot.oom || !rot.p || plain.oom || !plain.p)
        return kit_fail(art, "pf_walk: out of memory");
    return kit_compiler_block(file, name.p, "S, N, LO, T", rot.p, plain.p);
}

/* `while (lo[ + 1] < n && !T[s[lo]]) lo++;` over pcrec's table T.
 *
 * THE ROTATED WALK, ON BY DEFAULT (R-70, R-71, R-72; D258, the owner's go;
 * the PAIR row `walk-rotated`). DO NOT EDIT IT AWAY: the owner asked for
 * this note so the form survives later edits ("Add notes around that loop
 * code if it passes so it doesn't get edited away in the future", R-70
 * R-8). BEFORE ANY CHANGE TO ITS LOOPS, THEIR BOUNDS, THE HINT, THE `#if`
 * OR THE MACRO, A NEW TIMING IS OWED (R-71's rule, on the box it was taken
 * on; the one sentence it shares with the window search's loop, R-69):
 * the gain below is measured on this text and on no other. THE LIMIT of
 * the checks that hold it (tests/codegen/run_landmark_walk.sh §5 in make
 * test-codegen, and the planted row S6074): they read OUR TEXT, not what a
 * later compiler does with it; a gcc that lays the loop out otherwise
 * turns nothing red.
 * WHERE: pcrec states the hit stream (`hit_stream`: its text runs this
 * site again from one past a hit it rejects) and the walk is end_back 0.
 * There the default text is the macro pf_walk_define writes at file scope,
 * one text for every compiler (D252):
 *     #if defined(__GNUC__) && !defined(__clang__)
 *     #define <UP>_MF<h>_PFWALK(S, N, LO, T) if (__builtin_expect(C, 1)) do LO++; while (C);
 *     #else
 *     #define <UP>_MF<h>_PFWALK(S, N, LO, T) while (C) LO++;
 *     #endif
 * (C the loop's test over the parameters) and, in the body, its one use.
 * WHY (measured): the plain `while` lets gcc 15.2 -O2 merge the loop's
 * `lo++` with the `lo++` of pcrec's back edge into one block outside the
 * loop, two taken jumps a byte (loopstep_report.md, "The joined step");
 * with the test at the back edge the loop is one jump a byte. THE HINT IS
 * FOR GCC'S LAYOUT: without it gcc 15.2 placed R-70's rotated loop out of
 * line, after the function's `ret`, so a walk of k bytes took k + 3 taken
 * jumps and short walks lost (32 gcc cells; r70why_report.md finding 1);
 * hinted, gcc places the loop inline and its stop falls through into the
 * hit path (r70why_report.md finding 2, exp1; r71c_report.md). R-71's
 * timing over 684 rows on the Linux box (lane r71, the r71time-linux
 * branch): gcc 4607 cells GAIN and 27 LOSE of 5902 (the owner accepts the
 * 27, D258); clang 326 GAIN and 274 LOSE, medians 0.98 to 1.02 (D258 item
 * 4: no reason to switch), so clang keeps the plain loop. Forced
 * (`--memfn=walk-rotated`): the rotated line alone, no macro and no `#if`,
 * for every compiler (R-71's timed arm, the lever that times clang
 * again). Denied (`--memfn=no-walk-rotated`), and at a site that states
 * no stream: the plain text, byte for byte the build before R-70. The same
 * positions are tested in the same order in every form, so the result and
 * the miss are the plain walk's. */
static int pf_walk_use(mf_art *art, uint32_t handle, const mf_hooks *h,
                       mf_sink *o)
{
    site_rec *r = &art->sites[handle - 1];
    const char *ind = h && h->indent ? h->indent : "";
    if (pf_use_ok(art, r, h, o, "pf_walk")) return -1;
    if (strcmp(h->lo, h->result))
        return kit_fail(art, "pf_walk: the walk is in place: result must be lo");
    if (!h->table_name)
        return kit_fail(art, "pf_walk: needs the table_name hook");
    if (r->site.empty != MF_EMPTY_MISS && h->on_miss)
        return kit_fail(art, "pf_walk: an on_miss is run only where the empty range runs "
                        "the miss (`empty` MISS): a stated one would be dropped");
    const char *t = h->table_name(h->u, r->site.pred.term[0].table_ref);
    if (!t || !*t)
        return kit_fail(art, "pf_walk: table_name gave no name for table_ref %u",
                        r->site.pred.term[0].table_ref);
    if (r->site.end_back == 1) moved_open(o, ind, h);
    int st = pf_walk_state(r);
    if (st == 0)
        kit_out(o, "%s" PF_WALK_MACRO "(%s, %s, %s, %s)\n", ind, art->up, handle, h->s, h->n,
                h->lo, t);
    else
        pf_walk_loop(art, handle, h, t, ind, st > 0, o);
    if (r->site.end_back == 1) moved_close(o, ind, h);
    if (r->site.empty == MF_EMPTY_MISS)
        kit_out(o, "%sif (%s >= %s) %s\n", ind, h->lo, h->n, h->on_miss);
    return 0;
}

/* ---- the contracts ([MEMFN-ROWCON]; enforced since N3) --------------------
 *
 * `uses`: the fields the text reads with no reading of its own left
 * unstated; `serves`: per field, the classes the text is right for (MF_ANY:
 * irrelevant to the text). Each cites, by function, the code above that
 * justifies it. Held by the predicates rather than declared: the set's size
 * and table (memchr_shape, walk_applies), `result` being `lo` (walk_applies,
 * pf_walk_use) and the miss text's exact value (miss_is_end, re-read by
 * pf_use_ok at the use): a class cannot say "the text of n, minus 1". */

/* The rows' common `serves`: every field but pred, floor, end_back, empty,
 * miss, on_miss, on_miss_leaves, table_ref and table_name, which each row
 * states (pf_memchr_back's term sits below the candidate and states a floor).
 * The convention (the same as ofsskip's): a field the contract makes
 * irrelevant to this site shape, or one the text neither reads nor depends
 * on, is MF_ANY; a field the text would silently drop or misrender when
 * stated (floor, result_decl, note, on_miss_leaves, and below) keeps its
 * decline (R2). */
/* The offset-0 rows: the term is the candidate's own byte, and nothing below
 * lo is read, so a stated floor declines (R2). */
#define PF_AT_ZERO \
    [FLD_pred]            = CM(NONNEG),               /* pf_shape: one term at offset 0 */ \
    [FLD_floor]           = 0,                        /* nothing below lo is read: a stated \
                                                         floor declines (R2) */

#define PF_SERVES \
    [FLD_form]            = CM(STMT),                 /* pf_shape */ \
    [FLD_op]              = CM(FIND),                 /* pf_shape */ \
    [FLD_handoff]         = CM(ASSIGN),               /* pf_shape */ \
    [FLD_reverse]         = CM(NO),                   /* pf_shape: the scan is forward */ \
    [FLD_preds]           = MF_ANY,                   /* not read: memfn.h reads preds/npred on \
                                                         ALL_PRESENT and DENSE only, as ofsskip */ \
    [FLD_ret_pred]        = MF_ANY,                   /* not read (ALL_PRESENT's), as ofsskip */ \
    [FLD_guard_by_caller] = CM(NO),                   /* pf_shape */ \
    [FLD_span_hi]         = MF_ANY,                   /* not read: a proven fact the text needs not */ \
    [FLD_denies]          = CM(NONE) | CM(RUN_OVERLAP), /* not read: no run is rendered */ \
    [FLD_fn_ref]          = MF_ANY,                   /* not read: a STMT site has no name */ \
    [FLD_s]               = CM(IDENT),                /* pasted raw in `%s + %s`, `%s[...]`, \
                                                         `q - %s` */ \
    [FLD_n]               = CM(IDENT),                /* pasted raw in `%s - %s`, `< %s` */ \
    [FLD_lo]              = CM(IDENT),                /* pasted raw, as n; `%s++` on the walk */ \
    [FLD_result]          = MF_ANY,                   /* an lvalue at a statement's start */ \
    [FLD_result_decl]     = 0,                        /* no declaration is written: a stated \
                                                         one declines (R2) */ \
    [FLD_step]            = MF_ANY,                   /* not read (ADVANCE's) */ \
    [FLD_more]            = MF_ANY,                   /* not read (ADVANCE's) */ \
    [FLD_peek]            = MF_ANY,                   /* not read (ADVANCE's) */ \
    [FLD_cursor]          = MF_ANY,                   /* not read (ADVANCE's) */ \
    [FLD_count]           = MF_ANY,                   /* not read (ADVANCE's) */ \
    [FLD_count_start]     = MF_ANY,                   /* not read (ADVANCE's) */ \
    [FLD_count_by_caller] = MF_ANY,                   /* not read (ADVANCE's; 0 off ADVANCE, site_check) */ \
    [FLD_stride]          = MF_ANY,                   /* not read (ADVANCE's; unstated off ADVANCE) */ \
    [FLD_on_cand]         = MF_ANY,                   /* not read (ON_CAND's) */ \
    [FLD_on_cand_reach]   = MF_ANY,                   /* not read (ON_CAND's) */ \
    [FLD_member]          = MF_ANY,                   /* not read: a memchr reads the set's one \
                                                         bit, a walk pcrec's table (rule 7) */ \
    [FLD_fn_name]         = MF_ANY,                   /* not read: no function is defined */ \
    [FLD_note]            = 0,                        /* never called: a stated writer would \
                                                         lose its comment, so it declines (R2) */ \
    [FLD_note_tag]        = MF_ANY,                   /* not read */ \
    [FLD_indent]          = MF_ANY,                   /* pcrec's prefix, as given */ \
    [FLD_comment_tier]    = MF_ANY,                   /* not read: no comment is written */ \
    MF_SERVES_WINDOW_TODAY \
    [FLD_policy]          = MF_ANY,                   /* scalar: right under every policy (R4e' batch 1) */ \
    [FLD_target]          = MF_ANY,                   /* scalar: right at every target (unit U2) */

static const gate_use pf_memchr_uses[] = {
    /* pf_memchr_use pastes s, n, lo, result; runs on_miss on a NULL hit */
    { CM(STMT), CM(ASSIGN), MF_PH_USE,
      FM(s) | FM(n) | FM(lo) | FM(result) | FM(on_miss), GATE_ALWAYS },
};

static const gate_use pf_memchr_bounded_uses[] = {
    /* pf_memchr_use pastes s, n, lo, result and the miss after `: ` */
    { CM(STMT), CM(ASSIGN), MF_PH_DEFINE | MF_PH_USE, FM(miss), GATE_ALWAYS },
    { CM(STMT), CM(ASSIGN), MF_PH_USE, FM(s) | FM(n) | FM(lo) | FM(result), GATE_ALWAYS },
};

static const gate_use pf_walk_uses[] = {
    /* walk_applies reads lo, result, miss and table_name at define;
       pf_walk_use pastes s, n, lo and the table's name */
    { CM(STMT), CM(ASSIGN), MF_PH_DEFINE | MF_PH_USE,
      FM(lo) | FM(result) | FM(miss) | FM(table_name), GATE_ALWAYS },
    { CM(STMT), CM(ASSIGN), MF_PH_USE, FM(s) | FM(n), GATE_ALWAYS },
};

static const gate_contract pf_memchr_ct = {
    "arms", "pf_memchr", pf_memchr_uses,
    sizeof pf_memchr_uses / sizeof pf_memchr_uses[0], {
    PF_SERVES
    PF_AT_ZERO
    [FLD_empty]           = CM(E_EXCLUDED) | CM(E_MISS), /* pf_memchr_applies: pcrec's `lo >= n`
                                                         guard precedes the site, or (B2,
                                                         KW-3) pf_memchr_use writes it */
    [FLD_end_back]        = CM(ZERO),                 /* pf_memchr_applies */
    [FLD_on_miss_leaves]  = CM(YES),                  /* the miss_leaves column: nothing after
                                                         the NULL test may run on a miss */
    [FLD_table_ref]       = CM(NONE) | CM(REF),       /* memchr_shape: the one bit is read; an
                                                         offered table is not (PR-1) */
    [FLD_table_name]      = MF_ANY,                   /* not read */
    [FLD_miss]            = MF_ANY,                   /* not read: a miss runs on_miss, which
                                                         leaves; no value is stored */
    [FLD_on_miss]         = CM(JUMP) | CM(BRACED),    /* pf_memchr_use: `if (!q) %s`, the if's
                                                         one statement, unbraced */
}};

static const gate_contract pf_memchr_bounded_ct = {
    "arms", "pf_memchr_bounded", pf_memchr_bounded_uses,
    sizeof pf_memchr_bounded_uses / sizeof pf_memchr_bounded_uses[0], {
    PF_SERVES
    PF_AT_ZERO
    [FLD_empty]           = CM(E_EXCLUDED) | CM(E_NOP), /* pf_memchr_bounded_applies: pcrec's
                                                         `lo + 1 < n` block encloses the
                                                         site, or (B2, KW-3) pf_memchr_use
                                                         writes it */
    [FLD_end_back]        = CM(ONE),                  /* pf_memchr_bounded_applies */
    [FLD_moved]           = CM(OTHER),                /* moved_close; one_stmt holds it to one
                                                         statement (B2, PR-2) */
    [FLD_on_miss_leaves]  = CM(NO),                   /* no on_miss is run. KEPT as a decline
                                                         although moot: it is the DEFINE-time
                                                         witness of an on_miss the use will
                                                         state (on_miss itself is use-only), so
                                                         a leaving ASSIGN goes to the generic
                                                         row at mf_define instead of being
                                                         refused at mf_use (r4gfix) */
    [FLD_table_ref]       = CM(NONE) | CM(REF),       /* memchr_shape; an offered table is not
                                                         read (PR-1) */
    [FLD_table_name]      = MF_ANY,                   /* not read */
    [FLD_miss]            = CM(OTHER),                /* stored after `: `; miss_is_end holds it
                                                         to `n - 1` exactly (not MISS_N: `n` is
                                                         not this range's end) */
    [FLD_on_miss]         = 0,                        /* never run: a stated one declines (R2) */
}};

static const gate_contract pf_walk_ct = {
    "arms", "pf_walk", pf_walk_uses,
    sizeof pf_walk_uses / sizeof pf_walk_uses[0], {
    PF_SERVES
    PF_AT_ZERO
    [FLD_empty]           = CM(E_NOP) | CM(E_MISS),   /* pf_walk_applies: the loop test fails
                                                         first (NOP); or (B2, KW-3) the kit's
                                                         `lo >= n` test after it runs on_miss */
    [FLD_end_back]        = CM(ZERO),                 /* pf_walk_applies */
    [FLD_on_miss_leaves]  = CM(NO) | CM(YES),         /* pf_walk_applies pairs them: NO with a
                                                         NOP empty (no on_miss is run: the
                                                         DEFINE-time witness r4gfix kept, so a
                                                         leaving ASSIGN under NOP goes to the
                                                         generic row), YES with MISS (the
                                                         post-test runs it and leaves) */
    [FLD_table_ref]       = CM(REF),                  /* walk_applies: pcrec's table is read */
    [FLD_table_name]      = MF_ANY,                   /* pf_walk_use: any name, as given */
    [FLD_miss]            = CM(MISS_N),               /* a miss leaves the cursor at n */
    [FLD_on_miss]         = CM(JUMP) | CM(BRACED),    /* pf_walk_use: `if (lo >= n) %s`, under
                                                         MISS only (pf_use_ok requires it
                                                         there) */
}};

static const gate_contract pf_walk_bounded_ct = {
    "arms", "pf_walk_bounded", pf_walk_uses,
    sizeof pf_walk_uses / sizeof pf_walk_uses[0], {
    PF_SERVES
    PF_AT_ZERO
    [FLD_empty]           = CM(E_NOP),                /* pf_walk_bounded_applies */
    [FLD_end_back]        = CM(ONE),                  /* pf_walk_bounded_applies */
    [FLD_moved]           = CM(OTHER),                /* moved_close; one_stmt holds it to one
                                                         statement (B2, PR-2) */
    [FLD_on_miss_leaves]  = CM(NO),                   /* no on_miss is run. KEPT as a decline
                                                         although moot: it is the DEFINE-time
                                                         witness of an on_miss the use will
                                                         state (on_miss itself is use-only), so
                                                         a leaving ASSIGN goes to the generic
                                                         row at mf_define instead of being
                                                         refused at mf_use (r4gfix) */
    [FLD_table_ref]       = CM(REF),                  /* walk_applies */
    [FLD_table_name]      = MF_ANY,                   /* pf_walk_use */
    [FLD_miss]            = CM(OTHER),                /* a miss leaves the cursor at n - 1;
                                                         miss_is_end holds the text to it */
    [FLD_on_miss]         = 0,                        /* never run */
}};

static const gate_use pf_memchr_back_uses[] = {
    /* pf_memchr_back_applies reads lo and floor at define (floor_is_lo);
       pf_memchr_use pastes s, n, lo, result, runs on_miss on a NULL hit and
       pf_use_ok re-reads floor against lo */
    { CM(STMT), CM(ASSIGN), MF_PH_DEFINE | MF_PH_USE, FM(lo) | FM(floor), GATE_ALWAYS },
    { CM(STMT), CM(ASSIGN), MF_PH_USE,
      FM(s) | FM(n) | FM(result) | FM(on_miss), GATE_ALWAYS },
};

static const gate_contract pf_memchr_back_ct = {
    "arms", "pf_memchr_back", pf_memchr_back_uses,
    sizeof pf_memchr_back_uses / sizeof pf_memchr_back_uses[0], {
    PF_SERVES
    [FLD_pred]            = CM(BACK),                 /* pf_memchr_back_applies: its one term
                                                         at -1 (pf_shape_at) */
    [FLD_floor]           = CM(ZERO) | CM(OTHER),     /* stated; floor_is_lo holds it to lo's
                                                         text (a class cannot say "lo") */
    [FLD_empty]           = CM(E_AT_N),               /* Q-R7-2: lo == n over a non-NULL
                                                         subject, where the zero-length memchr
                                                         misses; EXCLUDED is NOT served: on a
                                                         read-bounded range (Q-R7-1) it proves
                                                         lo <= n only, so s may be NULL at n 0 */
    [FLD_end_back]        = CM(ZERO),                 /* pf_memchr_back_applies: c reaches n */
    [FLD_on_miss_leaves]  = CM(YES),                  /* the miss_leaves column, as pf_memchr */
    [FLD_table_ref]       = CM(NONE),                 /* the one bit is read */
    [FLD_table_name]      = MF_ANY,                   /* not read */
    [FLD_miss]            = MF_ANY,                   /* not read: a miss runs on_miss, which
                                                         leaves; no value is stored */
    [FLD_on_miss]         = CM(JUMP) | CM(BRACED) | CM(LOOP_EXIT),
                                                      /* `if (!q) %s`: the text opens no loop
                                                         or switch around it, so `break;`
                                                         leaves pcrec's loop (Q-R7-3) */
}};

#undef PF_AT_ZERO
#undef PF_SERVES

/* Every row tests its site's one term (pf_shape: REQUIRED): ARM_TESTS_EVERY. */
const arm pf_memchr_arm = {
    "pf_memchr", 1, pf_memchr_applies, pf_define, pf_memchr_use, &pf_memchr_ct, NULL,
    0, MF_INC_STRING_H, 1, ARM_TESTS_EVERY,
};

const arm pf_memchr_bounded_arm = {
    "pf_memchr", 0, pf_memchr_bounded_applies, pf_define, pf_memchr_use,
    &pf_memchr_bounded_ct, NULL, 0, MF_INC_STRING_H, 1, ARM_TESTS_EVERY,
};

const arm pf_walk_arm = {
    "pf_walk", 0, pf_walk_applies, pf_walk_define, pf_walk_use, &pf_walk_ct, NULL, 1, 0, 0,
    ARM_TESTS_EVERY,
};

const arm pf_memchr_back_arm = {
    "pf_memchr", 1, pf_memchr_back_applies, pf_define, pf_memchr_use,
    &pf_memchr_back_ct, NULL, 0, MF_INC_STRING_H, 1, ARM_TESTS_EVERY,
};

const arm pf_walk_bounded_arm = {
    "pf_walk", 0, pf_walk_bounded_applies, pf_walk_define, pf_walk_use,
    &pf_walk_bounded_ct, NULL, 1, 0, 0, ARM_TESTS_EVERY,
};
