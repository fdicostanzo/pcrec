/* SPDX-License-Identifier: 0BSD
 * Provenance: pcrec 691a8b7c (relicensed 0BSD by its author, D145 addendum 1):
 *   src/gen/emit_dfa.c (emit_req_one_byte, emit_req_run_check's call lines,
 *   emit_req_handoff's declaration and miss test, emit_req_set_rest's block,
 *   pcrec_emit_req_run_blocks' comment), transcribed (memfn/PROVENANCE.md);
 *   `landmark` (R-15, lane r15b) is original kit text.
 *
 * memfn/src/precheck.c — THE PRE-CHECK COMPOSITE, a scalar arm born at R4c
 * (integration.md §15.3-§15.5): one ALL_PRESENT site whose predicates are,
 * in pcrec's order, an optional one-byte gate, the necessary run's part
 * (since MF_SITE_ABI 27 the kit's DERIVED part, window.c), and the rest of
 * the necessary set. Every predicate must hold somewhere in [lo, n), else
 * the site runs pcrec's `on_miss`; where `ret_pred` names the run part, the
 * LEFTMOST candidate (the run occurrence's position 0) is assigned to
 * pcrec's `result` (the handoff). THE RUN's FLOOR (span_runs_sheet.md §3.3):
 * the run part's candidates lie at or after max(0, lo + omin), `omin` the
 * run presence span's, spelled with no unsigned wrap (0 below `lo` only
 * where `omin` is negative; `lo` itself where it is not): kit.h
 * kit_run_floor, the one spelling generic.c's loop reads too.
 *
 * THE FORM, per predicate, in order:
 *   - a RUN predicate with a FUNC part is a call of the offset-skip function
 *     (ofsskip.c) defined for it at file scope; its miss is `n`;
 *   - the first predicate, a single byte, is one `memchr` behind the empty
 *     test `n <= lo` (an empty window cannot hold the byte, and `memchr` is
 *     never handed a NULL subject with length 0); where `ret_pred` names it
 *     (R-15, the row precheck_assign_byte), the same `memchr` behind the same
 *     test KEEPS its hit: the leftmost position is assigned to `result`, `n`
 *     on a miss, which runs pcrec's `on_miss`;
 *   - every later single byte joins ONE table loop of `memchr`s, after the
 *     first predicate has already missed on an empty window, so it carries
 *     no empty test of its own (EXCLUDED in place, §14.4).
 * A reorder is a different arm (§15.5 [rev4.5]); this one keeps pcrec's.
 * Both the sequence and the rest's missing empty test are right only where a
 * miss never falls through to the next test, so the row needs the site's
 * `on_miss_leaves` (its `miss_leaves` column, Q-G2-18); where pcrec has not
 * stated it, the generic row renders the site. The on_miss text itself is
 * never read.
 *
 * pcrec's notes (`note`) sit where pcrec's text had them: the first byte's,
 * each run's and the set rest's comment ahead of its statement. At file
 * scope each FUNC part is preceded by the word-load helpers its run compare
 * needs (runcmp.c, since M1b), then pcrec's `note` if it gives one, then the
 * part's comment.
 */
#include <stdarg.h>
#include <stdio.h>
#include <string.h>

#include "kit.h"

/* The one byte of single-byte SET predicate `p`. */
static int only_byte(const mf_pred *p)
{
    return kit_pos_first(p->term[0].set);
}

/* Is `p` one SET term of exactly one byte at offset 0? */
static int single_byte(const mf_pred *p)
{
    if (p->nterm != 1 || p->term[0].kind != MF_T_SET || p->term[0].offset)
        return 0;
    int n = (int)kit_pos_count(p->term[0].set);
    return n == 1;
}

/* Is `p` a run with a FUNC part (the derived run part, MF_SITE_ABI 27):
 * every term at an offset >= 0 (the verified extent's positions), at most one
 * RUN term, which is the scanned one (`plan_hint`'s), or no scan and no RUN
 * term (P0's scan-less run, part_d.md §2.1 [r1pd F23]); wide positions are
 * SET terms. Admitted by the offset-skip function with the derived part's
 * SCOPE (ofs_fn_applies `derived`), passed only where `s` states a run
 * presence span. */
