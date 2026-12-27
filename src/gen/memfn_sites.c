/* src/gen/memfn_sites.c — pcrec's side of the memfn kit's sites ([MEMFN]
 * R4c; docs/design/memfn/integration.md §14, §15; memfn/CLAUDE.md "The
 * boundary with pcrec"): DELEG_SITES, the in-emitter deny map, the
 * attempt's mf_art, the sink and arena the kit writes and allocates through,
 * the common pieces of a site description, pcrec's doors into the kit and
 * the end-of-attempt checks.
 *
 * WHAT STAYS OUT OF HERE: every decision. Which site exists, which
 * predicates it carries and which route reads its result are read where they
 * always were, beside the facts they read (src/gen/emit_dfa.c's builders);
 * this file only turns a description into kit calls and checks the
 * description against DELEG_SITES (C10). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "gen/memfn_sites.h"

/* The loader's bound and the kit's are one number: this file sees both
 * headers, ks_measures.h may not read the kit's (K138). */
_Static_assert(KS_MEAS_MAX == MF_MEASURE_MAX,
               "KS_MEAS_MAX (ks_measures.h) and MF_MEASURE_MAX (memfn.h) are one bound");

/* ---- DELEG_SITES (gen/memfn_sites.def) ------------------------------------ */

const DelegRow pcrec_deleg_sites[DELEG_NSITES] = {
#define DELEG_SITE(id, op, handoffs, kinds, budget, use_ceiling, entry) \
    { #id, op, handoffs, kinds, budget, use_ceiling, entry },
#include "gen/memfn_sites.def"
#undef DELEG_SITE
};

/* ---- the in-emitter deny map (integration.md §14.10, §R4.8) -------------- */

/* THE ONE MAP from pcrec's flag bits to the kit's MF_D_* denies (RULED
 * Q-M1b-1): a deny that selects among the emitted FORMS of one predicate
 * crosses into the kit, which honours it in every arm; selection and fact
 * denies stay pcrec's (src/core/axes.def). Read three ways: every site's
 * `denies` (`pcrec_memfn_site`), the attempt's `mf_art_begin`, and, reversed,
 * `--list-axes`' run-overlap section over the kit's rows. */
/* [FLAG-DEMOTE] a row's pcrec side is a public bit or an internal key. */
static const struct { uint64_t flag; PcrecXKey xkey; uint64_t mf; } deny_map[] = {
    { .flag = 0, .xkey = PCREC_XKEY(RUN_OVERLAP), .mf = MF_D_RUN_OVERLAP },
};

uint64_t pcrec_memfn_denies(PcrecDenies dn)
{
    uint64_t d = 0;
    for (size_t i = 0; i < sizeof deny_map / sizeof deny_map[0]; i++)
        if (pcrec_denied(dn, deny_map[i].flag, deny_map[i].xkey)) d |= deny_map[i].mf;
    return d;
}

PcrecDenies pcrec_memfn_deny_pair(uint64_t mf)
{
    PcrecDenies p = { 0, { 0 } };
    for (size_t i = 0; i < sizeof deny_map / sizeof deny_map[0]; i++)
        if (mf & deny_map[i].mf) {
            p.flags |= deny_map[i].flag;
            pcrec_xset_add(&p.x, deny_map[i].xkey);
        }
    return p;
}

/* The kit's hook-less comments (its helpers', §R4.8.1 item 2) open at the
 * tier the sink reads as pcrec's NONESSENTIAL. */
_Static_assert(MF_CMT_NONESSENTIAL == PCREC_CMT_NONESSENTIAL,
               "the kit's NONESSENTIAL comment tier is pcrec's");

/* ---- the attempt's kit state --------------------------------------------- */

/* The kit's arena op over a pcrec Arena (`u`): the attempt's art allocates
 * through it. */
static void *pcrec_memfn_arena_alloc(void *u, size_t n)
{
    return pcrec_arena_alloc(u, n);
}

/* [MEASURE-SET] M0 the kit's view of the attempt's loaded set (R-MS1,
 * measure_sets.md §4.1): its `kit.` rows that carry a value — a NULL row is
 * not handed over, so NULL and absent read alike, as a skip — and its
 * identity. Facts only (D157): no `pcrec.` row, no status, no provenance.
 * A row's noise is MEASURED exactly when the loader parsed one, which it does
 * on a format-2 set only, whose digest covers the noise (span_cards.md §4.2):
 * a `-` noise and every row of a format-1 set are UNMEASURED.
 * NULL when the attempt loaded no set. */
static const mf_measures *memfn_measures(Ctx *cx)
{
    const KsMeasSet *set = cx->job->meas;
    mf_measures *ms;
    mf_measure *rows;
    char *hex;
    if (!set) return NULL;
    ms = pcrec_arena_alloc(&cx->arena, sizeof *ms);
    rows = pcrec_arena_alloc(&cx->arena, (set->nrows + 1) * sizeof *rows);
    hex = pcrec_arena_alloc(&cx->arena, 17);
    for (size_t i = 0; i < set->nrows; i++) {
        const KsMeasRow *r = &set->rows[i];
        if (strncmp(r->col[KS_MR_key], "kit.", 4) || r->value_e6 == KS_MEAS_EMPTY)
            continue;
        bool measured = r->noise_e6 != KS_MEAS_EMPTY;
        rows[ms->nrows++] = (mf_measure){ r->col[KS_MR_key], r->value_e6,
                                          r->col[KS_MR_unit], r->col[KS_MR_source],
                                          measured ? MF_NOISE_MEASURED : MF_NOISE_UNMEASURED,
                                          measured ? r->noise_e6 : 0 };
    }
    pcrec_ks_meas_hex(set->digest, hex);
    ms->id = set->hdr[KS_MH_ID];
    ms->rev = set->rev;
    ms->values_digest = hex;
    ms->cls = set->hdr[KS_MH_CLASS];
    ms->tier = set->hdr[KS_MH_TIER];
    ms->composite = set->composite;
    ms->rows = rows;
    return ms;
}

void pcrec_memfn_measures_build(Ctx *cx)
{
    const PcrecEmitIn *in = cx->emit_in;
    /* a part: the walking attempt's view, the same object its own art is
       handed (§5¶8); R17-b' B1: the harness lever's set (a test build's);
       else ([MEASURE-SET] M0) the attempt's loaded set, the build's default
       when nothing was named */
    cx->job->mf_ms = in && in->meas ? in->meas->kit
                   : in && in->harness && in->harness->measures ? in->harness->measures
                   : memfn_measures(cx);
}

#ifdef PCREC_CAND_TRACE
#include <stdlib.h>
/* qsort's comparator for the handed rows' canonical (bytewise key) order. */
static int meas_key_cmp(const void *a, const void *b)
{
    return strcmp((*(const mf_measure *const *)a)->key, (*(const mf_measure *const *)b)->key);
}

/* [MEASURE-SET] THE MEASURES RECORD: the set an art is handed, read off
 * mf_art_begin's argument, `MFMEAS<TAB>role<TAB>id@rev:digest<TAB>view
 * object<TAB>loaded set object<TAB>measured<TAB>noise digest`, the role `-`
 * off a part and a NULL set `-` (its last two columns `-`), one per art, in
 * the trace build with PCREC_MF_MEAS_TRACE set. The two object columns are
 * addresses, compared within one run only: equal on P and its parts is the
 * SAME set, not an equal one. `measured` counts the MEASURED rows; the noise
 * digest (span_cards.md §4.2) is FNV-1a-64, 16 lowercase hex, over the lines
 * `key TAB state TAB value_e6 TAB noise_e6 LF` of every handed row in canonical
 * key order, state `measured` or `unmeasured` (`unstated` otherwise), value_e6
 * and noise_e6 in decimal: text that survives a write and a read, unlike the addresses. */
static void meas_record(Ctx *cx, const mf_measures *ms)
{
    if (!getenv("PCREC_MF_MEAS_TRACE")) return;
    fprintf(stderr, "MFMEAS\t%s\t", cx->emit_in && cx->emit_in->part_role
                                         ? cx->emit_in->part_role : "-");
    if (ms) fprintf(stderr, "%s@%u:%s", ms->id, ms->rev, ms->values_digest);
    else fprintf(stderr, "-");
    fprintf(stderr, "\t%p\t%p", (const void *)ms, (const void *)cx->job->meas);
    if (!ms) {
        fprintf(stderr, "\t-\t-\n");
        return;
    }
    {
        const mf_measure **by = pcrec_arena_alloc(&cx->arena, (ms->nrows + 1) * sizeof *by);
        uint64_t h = pcrec_ks_fnv_basis;
        uint32_t nm = 0;
        for (uint32_t i = 0; i < ms->nrows; i++) by[i] = &ms->rows[i];
        /* the sort serves the harness lever, which hands rows in FILE order;
           a loaded set is already in canonical order */
        qsort(by, ms->nrows, sizeof *by, meas_key_cmp);
        for (uint32_t i = 0; i < ms->nrows; i++) {
            char num[48];
            const char *st = by[i]->noise_state == MF_NOISE_MEASURED ? "measured"
                           : by[i]->noise_state == MF_NOISE_UNMEASURED ? "unmeasured"
                           : "unstated";
            snprintf(num, sizeof num, "\t%lld\t%lld\n", (long long)by[i]->value_e6,
                     (long long)by[i]->noise_e6);
            h = pcrec_ks_fnv1a(h, by[i]->key, strlen(by[i]->key));
            h = pcrec_ks_fnv1a(h, "\t", 1);
            h = pcrec_ks_fnv1a(h, st, strlen(st));
            h = pcrec_ks_fnv1a(h, num, strlen(num));
            nm += by[i]->noise_state == MF_NOISE_MEASURED;
        }
        fprintf(stderr, "\t%u\t%016llx\n", nm, (unsigned long long)h);
    }
}
#endif

mf_rows *pcrec_memfn_rows(Ctx *cx, const mf_site *s, PcrecRowsPart part)
{
    uint32_t proof_cap, plan_cap;
    if (mf_rows_need(s, &proof_cap, &plan_cap))
        pcrec_ctx_fail(cx, 0, "internal error: the kit refuses to size an ask's storage "
                       "(mf_rows_need) (src/gen/memfn_sites.c)");
    switch (part) {             /* no default: a new part is a -Wswitch alarm */
    case PCREC_ROWS_PROOF:         plan_cap = 0; break;
    case PCREC_ROWS_PROOF_CEILING: proof_cap = MF_MAX_FWD - MF_PROOF_LO; plan_cap = 0; break;
    case PCREC_ROWS_PLAN:          proof_cap = 0; break;
    }
    mf_rows *r = pcrec_arena_alloc(&cx->arena, sizeof *r);
    r->proof_cap = proof_cap;
    r->plan_cap = plan_cap;
    if (proof_cap) r->proof = pcrec_arena_alloc(&cx->arena, (size_t)proof_cap * 32);
    if (plan_cap) {
        r->plan = pcrec_arena_alloc(&cx->arena, plan_cap * sizeof *r->plan);
        r->plan_term = pcrec_arena_alloc(&cx->arena, plan_cap * sizeof *r->plan_term);
        r->plan_test = pcrec_arena_alloc(&cx->arena, plan_cap * sizeof *r->plan_test);
    }
    return r;
}

mf_art *pcrec_memfn_art(Ctx *cx)
{
    Job *job = cx->job;
    if (!job->mf) {
        mf_arena *ma = pcrec_arena_alloc(&cx->arena, sizeof *ma);
        ma->u = &cx->arena;
        ma->alloc = pcrec_memfn_arena_alloc;
        /* the set view and the analysis object are the attempt's, built
           eagerly by compile_driver (pcrec_memfn_measures_build,
           pcrec_memfn_analysis_build): passed, never built, here (NULL only
           for a Job no compile_driver attempt made) */
#ifdef PCREC_CAND_TRACE
        meas_record(cx, job->mf_ms);
#endif
        /* the art-level policy word is read by nothing (memfn.h); the CPU
           target is stated by its own entry, at once, on every art */
        job->mf = mf_art_begin(ma, cx->opt->prefix,
                               pcrec_memfn_denies(pcrec_cx_denies(cx)), job->mf_ms,
                               job->analysis);
        if (!job->mf) pcrec_ctx_nomem(cx);
        if (mf_art_target(job->mf, pcrec_memfn_target(cx)))
            pcrec_ctx_fail(cx, 0, "internal error: the memfn kit refused the "
                           "art's CPU target: %s", mf_art_error(job->mf));
        /* R17-b' B2 (R-MS6): the harness lever's arm-entry counter, under the
           reserved prefix and the artifact's own (placeholder, rendered with
           the rest of the text); never on a shipped compile */
        if (pcrec_harness_lever_on(pcrec_harness_of(cx), LEVER_ARM_REACH) &&
            mf_reach(job->mf, pcrec_sb_fragf(&cx->arena, "%sreach_%s",
                                             PCREC_HARNESS_PREFIX, cx->opt->prefix)))
            pcrec_ctx_fail(cx, 0, "internal error: the memfn kit refused the arm-entry "
                           "counter: %s", mf_art_error(job->mf));
        /* R-38 K38-2a: the harness lever's probe of the run decision's tie;
           never on a shipped compile */
        if (pcrec_harness_lever_on(pcrec_harness_of(cx), LEVER_RUN_TIE_LEFT) &&
            mf_lever(job->mf, "run-tie-left"))
            pcrec_ctx_fail(cx, 0, "internal error: the memfn kit refused the lever "
                           "`run-tie-left`: %s", mf_art_error(job->mf));
        /* lane mfind: the harness lever's probe of the inline one-member
           finder (fn-mfind); never on a shipped compile */
        if (pcrec_harness_lever_on(pcrec_harness_of(cx), LEVER_MFIND) &&
            mf_lever(job->mf, "mfind"))
            pcrec_ctx_fail(cx, 0, "internal error: the memfn kit refused the lever "
                           "`mfind`: %s", mf_art_error(job->mf));
        /* R-45: the harness lever's span-forms head (the form cards' and the
           identity check's instrument); never on a shipped compile */
        if (cx->emit_in && cx->emit_in->harness && cx->emit_in->harness->span_head &&
            mf_lever(job->mf, pcrec_sb_fragf(&cx->arena, "span-head=%u",
                                             cx->emit_in->harness->span_head - 1)))
            pcrec_ctx_fail(cx, 0, "internal error: the memfn kit refused the lever "
                           "`span-head`: %s", mf_art_error(job->mf));
    }
    return job->mf;
}

/* ---- the analysis object ([WINDOW-E1], window_contract.md §3.1, §3.7.1) ---
 *
 * ONE `mf_analysis` per compile attempt, stated once, on `mf_art_begin`: every
 * query of the vocabulary (`pcrec_find_query`) listed by its tag, present or
 * absent, as `pcrec_find_offer` states it. This file holds the MAPPING from
 * pcrec's offer vocabulary onto the kit's, because it is the one file that
 * includes `memfn.h` for art state; the object's facts are findings.c's. */

/* pcrec's kind state onto the kit's: one cell each, every enumerator stated
 * (0 is UNSTATED on both sides). The offer's source, bundle and provenance
 * stanza stay pcrec's (stamp, trace): the kit is handed the payload and its
 * digest only (span_pick.md unit 1g, D186 add. 2). */
static const uint8_t akind_state_map[] = {
    [PCREC_FIND_KIND_UNSTATED] = MF_KIND_UNSTATED,
    [PCREC_FIND_KIND_PRESENT]  = MF_KIND_PRESENT,
    [PCREC_FIND_KIND_ABSENT]   = MF_KIND_ABSENT,
};

/* The offer's invariant (window_contract.md §3.1; the object is built from
 * the offer), checked as it is built: a payload travels iff the kind is
 * PRESENT with a table-bearing source; the digest is 0 iff there is no
 * payload; PRIOR_NONE states no bundle, digest or bytes; an ABSENT kind
 * states no source. A violation is pcrec's own defect, so an internal-error
 * refusal. */
static void analysis_invariant(Ctx *cx, const char *tag, const PcrecFindOffer *o)
{
    bool table = o->present == PCREC_FIND_KIND_PRESENT &&
                 (o->source == PCREC_FIND_SRC_PRIOR_AUTHORED ||
                  o->source == PCREC_FIND_SRC_MEASURED);
    const char *why =
        (o->present == PCREC_FIND_KIND_UNSTATED) ? "its state is unstated" :
        (table != (o->payload != NULL)) ? "a payload without a table-bearing "
                                          "source, or the reverse" :
        ((o->payload == NULL) != (o->digest == 0)) ? "a digest without a payload, "
                                                     "or the reverse" :
        (o->source == PCREC_FIND_SRC_PRIOR_NONE &&
         (o->bundle || o->digest || o->bytes)) ? "prior-none states a bundle, "
                                                 "digest or bytes" :
        (o->present == PCREC_FIND_KIND_ABSENT &&
         o->source != PCREC_FIND_SRC_UNSTATED) ? "an absent kind states a source" :
        NULL;
    if (why)
        pcrec_ctx_fail(cx, 0, "internal error: the analysis offer's '%s' kind "
                       "(T-KIND row '%s') breaks its invariant: %s",
                       tag, o->row, why);
}

#ifdef PCREC_KS_TRACE
/* The object's trace record (findings.h's lookup trace, its own line kind,
 * so `scripts/emit_sweep.py --data` never reads it as an ask): one per kind
 * per attempt, written where the object is built, right after the attempt's
 * `KSTRACE ... resolve` record. `payload` is the payload's ppm sum for the
 * one shaped kind today (byte-rate's uint32_t[256]), `-` without one. */
static const char *const akind_state_name[] = { "UNSTATED", "PRESENT", "ABSENT" };
static const char *const akind_source_name[] = { "UNSTATED", "PRIOR_AUTHORED",
                                                 "PRIOR_NONE", "MEASURED" };
static const char *const akind_unmeasured_name[] = { "UNSTATED", "ARRIVES", "ABSENT" };

/* The record is written from pcrec's OFFER (the kit's object carries no
 * provenance since span_pick.md unit 1g) except DIGEST, read from the BUILT
 * object's `k->digest`, the one field the seam keeps, so that
 * tests/findings/e1_object_check.py holds the object's digest to its
 * hand-written table too. */
static void analysis_trace(const PcrecFindQuery *q, const PcrecFindOffer *o,
                           const mf_akind *k)
{
    char sum[24] = "-";
    if (o->payload && q->version == 1 && !strcmp(q->tag, "byte-rate")) {
        unsigned long long t = 0;
        for (int b = 0; b < 256; b++) t += ((const uint32_t *)o->payload)[b];
        snprintf(sum, sizeof sum, "%llu", t);
    }
    fprintf(stderr, "KSRCTRACE\tobject\t%s\t%s\t%s\t%s\t%s\t%016llx\t%llu"
            "\t%s\t%s\t%s\n", q->tag, o->row, akind_state_name[o->present],
            akind_source_name[o->source],
            o->bundle ? o->bundle : "-", (unsigned long long)k->digest,
            o->bytes, o->fidelity ? o->fidelity : "-", sum,
            akind_unmeasured_name[q->unmeasured]);
}
#endif

void pcrec_memfn_analysis_build(Ctx *cx)
{
    const PcrecFindQuery *q;
    size_t n = 0;
    /* [K113] a part is handed its walk's object, built from the chain it
       shares (the walk's invariant check stands) */
    if (cx->emit_in && cx->emit_in->meas) {
        cx->job->analysis = cx->emit_in->meas->analysis;
        return;
    }
    while (pcrec_find_query(n)) n++;
    mf_akind *k = pcrec_arena_alloc(&cx->arena, n * sizeof *k);
    mf_analysis *an = pcrec_arena_alloc(&cx->arena, sizeof *an);
    for (size_t i = 0; (q = pcrec_find_query(i)); i++) {
        PcrecFindOffer o;
        pcrec_find_offer(cx, i, &o);
        analysis_invariant(cx, q->tag, &o);
        k[i].tag = q->tag;
        k[i].version = q->version;
        k[i].present = akind_state_map[o.present];
        k[i].digest = o.digest;
#ifdef PCREC_KS_TRACE
        analysis_trace(q, &o, &k[i]);
#endif
        k[i].payload = o.payload;
    }
    an->list_v = MF_ANALYSIS_LIST_V;
    an->nkinds = (uint16_t)n;
    an->kinds = k;
    cx->job->analysis = an;
}

/* ---- the sink over a StrBuf ----------------------------------------------- */

static void sink_puts(void *u, const char *s)
{
    pcrec_sb_puts(((PcrecMfSink *)u)->sb, s);
}

static void sink_vprintf(void *u, const char *fmt, va_list ap)
{
    pcrec_sb_vprintf(((PcrecMfSink *)u)->sb, fmt, ap);
}

static int sink_cmt_open(void *u, int tier)
{
    StrBuf *sb = ((PcrecMfSink *)u)->sb;
    pcrec_sb_cmt_open(sb, tier == PCREC_CMT_ESSENTIAL ? PCREC_CMT_ESSENTIAL
                                                      : PCREC_CMT_NONESSENTIAL);
    pcrec_sb_puts(sb, "/* ");
    return 1;
}

static void sink_cmt_close(void *u)
{
    StrBuf *sb = ((PcrecMfSink *)u)->sb;
    pcrec_sb_puts(sb, " */\n");
    pcrec_sb_cmt_close(sb);
}

static void sink_cstr(void *u, const uint8_t *bytes, size_t len)
{
    pcrec_sb_ctext(((PcrecMfSink *)u)->sb, bytes, len, PCREC_CTEXT_STRING);
}

static void sink_legend_byte(void *u, uint8_t byte)
{
    pcrec_emit_legend_byte(((PcrecMfSink *)u)->sb, byte);
}

void pcrec_memfn_sink_simd_open(void *u, int level)
{
    PcrecMfSink *ps = u;
    ps->level = level;
    pcrec_sb_simd_open(ps->sb);
}

/* The SIMD-off bytes the open bracket's text stands for (K264). The kit
 * brackets two things (memfn.h, `simd_open`): a level's whole block, which
 * the SIMD-off text does not have (0), and a selector's ONE call line,
 * `    return <fn>__<stamp>(<args>);`, where the SIMD-off text calls
 * `<fn>__body` with the same arguments. Any other one-line bracket is an
 * internal error: a new kind of replaced line must say here what it stands
 * for, or every length decision would lose it. */
static size_t bracket_stands_for(const PcrecMfSink *ps)
{
    static const char ret[] = "    return ", body[] = "__body";
    const StrBuf *sb = ps->sb;
    const char *t = sb->p ? sb->p + sb->simd_at : "";
    size_t n = sb->p ? sb->len - sb->simd_at : 0, nlevel;
    const char *eol = memchr(t, '\n', n);
    if (sb->oom) return 0;      /* its text is already refused */
    if (!eol || eol + 1 != t + n) return 0;
    const mf_level *lv = mf_levels(&nlevel);
    const char *stamp = ps->level >= 0 && (size_t)ps->level < nlevel ? lv[ps->level].stamp : "";
    size_t k = strlen(stamp), at = strcspn(t, "(\n");
    if (!k || strncmp(t, ret, sizeof ret - 1) || t[at] != '(' || at < k + 2 ||
        memcmp(t + at - k, stamp, k) || memcmp(t + at - k - 2, "__", 2))
        pcrec_ctx_fail(pcrec_err_chan(sb->cx), 0, "internal error: the memfn kit "
                       "bracketed one line that is no selector's call");
    return n - (k + 2) + (sizeof body - 1);
}

void pcrec_memfn_sink_simd_close(void *u)
{
    const PcrecMfSink *ps = u;
    pcrec_sb_simd_close_as(ps->sb, bracket_stands_for(ps));
}

#ifdef PCREC_SIMD_WITNESS
/* Pad lines in one synthetic block (`-DPCREC_SIMD_WITNESS_PAD=N` moves it).
 * Sized against the readers it must reach: one block's CODE bytes (60,000 x
 * 27) exceed both caps, so a cap reader that forgets the subtraction refuses
 * every compile rather than only a near-cap one, and a VM artifact's two
 * blocks (its program's, spliced, and the file's) exceed 3 x
 * PCREC_MAX_EMIT_BYTES, the size stop's bound. */
#ifndef PCREC_SIMD_WITNESS_PAD
#define PCREC_SIMD_WITNESS_PAD 60000
#endif

/* [MEMFN] RQ-3 THE SYNTHETIC GUARDED BLOCK, compiled only into the test
 * build `-DPCREC_SIMD_WITNESS` (tests/memfn/run_simd_guarded.sh). It writes
 * one block through the sink exactly as a SIMD form will, bracketed by the
 * sink's own `simd_open`/`simd_close`: a guard line no compiler defines, a
 * NONESSENTIAL comment (so the bracket counts muted bytes), a table line and
 * pad lines (so the caps' prose and table subtraction are both exercised),
 * and the `#endif`. The check holds the witness build's artifacts to the
 * plain build's, block and stamp value aside: the decisions cannot see it. */
void pcrec_memfn_simd_witness(StrBuf *sb)
{
    PcrecMfSink ps;
    pcrec_memfn_sink(&ps, sb);
    pcrec_memfn_sink_simd_open(&ps, 0);
    ps.s.puts(&ps, "#if defined(PCREC_RQ3_WITNESS_GUARD)\n");
    if (ps.s.cmt_open(&ps, MF_CMT_NONESSENTIAL)) {
        ps.s.puts(&ps, "[MEMFN] RQ-3 synthetic guarded block (test-only build)");
        ps.s.cmt_close(&ps);
    }
    ps.s.puts(&ps, "static const unsigned char pcrec_rq3w_t[4] = { 0, 1, 2, 3 };\n");
    for (int i = 0; i < PCREC_SIMD_WITNESS_PAD; i++)
        pcrec_sb_printf(sb, "int pcrec_rq3w_pad_%06d;\n", i);
    ps.s.puts(&ps, "#endif\n");
    pcrec_memfn_sink_simd_close(&ps);
}
#endif

void pcrec_memfn_sink(PcrecMfSink *ps, StrBuf *sb)
{
    memset(ps, 0, sizeof *ps);
    ps->sb = sb;
    ps->s.u = ps;
    ps->s.puts = sink_puts;
    ps->s.vprintf = sink_vprintf;
    ps->s.cmt_open = sink_cmt_open;
    ps->s.cmt_close = sink_cmt_close;
    ps->s.cstr = sink_cstr;
    ps->s.legend_byte = sink_legend_byte;
    ps->s.simd_open = pcrec_memfn_sink_simd_open;
    ps->s.simd_close = pcrec_memfn_sink_simd_close;
}

StrBuf *pcrec_memfn_sink_sb(Ctx *cx, mf_sink *c)
{
    if (!c || c->puts != sink_puts)
        pcrec_ctx_fail(cx, 0, "internal error: a memfn hook was handed a sink "
                       "pcrec did not make");
    return ((PcrecMfSink *)c->u)->sb;
}

/* ---- building a site ------------------------------------------------------ */

/* RQ-1: the kit validates the string, pcrec shows its refusal unchanged (D26). */
void pcrec_memfn_opts_check(Ctx *cx)
{
    char err[256];
    if (mf_opts_check(cx->opt->memfn, err, sizeof err) != 0)
        pcrec_ctx_fail(cx, 0, "%s", err);
}

void pcrec_memfn_price_derive(Ctx *cx)
{
    cx->search_price = mf_search_price(cx->opt->memfn);
}

mf_site *pcrec_memfn_site(Ctx *cx, DelegSite id)
{
    mf_site *s = pcrec_arena_alloc(&cx->arena, sizeof *s);
    s->abi = MF_SITE_ABI;
    /* `body` is NOT written here (R-23, MF_SITE_ABI 14): it is a stated fact
       with an UNSTATED zero, and every builder states it */
    s->ret_pred = MF_NO_PRED;
    s->span_hi = MF_SPAN_UNBOUNDED;
    s->cand_ppm_hi = MF_PPM_FULL;
    s->pred.plan_hint = MF_NO_PRED;
    s->policy = pcrec_deleg_sites[id].budget == DELEG_LOOP ? MF_P_INLOOP : 0u;
    s->denies = pcrec_memfn_denies(pcrec_cx_denies(cx));
    s->opts = cx->opt->memfn;
    return s;
}

mf_pred *pcrec_memfn_preds(Ctx *cx, int n)
{
    return pcrec_arena_alloc(&cx->arena, (size_t)n * sizeof(mf_pred));
}

/* The density hint's default, "unknown" (§7.6). */
static void term_unknown_density(mf_term *t)
{
    t->ppm_lo = 0;
    t->ppm_hi = MF_PPM_FULL;
}

void pcrec_memfn_term_byte(mf_term *t, int off, int b, mf_need need)
{
    memset(t, 0, sizeof *t);
    t->kind = MF_T_SET;
    t->offset = off;
    t->need = need;
    t->set[b >> 3] = (uint8_t)(1u << (b & 7));
    term_unknown_density(t);
}

void pcrec_memfn_term_set(mf_term *t, int off, const uint8_t set[256],
                          uint32_t table_ref, mf_need need)
{
    memset(t, 0, sizeof *t);
    t->kind = MF_T_SET;
    t->offset = off;
    t->need = need;
    for (int b = 0; b < 256; b++)
        if (set[b]) t->set[b >> 3] |= (uint8_t)(1u << (b & 7));
    t->table_ref = table_ref;
    term_unknown_density(t);
}

void pcrec_memfn_term_bits(mf_term *t, int off, const uint8_t bits[32], mf_need need)
{
    memset(t, 0, sizeof *t);
    t->kind = MF_T_SET;
    t->offset = off;
    t->need = need;
    memcpy(t->set, bits, 32);
    term_unknown_density(t);
}

void pcrec_memfn_term_run(mf_term *t, int off, const unsigned char *run,
                          const unsigned char *mask, int len, mf_need need)
{
    memset(t, 0, sizeof *t);
    t->kind = MF_T_RUN;
    t->offset = off;
    t->need = need;
    t->run = run;
    t->mask = mask;
    t->run_len = (uint32_t)len;
    term_unknown_density(t);
}

mf_walt *pcrec_memfn_walts(Ctx *cx, int n)
{
    return pcrec_arena_alloc(&cx->arena, (size_t)n * sizeof(mf_walt));
}

mf_wspan *pcrec_memfn_walt_spans(Ctx *cx, mf_walt *a, mf_entry entry, int n)
{
    mf_wspan *w = pcrec_arena_alloc(&cx->arena, (size_t)n * sizeof(mf_wspan));
    a->entry = (uint8_t)entry;
    a->nspan = (uint8_t)n;
    a->spans = w;
    return w;
}

/* The span's per-position lists live in storage pcrec owns (MF_SITE_ABI
 * 30, r45_reply.md §5 (e)): `len` sets and table offers from the compile's
 * arena, zeroed. The struct's members are `const` to every reader; the
 * writers below store through these, the owner's own pointers. */
static uint32_t *wpos_table(mf_wspan *w) { return (uint32_t *)w->table_ref; }

/* Position `j`'s set, refused loudly unless `j` lies inside the span's `len`
 * (cover_cap.md §11.1 B1): the storage is exactly `len` entries, so a
 * position past it is pcrec's defect, never a write past the arena block. */
static uint8_t *wpos_set(Ctx *cx, mf_wspan *w, int j)
{
    if (j < 0 || j >= (int)w->len)
        pcrec_ctx_fail(cx, 0, "internal error: a window span position %d lies outside "
                       "the span's %d positions (src/gen/memfn_sites.c)", j, (int)w->len);
    return (uint8_t *)w->set[j];
}

void pcrec_memfn_wspan(Ctx *cx, mf_wspan *w, int start, int len, mf_verify v)
{
    /* the length is refused HERE, before the storage is sized by it and
       before the uint16_t fields take it (review r27 HOUSE-4): a later
       bounds check would read the truncated value */
    if (len < 0 || len > MF_WSPAN_POS)
        pcrec_ctx_fail(cx, 0, "internal error: a window span of %d positions lies outside "
                       "the kit's shape bound MF_WSPAN_POS (src/gen/memfn_sites.c)", len);
    size_t n = len > 0 ? (size_t)len : 1;
    uint8_t (*set)[32] = pcrec_arena_alloc(&cx->arena, n * 32);
    uint32_t *table = pcrec_arena_alloc(&cx->arena, n * sizeof *table);   /* zeroed */
    memset(w, 0, sizeof *w);
    w->start = start;
    w->len = (uint16_t)len;
    w->verify = (uint8_t)v;
    w->core = MF_CORE_STATED;
    w->core_lo = 0;
    w->core_len = (uint16_t)len;
    w->set = (const uint8_t (*)[32])set;
    w->table_ref = table;
}

void pcrec_memfn_wspan_core(mf_wspan *w, int lo, int len)
{
    w->core_lo = (uint16_t)(len ? lo : 0);
    w->core_len = (uint16_t)len;
}

void pcrec_memfn_wpos_table(Ctx *cx, mf_wspan *w, int j, const uint8_t set[256], uint32_t offer)
{
    uint8_t *s = wpos_set(cx, w, j);
    memset(s, 0, 32);
    for (int b = 0; b < 256; b++)
        if (set[b]) s[b >> 3] |= (uint8_t)(1u << (b & 7));
    wpos_table(w)[j] = offer;
}

void pcrec_memfn_wpos_bits(Ctx *cx, mf_wspan *w, int j, const uint8_t bits[32])
{
    memcpy(wpos_set(cx, w, j), bits, 32);
}

void pcrec_memfn_wpos_any(Ctx *cx, mf_wspan *w, int j)
{
    memset(wpos_set(cx, w, j), 0xFF, 32);
}

void pcrec_memfn_wpos_cube(Ctx *cx, mf_wspan *w, int j, unsigned byte, unsigned mask)
{
    uint8_t *s = wpos_set(cx, w, j);
    memset(s, 0, 32);
    for (unsigned b = 0; b < 256; b++)
        if ((b & mask) == (byte & mask)) s[b >> 3] |= (uint8_t)(1u << (b & 7));
}

/* Fails loudly where window statement `alts[0..n)` lies outside the kit's
 * shape bounds: a statement past one is pcrec's defect, never truncated. */
static void window_bounds_check(Ctx *cx, const mf_walt *alts, int n)
{
    if (n < 1 || n > MF_WMAX_ALT)
        pcrec_ctx_fail(cx, 0, "internal error: a window site states %d alternatives "
                       "(1..MF_WMAX_ALT) (src/gen/memfn_sites.c)", n);
    for (int a = 0; a < n; a++) {
        if (alts[a].nspan < 1 || alts[a].nspan > MF_WMAX_SPAN)
            pcrec_ctx_fail(cx, 0, "internal error: a window alternative states %u spans "
                           "(1..MF_WMAX_SPAN) (src/gen/memfn_sites.c)",
                           (unsigned)alts[a].nspan);
        for (int i = 0; i < alts[a].nspan; i++) {
            const mf_wspan *w = &alts[a].spans[i];
            if (w->len < 1 || w->len > MF_WSPAN_POS || w->start < -MF_MAX_BACK ||
                w->start + w->len > MF_WREACH)
                pcrec_ctx_fail(cx, 0, "internal error: a window span of %u positions at "
                               "%d lies outside the kit's shape bounds (MF_WSPAN_POS, "
                               "[-MF_MAX_BACK, MF_WREACH)) (src/gen/memfn_sites.c)",
                               (unsigned)w->len, (int)w->start);
        }
    }
}

void pcrec_memfn_window_stated(Ctx *cx, mf_site *s, const mf_walt *alts, int n,
                               mf_wfloor fl)
{
    window_bounds_check(cx, alts, n);
    s->nalt = (uint8_t)n;
    s->alts = alts;
    s->wfloor = (uint8_t)fl;
}

void pcrec_memfn_part_window_stated(Ctx *cx, mf_pred *p, const mf_walt *alts, int n,
                                    mf_wfloor fl)
{
    window_bounds_check(cx, alts, n);
    p->nalt = (uint8_t)n;
    p->alts = alts;
    p->wfloor = (uint8_t)fl;
}

/* A presence entry is the RUN exactly where `pcrec_memfn_part_window_stated`
 * stated it: one window alternative and no term (req_pres_spans' layout). */
PcrecPresKind pcrec_memfn_pres_kind(const mf_pred *p)
{
    return p->nalt == 1 && p->nterm == 0 ? PCREC_PRES_RUN : PCREC_PRES_MEMBER;
}

/* ---- C10: a site against its DELEG_SITES row ------------------------------ */

/* The MF_TK_* kinds a predicate's terms use. */
static uint32_t pred_kinds(const mf_pred *p)
{
    uint32_t k = 0;
    for (unsigned i = 0; i < p->nterm && i < MF_MAX_TERM; i++)
        k |= p->term[i].kind == MF_T_RUN ? MF_TK_RUN
           : p->term[i].kind == MF_T_REF ? MF_TK_REF : MF_TK_SET;
    return k;
}

/* Fails the compile unless site `s` is one DELEG_SITES row `id` describes:
 * its op, a handoff and term kinds the row allows and the vocabulary has,
 * MF_P_INLOOP exactly from the row's budget, and a `use` within the row's
 * ceiling. */
static void deleg_check(Ctx *cx, DelegSite id, const mf_site *s)
{
    const DelegRow *row = &pcrec_deleg_sites[id];
    uint32_t kinds = 0;
    if (s->op == MF_OP_ALL_PRESENT)
        for (unsigned i = 0; i < s->npred; i++) kinds |= pred_kinds(&s->preds[i]);
    else
        kinds = pred_kinds(&s->pred);
    const char *why =
        s->op != row->op                              ? "its op is not the row's"
      : !(row->handoffs & DELEG_H(s->handoff))       ? "its handoff is not the row's"
      : (kinds & ~row->kinds) != 0                   ? "its term kinds are not the row's"
      : !mf_vocab_has(s->op, s->handoff, kinds)      ? "the kit's vocabulary lacks it"
      : !(s->policy & MF_P_INLOOP) != (row->budget != DELEG_LOOP)
                                                     ? "MF_P_INLOOP disagrees with the row's budget"
      : s->use > row->use_ceiling                    ? "its use is past the row's ceiling"
      : s->op == MF_OP_ALL_PRESENT && s->npspan && s->use != MF_USE_ENTRY
                                                     ? "a presence site's use is not ENTRY (MF_VOCAB 4)"
      :                                                NULL;
    if (why)
        pcrec_ctx_fail(cx, 0, "internal error: a memfn %s site outside its "
                       "DELEG_SITES row: %s", row->id, why);
}

void pcrec_memfn_check_use(Ctx *cx, const mf_site *s, bool read)
{
    /* [MEMFN] R17-b' B3b MF_USE_ENTRY (MF_VOCAB 4): the presence verdict's
       use, a position exactly where the site ASSIGNs its landmark */
    bool pos = s->use == MF_USE_POSITION ||
               (s->use == MF_USE_ENTRY && s->handoff == MF_H_ASSIGN);
    if (pos != read)
        pcrec_ctx_fail(cx, 0, "internal error: a memfn site's use is %s where "
                       "pcrec's text %s its result as a position",
                       s->use == MF_USE_POSITION ? "POSITION"
                       : s->use == MF_USE_ENTRY ? "ENTRY" : "DISCARD",
                       read ? "reads" : "never reads");
}

/* ---- the kit's calls ------------------------------------------------------ */

/* Raises the kit's refusal, if it gave one: its out-of-memory answer as
 * pcrec's own (memfn R-59, K222), any other as an internal error. */
static void kit_check(Ctx *cx, mf_art *art, int rc)
{
    if (rc == MF_NOMEM)
        pcrec_ctx_nomem(cx);
    if (rc)
        pcrec_ctx_fail(cx, 0, "internal error: the memfn kit refused a site: %s",
                       mf_art_error(art) ? mf_art_error(art) : "(no reason)");
}

#ifdef PCREC_RANK_PROBE
#include <stdio.h>
/* [MEMFN] RQ-2 THE RANK PROBE, compiled only into the test build
 * `-DPCREC_RANK_PROBE` (tests/memfn/run_rank.sh): one stderr line per
 * predicate of every defined site, stating the ranking the kit is handed
 * (`mf_pred.rank_*`) and, where plan_hint names a RUN term, the term's bytes,
 * masks and scanned position. The check re-derives the ranking by brute
 * force and compares. */
static void rank_probe(DelegSite id, const mf_site *s)
{
    int np = s->op == MF_OP_ALL_PRESENT ? s->npred : 1;
    for (int i = 0; i < np; i++) {
        const mf_pred *p = s->op == MF_OP_ALL_PRESENT ? &s->preds[i] : &s->pred;
        const mf_term *t = p->plan_hint < p->nterm ? &p->term[p->plan_hint] : NULL;
        fprintf(stderr, "RANK\t%s\t%d\t", pcrec_deleg_sites[id].id, i);
        if (t && t->kind == MF_T_RUN) {
            for (uint32_t j = 0; j < t->run_len; j++) fprintf(stderr, "%02x", t->run[j]);
            fprintf(stderr, "\t");
            for (uint32_t j = 0; j < t->run_len; j++)
                fprintf(stderr, "%02x", t->mask ? t->mask[j] : 0xFF);
            fprintf(stderr, "\t%u\t", (unsigned)p->plan_pos);
        } else {
            fprintf(stderr, "-\t-\t-\t");
        }
        fprintf(stderr, "%u\t", (unsigned)p->rank_n);
        for (int j = 0; j < p->rank_n; j++) fprintf(stderr, "%s%u", j ? "," : "", (unsigned)p->rank_pos[j]);
        fprintf(stderr, "\t");
        for (int j = 0; j < p->rank_n; j++) fprintf(stderr, "%s%u", j ? "," : "", (unsigned)p->rank_ppm[j]);
        fprintf(stderr, "\n");
    }
}
#endif

#ifdef PCREC_CAND_TRACE
#include <stdio.h>
#include <stdlib.h>
/* [MEMFN] R17-b' B2 THE ROUTED-RECORD (r17b_prime.md §1.6 [rev3 B5] item 1):
 * pcrec's own record of a site the kit decided with a ROUTED finder row, read
 * from the define's REPORT (mf_result.row), never from a kit counter or
 * trace: `MFROUTED<TAB>site<TAB>kind<TAB>row`, one per defined site, in the
 * trace build with PCREC_MF_ROUTE_TRACE set (unset, nothing, so the trace
 * build's CANDTRACE stream is unchanged). The floors per (kind, row) are the
 * routing census's (docs/design/memfn/r17b_prime/fdb2/routed_census.py). */
static const char *const routed_kind_name[] = {
    [MF_SK_UNSTATED] = "UNSTATED", [MF_SK_DFA_SCAN] = "DFA_SCAN",
    [MF_SK_DFA_HAT] = "DFA_HAT", [MF_SK_HYB_PF] = "HYB_PF",
    [MF_SK_VM_ATTEMPT] = "VM_ATTEMPT", [MF_SK_DFA_ATTEMPT] = "DFA_ATTEMPT",
    [MF_SK_REPORT] = "REPORT" };
static void routed_record(DelegSite id, const mf_site *s, const char *row)
{
    const char *const *kn = routed_kind_name;
    if (!getenv("PCREC_MF_ROUTE_TRACE")) return;
    fprintf(stderr, "MFROUTED\t%s\t%s\t%s\n", pcrec_deleg_sites[id].id,
            s->site_kind < sizeof routed_kind_name / sizeof kn[0] ? kn[s->site_kind] : "?",
            row && row[0] ? row : "-");
}

/* [MEMFN] R17-b' B3a THE PRESENCE RECORD (r17b_prime.md §3.4's C10 row,
 * Q-R17P-18): the presence spans a site STATES, read off the site pcrec
 * defines (`mf_site.pspans`), under the same switch:
 * `MFPRES<TAB>site<TAB>kind<TAB>members<TAB>runlen<TAB>need<TAB>head_max
 *  <TAB>ctx_w<TAB>ctx_cut<TAB>ctx_exact<TAB>omin`,
 * one per defined site that states any (`members` the one-byte spans,
 * `runlen` the run's OWN length (`len` + `start`) or 0, `head_max` signed
 * since R-38 K38-2, `need` REQUIRED/OPTIONAL, every span's one need).
 * [FLIP-LOSSES] unit 4 appends THE LANDMARK CONTEXT, each a SUM over the
 * site's entries: `ctx_w` the context positions stated, `ctx_cut` the
 * positions the fact held that the statement drops (past MF_MAX_BACK, or
 * past the run's statement bound), `ctx_exact` the positions marked EXACT;
 * and `omin` the run entry's (0 without a run). C10's presence fixtures
 * read it. */
static void pres_record(Ctx *cx, DelegSite id, const mf_site *s)
{
    const char *const *kn = routed_kind_name;
    unsigned members = 0, runlen = 0, cw = 0, cut = 0, cex = 0;
    long long omin = 0;
    if (!getenv("PCREC_MF_ROUTE_TRACE") || !s->npspan) return;
    const LandCtx *lc = pcrec_fact_landmark_ctx_stated(cx);
    for (unsigned i = 0; i < s->npspan; i++) {
        const mf_pred *p = &s->pspans[i];
        const LcEntry *e;
        unsigned w;
        /* the run in set form (R-38 K38-2): one window alternative, no term */
        if (pcrec_memfn_pres_kind(p) == PCREC_PRES_RUN) {
            w = (unsigned)-p->alts[0].spans[0].start;
            runlen = p->alts[0].spans[0].len - w;
            omin = p->omin;
            e = lc->run;
        } else {
            w = p->nterm - 1u;
            members++;
            int b = 0;   /* the own term's one member */
            while (b < 255 && !((p->term[w].set[b >> 3] >> (b & 7)) & 1)) b++;
            e = lc->member[b];
        }
        cw += w;
        for (uint8_t x = p->ctx_exact; x; x &= (uint8_t)(x - 1)) cex++;
        if (e && e->st == LC_STATED) cut += e->cut + e->w - w;
    }
    fprintf(stderr, "MFPRES\t%s\t%s\t%u\t%u\t%s\t%lld\t%u\t%u\t%u\t%lld\n",
            pcrec_deleg_sites[id].id,
            s->site_kind < sizeof routed_kind_name / sizeof kn[0] ? kn[s->site_kind] : "?",
            members, runlen, s->pspans[0].need == MF_REQUIRED ? "REQUIRED" : "OPTIONAL",
            (long long)s->head_max, cw, cut, cex, omin);
}

/* [COVER-CAP] THE WINDOW STATEMENT RECORD (r45_reply.md rev 6 §3 "The record
 * the prediction reads", R5-5; r45chk P1): the window spans pcrec STATES, read
 * off the site it defines (never a kit reply or plan), under the same switch,
 * one line per stated span:
 * `MFWSTMT<TAB>site<TAB>kind<TAB>owner<TAB>alt<TAB>entry<TAB>reseeds<TAB>span
 * <TAB>start<TAB>len<TAB>verify<TAB>core_lo<TAB>core_len<TAB>sets`, where
 * `owner` is `site` (the site's own alternatives, `mf_site.alts`) or `part<I>`
 * (pre-check part I's, `mf_site.pspans[I].alts`), `reseeds` is 1 where any of
 * that owner's alternatives enters RESEED, and `sets` is the span's `len`
 * position sets, comma-separated, each 64 hex digits (the 32 bytes in order).
 * The cover-cap sweep's mover prediction reads it. Trace build only: no
 * emitted byte. */
static const char *const stmt_entry_name[] = {
    [MF_ENTRY_UNSTATED] = "UNSTATED", [MF_ENTRY_NONE] = "NONE",
    [MF_ENTRY_PARKED] = "PARKED", [MF_ENTRY_RESEED] = "RESEED" };
static void stmt_owner_record(const char *site, const char *kind, const char *owner,
                              const mf_walt *alts, unsigned nalt)
{
    int reseeds = 0;
    for (unsigned a = 0; a < nalt; a++) reseeds |= alts[a].entry == MF_ENTRY_RESEED;
    for (unsigned a = 0; a < nalt; a++) {
        const mf_walt *al = &alts[a];
        const char *en = al->entry < sizeof stmt_entry_name / sizeof stmt_entry_name[0]
                       ? stmt_entry_name[al->entry] : "?";
        for (unsigned i = 0; i < al->nspan; i++) {
            const mf_wspan *w = &al->spans[i];
            fprintf(stderr, "MFWSTMT\t%s\t%s\t%s\t%u\t%s\t%d\t%u\t%ld\t%u\t%u\t%u\t%u\t",
                    site, kind, owner, a, en, reseeds, i, (long)w->start, (unsigned)w->len,
                    (unsigned)w->verify, (unsigned)w->core_lo, (unsigned)w->core_len);
            for (unsigned j = 0; j < w->len; j++) {
                if (j) fputc(',', stderr);
                for (int b = 0; b < 32; b++) fprintf(stderr, "%02x", w->set[j][b]);
            }
            fputc('\n', stderr);
        }
    }
}
static void stmt_record(DelegSite id, const mf_site *s)
{
    const char *const *kn = routed_kind_name;
    const char *kind = s->site_kind < sizeof routed_kind_name / sizeof kn[0]
                     ? kn[s->site_kind] : "?";
    if (!getenv("PCREC_MF_ROUTE_TRACE")) return;
    stmt_owner_record(pcrec_deleg_sites[id].id, kind, "site", s->alts, s->nalt);
    for (unsigned p = 0; p < s->npspan; p++) {
        char owner[24];
        snprintf(owner, sizeof owner, "part%u", p);
        stmt_owner_record(pcrec_deleg_sites[id].id, kind, owner, s->pspans[p].alts,
                          s->pspans[p].nalt);
    }
}
#endif

/* [MEMFN] R17-b' B3b THE PRESENCE ROUTED-RECORD (r17b_prime.md §1.6 [rev3
 * B5] item 1, for slot PRES): pcrec's own record of each presence span the
 * kit's routed PRES rows decided, read from the links pcrec CONSUMED (the
 * class the define reports, or the admission's ask where P2 drops the whole
 * pre-check and nothing is defined), never from a kit counter or trace:
 * `MFROUTED<TAB>PRE<TAB>kind<TAB>row` for a defined pre-check, one per span,
 * the row the kit's decision CARRIES for the link (`mf_class.pres_row`, an
 * index in `mf_finder_rows`' listing; b3brev U5: never inferred from the
 * link's shape), and one more for the ORDER row (`pres_led`, P4) where it
 * put a member at the head; a pre-check P2 drops is never defined, so its spans
 * print `MFPRESDROP<TAB>PRE<TAB>kind<TAB>row` instead. Two more columns on a
 * deciding row's record (`-` on the order row's): the link it decided
 * (`v%dp%dm%do%d`) and the row's own template from the listing (its `pick`), so
 * a census can hold a decided link to its row's kind (a row that decides
 * another row's link shape, S1103's narrowing, is a census failure) (a site with no define
 * is no `MFROUTED` site: C10's fixtures read those as the defined sites'
 * own). A link with no row (0, or past the listing) prints `?`. Under the
 * same switch as `routed_record`. */
#ifdef PCREC_CAND_TRACE
void pcrec_memfn_pres_routed(const mf_site *s, const mf_class *cls)
{
    const char *const *kn = routed_kind_name;
    mf_finder_listing fl;
    if (!getenv("PCREC_MF_ROUTE_TRACE")) return;
    mf_finder_rows(&fl);
    for (unsigned i = 0; i < s->npspan && i < cls->npres; i++) {
        const mf_link *k = &cls->pres[i];
        unsigned ri = cls->pres_row[i], li = cls->pres_led[i];
        const char *row = ri && ri <= fl.n ? fl.rows[ri - 1].id : "?";
        const char *kind = s->site_kind < sizeof routed_kind_name / sizeof kn[0]
                         ? kn[s->site_kind] : "?";
        fprintf(stderr, "%s\tPRE\t%s\t%s\tv%dp%dm%do%d\t%s\n",
                k->proven_by ? "MFPRESDROP" : "MFROUTED", kind, row, k->verify, k->proven_by,
                k->member, k->order, ri && ri <= fl.n ? fl.rows[ri - 1].pick : "-");
        if (li)
            fprintf(stderr, "MFROUTED\tPRE\t%s\t%s\t-\t-\n", kind,
                    li <= fl.n ? fl.rows[li - 1].id : "?");
    }
}
#endif

uint32_t pcrec_memfn_define(Ctx *cx, DelegSite id, const mf_site *s,
                            const mf_hooks *h, StrBuf *file)
{
    mf_art *art = pcrec_memfn_art(cx);
    PcrecMfSink ps;
    uint32_t handle = 0;
    deleg_check(cx, id, s);
#ifdef PCREC_RANK_PROBE
    rank_probe(id, s);
#endif
    pcrec_memfn_sink(&ps, file);
    kit_check(cx, art, mf_define(art, s, h, &ps.s, &handle));
#ifdef PCREC_CAND_TRACE
    {
        mf_result *r = pcrec_arena_alloc(&cx->arena, sizeof *r);
        kit_check(cx, art, mf_defined(art, handle, r));
        routed_record(id, s, r->row);
        pres_record(cx, id, s);
        stmt_record(id, s);
        if (s->npspan) pcrec_memfn_pres_routed(s, &r->cls);
    }
#endif
    return handle;
}

void pcrec_memfn_use(Ctx *cx, uint32_t handle, const mf_hooks *h, StrBuf *body)
{
    mf_art *art = pcrec_memfn_art(cx);
    PcrecMfSink ps;
    pcrec_memfn_sink(&ps, body);
    kit_check(cx, art, mf_use(art, handle, h, &ps.s, NULL));
}

void pcrec_memfn_locals(Ctx *cx, uint32_t handle, const mf_hooks *h, StrBuf *body)
{
    mf_art *art = pcrec_memfn_art(cx);
    PcrecMfSink ps;
    pcrec_memfn_sink(&ps, body);
    kit_check(cx, art, mf_locals(art, handle, h, &ps.s));
}

void pcrec_memfn_defined(Ctx *cx, uint32_t handle, mf_result *out)
{
    mf_art *art = pcrec_memfn_art(cx);
    kit_check(cx, art, mf_defined(art, handle, out));
}

void pcrec_memfn_call(Ctx *cx, uint32_t handle, const mf_hooks *h, StrBuf *body)
{
    mf_art *art = pcrec_memfn_art(cx);
    PcrecMfSink ps;
    pcrec_memfn_sink(&ps, body);
    kit_check(cx, art, mf_call(art, handle, h, &ps.s));
}

void pcrec_memfn_emit(Ctx *cx, DelegSite id, const mf_site *s,
                      const mf_hooks *h, StrBuf *body)
{
    mf_art *art = pcrec_memfn_art(cx);
    PcrecMfSink ps;
    deleg_check(cx, id, s);
    pcrec_memfn_sink(&ps, body);
#ifdef PCREC_CAND_TRACE
    mf_result *r = pcrec_arena_alloc(&cx->arena, sizeof *r);
    kit_check(cx, art, mf_emit(art, s, h, &ps.s, NULL, r));
    routed_record(id, s, r->row);
#else
    kit_check(cx, art, mf_emit(art, s, h, &ps.s, NULL, NULL));
#endif
}

/* ---- the encoding seam's span compare (N7, [MEMFN] M7) ------------------- */

/* The kit's fold FACT for the backend's (one spelling each side: enc's enum
 * is pcrec's, `mf_fold` the kit's; enc includes no kit header). */
static uint8_t span_fold_kind(PcrecEncFoldKind k)
{
    switch (k) {
    case PCREC_ENC_FOLD_NONE:  return MF_FOLD_NONE;
    case PCREC_ENC_FOLD_ASCII: return MF_FOLD_ASCII;
    case PCREC_ENC_FOLD_UCP:   return MF_FOLD_UCP;
    }
    return MF_FOLD_NONE;
}

mf_site *pcrec_memfn_span_site(Ctx *cx, const PcrecEncSite *es, mf_hooks *h)
{
    mf_site *s = pcrec_memfn_site(cx, DELEG_N7);
    s->body = MF_BODY_ONESHOT;          /* R-23: every entry body is one-shot (no iterator yet) */
    s->form = MF_FORM_STMT;
    s->op = MF_OP_MISMATCH;
    s->handoff = MF_H_ON_DIFF;
    s->empty = MF_EMPTY_NOP;
    s->on_miss_leaves = 1;              /* `on_diff` returns */
    s->use = MF_USE_POSITION;
    s->fold_kind = span_fold_kind(es->fold_kind);
    s->pred.nterm = 1;
    s->pred.need = MF_REQUIRED;
    s->pred.term[0].kind = MF_T_REF;
    s->pred.term[0].need = MF_REQUIRED;
    s->pred.term[0].ppm_hi = MF_PPM_FULL;
    const char *fold = NULL;
    if (es->fold) {                     /* its `$` is the artifact's prefix */
        StrBuf fb = pcrec_sb_scratch(&cx->arena);
        pcrec_enc_emit_site_text(&fb, es->fold, cx->opt->prefix);
        char *t = pcrec_arena_alloc(&cx->arena, fb.len + 1);
        memcpy(t, fb.p, fb.len);
        t[fb.len] = '\0';
        pcrec_sb_free(&fb);
        fold = t;
    }
    PcrecMfU *u = pcrec_arena_alloc(&cx->arena, sizeof *u);
    *u = (PcrecMfU){ .cx = cx, .site = s, .own = es, .indent = PCREC_ENC_SPAN_INDENT };
    *h = (mf_hooks){ .s = PCREC_ENC_SPAN_S, .n = PCREC_ENC_SPAN_N,
                     .lo = PCREC_ENC_SPAN_AT, .ref = PCREC_ENC_SPAN_REF,
                     .reflen = PCREC_ENC_SPAN_REFLEN, .result = PCREC_ENC_SPAN_I,
                     .result_decl = PCREC_ENC_SPAN_I_DECL, .on_miss = es->on_diff,
                     .fold = fold, .indent = PCREC_ENC_SPAN_INDENT,
                     .comment_tier = PCREC_CMT_NONESSENTIAL, .u = u };
    pcrec_memfn_check_use(cx, s, true);     /* on_diff reads the index */
    return s;
}

/* ---- an in-loop ADVANCE site ([MEMFN] R4h, M3) ---------------------------- */

/* The ADVANCE site's member hook: the caller's own class test of position
 * `term`, as written (the byte expression the kit offers is never read: T4
 * stays pcrec's). */
static const char *adv_member(void *u, uint32_t term, const char *byte_expr)
{
    (void)byte_expr;
    const PcrecAdvance *a = ((const PcrecMfU *)u)->own;
    return term < (uint32_t)a->stride ? a->member[term] : NULL;
}

mf_site *pcrec_memfn_advance_site(Ctx *cx, DelegSite id, const PcrecAdvance *a,
                                  mf_hooks *h)
{
    if (a->stride < 1 || a->stride > MF_MAX_TERM)
        pcrec_ctx_fail(cx, 0, "internal error: an ADVANCE site of row %s states "
                       "stride %d (1..%d; no stride is presumed)",
                       pcrec_deleg_sites[id].id, a->stride, MF_MAX_TERM);
    mf_site *s = pcrec_memfn_site(cx, id);
    s->body = MF_BODY_ONESHOT;          /* R-23 */
    s->form = MF_FORM_STMT;
    s->op = MF_OP_SKIP;
    s->handoff = MF_H_ADVANCE;
    s->reverse = a->reverse;
    s->empty = MF_EMPTY_NOP;
    s->use = MF_USE_POSITION;
    s->span_hi = a->span;
    s->count_by_caller = a->count != NULL;
    s->pred.nterm = (uint8_t)a->stride;
    s->pred.need = MF_REQUIRED;
    for (int i = 0; i < a->stride; i++)
        pcrec_memfn_term_set(&s->pred.term[i], i, a->set + 256 * (size_t)i, 0,
                             MF_REQUIRED);
    PcrecAdvance *own = pcrec_arena_alloc(&cx->arena, sizeof *own);
    *own = *a;
    PcrecMfU *u = pcrec_arena_alloc(&cx->arena, sizeof *u);
    *u = (PcrecMfU){ .cx = cx, .site = s, .own = own, .indent = a->indent };
    *h = (mf_hooks){ .s = a->subject, .more = a->more, .peek = a->peek,
                     .step = a->step, .cursor = a->cursor, .count = a->count,
                     .count_start = a->count_start, .member = adv_member,
                     .indent = a->indent, .comment_tier = PCREC_CMT_NONESSENTIAL,
                     .u = u };
    pcrec_memfn_check_use(cx, s, true);     /* the caller reads the cursor */
    return s;
}

void pcrec_memfn_flush_helpers(Ctx *cx, StrBuf *file)
{
    mf_art *art = pcrec_memfn_art(cx);
    PcrecMfSink ps;
    pcrec_memfn_sink(&ps, file);
    kit_check(cx, art, mf_flush_helpers(art, &ps.s));
}

/* ---- the end of an attempt ------------------------------------------------ */

void pcrec_memfn_art_end(Ctx *cx, mf_art *art)
{
    /* `consulted` (R-MS2): its reader is the `<PREFIX>_MEASURES` stamp
       ([MEASURE-SET] M0, §3.5), rendered after this call. Through the kit's
       B3b no routed finder row reads a set key, so it reads 0 today */
    uint8_t consulted = 0;
    if (mf_art_end(art, &consulted))
        pcrec_ctx_fail(cx, 0, "internal error: the memfn kit's artifact end "
                       "failed: %s", mf_art_error(art));
#ifdef PCREC_CAND_TRACE
    /* [MEASURE-SET] the SYNTHETIC CONSULT (trace build only): with
       PCREC_MF_MEAS_CONSULT=ROLE the part ROLE's art reads as consulted, so
       the shell's union (memfn_stamps.c's meas_stamp) is checkable before
       any kit row reads a set key (tests/knowledge/run_part_measures.sh) */
    {
        const char *r = getenv("PCREC_MF_MEAS_CONSULT");
        if (r && cx->emit_in && cx->emit_in->part_role &&
            !strcmp(r, cx->emit_in->part_role))
            consulted = 1;
    }
#endif
    cx->job->meas_consulted = cx->job->meas_consulted || consulted;
    if ((mf_includes(art) & MF_INC_STRING_H) && !cx->job->string_h)
        pcrec_ctx_fail(cx, 0, "internal error: the memfn kit's text calls "
                       "<string.h> functions the prologue did not include");
}
