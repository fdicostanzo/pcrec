/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (memfn/PROVENANCE.md).
 *
 * memfn/src/window_parts.c — THE PARTS (window_site.md §1.2's pre-check row): wf_has_parts, wf_parts_check, wf_parts_prepare.
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"
#include "window.h"

/* ---- THE PARTS (window_site.md §1.2's pre-check row; the kit manager's wsc3
 * ruling 3: window facts PER PART) ---------------------------------------------
 *
 * A pre-check (ALL_PRESENT) site's FUNC part is a candidate definition of its
 * own: precheck.c renders it as the offset-skip function (FUNC/RETURN, miss
 * `n`), so a part's window facts ride its `mf_pred` and the family decides
 * each part as that FIND site (`wf_part_site`). On every art the part's
 * plan, translated into today's part shape (one RUN term, the stop its scan:
 * E-func's legacy translation), replaces the part's terms; the composite
 * itself stays precheck's. */

/* 1 iff part predicate `p` states window facts. */
static int part_states(const mf_pred *p)
{
    return WF_STATES(p);
}

/* 1 iff part predicate `p` of `s` is THE DERIVED RUN PART (MF_SITE_ABI 27,
 * span_runs_sheet.md §2.1): a FUNC part of an ALL_PRESENT site stating no
 * window and no term; the kit derives its statement from the run's presence
 * span and the run's reply (wf_parts_prepare). */
static int part_derived(const mf_site *s, const mf_pred *p)
{
    return s->op == MF_OP_ALL_PRESENT && p->fn_ref && !part_states(p) && p->nterm == 0;
}

/* 1 iff a pre-check part of `s` states window facts, or is derived (kit.h). */
int wf_has_parts(const mf_site *s)
{
    for (unsigned i = 0; s->preds && i < s->npred; i++)
        if (part_states(&s->preds[i]) || part_derived(s, &s->preds[i])) return 1;
    return 0;
}

/* Fills `*out` with FUNC part `i` of pre-check site `s` as the FIND site the
 * family decides: the offset-skip function's frame (FUNC/RETURN, miss `n`),
 * the part's predicate, and its window facts as the site's. */
static void wf_part_site(const mf_site *s, unsigned i, mf_site *out)
{
    const mf_pred *p = &s->preds[i];
    memset(out, 0, sizeof *out);
    out->abi = s->abi;
    out->form = MF_FORM_FUNC;
    out->op = MF_OP_FIND;
    out->handoff = MF_H_RETURN;
    out->empty = MF_EMPTY_MISS;
    out->use = MF_USE_POSITION;
    out->body = MF_BODY_ONESHOT;
    out->site_kind = s->site_kind;
    out->policy = s->policy;
    out->denies = s->denies;
    out->opts = s->opts;
    out->ret_pred = MF_NO_PRED;
    out->pred = *p;
    out->pred.nalt = 0;
    out->pred.alts = NULL;
    out->pred.wfloor = 0;
    out->nalt = p->nalt;
    out->alts = p->alts;
    out->wfloor = p->wfloor;
}

/* NULL iff every part's window statement is one the family describes
 * (kit.h). */
const char *wf_parts_check(const mf_site *s)
{
    if (part_states(&s->pred))
        return "`pred` states a part's window facts (mf_pred's `nalt`/`alts`/`wfloor` are a "
               "pre-check FUNC part's; a site states its own on mf_site)";
    int run = kit_pres_run(s), nderived = 0;
    for (unsigned i = 0; s->preds && i < s->npred; i++) {
        const mf_pred *p = &s->preds[i];
        if (part_derived(s, p)) {
            /* each field that would state a span is UNREAD here and must be 0
               (memory pcrec-no-silent-defaults: 0 is "unread", never a default) */
            if (run < 0)
                return "a FUNC part states no window and no term (the derived run part) on a "
                       "site stating no run presence span (MF_SITE_ABI 27)";
            if (p->need || p->omin || p->plan_hint || p->plan_pos || p->rank_n)
                return "the derived run part states a span fact (`need`, `omin`, `plan_hint`, "
                       "`plan_pos`, `rank_n`): the run's span states them, once (MF_SITE_ABI 27)";
            if (++nderived > 1) return "a second derived run part (one run, one part)";
            continue;
        }
        if (run >= 0 && p->fn_ref)
            return "a FUNC part stating its own run on a site stating a run presence span: "
                   "the run part is DERIVED (state it with no window and no term, "
                   "MF_SITE_ABI 27)";
        if (!part_states(p)) continue;
        if (s->op != MF_OP_ALL_PRESENT || !s->preds[i].fn_ref)
            return "a `preds[]` entry states window facts but is no FUNC part (`fn_ref`) of "
                   "an ALL_PRESENT site";
        mf_site ps;
        wf_part_site(s, i, &ps);
        const char *why = wf_check(&ps, 1);
        if (why) return why;
    }
    return NULL;
}

/* THE DERIVED RUN PART's TERMS, a DIRECT TRANSLATION of the run's reply
 * (R-38 Part D; part_d.md rev 4 §2.1 [r1pd F26]): part `q` (a copy, in the
 * art's arena) of site `s` gets its terms from the run span's sets and the
 * reply `(has_scan, scan, ver_lo, ver_len)` (fd_pres_run), with no second
 * decision. THE SCAN STRETCH [a, b) is the maximal stretch of positions
 * inside the extent holding `scan`, each with a (T, K) spelling
 * (kit_pos_spelled); it is ONE RUN term of `run_len` b - a (1 included),
 * the scanned one (`plan_hint` its index, `plan_pos` scan - a, the ranking
 * run_rank's over its positions, its first answer the scan: a loud check);
 * every other extent position is its own SET term (its FULL set, `table_ref`
 * 0: the kit's own set test, never a cover). Scan-less (`has_scan` 0, P0's
 * REQUIRED run with no position the kit finds): every extent position is a
 * SET term, `plan_hint` MF_NO_PRED, no ranking. Terms ascending by offset,
 * each REQUIRED with the full ppm range, `need` REQUIRED, as translate
 * writes them. Where every extent position is spelled (every run stated
 * before Part D) the part is one RUN term at `ver_lo`: today's. Refused
 * where the run's link is not tested (the host lays a run part out only
 * where it is). In the trace build a define (`quiet` 0) prints ONE record
 * per part, `MFTRACE run_part_terms` (§5.1 D3's), for the census. */
static int run_part_terms(const mf_art *art, const mf_site *s, unsigned part, int quiet,
                          mf_pred *q, const char **why)
{
    mf_run_reply rr;
    if (fd_pres_run(art, s, &rr, why)) return -1;
    if (!rr.ver_len) {
        *why = "a derived run part where the run's presence link is not tested (or its "
               "reply verifies nothing)";
        return -1;
    }
    const mf_wspan rv = kit_pres_run_span(s, kit_pres_run(s)), *run = &rv;
    unsigned lo = rr.ver_lo, hi = (unsigned)rr.ver_lo + rr.ver_len, a = hi, b = hi;
    if (rr.has_scan) {
        if (rr.scan < lo || rr.scan >= hi) {
            *why = "the run reply's scan lies outside its verified extent";
            return -1;
        }
        a = rr.scan;
        b = (unsigned)rr.scan + 1;
        while (a > lo && kit_pos_spelled(run->set[a - 1])) a--;
        while (b < hi && kit_pos_spelled(run->set[b])) b++;
    }
    /* THE DECLINING ROW CONTRACT (review r27 READ-1): the part is one RUN
       term over the scan stretch [a, b) plus one SET term per other verified
       position, and the RUN term's ranking has one entry per stretch
       position. A stretch over MF_RANK_MAX positions, or more than
       MF_MAX_TERM terms, has no spelling in mf_pred (rank_pos[], term[]):
       refused here, before any term or ranking entry is written */
    unsigned nterms = (hi - lo) - (b - a) + (rr.has_scan ? 1u : 0u);
    if (b - a > MF_RANK_MAX) {
        *why = "a derived run part whose scan stretch is over MF_RANK_MAX positions (its "
               "ranking has no spelling)";
        return -1;
    }
    if (nterms > MF_MAX_TERM) {
        *why = "a derived run part of more than MF_MAX_TERM terms";
        return -1;
    }
    q->nterm = 0;
    memset(q->term, 0, sizeof q->term);
    q->need = MF_REQUIRED;
    q->plan_hint = MF_NO_PRED;
    q->plan_pos = 0;
    q->rank_n = 0;
    for (unsigned j = lo; j < hi;) {
        mf_term *t = &q->term[q->nterm];
        t->offset = (int32_t)j;
        t->need = MF_REQUIRED;
        t->ppm_lo = 0;
        t->ppm_hi = MF_PPM_FULL;
        if (j == a) {                   /* the scan stretch: ONE RUN term */
            /* sized by the run's length (r45_reply.md §1), not the bound */
            uint8_t *rb = art->a->alloc(art->a->u, 2u * (b - a));
            int exact;
            if (!rb) { *why = "out of memory"; return -1; }
            t->kind = MF_T_RUN;
            t->run_len = b - a;
            if (run_bytes(art, kit_wspan_at, run, a, b, rb, rb + (b - a), &exact)) {
                *why = art->err;
                return -1;
            }
            t->run = rb;
            t->mask = exact ? NULL : rb + (b - a);
            q->plan_hint = q->nterm;
            q->plan_pos = (uint16_t)(rr.scan - a);
            if (run_rank(art, kit_run_opts_of(art, s, KIT_RUN_WHOLE), kit_byte_rate(art),
                         run->set[a], b - a, q)) {
                *why = art->err;
                return -1;
            }
            if (q->rank_pos[0] != q->plan_pos) {
                *why = "the derived run part's ranking does not lead with the run reply's scan";
                return -1;
            }
            j = b;
        } else {                        /* a position outside the stretch: its own SET */
            t->kind = MF_T_SET;
            memcpy(t->set, run->set[j], 32);
            t->table_ref = 0;
            j++;
        }
        q->nterm++;
    }
#ifdef MF_TRACE
    if (!quiet) {
        fprintf(stderr, "MFTRACE run_part_terms art=%u site=%u part=%u hint=", art->trace_id,
                art->nsites + 1, part);
        if (q->plan_hint == MF_NO_PRED) fputs("-", stderr);
        else fprintf(stderr, "%u", (unsigned)q->plan_hint);
        fputs(" terms=", stderr);
        for (unsigned i = 0; i < q->nterm; i++) {
            const mf_term *t = &q->term[i];
            fprintf(stderr, "%s%d:%s:", i ? "," : "", (int)t->offset,
                    t->kind == MF_T_RUN ? "RUN" : "SET");
            if (t->kind == MF_T_RUN) fprintf(stderr, "%u", (unsigned)t->run_len);
            else for (unsigned x = 0; x < 32; x++) fprintf(stderr, "%02x", t->set[x]);
        }
        fputc('\n', stderr);
    }
#else
    (void)part;
    (void)quiet;
#endif
    return 0;
}

/* `s` with each stating part's plan translated into today's part shape
 * (kit.h); the derived run part's terms written from the run's reply
 * (run_part_terms: no family decision). */
int wf_parts_prepare(const mf_art *art, const mf_site *s, const mf_hooks *def, int quiet,
                     const mf_site **out, const char **why)
{
    mf_site *t = art->a->alloc(art->a->u, sizeof *t);
    mf_pred *np = art->a->alloc(art->a->u, s->npred * sizeof *np);
    if (!t || !np) { *why = "out of memory"; return -1; }
    *t = *s;
    memcpy(np, s->preds, s->npred * sizeof *np);
    t->preds = np;
    /* the part's frame: precheck.c calls the offset-skip function, miss `n` */
    mf_hooks hd = def ? *def : (mf_hooks){ 0 };
    if (!hd.miss) hd.miss = MF_MISS_N;
    for (unsigned i = 0; i < s->npred; i++) {
        if (part_derived(s, &s->preds[i])) {
            if (run_part_terms(art, s, i, quiet, &np[i], why)) return -1;
            continue;
        }
        if (!part_states(&np[i])) continue;
        mf_site ps;
        const mf_site *leg;
        const struct wf_plan *plan;
        const char *pid;
        wf_part_site(t, i, &ps);
        if (wf_prepare(art, &ps, &hd, MF_PH_DEFINE, quiet, &leg, &plan, &pid, why)) return -1;
        if (!leg) {
            *why = "a pre-check part's plan renders through no legacy row (the family's "
                   "floor renders a whole site, never a part)";
            return -1;
        }
        mf_pred *q = &np[i];
        q->nterm = leg->pred.nterm;
        memcpy(q->term, leg->pred.term, sizeof q->term);
        q->need = leg->pred.need;
        q->plan_hint = leg->pred.plan_hint;
        q->plan_pos = leg->pred.plan_pos;
        q->rank_n = leg->pred.rank_n;
        memcpy(q->rank_pos, leg->pred.rank_pos, sizeof q->rank_pos);
        memcpy(q->rank_ppm, leg->pred.rank_ppm, sizeof q->rank_ppm);
        q->nalt = 0;
        q->alts = NULL;
        q->wfloor = 0;
    }
    *out = t;
    return 0;
}