static int run_part(const mf_site *s, const mf_pred *p, const mf_hooks *def)
{
    if (!p->fn_ref || !p->nterm || !def->fn_name) return 0;
    unsigned runs = 0;
    for (unsigned i = 0; i < p->nterm; i++) {
        if (p->term[i].offset < 0) return 0;
        if (p->term[i].kind == MF_T_RUN && (runs++ || i != p->plan_hint)) return 0;
    }
    if (p->plan_hint == MF_NO_PRED ? runs != 0 : runs != 1) return 0;
    return ofs_fn_applies(p, def, kit_pres_run(s) >= 0);
}

/* Is the site a composite of parts this renderer writes, in an order it
 * keeps: runs with a FUNC part, then single bytes, the bytes after the first
 * part (the set rest) last? Its ret_pred is each row's own question. */
static int precheck_parts(const mf_site *s, const mf_hooks *def)
{
    if (s->form != MF_FORM_STMT || s->op != MF_OP_ALL_PRESENT ||
        (s->handoff != MF_H_ON_MISS && s->handoff != MF_H_ASSIGN) ||
        s->empty != MF_EMPTY_MISS || s->end_back || s->reverse ||
        s->npred == 0 || !s->preds || !def)
        return 0;
    int rest = 0;
    for (unsigned i = 0; i < s->npred; i++) {
        const mf_pred *p = &s->preds[i];
        if (run_part(s, p, def)) {
            if (rest) return 0;       /* the set rest is the last part */
        } else if (single_byte(p) && !p->fn_ref) {
            if (i > 0) rest = 1;
        } else {
            return 0;
        }
    }
    return 1;
}

static int precheck_applies(const mf_site *s, const mf_hooks *def)
{
    return precheck_parts(s, def) &&
           (s->ret_pred == MF_NO_PRED || run_part(s, &s->preds[s->ret_pred], def));
}

/* Is ret_pred a position the one-byte ASSIGN line may keep: part 0, one
 * REQUIRED byte in a REQUIRED predicate (an OPTIONAL part's position is no
 * fact about the match)? Only part 0 is written as a `memchr` of its own; a
 * later byte joins the set rest's loop, which keeps no position. */
static int byte_landmark(const mf_site *s)
{
    const mf_pred *p = &s->preds[0];
    return s->ret_pred == 0 && single_byte(p) && !p->fn_ref &&
           p->need == MF_REQUIRED && p->term[0].need == MF_REQUIRED;
}

/* The three rows of the split (the contracts' comment, end of file): each
 * row's predicate is its own handoff's and ret_pred's, so a row's predicate
 * and its contract name the same sites and a trace build can tell a move by
 * the gate from the split itself. */
static int precheck_on_miss_applies(const mf_site *s, const mf_hooks *def)
{
    return s->handoff == MF_H_ON_MISS && precheck_applies(s, def);
}

static int precheck_assign_applies(const mf_site *s, const mf_hooks *def)
{
    return s->handoff == MF_H_ASSIGN && precheck_applies(s, def);
}

static int precheck_assign_byte_applies(const mf_site *s, const mf_hooks *def)
{
    return s->handoff == MF_H_ASSIGN && precheck_parts(s, def) && byte_landmark(s);
}

/* ---- file scope: the FUNC parts ------------------------------------------ */

/* The run search's comment: what the block finds and how, and the frozen
 * deny literals. `whole` picks the noun for a later part (the whole run).
 * `n` is the stated run's length: where the part verifies a STRETCH of it
 * (the run decision's window, its term at offset `ver_lo` holding `ver_len`
 * positions), the text says which positions each hit compares and that the
 * candidate is run position 0, never "the whole run" (review 2026-11-11 r1
 * k382 F4). Since R-38 Part D the run is the RUN term `plan_hint` names, the
 * part's other terms each a set test at one position (part_d.md §2.1); a
 * scan-less part (no RUN term) tests every position from `pos`. */
static void set_positions(const mf_pred *p, mf_sink *o)
{
    unsigned m = 0;
    for (unsigned j = 0; j < p->nterm; j++)
        if (p->term[j].kind == MF_T_SET) kit_out(o, "%s%d", m++ ? ", " : "", (int)p->term[j].offset);
}

/* R-55 LC-1b (landctx_design.md rev 3.1 TEXT FACTS): under PC1 (`pc`, the
 * site's record, says so) the text gains ONE form on every branch alike: the
 * position clause "AND its W-position stated left context holds" after
 * `[pos, n)`, and the per-hit clause "and of the W context positions"
 * before ` per hit` (the scan-less branch, which has none, says "and a test
 * of the W context positions below it"). Under PC2, or undecided, both are
 * empty and the text is today's byte for byte. It reads the record, never
 * re-derives it, so it must run after the decide half wrote it. */
