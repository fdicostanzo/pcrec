/* SPDX-License-Identifier: 0BSD
 * Provenance: pcrec 691a8b7c (relicensed 0BSD by its author, D145 addendum 1):
 *   src/gen/emit_dfa.c (ofs_test_emit_fn, ofs_test_emit_pair,
 *   ofsk_emit_verify, ofsk_emit_params, pf_block_ofs's comment), transcribed
 *   (memfn/PROVENANCE.md).
 *
 * memfn/src/ofsskip.c — THE OFFSET-SKIP FUNCTION, a scalar arm born at R4c
 * (integration.md §15.1, §16): a file-scope `static inline size_t` that
 * returns the first position >= `pos` at which every term of one predicate
 * holds, or `n`. Two sites render through it: the offset-skip site itself
 * (`ofsskip_arm`, FIND / FUNC / RETURN, pcrec's prefilter block) and the
 * pre-check composite's FUNC parts (precheck.c). Since R4e'.0b (D155 item
 * 6) the work is the helper `<fn>__body` and the function itself is its
 * SELECTOR, whose whole body is one call (see THE SEAM below).
 *
 * THE FORM. One `memchr` stream on the scanned term (`plan_hint`, and
 * `plan_pos` inside a RUN term), then at each hit the other terms in array
 * order, a failed candidate resuming one position later. A RUN term whose
 * scanned position is a two-member cube takes the PAIR leapfrog instead:
 * one `memchr` stream per member, the nearer hit taken. Which term is
 * scanned and the verify order are PCREC'S STATED facts (`plan_hint`,
 * `plan_pos`, the term array): no kit decider picks either, so ofsskip's
 * legacy plan is no member of the window family's Table C (span_pick.md U10).
 *
 * THE RETURNED POSITION IS THE CONTRACT, not only its comparison with `n`
 * (pcrec's litscan_k82h.md §1.1a): the leftmost position >= `pos` at which
 * every term holds. pcrec's handoff reads it as a scan start, so an arm that
 * returned "some occurrence" would be a correct discard gate and a wrong
 * handoff gate. The pair arm keeps it by taking the LESSER hit, each stream
 * searched only as far as the other's frontier needs (THE PAIR LEAPFROG
 * below), so a byte that is absent or far costs a call no more than about
 * twice the distance to its answer, and a find-all stays linear.
 *
 * EVERY SEARCH IS INSIDE THE GUARDED LOOP: `pos + maxk < n`, maxk the
 * largest byte any term reads, makes every `memchr` length at least 1 and
 * every pointer inside the subject, so no `memchr(NULL, c, 0)` is ever
 * formed on an empty subject. A stream is re-searched iff its hit lies below
 * `pos + k`: after a failed verify `pos = cand + 1`, and a bound of `< pos`
 * would keep the hit that produced `cand` and never advance.
 *
 * The function's parameters and locals are the arm's own names (`subject`,
 * `n`, `pos`, `cand`, `q`; the pair arm's `ha`, `hb`, `fresh`): its scope is
 * its own, so the definition takes no subject or bound hook. The call passes
 * the caller's `s`, `n` and `lo`. The run compare is the kit's own (runcmp.c,
 * since M1b) and a multi-byte set's table is pcrec's (`table_name`, rule 7).
 *
 * The function's miss is its `n` and it reads nothing below 0 (a stated
 * landmark context, R-55 LC-1b, reads below `pos`, down to 0) and nothing
 * at or past `n`; it serves no stated floor (§14.7), so the arm serves only a site whose `miss` is STATED as `n` (MF_MISS_N, or
 * the `n` hook's own text) and that states no `floor` (K96: lane m1bfix's G2
 * sites, a `((size_t)-1)` miss and a floor above `lo`). Since N3 that is the
 * row contract's, at the end of this file, and the gate's, not this file's
 * code: the define walk DECLINES the row for any other `miss` (an unstated
 * one included, R1) or a stated `floor` (R2), so the site is the generic
 * row's; a call whose hooks do so is REFUSED by `mf_use`'s re-check, naming
 * the field. The ad hoc tests that did both before N3 are deleted.
 */
#include <stdarg.h>
#include <stdio.h>
#include <string.h>

#include "kit.h"


/* The mask byte of RUN term `t` at position `j` (0xFF where exact). */
static int run_mask_at(const mf_term *t, int j)
{
    return t->mask ? t->mask[j] : 0xFF;
}

/* The largest offset from the candidate any term of `p` reads: the loop
 * guard's `maxk`. */
static int max_reach(const mf_pred *p)
{
    int maxk = 0;
    for (unsigned i = 0; i < p->nterm; i++) {
        const mf_term *t = &p->term[i];
        int last = t->offset + (t->kind == MF_T_RUN ? (int)t->run_len : 1) - 1;
        if (last > maxk) maxk = last;
    }
    return maxk;
}

/* Is term `i` the scanned term that is NOT re-verified at the candidate (a
 * SET: the scan proved it)? A scanned RUN term is compared whole. */
static int scan_only(const mf_pred *p, unsigned i)
{
    return i == p->plan_hint && p->term[i].kind == MF_T_SET;
}

/* The function reads nothing below 0 (a landmark context, R-55 LC-1b, reads
 * below `pos`) and nothing at or past `n`; it serves no stated `floor`
 * (§14.7): the row contracts of its two customers say so
 * (ofsskip's, precheck's), and the gate declines such a site before this
 * predicate is asked (N3). pcrec states none at OFS/PRE. `derived` (kit.h):
 * the derived run part's SCOPED admissions, a tableless multi-member SET
 * term (the kit's own set test) and no scan (fn-every-pos), part_d.md §2.1;
 * every other caller passes 0 and keeps the refusals. */
int ofs_fn_applies(const mf_pred *p, const mf_hooks *def, int derived)
{
    int scanless = derived && p->plan_hint == MF_NO_PRED;
    if (!def || p->nterm == 0 || p->nterm > MF_MAX_TERM ||
        (p->plan_hint >= p->nterm && !scanless))
        return 0;
    int runs = 0, checked = 0;
    for (unsigned i = 0; i < p->nterm; i++) {
        const mf_term *t = &p->term[i];
        if (t->offset < 0) return 0;
        if (t->kind == MF_T_RUN) {
            if (!run_cmp_sat(t)) return 0;
            runs++;
        } else {
            int c = kit_pos_count(t->set);
            if (c == 0 || (c > 1 && !(derived && !t->table_ref) &&
                           (!t->table_ref || !def->table_name)))
                return 0;
        }
        if (!scan_only(p, i)) checked++;
    }
    if (scanless) return runs <= 1 && checked > 0;
    const mf_term *sc = &p->term[p->plan_hint];
    if (sc->kind == MF_T_SET && kit_pos_count(sc->set) != 1) return 0;
    if (sc->kind == MF_T_RUN) {
        if (p->plan_pos >= sc->run_len) return 0;
        int m = run_mask_at(sc, p->plan_pos);
        /* exact, or a two-member cube (its run byte is the lower member: the
           loop above refused every term failing `run_cmp_sat`, the normal
           form's one spelling) */
        if (m != 0xFF && __builtin_popcount(~m & 0xFF) != 1)
            return 0;
    }
    return runs <= 1 && checked > 0;
}

void ofs_fn_scan(const mf_pred *p, int *k, int *a, int *b)
{
    if (p->plan_hint == MF_NO_PRED) {   /* no scan: fn-every-pos's fact */
        *k = *a = *b = -1;
        return;
    }
    const mf_term *sc = &p->term[p->plan_hint];
    if (sc->kind == MF_T_SET) {
        *k = sc->offset;
        *a = kit_pos_first(sc->set);
        *b = -1;
        return;
    }
    int m = run_mask_at(sc, p->plan_pos);
    *k = sc->offset + p->plan_pos;
    *a = sc->run[p->plan_pos];
    *b = m != 0xFF ? (*a | (~m & 0xFF)) : -1;
}

/* The table pcrec names for multi-byte SET term `t`, or NULL after
 * recording why. */
static const char *table_of(mf_art *art, const mf_hooks *h, const mf_term *t)
{
    const char *tbl = h && h->table_name ? h->table_name(h->u, t->table_ref) : NULL;
    if (!tbl || !*tbl)
        kit_fail(art, "ofsskip: no table name for table_ref %u", t->table_ref);
    return tbl;
}

/* The tables the function takes, in the verify chain's order: `, const
 * unsigned char *<table>` in the definition, `, <table>` in a call. A
 * tableless multi-member SET term (`table_ref` 0, the derived run part's)
 * takes none: it is the kit's own set test. */