static void run_comment(const mf_hooks *h, const mf_pred *p, uint32_t i,
                        int whole, unsigned n, const kit_pc_rec *pc, mf_sink *o)
{
    if (!o->cmt_open || !o->cmt_open(o->u, h->comment_tier)) return;
    const char *tag = h->note_tag ? h->note_tag(h->u, i) : NULL;
    char cpos[64] = "", chit[48] = "", cscan[64] = "";
    if (pc && pc->row == KIT_PC1 && pc->ctx) {
        unsigned w = pc->ctx->w;
        snprintf(cpos, sizeof cpos, " AND its %u-position stated left context holds", w);
        snprintf(chit, sizeof chit, " and of the %u context positions", w);
        snprintf(cscan, sizeof cscan, ", and a test of the %u context positions below it", w);
    }
    if (p->plan_hint == MF_NO_PRED) {
        kit_out(o,
            "%s THE NECESSARY-RUN SEARCH: the first position >= `pos` at\n"
            " * which the %u-position %s every match contains may begin inside\n"
            " * [pos, n)%s, or `n` when there is none -- no position is searched\n"
            " * for: every position from `pos` is tested, a set test at each of\n"
            " * positions ",
            tag ? tag : "", n, whole ? "whole run" : "run", cpos);
        set_positions(p, o);
        kit_out(o,
            "%s.\n"
            " * The search entry answers NOMATCH on `n`. -fno-req-byte removes\n"
            " * the pre-check.", cscan);
        if (o->cmt_close) o->cmt_close(o->u);
        return;
    }
    const mf_term *t = &p->term[p->plan_hint];
    int k, a, b;
    ofs_fn_scan(p, &k, &a, &b);
    if (p->nterm > 1) {
        kit_out(o,
            "%s THE NECESSARY-RUN SEARCH: the first position >= `pos` at\n"
            " * which the %u-position %s every match contains may begin inside\n"
            " * [pos, n)%s, or `n` when there is none --\n * ",
            tag ? tag : "", n, whole ? "whole run" : "run", cpos);
        if (b >= 0) kit_out(o, "two memchr streams for its bytes %d and %d", a, b);
        else        kit_out(o, "one memchr for its byte %d", a);
        kit_out(o,
            " at offset %d, one %scompare of its\n"
            " * positions %d..%d%s per hit, and a set test at each of positions ",
            k, t->mask ? "masked " : "", (int)t->offset, (int)(t->offset + t->run_len - 1),
            chit);
        set_positions(p, o);
        kit_out(o,
            ".\n"
            " * The search entry answers NOMATCH on `n`. -fno-req-run replaces it\n"
            " * with the one-byte check, -fno-req-byte removes the pre-check.");
    } else if (t->offset || t->run_len != n) {
        kit_out(o,
            "%s THE NECESSARY-RUN SEARCH: the first position >= `pos` at\n"
            " * which the %u-position %s every match contains may begin inside\n"
            " * [pos, n)%s, or `n` when there is none --\n * ",
            tag ? tag : "", n, whole ? "whole run" : "run", cpos);
        if (b >= 0) kit_out(o, "two memchr streams for its bytes %d and %d", a, b);
        else        kit_out(o, "one memchr for its byte %d", a);
        kit_out(o,
            " at offset %d, one %scompare of its\n"
            " * positions %d..%d%s per hit. The search entry answers NOMATCH on `n`.\n"
            " * -fno-req-run replaces it with the one-byte check, -fno-req-byte\n"
            " * removes the pre-check.",
            k, t->mask ? "masked " : "", (int)t->offset, (int)(t->offset + t->run_len - 1),
            chit);
    } else if (!t->mask)
        kit_out(o,
            "%s THE NECESSARY-RUN SEARCH: the first position >= `pos` at\n"
            " * which the %d-byte %s every match contains begins inside [pos, n)%s,\n"
            " * or `n` when there is none -- one memchr for its byte %d at offset\n"
            " * %d, one compare of the whole run%s per hit. The search entry answers\n"
            " * NOMATCH on `n`. -fno-req-run replaces it with the one-byte check,\n"
            " * -fno-req-byte removes the pre-check.",
            tag ? tag : "", (int)t->run_len, whole ? "whole run" : "run", cpos, a, k, chit);
    else {
        kit_out(o,
            "%s THE NECESSARY-RUN SEARCH: the first position >= `pos` at\n"
            " * which the %d-position MASKED %s every match contains begins\n"
            " * inside [pos, n)%s, or `n` when there is none -- ",
            tag ? tag : "", (int)t->run_len, whole ? "whole run" : "run", cpos);
        if (b >= 0) kit_out(o, "two memchr streams for its bytes %d and %d", a, b);
        else        kit_out(o, "one memchr for its byte %d", a);
        kit_out(o,
            " at offset %d, one\n"
            " * masked compare of the whole run%s per hit. The search entry answers\n"
            " * NOMATCH on `n`. -fno-req-run-fold keeps exact positions only,\n"
            " * -fno-req-run replaces it with the one-byte check, -fno-req-byte\n"
            " * removes the pre-check.", k, chit);
    }
    if (o->cmt_close) o->cmt_close(o->u);
}