static int table_params(mf_art *art, const mf_hooks *h, const mf_pred *p,
                        int decl, mf_sink *o)
{
    for (unsigned i = 0; i < p->nterm; i++) {
        const mf_term *t = &p->term[i];
        if (scan_only(p, i) || t->kind != MF_T_SET || kit_pos_count(t->set) <= 1 ||
            !t->table_ref)
            continue;
        const char *tbl = table_of(art, h, t);
        if (!tbl) return -1;
        kit_out(o, ", %s%s", decl ? "const unsigned char *" : "", tbl);
    }
    return 0;
}

/* `<subj>[<cand> + d]` (wf_at's index spelling) into the temporary `idx`:
 * the chain's ONE spelling of the byte a SET term reads. 0, or -1 after
 * kit_fail. */
static int set_index(mf_art *art, kb *idx, const char *subj, const char *cand, int32_t d)
{
    kb_init(idx, art->a);
    kb_printf(idx, "%s[", subj);
    wf_at(idx, cand, d);
    kb_puts(idx, "]");
    return idx->oom || !idx->p ? kit_fail(art, "ofsskip: out of memory") : 0;
}

/* The chain's test that the byte at `cand` + d is in the TABLELESS set
 * `set` (landctx_design.md rev 3.1 "The readers raised"): a compare for one
 * member, else the kit's own membership test (kit_set_test), put to `o`.
 * verify_chain's own chooser, extracted; the context chain (R-55 LC-1b)
 * joins it. 0, or -1 after kit_fail. */
static int set_at(mf_art *art, mf_sink *o, const char *subj, const char *cand, int32_t d,
                  const uint8_t *set)
{
    kb idx, test;
    if (set_index(art, &idx, subj, cand, d)) return -1;
    if (kit_pos_count(set) == 1) {
        kit_out(o, "%s == %d", idx.p, kit_pos_first(set));
        return 0;
    }
    kb_init(&test, art->a);
    kit_set_test(&test, set, idx.p);
    if (test.oom || !test.p) return kit_fail(art, "ofsskip: out of memory");
    o->puts(o->u, test.p);
    return 0;
}

/* kit.h: THE CONTEXT CHAIN. The bound first, so no read below 0 happens
 * where it fails (`&&` short-circuits): every context position is CORE and
 * contiguous from -w, so `cand >= w` is the whole lower bound (THE BOUND'S
 * HOMES: kit_back_bound's form, no floor). */
int kit_ctx_chain(mf_art *art, mf_sink *o, const char *subj, const char *cand,
                  const kit_ctx *ctx)
{
    kb bnd;
    kb_init(&bnd, art->a);
    kit_back_bound(&bnd, cand, ctx->w, NULL);
    if (bnd.oom || !bnd.p) return kit_fail(art, "ofsskip: out of memory");
    o->puts(o->u, bnd.p);
    for (unsigned d = ctx->w; d >= 1; d--) {
        o->puts(o->u, " && ");
        if (set_at(art, o, subj, cand, -(int32_t)d, ctx->set[ctx->w - d])) return -1;
    }
    return 0;
}

/* The `if (...)` a candidate must pass: every term but the scanned SET, in
 * the predicate's order (pcrec sends them ascending by offset, so a reader
 * of the artifact sees the pattern's own order). A singleton set is a byte
 * compare, a wider one a probe of pcrec's table (or, with no table, the
 * kit's own exact membership test, kit_set_test: the derived run part's
 * wide positions, part_d.md §3.3), a run the kit's run compare (runcmp.c)
 * at the term's offset from the candidate. */
static int verify_chain(mf_art *art, const mf_hooks *h, const fn_in *x,
                        mf_sink *o)
{
    const mf_pred *p = x->lv.p;
    int first = 1;
    for (unsigned i = 0; i < p->nterm; i++) {
        const mf_term *t = &p->term[i];
        if (scan_only(p, i)) continue;
        o->puts(o->u, first ? "" : " &&\n            ");
        first = 0;
        if (t->kind == MF_T_RUN) {
            if (run_cmp_render(art, t, "subject + cand", t->offset, o))
                return -1;
        } else if (kit_pos_count(t->set) == 1 || !t->table_ref) {
            if (set_at(art, o, "subject", "cand", t->offset, t->set)) return -1;
        } else {
            const char *tbl = table_of(art, h, t);
            kb idx;
            if (!tbl || set_index(art, &idx, "subject", "cand", t->offset)) return -1;
            kit_out(o, "%s[%s]", tbl, idx.p);
        }
    }
    if (first) return kit_fail(art, "ofsskip: an empty verify chain");
    /* R-55 LC-1b: under PC1 (the decide half set `ctx`) the landmark's
       context, after the candidate's own chain */
    if (x->ctx) {
        o->puts(o->u, " && (");
        if (kit_ctx_chain(art, o, "subject", "cand", x->ctx)) return -1;
        o->puts(o->u, ")");
    }
    return 0;
}

/* kit.h: the chain for a row of another file (vrun.c's one-member finder). */
int ofs_verify_chain(mf_art *art, const mf_hooks *h, const fn_in *x, mf_sink *o)
{
    return verify_chain(art, h, x, o);
}

/* ---- THE FUNCTION'S BODY, a selected row table: fn_rows[] -----------------
 *
 * integration.md §R4.9.2.1, step R4e'.0 (the seam): the function's text is
 * ONE first-match table, `fn_rows[]`, walked by the kit's shared walk
 * (kit_walk) over the calling site, its define hooks and the predicate. Each
 * row has a SLOT, the question it answers:
 *   BODY    which scalar loop is the function's body, by three DISJOINT
 *           facts of the scan (ofs_fn_scan), so the rows' order moves no
 *           pick (part_d.md §2.1 [r2pd P2, P9]): `fn-every-pos` (no scan is
 *           stated: every candidate position runs the verify chain, the
 *           derived run part's scan-less REQUIRED run), `fn-pair` (the
 *           scanned position is a two-member cube: the PAIR leapfrog) and
 *           `fn-memchr` (the scanned position is one byte: one `memchr`
 *           stream). A BODY no row holds is the walk's error;
 *   PREFIX  which per-level helper DEFINITIONS sit at file scope
 *           beside the body (D155). BORN EMPTY: an empty slot renders zero
 *           bytes, and SIMD rows arrive as its rows (batch 1).
 * BODY is asked first, so the floor is known before any PREFIX row is asked,
 * and the PREFIX walk is handed the chosen BODY row and its helper's name.
 * Neither row calls, wraps or splices the other: the seam (ofs_fn_define)
 * owns the order, and each row writes only its own slot. Both BODY rows are
 * scalar and move no byte, so neither has an options.def deny. */

enum { FN_BODY, FN_PREFIX };

/* The walk's input is kit.h's `fn_in` (shared with the PREFIX rows' file,
 * vrun.c). One row: its slot, its predicate over the input and the text it
 * writes (BODY rows), or its declaration (PREFIX rows: the SIMD rows, whose
 * predicate is prefix_holds over the declaration and whose text the seam
 * frames, R4e' batch 1); and its contract. */
typedef struct fn_row {
    int slot;
    int (*holds)(const fn_in *x);
    int (*render)(mf_art *art, const mf_hooks *h, const fn_in *x, mf_sink *o);
    const gate_contract *ct;    /* a BODY row's; NULL on a PREFIX row, whose
                                   contract is its decl's (formlevels.def) */
    const mf_formdecl *decl;
    fd_form pick;       /* a BODY row's search pick (the fact the window
                           family's reply reads, unit 3.0b); FF_UNSTATED on
                           a PREFIX row */
    int checks_cand;    /* 1: a scalar BODY row whose returned candidate is
                           its own checked scan's, so a landmark context may
                           follow it (the `pc` table's rule P4, R-55 LC-1b:
                           fn_body_checks); 0: fn-mfind and every PREFIX row,
                           whose text checks nothing of it */
} fn_row;

/* THE PAIR LEAPFROG (kit.h's ofs_pair). Each stream keeps a FRONTIER, an
 * offset (never a pointer, so nothing NULL is compared relationally) below
 * which, from `at`, its byte does not occur; the frontier is a hit where the
 * byte there is the stream's. The lower frontier is searched next, a
 * frontier below `at` first raised to it, until the lower one is a hit: then
 * it is the leftmost of the two bytes at or past `at`.
 *
 * WHY BOUNDED LOOK-AHEADS: a search call starts with no frontier, so a
 * stream searched to `n` on every call costs O(n) per call when its byte is
 * absent or far, and a find-all O(n x matches). Each `memchr` here reads at most the stream's width, which
 * doubles only when a look-ahead comes up empty; a stream is searched only
 * while its frontier is the lower, so it never reads more than about twice
 * the distance from the call's start to its answer, plus the first width.
 * One `memchr` per look-ahead, so a near byte costs one call, as before.
 *
 * PAIR_LOOKAHEAD, the first width in bytes: MEASURED by instruction count
 * only (docs/dev/lanes/s3_report.md Part 11: 32, 64, 128, 256 and 512, a
 * find-all over the review's adversarial repros and a real text, Linux dev
 * box, gcc 15.2 -O2): 128 is within 1% of the best on every row; its TIME
 * is an UNMEASURED DEFAULT (instructions under-count memchr's call cost). */
enum { PAIR_LOOKAHEAD = 128 };

/* The streams' declaration, each width at PAIR_LOOKAHEAD (kit.h). */
void ofs_pair_decl(kb *o, const ofs_pair *t)
{
    kb_printf(o, "size_t %s = 0, %s = 0, %s = %d, %s = %d;", t->ha, t->hb, t->wa,
              PAIR_LOOKAHEAD, t->wb, PAIR_LOOKAHEAD);
}

/* The leapfrog's text: raise, search the lower frontier, take the candidate
 * (kit.h). */
void ofs_pair_text(kb *o, const ofs_pair *t, const int m[2], int k)
{
    const char *hit[2] = { t->ha, t->hb }, *wid[2] = { t->wa, t->wb };
    const char *I = t->ind, *J = t->in2, *L = t->nl;
    for (unsigned i = 0; i < 2; i++)
        kb_printf(o, "%sif (%s < %s) %s = %s;%s", I, hit[i], t->at, hit[i], t->at, L);
    kb_printf(o, "%sfor (;;) {%s", I, L);
    for (unsigned i = 0; i < 2; i++) {
        const char *h = hit[i], *w = wid[i], *g = hit[1 - i];
        if (i == 0) kb_printf(o, "%s%sif (%s <= %s) {%s", I, J, t->ha, t->hb, L);
        else        kb_printf(o, "%s%s} else {%s", I, J, L);
        kb_printf(o, "%s%s%ssize_t %s = %s - %s > %s ? %s + %s : %s;%s", I, J, J,
                  t->e, t->n, h, w, h, w, t->n, L);
        /* the lower frontier is below `n` unless both are (stream a only):
           then its look-ahead is empty. Every pass breaks or moves a frontier
           forward (a hit that stays the lower breaks), so the loop ends by
           construction, whatever one comparison says */
        kb_printf(o, "%s%s%sif (%s%s%s%s%s[%s] == %d) break;%s", I, J, J,
                  i ? "" : t->e, i ? "" : " == ", i ? "" : h, i ? "" : " || ",
                  t->subject, h, m[i], L);
        kb_printf(o, "%s%s%sconst void *%s = memchr(%s + %s, %d, %s - %s);%s", I, J, J,
                  t->q, t->subject, h, m[i], t->e, h, L);
        /* a hit that is still the lower frontier is the answer at once */
        kb_printf(o, "%s%s%sif (%s) { %s = (size_t)((const unsigned char *)%s - %s); "
                     "if (%s %s %s) break; } else { %s = %s; %s += %s; }%s", I, J, J,
                  t->q, h, t->q, t->subject, h, i ? "<" : "<=", g, h, t->e, w, w, L);
    }
    kb_printf(o, "%s%s}%s%s}%s", I, J, L, I, L);
    kb_printf(o, "%s%s = %s < %s ? %s : %s;%s", I, t->cand, t->ha, t->hb, t->ha, t->hb, L);
    kb_printf(o, "%sif (%s >= %s) %s;%s", I, t->cand, t->n, t->miss, L);
    if (k) kb_printf(o, "%s%s -= %d;%s", I, t->cand, k, L);
}

/* The `memchr` a scanning body writes: its header bit and its libc note (a
 * BODY row's own, so a body that writes none notes none, part_d.md §2.1
 * [r2pd P2]); an error from here on is sticky. */
static int note_memchr(mf_art *art)
{
    art->includes |= MF_INC_STRING_H;
    return mf_art_note_libc(art, "memchr");
}

/* fn-pair's body: the PAIR leapfrog (ofs_pair_text) over members `a` and
 * `b` of the cube at offset `k`, inside the function's guarded loop. */
static int pair_body(mf_art *art, const mf_hooks *h, const fn_in *x, mf_sink *o)
{
    int maxk = x->maxk, k = x->k, a = x->a, b = x->b;
    if (note_memchr(art)) return -1;
    kb at, decl, lf;
    kb_init(&at, art->a);
    kb_init(&decl, art->a);
    kb_init(&lf, art->a);
    if (k) kb_printf(&at, "pos + %d", k);
    else   kb_puts(&at, "pos");
    if (at.oom) return kit_fail(art, "ofsskip: out of memory");
    const ofs_pair t = { "subject", "n", "ha", "hb", "wa", "wb", "e", "q", "cand", at.p,
                         "return n", "        ", "    ", "\n" };
    const int m[2] = { a, b };
    kb_puts(&decl, "    ");
    ofs_pair_decl(&decl, &t);
    kb_puts(&decl, "\n");
    ofs_pair_text(&lf, &t, m, k);
    if (lf.oom || !lf.p || decl.oom) return kit_fail(art, "ofsskip: out of memory");

    o->puts(o->u, decl.p);
    kit_out(o, "    while (pos + %d < n) {\n", maxk);
    o->puts(o->u,   "        size_t cand;\n");
    o->puts(o->u, lf.p);
    kit_out(o, "        if (cand + %d >= n) return n;\n", maxk);
    o->puts(o->u,   "        if (");
    if (verify_chain(art, h, x, o)) return -1;
    o->puts(o->u,   ") return cand;\n"
                    "        pos = cand + 1;\n"
                    "    }\n"
                    "    return n;\n}\n\n");
    return 0;
}

/* fn-memchr's body: one `memchr` stream on byte `a` at offset `k`. */
static int memchr_body(mf_art *art, const mf_hooks *h, const fn_in *x, mf_sink *o)
{
    int maxk = x->maxk, k = x->k, a = x->a;
    if (note_memchr(art)) return -1;
    kit_out(o, "    while (pos + %d < n) {\n", maxk);
    o->puts(o->u,   "        size_t cand;\n");
    /* THE memchr FORM. `pos + maxk < n` above implies `pos + k < n`, so the
     * pointer is inside the subject and the length is non-zero. No `+ 0`
     * at k == 0: an unsigned `>= 0` would be a -Wtype-limits finding. */
    if (k == 0)
        kit_out(o, "        const void *q = memchr(subject + pos, %d, n - pos);\n", a);
    else
        kit_out(o, "        const void *q = memchr(subject + pos + %d, %d, n - pos - %d);\n",
                k, a, k);
    o->puts(o->u,   "        if (!q) return n;\n");
    if (k == 0)
        o->puts(o->u, "        cand = (size_t)((const unsigned char *)q - subject);\n");
    else
        kit_out(o, "        cand = (size_t)((const unsigned char *)q - subject) - %d;\n", k);
    kit_out(o, "        if (cand + %d >= n) return n;\n", maxk);
    o->puts(o->u,   "        if (");
    if (verify_chain(art, h, x, o)) return -1;
    o->puts(o->u,   ") return cand;\n");
    o->puts(o->u,   "        pos = cand + 1;\n"
                    "    }\n"
                    "    return n;\n}\n\n");
    return 0;
}

/* fn-every-pos's body (R-38 Part D, part_d.md §2.1 [r2pd P9]; D174's
 * name: "verify every candidate position", never `walk`, which is a find
 * over a TABLE): NO find; every candidate position in [pos, n - maxk) runs
 * the verify chain, every term checked. The derived run part's scan-less
 * REQUIRED run (P0's, K66's linear no-match proof); the only renderable
 * body for it, so no deny (D158). Its card is its own, UNMEASURED
 * (formhash.c `every-pos`). Writes no `memchr`, so notes none. */
static int every_pos_body(mf_art *art, const mf_hooks *h, const fn_in *x, mf_sink *o)
{
    kit_out(o, "    for (; pos + %d < n; pos++) {\n", x->maxk);
    o->puts(o->u,   "        size_t cand = pos;\n"
                    "        if (");
    if (verify_chain(art, h, x, o)) return -1;
    o->puts(o->u,   ") return cand;\n"
                    "    }\n"
                    "    return n;\n}\n\n");
    return 0;
}