/* Each FUNC part, in predicate order: its run compare's helpers, pcrec's
 * file-scope note for it, its comment, its function. The function's DECIDE
 * half runs before the comment and writes no byte, its RENDER half after it
 * (R-55 LC-0, landctx_design.md rev 3.1: the comment is a reader of the
 * decision, never ahead of its writer). The names are kept on
 * the record for the use. (R-30's implied part and led compare retired at
 * R-38 K38-2: the host states one run part.) */
static int precheck_define(mf_art *art, uint32_t handle, const mf_hooks *h,
                           mf_sink *o)
{
    site_rec *r = &art->sites[handle - 1];
    const mf_site *s = &r->site;
    if (kit_sink_ok(art, o, "precheck")) return -1;
    r->fns = art->a->alloc(art->a->u, s->npred * sizeof *r->fns);
    if (!r->fns) return kit_fail(art, "precheck: out of memory");
    memset(r->fns, 0, s->npred * sizeof *r->fns);
    /* R-55 LC-1b: THE ASK POPULATION's landmark. The member landmark (the
       kept byte of part 0, this row precheck_assign_byte) is decided here,
       before any part: its one render (`landmark`) runs at the use. The run
       landmark is decided by its FUNC's decide half, below */
    int ask = kit_pc_asks(s, &r->cls);
    if (ask && byte_landmark(s) &&
        kit_pc_ask(art, handle, kit_pres_landmark(s, &r->cls), r->arm, NULL, 0))
        return -1;
    int part = 0;
    for (uint32_t i = 0; i < s->npred; i++) {
        const mf_pred *p = &s->preds[i];
        if (!p->fn_ref) continue;
        if (!h || !h->fn_name)
            return kit_fail(art, "precheck: a FUNC part needs the fn_name hook");
        r->fns[i] = h->fn_name(h->u, p->fn_ref);
        if (!r->fns[i] || !*r->fns[i])
            return kit_fail(art, "precheck: fn_name gave no name for fn_ref %u",
                            p->fn_ref);
        if (run_cmp_prepare(art, p, o)) return -1;
        if (h->note) h->note(h->u, o, i);
        int run = kit_pres_run(s);
        fn_plan pl;
        int lm_part = ask && i == s->ret_pred;
        if (ofs_fn_decide(art, handle, s, h, p, r->fns[i], o, lm_part, &pl)) return -1;
        run_comment(h, p, i, part++ > 0,
                    run >= 0 ? kit_pres_run_span(s, run).len : p->term[0].run_len,
                    lm_part ? &r->pc : NULL, o);
        if (ofs_fn_render(art, h, p, r->fns[i], &pl, o)) return -1;
    }
    return 0;
}

/* ---- the entry: the statements ------------------------------------------- */

/* The first predicate's one-byte gate: NOMATCH on an empty window or a
 * window without the byte. */
static void gate(const mf_hooks *h, int b, mf_sink *o)
{
    const char *ind = h->indent;
    kit_out(o,
        "%sif (%s <= %s ||\n"
        "%s    !memchr(%s + %s, %d, %s - %s))\n"
        "%s    %s\n",
        ind, h->n, h->lo,
        ind, h->s, h->lo, b, h->n, h->lo,
        ind, h->on_miss);
}