/* No scan is stated (ofs_fn_scan's -1s): the derived run part's scan-less
 * predicate, which no other BODY row holds. */
static int every_pos_holds(const fn_in *x)
{
    return x->a < 0;
}

/* A scan is stated and its position is a two-member cube. */
static int pair_holds(const fn_in *x)
{
    return x->a >= 0 && x->b >= 0;
}

/* A scan is stated and its position is one byte. */
static int memchr_holds(const fn_in *x)
{
    return x->a >= 0 && x->b < 0;
}

/* fn-memchr's site on an art carrying the test-only lever `mfind` (lane
 * mfind): the inline one-member finder takes it. UNPICKED (D197): no shipped
 * compile sets the lever, so the row moves no byte and has no deny (memory
 * pcrec-flag-follows-caller-effect: a test-only lever, never a public
 * flag); no selection table picks the form. */
static int mfind_holds(const fn_in *x)
{
    return memchr_holds(x) && (x->levers & KIT_LEVER_MFIND);
}

static const gate_contract fn_every_pos_ct, fn_pair_ct, fn_memchr_ct, fn_mfind_ct;

/* A PREFIX row's predicate, walk tests 3-5 of §R4.9.2.3 over its
 * declaration (tests 1-2, the deny and the gate, are kit_walk's): REACH,
 * the site's proven span is not shorter than the row's derived reach (an
 * unbounded span passes); OVER, the chosen BODY row is one the row sits
 * over; APPLIES, the row's own shape. The define sink must offer the
 * bracket ops (a host that cannot count guarded bytes gets none). As built,
 * REACH and OVER are this predicate's first two conjuncts, not walk tests
 * of their own: they read the declaration and the chosen BODY row, which
 * only this table has; the verdict is the same PRED_FALSE. It reads the
 * walk input's level-row half alone (`mf_lvin`, fn_in's first member `lv`),
 * the input every (form, level) row's predicate is asked over. */
static int prefix_holds(const mf_formdecl *d, const void *in)
{
    const mf_lvin *x = in;
    if (!x->brackets) return 0;
    uint32_t reach = d->reach(x->site, x->p);
    if (x->site->span_hi != MF_SPAN_UNBOUNDED && x->site->span_hi < reach)
        return 0;
    int over = 0;
    for (const char *const *o = d->over; *o && !over; o++)
        over = x->body_row && strcmp(*o, x->body_row) == 0;
    return over && d->applies(in, d);
}

static const fn_row fn_rows[] = {
    { FN_BODY, every_pos_holds, every_pos_body, &fn_every_pos_ct, NULL, FF_NONE, 1 },
    { FN_BODY, pair_holds,   pair_body,   &fn_pair_ct,   NULL, FF_PAIR, 1 },
    /* the inline one-member finder (vrun.c's mfind_text, its SWAR word):
       ahead of fn-memchr, whose site it takes under the lever alone. A
       measuring instrument only (D197): unpicked, never a pick */
    { FN_BODY, mfind_holds,  mfind_body,  &fn_mfind_ct,  NULL, FF_MFIND, 0 },
    { FN_BODY, memchr_holds, memchr_body, &fn_memchr_ct, NULL, FF_LIBC, 1 },
    /* FN_PREFIX (R4e' batch 1, §R4.9.2.4): the SIMD rows, first match, the
       widest level first; a chosen row's narrower rungs are its NAMED ones */
    { FN_PREFIX, NULL, NULL, NULL, &mf_formlv[FLV_VRUN_W32], FF_UNSTATED, 0 },
    { FN_PREFIX, NULL, NULL, NULL, &mf_formlv[FLV_VRUN_W16], FF_UNSTATED, 0 },
    /* the one-member finder's levels, over fn-mfind only (their OVER), so
       disjoint from vrun's (over fn-pair): their order decides nothing. A
       measuring instrument only (D197): unpicked, never a pick */
    { FN_PREFIX, NULL, NULL, NULL, &mf_formlv[FLV_MFIND_W32], FF_UNSTATED, 0 },
    { FN_PREFIX, NULL, NULL, NULL, &mf_formlv[FLV_MFIND_W16], FF_UNSTATED, 0 },
};
#define NFN (sizeof fn_rows / sizeof fn_rows[0])

static const gate_contract *fn_ct(size_t i)
{
    return fn_rows[i].decl ? fn_rows[i].decl->ct : fn_rows[i].ct;
}

static int fn_slot(size_t i)
{
    return fn_rows[i].slot;
}

static int fn_row_holds(size_t i, const void *x)
{
    return fn_rows[i].decl ? prefix_holds(fn_rows[i].decl, x) : fn_rows[i].holds(x);
}

/* A SIMD row's options.def name: its `--memfn=no-<name>` deny (walk test 1).
 * The BODY rows move no byte and have none. */
static const char *fn_opt(size_t i)
{
    return fn_rows[i].decl ? fn_rows[i].decl->opt : NULL;
}

static const kit_table fn_table = { "fn", NFN, fn_ct, fn_slot, NULL, fn_row_holds, fn_opt };

const gate_contract *fn_row_contract(size_t i)
{
    return i < NFN ? fn_ct(i) : NULL;
}

/* kit.h. The row's own flag, found by its contract (the record's key). */
int fn_body_checks(const gate_contract *ct)
{
    for (size_t i = 0; i < NFN; i++)
        if (fn_ct(i) == ct) return fn_rows[i].slot == FN_BODY && fn_rows[i].checks_cand;
    return 0;
}

/* The row slot `slot` chooses for predicate `x` of site `handle` (the site
 * the gate reads is `x->lv.site`), NULL when none does. A BODY with no row is an
 * error (the slot has a floor); an empty PREFIX is the ordinary answer, and
 * renders nothing. */
static const fn_row *fn_select(mf_art *art, uint32_t handle, const mf_hooks *h,
                               const fn_in *x, int slot)
{
    gate_in in = { .s = x->lv.site, .h = h, .art = art };
    gate_tctx tc = { art, "fn", handle, MF_PH_DEFINE, &in, slot == FN_PREFIX, 0, 0, NULL };
    gate_verdict why = { 0, 0 };
    size_t i = kit_walk(&fn_table, slot, &in, MF_PH_DEFINE, art->denies, x, &tc, &why);
    if (i < NFN) return &fn_rows[i];
    if (slot == FN_BODY) {
        char f[200];
        gate_describe(f, sizeof f, &why, &in);
        kit_fail(art, "ofsskip: no fn row serves the function's body: %s",
                 f[0] ? f : "(no row applies; the slot lost its floor)");
    }
    return NULL;
}

/* 1 iff the function serves predicate `p` of site `site` under the define
 * hooks `h`: ofs_fn_applies, then the BODY slot's walk, asked quietly (the
 * gate reads `site`: what fn_select would decline is not served); *pick the
 * pick column of the BODY row that walk takes. */
int ofs_fn_serves(const mf_art *art, const mf_site *site, const mf_hooks *h,
                  const mf_pred *p, fd_form *pick)
{
    *pick = FF_UNSTATED;
    if (!ofs_fn_applies(p, h, 0)) return 0;
    fn_in x = { { site, p, NULL, 0 }, max_reach(p), 0, 0, 0, NULL, art->levers, NULL, NULL,
                NULL };
    ofs_fn_scan(p, &x.k, &x.a, &x.b);
    gate_in in = { .s = site, .h = h, .art = art };
    gate_tctx tc = { art, "fn", art->nsites + 1, MF_PH_DEFINE, &in, 0, 1, 0, NULL };
    gate_verdict why = { 0, 0 };
    size_t r = kit_walk(&fn_table, FN_BODY, &in, MF_PH_DEFINE, art->denies, &x, &tc, &why);
    if (r < NFN) *pick = fn_rows[r].pick;
    return r < NFN;
}

/* The PREFIX row named `name` (a declaration's rung), NFN when none. */
static size_t fn_row_named(const char *name)
{
    for (size_t i = 0; i < NFN; i++)
        if (fn_rows[i].decl && strcmp(fn_rows[i].decl->name, name) == 0) return i;
    return NFN;
}

/* kit.h: THE LADDER WALKER. */
unsigned kit_rungs(const kit_table *t, size_t top, const char *const *rungs,
                   size_t (*named)(const char *name), const gate_in *in, const gate_tctx *tc,
                   uint64_t denies, const void *x, size_t *out, unsigned max)
{
    unsigned nr = 0;
    out[nr++] = top;
    for (const char *const *r = rungs; r && *r && nr < max; r++) {
        size_t i = named(*r);
        if (i < t->n && kit_ask(t, i, in, MF_PH_DEFINE, denies, x, tc, NULL)) out[nr++] = i;
    }
    return nr;
}

/* The RENDERED rungs, top-down (§R4.9.2.3 "the ladder"): the chosen PREFIX
 * row, then each rung its declaration NAMES, re-asked walk tests 1-5 by
 * kit_ask (a rung that fails is skipped, and traced), by the kit's one
 * ladder walker. Their count. */
static unsigned fn_rungs(mf_art *art, uint32_t handle, const mf_hooks *h,
                         const fn_in *x, const fn_row *top,
                         const fn_row *rung[MF_NLEVEL])
{
    gate_in in = { .s = x->lv.site, .h = h, .art = art };
    gate_tctx tc = { art, "fn", handle, MF_PH_DEFINE, &in, 1, 0, 0, NULL };
    size_t ix[MF_NLEVEL];
    unsigned nr = kit_rungs(&fn_table, (size_t)(top - fn_rows), top->decl->rungs, fn_row_named,
                            &in, &tc, art->denies, x, ix, MF_NLEVEL);
    for (unsigned j = 0; j < nr; j++) rung[j] = &fn_rows[ix[j]];
    return nr;
}

/* `static inline size_t <name>(const unsigned char *subject, size_t n,
 * size_t pos[, tables])` and the opening brace: the one head every piece of
 * the function shares, so every call forwards the same argument list. */
static int fn_head(mf_art *art, const mf_hooks *h, const mf_pred *p,
                   const char *name, mf_sink *o)
{
    kit_out(o, "static inline size_t %s(const unsigned char *subject, size_t n, size_t pos", name);
    if (table_params(art, h, p, 1, o)) return -1;
    o->puts(o->u, ")\n{\n");
    return 0;
}

/* `    return <callee>(subject, n, pos[, tables]);`, the one call a selector
 * arm makes. */
static int fn_call_line(mf_art *art, const mf_hooks *h, const mf_pred *p,
                        const char *callee, mf_sink *o)
{
    kit_out(o, "    return %s(subject, n, pos", callee);
    if (table_params(art, h, p, 0, o)) return -1;
    o->puts(o->u, ");\n");
    return 0;
}

/* kit.h: a fall-through line for a row of another file (vrun.c). */
int ofs_fn_fall(mf_art *art, const mf_hooks *h, const mf_pred *p, const char *callee,
                mf_sink *o)
{
    return fn_call_line(art, h, p, callee, o);
}

/* kit.h: THE SELECTOR WRITER. */
int kit_selector(const char *fn, const char *body, const char *top, int level,
                 kit_sel_line head, kit_sel_line call, const void *ctx, mf_sink *o)
{
    if (head(ctx, fn, o)) return -1;
    if (top) {
        o->simd_open(o->u, level);
        if (call(ctx, top, o)) return -1;
        o->simd_close(o->u);
    } else if (call(ctx, body, o)) {
        return -1;
    }
    o->puts(o->u, "}\n\n");
    return 0;
}

/* The FUNC's line writers for kit_selector: fn_head and fn_call_line over
 * one context, the art, hooks and predicate every line of the FUNC reads. */
typedef struct {
    mf_art         *art;
    const mf_hooks *h;
    const mf_pred  *p;
} fn_sel_ctx;

static int fn_sel_head(const void *ctx, const char *name, mf_sink *o)
{
    const fn_sel_ctx *c = ctx;
    return fn_head(c->art, c->h, c->p, name, o);
}

static int fn_sel_call(const void *ctx, const char *callee, mf_sink *o)
{
    const fn_sel_ctx *c = ctx;
    return fn_call_line(c->art, c->h, c->p, callee, o);
}

/* THE FIT TEST's counting sink (kit.h ofs_fn_fits): every byte a helper's
 * render would write, never stored. `cstr` counts 4 per byte, the longest
 * C-string spelling of one byte (the octal `\ooo` memfn.h's sink contract
 * names, "as pcrec_sb_cstr does"); a comment counts 0 (cmt_open answers
 * closed: the finder writes none). */
static void fit_puts(void *u, const char *s)
{
    *(size_t *)u += strlen(s);
}

static void fit_vprintf(void *u, const char *fmt, va_list ap)
{
    int k = vsnprintf(NULL, 0, fmt, ap);
    if (k > 0) *(size_t *)u += (size_t)k;
}

static void fit_cstr(void *u, const uint8_t *bytes, size_t len)
{
    (void)bytes;
    *(size_t *)u += 4 * len;
}

static int fit_cmt_open(void *u, int tier)
{
    (void)u;
    (void)tier;
    return 0;
}

/* kit.h: THE FIT TEST's counting core, and FUNC's fit test (its caller
 * here). The helper's longest name is `<fn>__body`'s (a level
 * stamp is shorter: levels.def `w16`/`w32`), so the head, the fall-through
 * and the selector's call line are counted at x->body_fn. */
int kit_fits(mf_art *art, uint32_t gmax, kit_lvl_text text, void *ctx)
{
    size_t n = 0;
    mf_sink c = { .u = &n, .puts = fit_puts, .vprintf = fit_vprintf,
                  .cmt_open = fit_cmt_open, .cstr = fit_cstr };
    long long words = art->words;
    int rc = text(ctx, &c);
    art->words = words;
    return !rc && n + 1 <= gmax;   /* + the blank line after the helper */
}

/* The FUNC helper's counted text: its head, the row's body and the
 * selector's call line, at x->body_fn. */
typedef struct { const fn_in *x; const mf_formdecl *d; } fn_fit_ctx;
static int fn_fit_text(void *ctx, mf_sink *o)
{
    const fn_fit_ctx *f = ctx;
    const fn_in *x = f->x;
    return fn_head(x->art, x->h, x->lv.p, x->body_fn, o) ||
           f->d->render(x->art, x->h, x, f->d, x->body_fn, o) ||
           fn_call_line(x->art, x->h, x->lv.p, x->body_fn, o) ? -1 : 0;
}

int ofs_fn_fits(const fn_in *x, const mf_formdecl *d)
{
    if (!x->art || !x->h || !x->body_fn) return 0;
    fn_fit_ctx f = { x, d };
    return kit_fits(x->art, d->guarded_max, fn_fit_text, &f);
}

/* `<fn>__<level stamp>`, a rung's helper name ([D155]; levels.def's token). */
static const char *fn_level_name(mf_art *art, const char *fn, const fn_row *r)
{
    kb b;
    kb_init(&b, art->a);
    kb_printf(&b, "%s__%s", fn, kit_level(r->decl->level)->stamp);
    if (b.oom) { kit_fail(art, "ofsskip: out of memory"); return NULL; }
    return b.p;
}

typedef struct { mf_art *art; const mf_hooks *h; const fn_in *x; const fn_row *r;
                 const char *name, *fall; } fn_blk_ctx;
/* The rung's text inside kit_level_block: the helper's head, then the row's body. */
static int fn_blk_text(void *ctx, mf_sink *o)
{
    const fn_blk_ctx *c = ctx;
    return fn_head(c->art, c->h, c->x->lv.p, c->name, o) ||
           c->r->decl->render(c->art, c->h, c->x, c->r->decl, c->fall, o) ? -1 : 0;
}

/* One rung's BLOCK (§R4.9.2.5 piece 2), bracketed whole by the sink's
 * simd_open/simd_close (§R4.9.2.4) through kit_level_block: the helper's
 * head (the function's own, renamed), the row's body (its entry test falls
 * to `fall`) and a blank line.
 * The level's header is a FACT, its bit on the art's mf_includes, which the
 * host writes at file scope ahead of the region (review 2026-11-08 r5 X-1),
 * never text here. No CPU `#if` (unit U2): the rung is rendered only where
 * the art's target admits its level, and the host's region around the part
 * supplies the ISA. */
static int fn_level_block(mf_art *art, const mf_hooks *h, const fn_in *x,
                          const fn_row *r, const char *name, const char *fall,
                          mf_sink *o)
{
    fn_blk_ctx c = { art, h, x, r, name, fall };
    return kit_level_block(o, &art->includes, r->decl->level, fn_blk_text, &c);
}

/* THE SELECTOR, the function `fn` itself (D155 addendum 1), written by the
 * kit-wide selector writer (kit_selector, block_span.md §5) with the FUNC's
 * own head and call line: a function that
 * does work never contains `#if`; the selector's whole body is the choice,
 * ONE call (unit U2): with no PREFIX row rendered, the plain call to
 * `callee`, the SIMD-off FUNC byte for byte; with rungs, the call to the top
 * rung's helper, which the rungs' fall-throughs ladder down to `callee`. That
 * call line is the selector's bracketed byte range (it depends on the
 * target); the head and the brace are the SIMD-off FUNC's own. */