/* The first predicate's one byte KEPT (ret_pred names it): its leftmost
 * position in [lo, n) assigned to `result`, `n` when there is none (the
 * empty test first, as the gate's: an empty window cannot hold the byte and
 * `memchr` is never handed a NULL subject with length 0), and on `n` pcrec's
 * on_miss. The hit's pointer lives in a statement expression, so `result`
 * may be declared by the line (`result_decl`) and a second use of the site
 * in the same scope declares nothing twice.
 * R-55 LC-1b: under PC1 (the site's record) the memchr is a LOOP over the
 * landmark's hits, keeping the first whose stated left context holds (the
 * context chain, kit_ctx_chain, reading the subject as unsigned bytes) and
 * resuming at the hit + 1; its names (`_c`, `_q`) live in the statement
 * expression, as `_q` does in the memchr form. Under PC2 the text is
 * today's, byte for byte. 0, or -1 after kit_fail. */
static int landmark(mf_art *art, uint32_t handle, const mf_hooks *h,
                    int b, const kit_pc_rec *pc, mf_sink *o)
{
    const char *ind = h->indent;
    if (pc->row == KIT_PC1 && pc->ctx) {
        const char *pf = art->prefix;
        kb subj, cand;
        kb_init(&subj, art->a);
        kb_init(&cand, art->a);
        kb_printf(&subj, "((const unsigned char *)%s)", h->s);
        kb_printf(&cand, "%s_mf%u_c", pf, handle);
        if (subj.oom || cand.oom || !subj.p || !cand.p)
            return kit_fail(art, "precheck: out of memory");
        kit_out(o,
            "%s%s%s = ({ size_t %s = %s; for (;;) {"
            " const void *%s_mf%u_q = %s > %s ? memchr(%s + %s, %d, %s - %s) : NULL;"
            " if (!%s_mf%u_q) { %s = %s; break; }"
            " %s = (size_t)((const unsigned char *)%s_mf%u_q - (const unsigned char *)%s);"
            " if (",
            ind, h->result_decl ? h->result_decl : "", h->result, cand.p, h->lo,
            pf, handle, h->n, cand.p, h->s, cand.p, b, h->n, cand.p,
            pf, handle, cand.p, h->n,
            cand.p, pf, handle, h->s);
        if (kit_ctx_chain(art, o, subj.p, cand.p, pc->ctx)) return -1;
        kit_out(o, ") break; %s++; } %s; });\n"
                   "%sif (%s >= %s) %s\n",
                cand.p, cand.p, ind, h->result, h->n, h->on_miss);
        return 0;
    }
    kit_out(o,
        "%s%s%s = ({ const void *%s_mf%u_q = %s > %s ? memchr(%s + %s, %d, %s - %s) : NULL;"
        " %s_mf%u_q ? (size_t)((const unsigned char *)%s_mf%u_q - (const unsigned char *)%s) : %s; });\n"
        "%sif (%s >= %s) %s\n",
        ind, h->result_decl ? h->result_decl : "", h->result,
        art->prefix, handle, h->n, h->lo, h->s, h->lo, b, h->n, h->lo,
        art->prefix, handle, art->prefix, handle, h->s, h->n,
        ind, h->result, h->n, h->on_miss);
    return 0;
}

/* Every later byte, one table loop: `memchr` for each, any absent one
 * running `on_miss`. Members go out in predicate order. */
static void set_rest(const mf_hooks *h, const mf_site *s, uint32_t from,
                     mf_sink *o)
{
    const char *ind = h->indent;
    kit_out(o, "%s{\n%s    static const unsigned char rq_set[] = {", ind, ind);
    for (uint32_t i = from; i < s->npred; i++)
        kit_out(o, "%s %d", i > from ? "," : "", only_byte(&s->preds[i]));
    kit_out(o,
        " };\n"
        "%s    for (size_t rq_i = 0; rq_i < sizeof rq_set; rq_i++)\n"
        "%s        if (!memchr(%s + %s, rq_set[rq_i], %s - %s))\n"
        "%s            %s\n"
        "%s}\n",
        ind,
        ind, h->s, h->lo, h->n, h->lo,
        ind, h->on_miss,
        ind);
}

/* A run's call, from the run's floor: ASSIGN where `ret_pred` names it (the
 * handoff keeps the position), else a presence gate comparing the result
 * with `n`. */