static int fn_selector(mf_art *art, const mf_hooks *h, const mf_pred *p,
                       const char *fn, const char *callee,
                       const fn_row *const *rung, const char *const *names,
                       unsigned nr, mf_sink *o)
{
    fn_sel_ctx c = { art, h, p };
    return kit_selector(fn, callee, nr ? names[0] : NULL, nr ? (int)rung[0]->decl->level : 0,
                        fn_sel_head, fn_sel_call, &c, o);
}

/* MEMFN_FORMS' token for the FUNC (§R4.9.2.3 "The stamp"): `<form>@<level>`
 * per RENDERED rung, top-down, `+`-joined; comma-joined in site order. */
static void fn_note_form(mf_art *art, const fn_row *const *rung, unsigned nr)
{
    unsigned lv[MF_NLEVEL];
    for (unsigned j = 0; j < nr; j++) lv[j] = rung[j]->decl->level;
    kit_note_form(&art->forms, rung[0]->decl->form, lv, nr);
}

/* THE SEAM (integration.md §R4.9.2.5, step R4e'.0b), in two halves (R-55
 * LC-0, landctx_design.md rev 3.1 "THE FUNC DEFINE'S TWO HALVES"). DECIDE:
 * the BODY walk, then the PREFIX walk (handed the BODY row and its helper's
 * name) and its rungs, into `pl`, writing no byte to `o` (it reads only
 * whether `o` offers the bracket ops; the PREFIX fit test renders into its
 * own counting sink). RENDER: the text in its fixed order, the BODY row's
 * loop as the helper `<fn>__body`, the PREFIX row's helpers, then the
 * selector `<fn>`. The helper keeps the function's head and loop byte for
 * byte, renamed; the selector forwards the same arguments. A caller may
 * write between the halves (precheck.c's run comment); the plan lives on
 * its stack and holds pointers into the art's arena only. */
int ofs_fn_decide(mf_art *art, uint32_t handle, const mf_site *site, const mf_hooks *h,
                  const mf_pred *p, const char *fn, const mf_sink *o, int ask, fn_plan *pl)
{
    fn_in *x = &pl->x;
    *x = (fn_in){ { site, p, NULL, o->simd_open && o->simd_close }, max_reach(p), 0, 0, 0,
                  NULL, art->levers, art, h, NULL };
    ofs_fn_scan(p, &x->k, &x->a, &x->b);
    /* the libc note and include are the chosen BODY row's own (note_memchr) */

    kb body_fn;
    kb_init(&body_fn, art->a);
    kb_printf(&body_fn, "%s__body", fn);
    if (body_fn.oom) return kit_fail(art, "ofsskip: out of memory");
    x->body_fn = body_fn.p;

    const fn_row *body = fn_select(art, handle, h, x, FN_BODY);
    if (!body) return -1;
    /* the define's record of its BODY row's pick (site_rec.fn_pick: the
       agreement reads it where the site's own arm is this function) */
    art->sites[handle - 1].fn_pick = (uint8_t)body->pick;
    x->lv.body_row = body->ct->row;
    art->fn_body = body->ct->row;
    pl->body = body;
    const fn_row *prefix = fn_select(art, handle, h, x, FN_PREFIX);
    pl->nr = prefix ? fn_rungs(art, handle, h, x, prefix, pl->rung) : 0;
    for (unsigned j = 0; j < pl->nr; j++)
        if (!(pl->names[j] = fn_level_name(art, fn, pl->rung[j]))) return -1;
    if (!ask) return 0;
    /* R-55 LC-1b: the `pc` ask, its last inputs now fixed (the BODY row and
       the rungs, P4), before any byte of the part is written */
    site_rec *r = &art->sites[handle - 1];
    if (kit_pc_ask(art, handle, kit_pres_landmark(&r->site, &r->cls), r->arm, body->ct,
                   pl->nr))
        return -1;
    if (r->pc.row == KIT_PC1) x->ctx = r->pc.ctx;
    /* THE RULE P4 AS A CHECKED FACT: a context reaches the chain only over a
       scalar BODY row with no rung (every level's helper returns the body's
       candidate, so a rung would check nothing). It reads this define's rung
       count and the BODY row's own flag (fn_body_checks' one home), never the
       record's copies of them */
    if (x->ctx && (pl->nr || !body->checks_cand))
        return kit_fail(art, "ofsskip: a landmark context handed to a FUNC with a rung or a "
                        "non-scalar BODY row (`pc` rule P4)");
    return 0;
}

int ofs_fn_render(mf_art *art, const mf_hooks *h, const mf_pred *p, const char *fn,
                  const fn_plan *pl, mf_sink *o)
{
    const fn_in *x = &pl->x;
    const fn_row *body = pl->body;
    const fn_row *const *rung = pl->rung;
    const char *const *names = pl->names;
    unsigned nr = pl->nr;
    if (fn_head(art, h, p, x->body_fn, o) || body->render(art, h, x, o)) return -1;
    /* the level blocks in ASCENDING order (the rungs reversed): each helper
       is defined before the one that falls through to it */
    for (unsigned j = nr; j-- > 0;)
        if (fn_level_block(art, h, x, rung[j], names[j],
                           j + 1 < nr ? names[j + 1] : x->body_fn, o))
            return -1;
    if (fn_selector(art, h, p, fn, x->body_fn, rung, names, nr, o)) return -1;
    if (nr) fn_note_form(art, rung, nr);
    return 0;
}

int ofs_fn_define(mf_art *art, uint32_t handle, const mf_hooks *h,
                  const mf_pred *p, const char *fn, mf_sink *o)
{
    return ofs_fn_define_at(art, handle, &art->sites[handle - 1].site, h, p, fn, o);
}

int ofs_fn_define_at(mf_art *art, uint32_t handle, const mf_site *site, const mf_hooks *h,
                     const mf_pred *p, const char *fn, mf_sink *o)
{
    fn_plan pl;
    return ofs_fn_decide(art, handle, site, h, p, fn, o, 0, &pl) ||
           ofs_fn_render(art, h, p, fn, &pl, o) ? -1 : 0;
}

int ofs_fn_call(mf_art *art, const mf_hooks *h, const mf_pred *p,
                const char *fn, mf_sink *o)
{
    if (!h || !h->s || !h->n || !h->lo)
        return kit_fail(art, "ofsskip: the call needs the `s`, `n` and `lo` hooks");
    kit_out(o, "%s(%s, %s, %s", fn, h->s, h->n, h->lo);
    if (table_params(art, h, p, 0, o)) return -1;
    o->puts(o->u, ")");
    return 0;
}

/* ---- the offset-skip site's own arm (FIND / FUNC / RETURN) --------------- */

/* What the function tests at offset `o`, for the legend: 0 where nothing;
 * else `*byte` is the one byte tested there or -1 for several, `*count` how
 * many, `*inrun` whether a RUN term covers it. The scanned offset first,
 * then a run, then a set: the order of pcrec's `ofs_test_at`. */
static int legend_at(const mf_pred *p, int o, int *byte, int *count, int *inrun)
{
    int k, a, b;
    ofs_fn_scan(p, &k, &a, &b);
    *inrun = 0;
    for (unsigned i = 0; i < p->nterm; i++) {
        const mf_term *t = &p->term[i];
        if (t->kind == MF_T_RUN && o >= t->offset && o < t->offset + (int)t->run_len)
            *inrun = 1;
    }
    if (o == k) {
        *byte = b >= 0 ? -1 : a;
        *count = b >= 0 ? 2 : 1;
        return 1;
    }
    for (unsigned i = 0; i < p->nterm; i++) {
        const mf_term *t = &p->term[i];
        if (t->kind == MF_T_RUN && o >= t->offset && o < t->offset + (int)t->run_len) {
            int m = run_mask_at(t, o - t->offset);
            *byte = m == 0xFF ? t->run[o - t->offset] : -1;
            *count = 1 << __builtin_popcount(~m & 0xFF);
            return 1;
        }
    }
    for (unsigned i = 0; i < p->nterm; i++) {
        const mf_term *t = &p->term[i];
        if (t->kind == MF_T_SET && t->offset == o) {
            *count = kit_pos_count(t->set);
            *byte = *count == 1 ? kit_pos_first(t->set) : -1;
            return 1;
        }
    }
    return 0;
}

/* The block's comment: which byte, or how many, every offset tests, and
 * the frozen deny literals that remove the block. */
static void legend(const mf_hooks *h, const mf_pred *p, mf_sink *o)
{
    if (!o->cmt_open || !o->cmt_open(o->u, h->comment_tier)) return;
    int maxk = max_reach(p), k, a, b, run = 0;
    ofs_fn_scan(p, &k, &a, &b);
    for (unsigned i = 0; i < p->nterm; i++) run |= p->term[i].kind == MF_T_RUN;
    o->puts(o->u,
        "---- THE OFFSET-k CANDIDATE-START SKIP ---------------------------\n"
        " * Every match of this pattern carries a byte from a known set at each\n"
        " * of these offsets FROM ITS OWN START, so a position that fails any\n"
        " * one of them cannot begin a match and the transition loop need not\n"
        " * be entered there (docs/design/offset_k_skip.md):\n"
        " *\n");
    for (int off = 0; off <= maxk; off++) {
        int byte, count, inrun;
        if (!legend_at(p, off, &byte, &count, &inrun)) continue;
        kit_out(o, " *   offset %-2d  ", off);
        if (byte >= 0) {
            o->puts(o->u, "exactly ");
            if (o->legend_byte) o->legend_byte(o->u, (uint8_t)byte);
            else kit_out(o, "%d", byte);
            kit_out(o, " (%d)", byte);
        } else {
            kit_out(o, "one of %d bytes", count);
        }
        if (off == k) o->puts(o->u, "   <- SCANNED FOR");
        if (inrun) o->puts(o->u, "   (the run, one compare)");
        o->puts(o->u, "\n");
    }
    o->puts(o->u, k < 0
        ? " *\n"
          " * No offset is scanned: every position from `pos` is tested, each\n"
          " * offset above checked on each candidate before the loop is entered.\n"
          " * Returns the first position >= `pos` that satisfies every test, or\n"
          " * `n` when there is none.\n"
        : " *\n"
        " * The scan is one pass for the offset marked above; the others are\n"
        " * checked on each candidate before the loop is entered, and a failed\n"
        " * candidate resumes the scan one position later, so no position is\n"
        " * examined twice and none is skipped. Returns the first position >=\n"
        " * `pos` that satisfies every test, or `n` when there is none.\n");
    o->puts(o->u,
        " *\n"
        " * SPEED ONLY: it refuses exactly the starts the stepped scan would\n"
        " * refuse, so no answer depends on it. Compile with -fno-offset-skip\n");
    o->puts(o->u, run
        ? " * or -fno-run-prefilter to emit the same matcher without it.\n"
        : " * to emit the same matcher without it.\n");
    if (o->cmt_close) o->cmt_close(o->u);
}

/* The site's shape. Its `miss` (stated as `n`), its `floor` (none) and its
 * name (`fn_ref` stated, `fn_name` offered) are the contract's, which the
 * gate reads before this (N3). */
static int ofsskip_applies(const mf_site *s, const mf_hooks *def)
{
    return s->form == MF_FORM_FUNC && s->op == MF_OP_FIND &&
           s->handoff == MF_H_RETURN && s->empty == MF_EMPTY_MISS &&
           s->end_back == 0 && !s->reverse && !s->guard_by_caller &&
           ofs_fn_applies(&s->pred, def, 0);
}

/* The word-load helpers the predicate's run compare needs (runcmp.c), pcrec's
 * own note if it gives one, then the comment, then the function. */
static int ofsskip_define(mf_art *art, uint32_t handle, const mf_hooks *h,
                          mf_sink *o)
{
    site_rec *r = &art->sites[handle - 1];
    if (kit_sink_ok(art, o, "ofsskip")) return -1;
    if (!h || !h->fn_name)
        return kit_fail(art, "ofsskip: a FUNC site needs the fn_name hook");
    r->fn = h->fn_name(h->u, r->site.pred.fn_ref);
    if (!r->fn || !*r->fn)
        return kit_fail(art, "ofsskip: fn_name gave no name for fn_ref %u",
                        r->site.pred.fn_ref);
    if (run_cmp_prepare(art, &r->site.pred, o)) return -1;
    if (h->note) h->note(h->u, o, 0);
    legend(h, &r->site.pred, o);
    return ofs_fn_define(art, handle, h, &r->site.pred, r->fn, o);
}

static int ofsskip_use(mf_art *art, uint32_t handle, const mf_hooks *h,
                       mf_sink *o)
{
    site_rec *r = &art->sites[handle - 1];
    if (kit_sink_ok(art, o, "ofsskip")) return -1;
    return ofs_fn_call(art, h, &r->site.pred, r->fn, o);
}

/* ---- the contract ([MEMFN-ROWCON] N1; enforced since N3) ----------------
 *
 * `uses`: the fields the text reads with no reading of its own left
 * unstated; `serves`: per field, the classes the text is right for (MF_ANY:
 * irrelevant to the text). Each cites the code above that justifies it, by
 * function (N3 replaced the line citations: deleting the ad hoc K96 tests
 * moved every line below them). Read only for some shapes, and so held by
 * the predicate rather than declared: `table_name` (a multi-byte SET term:
 * ofs_fn_applies at define, table_of at the call). The run compare's own
 * fields are its rows' (runcmp.c). */
static const gate_use ofsskip_uses[] = {
    /* ofsskip_define names the function: fn_name(fn_ref); the function's
       miss is its `n` (ofs_fn_define's `return n;`), right only for a miss
       STATED as `n` (K96's miss half; R1 declines an unstated one) */
    { CM(FUNC), CM(RETURN), MF_PH_DEFINE, FM(fn_name) | FM(fn_ref) | FM(miss), GATE_ALWAYS },
    /* ofs_fn_call pastes s, n and lo; the call's value on a miss is `n` */
    { CM(FUNC), CM(RETURN), MF_PH_USE, FM(s) | FM(n) | FM(lo) | FM(miss), GATE_ALWAYS },
};

static const gate_contract ofsskip_ct = {
    "arms", "ofsskip", ofsskip_uses, sizeof ofsskip_uses / sizeof ofsskip_uses[0], {
    [FLD_form]            = CM(FUNC),                 /* ofsskip_applies */
    [FLD_op]              = CM(FIND),                 /* ofsskip_applies */
    [FLD_handoff]         = CM(RETURN),               /* ofsskip_applies */
    [FLD_reverse]         = CM(NO),                   /* ofsskip_applies; the memchr stream
                                                         is forward (ofs_fn_define) */
    [FLD_empty]           = CM(E_MISS),               /* ofsskip_applies; an empty range fails
                                                         the loop guard and returns n */
    [FLD_end_back]        = CM(ZERO),                 /* ofsskip_applies; the loop reads to n */
    [FLD_pred]            = CM(NONNEG),               /* ofs_fn_applies refuses offset < 0;
                                                         reads from cand up (verify_chain) */
    [FLD_preds]           = MF_ANY,                   /* not read: a FIND reads s->pred */
    [FLD_ret_pred]        = MF_ANY,                   /* not read (ALL_PRESENT's) */
    [FLD_guard_by_caller] = CM(NO),                   /* ofsskip_applies; the function bounds
                                                         its own reads (`cand + maxk >= n`) */
    [FLD_on_miss_leaves]  = MF_ANY,                   /* not read; 0 off ON_MISS/ASSIGN (site_check) */
    [FLD_span_hi]         = MF_ANY,                   /* not read: a proven fact the text needs not */
    [FLD_denies]          = CM(NONE) | CM(RUN_OVERLAP), /* verify_chain renders runs through the
                                                         run compare, whose walk reads them with a
                                                         fallback per domain (runcmp.c rows[]) */
    [FLD_fn_ref]          = CM(REF),                  /* ofsskip_define: fn_name(fn_ref) */
    [FLD_table_ref]       = CM(NONE) | CM(REF),       /* ofs_fn_applies: a multi-byte set needs
                                                         one; a singleton and a run read none */
    [FLD_s]               = CM(IDENT),                /* ofs_fn_call: raw in the call's argument
                                                         list, where a top-level comma would split it */
    [FLD_n]               = CM(IDENT),                /* ofs_fn_call, as s */
    [FLD_lo]              = CM(IDENT),                /* ofs_fn_call, as s */
    [FLD_floor]           = 0,                        /* the function reads nothing below `pos`
                                                         and takes no floor: a stated floor is
                                                         declined at define, refused at the call
                                                         (K96's floor half; R2) */
    [FLD_result]          = MF_ANY,                   /* not read: RETURN is the call's value */
    [FLD_result_decl]     = MF_ANY,                   /* not read */
    [FLD_miss]            = CM(MISS_N),               /* the function returns its `n` on a miss
                                                         (ofs_fn_define, pair_body) */
    [FLD_on_miss]         = MF_ANY,                   /* not read: a FUNC RETURN runs no statement */
    [FLD_step]            = MF_ANY,                   /* not read (ADVANCE's) */
    [FLD_more]            = MF_ANY,                   /* not read (ADVANCE's) */
    [FLD_peek]            = MF_ANY,                   /* not read (ADVANCE's) */
    [FLD_cursor]          = MF_ANY,                   /* not read (ADVANCE's) */
    [FLD_count]           = MF_ANY,                   /* not read (ADVANCE's) */
    [FLD_count_start]     = MF_ANY,                   /* not read (ADVANCE's) */
    [FLD_count_by_caller] = MF_ANY,                   /* not read (ADVANCE's; 0 off ADVANCE, site_check) */
    [FLD_stride]          = MF_ANY,                   /* not read (ADVANCE's; unstated off ADVANCE) */
    [FLD_on_cand]         = MF_ANY,                   /* not read (ON_CAND's) */
    [FLD_on_cand_reach]   = MF_ANY,                   /* not read (ON_CAND's) */
    [FLD_member]          = MF_ANY,                   /* not read: the set's bits are the truth, a
                                                         singleton compared, a wider set pcrec's
                                                         table (verify_chain, rule 7) */
    [FLD_table_name]      = MF_ANY,                   /* table_of names the table, any name */
    [FLD_fn_name]         = MF_ANY,                   /* ofsskip_define names the function, any name */
    [FLD_note]            = MF_ANY,                   /* ofsskip_define: pcrec's own writer, as given */
    [FLD_note_tag]        = MF_ANY,                   /* not read */
    [FLD_indent]          = MF_ANY,                   /* not read: the definition is file scope */
    [FLD_comment_tier]    = MF_ANY,                   /* legend: handed to cmt_open as given */
    MF_SERVES_WINDOW_TODAY
    [FLD_policy]          = MF_ANY,                   /* scalar: right under every policy (R4e' batch 1) */
    [FLD_target]          = MF_ANY,                   /* scalar: right at every target (unit U2) */
}};