static int run_line(mf_art *art, const mf_hooks *hk, const site_rec *r,
                    uint32_t i, mf_sink *o)
{
    const mf_pred *p = &r->site.preds[i];
    mf_hooks fh = *hk;
    const mf_hooks *h = &fh;
    if (!(fh.lo = kit_run_floor(art, hk->lo, &r->site, "precheck"))) return -1;
    const char *ind = h->indent;
    if (i == r->site.ret_pred) {
        if (!h->result)
            return kit_fail(art, "precheck: ASSIGN needs the result hook");
        kit_out(o, "%s%s%s = ", ind, h->result_decl ? h->result_decl : "",
                h->result);
        if (ofs_fn_call(art, h, p, r->fns[i], o)) return -1;
        kit_out(o, ";\n%sif (%s >= %s) %s\n", ind, h->result, h->n, h->on_miss);
        return 0;
    }
    kit_out(o, "%sif (", ind);
    if (ofs_fn_call(art, h, p, r->fns[i], o)) return -1;
    kit_out(o, " >= %s) %s\n", h->n, h->on_miss);
    return 0;
}

static int precheck_use(mf_art *art, uint32_t handle, const mf_hooks *h,
                        mf_sink *o)
{
    site_rec *r = &art->sites[handle - 1];
    const mf_site *s = &r->site;
    if (kit_sink_ok(art, o, "precheck")) return -1;
    if (!h || !h->s || !h->n || !h->lo || !h->indent || !h->on_miss)
        return kit_fail(art, "precheck: needs the s, n, lo, indent and on_miss hooks");
    art->includes |= MF_INC_STRING_H;   /* memchr */
    for (uint32_t i = 0; i < s->npred; i++) {
        const mf_pred *p = &s->preds[i];
        if (h->note) h->note(h->u, o, i);
        if (p->fn_ref) {
            if (run_line(art, h, r, i, o)) return -1;
        } else if (i == 0) {
            if (i == s->ret_pred) {
                if (!h->result)
                    return kit_fail(art, "precheck: ASSIGN needs the result hook");
                if (landmark(art, handle, h, only_byte(p), &r->pc, o)) return -1;
            } else {
                gate(h, only_byte(p), o);
            }
            if (mf_art_note_libc(art, "memchr")) return -1;
        } else {
            set_rest(h, s, i, o);
            if (mf_art_note_libc(art, "memchr")) return -1;
            break;
        }
    }
    return 0;
}

/* ---- the contracts ([MEMFN-ROWCON] N1; enforced and split at N3) ---------
 *
 * `uses`: the fields the text reads with no reading of its own left
 * unstated; `serves`: per field, the classes the text is right for (MF_ANY:
 * irrelevant to the text). Each cites the line above that justifies it.
 * Read only for some shapes, and so held by the predicate rather than
 * declared: `fn_name` (a FUNC part only, :187-189; run_part needs it, :70).
 * The run compare's own fields are its rows' (runcmp.c).
 *
 * THE SPLIT (N3, row_contracts.md §5: "a shape-dependent row is split"). The
 * text depends on `miss` by handoff: an ON_MISS site writes no value, so its
 * text is right for EVERY stated miss (the row serves a stated miss rather
 * than declining it, R2's reading of a field it never reads); an ASSIGN site
 * tests the run call's result against `n` (:273), right only for a miss
 * stated as `n`. A `serves` is per field, not per handoff, so the one
 * renderer is two rows, `precheck` (ON_MISS) and `precheck_assign`, each
 * with its own contract and both reporting the form id `precheck`. R-15
 * adds a third, `precheck_assign_byte`, split by what `ret_pred` names (a
 * one-byte part 0, kept by `memchr`, rather than a run's call): the same
 * declarations, a predicate of its own, and the kit's first scalar deny.
 * Their common declarations are PRECHECK_SERVES below. */
static const gate_use precheck_uses[] = {
    /* :288-289 refuses a use without s, n, lo, indent or on_miss */
    { CM(STMT), CM(ON_MISS), MF_PH_USE,
      FM(s) | FM(n) | FM(lo) | FM(indent) | FM(on_miss), GATE_ALWAYS },
};

static const gate_use precheck_assign_uses[] = {
    /* :288-289, as precheck's */
    { CM(STMT), CM(ASSIGN), MF_PH_USE,
      FM(s) | FM(n) | FM(lo) | FM(indent) | FM(on_miss), GATE_ALWAYS },
    /* :268-269 refuses an ASSIGN without result; :273 tests `result >= n`,
       right only for a miss STATED as `n` (S1; R1 declines an unstated one) */
    { CM(STMT), CM(ASSIGN), MF_PH_USE, FM(result) | FM(miss), GATE_ALWAYS },
};

/* The rows' common `serves`: every field but handoff, ret_pred, miss,
 * result and result_decl, which each row states itself. */
#define PRECHECK_SERVES \
    [FLD_form]            = CM(STMT),                 /* :79 */ \
    [FLD_op]              = CM(ALL_PRESENT),          /* :79 */ \
    [FLD_reverse]         = CM(NO),                   /* :81 */ \
    [FLD_empty]           = CM(E_MISS),               /* :81; the gate's `n <= lo` misses, :210 */ \
    [FLD_end_back]        = CM(ZERO),                 /* :81 */ \
    [FLD_pred]            = MF_ANY,                   /* not read: ALL_PRESENT reads preds, :86 */ \
    [FLD_preds]           = CM(NONNEG),               /* :58, run_part: every term at an offset >= 0 */ \
    [FLD_guard_by_caller] = MF_ANY,                   /* not read; 0 off EXPR VERIFY (site_check) */ \
    [FLD_on_miss_leaves]  = CM(YES),                  /* the miss_leaves column below (select_arm) */ \
    [FLD_span_hi]         = MF_ANY,                   /* not read: a proven fact the text needs not */ \
    [FLD_denies]          = CM(NONE) | CM(RUN_OVERLAP), /* :197 renders run parts through the run \
                                                         compare, whose walk reads them with a \
                                                         fallback per domain (runcmp.c rows[]) */ \
    [FLD_fn_ref]          = MF_ANY,                   /* not read: each part's own fn_ref, :187, is \
                                                         the predicate's (:69, :89) */ \
    [FLD_table_ref]       = MF_ANY,                   /* not read: a byte part reads its set bits, \
                                                         :48-53; the derived part's SET terms \
                                                         carry table_ref 0 and are the kit's own \
                                                         test (part_d.md §2.1) */ \
    [FLD_s]               = CM(IDENT),                /* :211, :251 raw in `%s + %s` (S2) */ \
    [FLD_n]               = CM(IDENT),                /* :210-211, :251 raw in `%s <= %s`, \
                                                         `%s - %s` (S3) */ \
    [FLD_lo]              = CM(IDENT),                /* :210-211, :251 raw, as n (S4) */ \
    [FLD_floor]           = 0,                        /* a run part's function and the kept \
                                                         landmark read nothing below 0 (a stated \
                                                         context, R-55 LC-1b, reads below `pos`) \
                                                         and serve no stated floor (§14.7; \
                                                         ofsskip.c ofs_fn_applies): a stated \
                                                         floor is declined at define and refused \
                                                         at the use (R2) */ \
    [FLD_on_miss]         = CM(JUMP) | CM(BRACED),    /* :212, :252, :273, :278 the `if`'s ONE \
                                                         statement, unbraced: one jump or one \
                                                         block is that statement (S5) */ \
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
    [FLD_member]          = MF_ANY,                   /* not read: a byte part is one memchr, \
                                                         :211, :251 */ \
    [FLD_table_name]      = MF_ANY,                   /* not read: the derived part's SET terms \
                                                         carry table_ref 0 and are the kit's own \
                                                         test, no table to name (ofsskip.c \
                                                         table_params) */ \
    [FLD_fn_name]         = MF_ANY,                   /* :190 names each part, any name */ \
    [FLD_note]            = MF_ANY,                   /* :195, :293 pcrec's own writer, as given */ \
    [FLD_note_tag]        = MF_ANY,                   /* :142 a comment tag, as given */ \
    [FLD_indent]          = MF_ANY,                   /* :208, :244 pcrec's prefix, as given */ \
    [FLD_comment_tier]    = MF_ANY,                   /* :141 handed to cmt_open as given */ \
    MF_SERVES_WINDOW_TODAY \
    [FLD_policy]          = MF_ANY,                   /* scalar: right under every policy (R4e' batch 1) */ \
    [FLD_target]          = MF_ANY,                   /* scalar: right at every target (unit U2) */