const arm ofsskip_arm = {
    "ofsskip",
    0,
    ofsskip_applies,
    ofsskip_define,
    ofsskip_use,
    &ofsskip_ct,
    NULL,
    1,                  /* a multi-byte offset reads pcrec's table (table_of) */
    MF_INC_STRING_H,    /* fn-memchr's memchr, the run compare's memcmp */
    1,                  /* fn-memchr's memchr, the run compare's memcmp */
    ARM_TESTS_EVERY,    /* the scan proves plan_hint's term, verify_chain
                           tests every other, whatever its need */
};

/* ---- fn_rows[]' contracts ------------------------------------------------
 *
 * What a BODY row's text reads beyond the predicate the walk hands it. The
 * site's shape, its name, its miss and its hooks' spelling are the calling
 * arm's (ofsskip_ct above, precheck.c's two), which the arms walk checked
 * before this walk runs; the body is the same text under all three, so it
 * serves every class of a field it does not read (MF_ANY). The predicate is
 * the walk's input, the site's `pred` (ofsskip) or one of its `preds`
 * (precheck), held to offset >= 0 by ofs_fn_applies, so the site-level
 * `pred`/`preds` classes are not the body's to read. The two rows read the
 * same fields (both end in verify_chain), so they share one `serves`; each
 * is its own contract only because the trace names the row by it. No row
 * USES an unstated field: the walk passes the define hooks the calling arm
 * was given. */
#define FN_BODY_SERVES \
    [FLD_form]            = MF_ANY,                   /* the calling arm's */ \
    [FLD_op]              = MF_ANY,                   /* the calling arm's */ \
    [FLD_handoff]         = MF_ANY,                   /* the calling arm's: RETURN, ON_MISS or \
                                                         ASSIGN read the same function */ \
    [FLD_reverse]         = CM(NO),                   /* the memchr streams are forward */ \
    [FLD_empty]           = MF_ANY,                   /* an empty range fails the loop guard and \
                                                         returns n, whatever the caller does with it */ \
    [FLD_end_back]        = MF_ANY,                   /* the calling arm's: the body reads to n */ \
    [FLD_pred]            = MF_ANY,                   /* the walk's input (above) */ \
    [FLD_preds]           = MF_ANY,                   /* the walk's input (above) */ \
    [FLD_ret_pred]        = MF_ANY,                   /* the calling arm's */ \
    [FLD_guard_by_caller] = MF_ANY,                   /* the body bounds its own reads */ \
    [FLD_on_miss_leaves]  = MF_ANY,                   /* the calling arm's */ \
    [FLD_span_hi]         = MF_ANY,                   /* not read */ \
    [FLD_denies]          = CM(NONE) | CM(RUN_OVERLAP), /* verify_chain renders runs through the \
                                                         run compare, whose walk reads them with a \
                                                         fallback per domain (runcmp.c rows[]) */ \
    [FLD_fn_ref]          = MF_ANY,                   /* the calling arm names the function */ \
    [FLD_table_ref]       = CM(NONE) | CM(REF),       /* verify_chain: a multi-byte set's table */ \
    [FLD_s]               = MF_ANY,                   /* the call's (ofs_fn_call); the body reads \
                                                         its own `subject` */ \
    [FLD_n]               = MF_ANY,                   /* as s: its own `n` */ \
    [FLD_lo]              = MF_ANY,                   /* as s: its own `pos` */ \
    [FLD_floor]           = 0,                        /* the body reads nothing below 0 (a \
                                                         landmark context reads below `pos`, R-55 \
                                                         LC-1b) and serves no stated floor \
                                                         (§14.7; K96's floor half) */ \
    [FLD_result]          = MF_ANY,                   /* not read */ \
    [FLD_result_decl]     = MF_ANY,                   /* not read */ \
    [FLD_miss]            = MF_ANY,                   /* the body returns its `n`; what a caller's \
                                                         miss means is the calling arm's */ \
    [FLD_on_miss]         = MF_ANY,                   /* not read */ \
    [FLD_step]            = MF_ANY,                   /* not read (ADVANCE's) */ \
    [FLD_more]            = MF_ANY,                   /* not read (ADVANCE's) */ \
    [FLD_peek]            = MF_ANY,                   /* not read (ADVANCE's) */ \
    [FLD_count]           = MF_ANY,                   /* not read (ADVANCE's) */ \
    [FLD_count_start]     = MF_ANY,                   /* not read (ADVANCE's) */ \
    [FLD_count_by_caller] = MF_ANY,                   /* not read (ADVANCE's) */ \
    [FLD_on_cand]         = MF_ANY,                   /* not read (ON_CAND's) */ \
    [FLD_on_cand_reach]   = MF_ANY,                   /* not read (ON_CAND's) */ \
    [FLD_member]          = MF_ANY,                   /* not read: a singleton is compared, a wider \
                                                         set is pcrec's table (verify_chain) */ \
    [FLD_table_name]      = MF_ANY,                   /* table_of names the table, any name */ \
    [FLD_fn_name]         = MF_ANY,                   /* the calling arm names the function */ \
    [FLD_note]            = MF_ANY,                   /* not read: the calling arm's */ \
    [FLD_note_tag]        = MF_ANY,                   /* not read */ \
    [FLD_indent]          = MF_ANY,                   /* not read: file scope */ \
    [FLD_comment_tier]    = MF_ANY,                   /* not read: the body writes no comment */ \
    MF_SERVES_WINDOW_TODAY \
    [FLD_policy]          = MF_ANY,                   /* scalar: right under every policy (R4e' batch 1) */ \
    [FLD_target]          = MF_ANY,                   /* scalar: right at every target (unit U2) */

static const gate_contract fn_every_pos_ct = {
    "fn", "fn-every-pos", NULL, 0, {
    FN_BODY_SERVES
}};

/* fn-mfind reads what fn-memchr reads (its scanned byte, then the verify
 * chain) and writes no libc call: FN_BODY_SERVES, like its two siblings. */
static const gate_contract fn_mfind_ct = {
    "fn", "fn-mfind", NULL, 0, {
    FN_BODY_SERVES
}};

static const gate_contract fn_pair_ct = {
    "fn", "fn-pair", NULL, 0, {
    FN_BODY_SERVES
}};

static const gate_contract fn_memchr_ct = {
    "fn", "fn-memchr", NULL, 0, {
    FN_BODY_SERVES
}};

#undef FN_BODY_SERVES