static const gate_contract precheck_ct = {
    "arms", "precheck", precheck_uses, sizeof precheck_uses / sizeof precheck_uses[0], {
    PRECHECK_SERVES
    [FLD_handoff]         = CM(ON_MISS),              /* :80 */
    [FLD_ret_pred]        = CM(NONE),                 /* :101; an ON_MISS site names none
                                                         (site_check) */
    [FLD_result]          = MF_ANY,                   /* not read: no part is ret_pred, :267 */
    [FLD_result_decl]     = MF_ANY,                   /* not read, as result */
    [FLD_miss]            = MF_ANY,                   /* not read: an ON_MISS site writes no
                                                         value on a miss, it runs on_miss */
}};

static const gate_contract precheck_assign_ct = {
    "arms", "precheck_assign", precheck_assign_uses,
    sizeof precheck_assign_uses / sizeof precheck_assign_uses[0], {
    PRECHECK_SERVES
    [FLD_handoff]         = CM(ASSIGN),               /* :80 */
    [FLD_ret_pred]        = CM(PRED),                 /* :101, :267 */
    [FLD_result]          = MF_ANY,                   /* :270, :273 an lvalue, which binds tighter
                                                         than the `>=` it is pasted before */
    [FLD_result_decl]     = MF_ANY,                   /* :270 a declaration prefix, as given */
    [FLD_miss]            = CM(MISS_N),               /* :273 tests `>= n`: the run call's miss is
                                                         its n (ofsskip.c ofs_fn_define) */
}};

/* R-15: the same ASSIGN site with ret_pred naming part 0, a one-byte SET;
 * the kept position is that byte's, found by `memchr` (landmark). It
 * declares what precheck_assign declares; what a class cannot say (one
 * member, at offset 0, REQUIRED in a REQUIRED predicate, ret_pred 0) is the
 * predicate's (byte_landmark). */
static const gate_contract precheck_assign_byte_ct = {
    "arms", "precheck_assign_byte", precheck_assign_uses,
    sizeof precheck_assign_uses / sizeof precheck_assign_uses[0], {
    PRECHECK_SERVES
    [FLD_handoff]         = CM(ASSIGN),               /* precheck_assign_byte_applies */
    [FLD_ret_pred]        = CM(PRED),                 /* byte_landmark: part 0 */
    [FLD_result]          = MF_ANY,                   /* landmark: an lvalue, assigned and then
                                                         compared, `>=` binding looser */
    [FLD_result_decl]     = MF_ANY,                   /* landmark: a declaration prefix, as given */
    [FLD_miss]            = CM(MISS_N),               /* landmark stores `n` on a miss and tests
                                                         `>= n` */
}};

#undef PRECHECK_SERVES

const arm precheck_arm = {
    "precheck",
    1,          /* tests each predicate after the one before it missed and
                   left, and the set rest carries no empty test (Q-G2-18) */
    precheck_on_miss_applies,
    precheck_define,
    precheck_use,
    &precheck_ct,
    NULL,       /* transcribed from pcrec: no deny */
    1,                  /* the run blocks' offset tables, the set rest's */
    MF_INC_STRING_H,    /* the one-byte gate's and the landmark's memchr */
    1,                  /* the one-byte gate's and the landmark's memchr */
    ARM_TESTS_UNSTATED, /* renders no FIND (its contract's op) */
};

/* The same renderer as precheck_arm, and the same form id: only the
 * handoff its predicate and contract name differs (the split above). */
const arm precheck_assign_arm = {
    "precheck",
    1,
    precheck_assign_applies,
    precheck_define,
    precheck_use,
    &precheck_assign_ct,
    NULL,       /* transcribed from pcrec: no deny */
    1,                  /* the run blocks' offset tables, the set rest's */
    MF_INC_STRING_H,    /* the one-byte gate's and the landmark's memchr */
    1,                  /* the one-byte gate's and the landmark's memchr */
    ARM_TESTS_UNSTATED, /* renders no FIND (its contract's op) */
};

/* The same renderer again (R-15): the ASSIGN site whose kept position is its
 * first byte's. Its deny leaves the site to the generic row, the text pcrec
 * would get without it (D147's OFF arm). */
const arm precheck_assign_byte_arm = {
    "precheck",
    1,
    precheck_assign_byte_applies,
    precheck_define,
    precheck_use,
    &precheck_assign_byte_ct,
    "precheck-assign-byte",
    1,                  /* the run blocks' offset tables, the set rest's */
    MF_INC_STRING_H,    /* the one-byte gate's and the landmark's memchr */
    1,                  /* the one-byte gate's and the landmark's memchr */
    ARM_TESTS_UNSTATED, /* renders no FIND (its contract's op) */
};
