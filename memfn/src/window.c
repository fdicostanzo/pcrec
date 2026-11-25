/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text, except the A-model and
 *   C-model rows, which transcribe pcrec 7050f8652's src/opt/prefix_k.c
 *   selection (verify_cost, model_cost, the scan loop, the greedy verify
 *   pick, its exchange sort, the materiality test), relicensed 0BSD by its
 *   author (D145 addendum 1) (memfn/PROVENANCE.md).
 *
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"
#include "window.h"


/* ---- TABLE A: the stop, per alternative (window_site.md §2.1) ------------- */


/* prefix_k's verify_cost and model_cost, verbatim (§3.2: integer, truncating,
 * in this order). */
static unsigned long long verify_cost(unsigned long long ppm)
{
    unsigned long long tail = ppm < PPM - ppm ? ppm : PPM - ppm;
    return COST(C_VERIFY) + COST(C_MISPRED) * tail / PPM;
}

static unsigned long long model_cost(unsigned long long scan, unsigned long long m,
                                     unsigned long long vc, unsigned long long vr)
{
    return scan + m * vc / PPM + m * vr / PPM * COST(C_ENTER) / PPM;
}

/* A-empty: an empty meet inside a core (C-meet step 1's floor clause). */
static int a_empty_holds(const wf_x *x)
{
    return x->d->a[x->ai].any_empty;
}

/* A-parked: the alternative's verify-YES core position at offset 0 (k0). */
static int a_parked_holds(const wf_x *x)
{
    const wf_pos *p = &x->d->a[x->ai].p[0 - WF_LO];
    return p->present && p->yes && p->ycore;
}

static void a_parked_choose(wf_x *x)
{
    wf_alt *m = &x->d->a[x->ai];
    const uint8_t *k0 = m->p[0 - WF_LO].yset;
    m->has_stop = 1;
    m->stop = 0;
    /* `base`: the parked scan priced by k0's count, not by B's form (§2.1) */
    m->cost = model_cost(kit_pos_count(k0) == 1 ? COST(C_MEMCHR) : COST(C_BITMAP),
                         kit_mass(x->d->rate, k0, 1, KIT_MASS_CAP),
                         0, PPM);
    m->priced = 1;
}

static int a_model_holds(const wf_x *x)
{
    const wf_alt *m = &x->d->a[x->ai];
    return m->f0 >= 0 && m->any_scan;
}

/* A-MODEL and C-MODEL: prefix_k's selection (§3.2), over the candidate
 * list's walked offsets (their OWN sets' masses, `cands`). The scan (the
 * stop) runs over every walked offset that may be the stop (scan cost
 * C_MEMCHR), in listed order; per scan, the other walked offsets by
 * ascending mass through prefix_k's exchange sort, taken greedily
 * (`continue`, never an early stop) while the plan holds fewer than
 * MAX_SET - 1 offsets, F0 the first; the least cost wins (the pick's one
 * before-relation, ties per T_MODEL). */
static void a_model_choose(wf_x *x)
{
    wf_alt *m = &x->d->a[x->ai];
    const wf_walk *w = m->walk;
    kit_pick best = KIT_PICK_NONE;
    int best_sel[2] = { -1, -1 };
    unsigned best_n = 0;
    for (unsigned si = 0; si < m->nwalk; si++) {
        if (!w[si].scan) continue;
        int order[MF_WMAX_SPAN], no = 0;
        for (unsigned j = 0; j < m->nwalk; j++)
            if (j != si) order[no++] = (int)j;
        if (kit_tie_exchanges(T_CMODEL))
            for (int p = 0; p < no; p++)
                for (int q = p + 1; q < no; q++)
                    if (w[order[q]].mass < w[order[p]].mass) {
                        int t = order[p]; order[p] = order[q]; order[q] = t;
                    }
        int sel[2] = { -1, -1 };
        unsigned n = 1;                                 /* F0 */
        unsigned long long vr = m->f0_mass, vc = verify_cost(m->f0_mass);
        unsigned long long cost = model_cost(COST(C_MEMCHR), w[si].mass, vc, vr);
        for (int p = 0; p < no && n < COST(MAX_SET) - 1; p++) {
            unsigned long long nv = vr * w[order[p]].mass / PPM;
            unsigned long long nvc = vc + verify_cost(w[order[p]].mass);
            unsigned long long nc = model_cost(COST(C_MEMCHR), w[si].mass, nvc, nv);
            if (nc >= cost) continue;
            sel[n - 1] = order[p];
            n++;
            vr = nv;
            vc = nvc;
            cost = nc;
        }
        if (kit_pick_takes(&best, cost, T_MODEL, w[si].off)) {
            best = (kit_pick){ (int)si, w[si].off, cost };
            best_n = n - 1;
            best_sel[0] = sel[0];
            best_sel[1] = sel[1];
        }
    }
    m->has_stop = 1;
    m->stop = w[best.pos].off;
    m->cost = best.v;
    m->priced = 1;
    m->npick = best_n;
    for (unsigned i = 0; i < best_n; i++) m->pick[i] = w[best_sel[i]].off;
}

/* A-mass: over the STOP candidates (`cands`: core, not the full set), the
 * least mass (PICK's position mass), ties per the TIE table (a stretch
 * position to the higher offset, a set position to the lower).
 * THE IN-RUN STOP (R-38 K38-2a, the kit ruling [r1.3 K7]): inside a stated
 * verify-YES run R, the stretch candidates are THE RUN DECISION's to order
 * (kit_run_decide over R's positions as C-meet left them, asked from each
 * answer as translate's ranking asks it): only the first of them in its
 * order is a candidate here, so a re-ruled run tie (the lever run-tie-left)
 * moves the stop with the member C-pin holds it to. Under the incumbent tie
 * that first one is the walk's own pick among them (the least mass, the
 * higher offset), so the stop is today's. A verify-NO R keeps the stretch
 * row: its member is that site's own decision (run_member). */
static int a_mass_holds(const wf_x *x)
{
    return x->d->a[x->ai].any_stop;
}

/* The run decision's reader of R's positions after C-meet (`src`, R's first
 * wf_pos): position j's meet set. */
static const uint8_t *meet_at(const void *src, unsigned j, uint8_t buf[32])
{
    (void)buf;
    return ((const wf_pos *)src)[j].set;
}

static void a_mass_choose(wf_x *x)
{
    wf_alt *m = &x->d->a[x->ai];
    kit_pick best = KIT_PICK_NONE;
    /* R's one stop candidate `rs`: the first stretch STOP candidate in the
       run decision's order (INT32_MIN: none, or R is no verify-YES run) */
    const mf_wspan *r = m->run >= 0 && m->alt->spans[m->run].verify == MF_VERIFY_YES
                      ? &m->alt->spans[m->run] : NULL;
    int32_t rs = INT32_MIN;
    if (r) {
        const wf_pos *p0 = &m->p[r->start - WF_LO];
        kit_run_reply rr = KIT_RUN_NONE;
        for (unsigned k = 0; k < r->len && rs == INT32_MIN; k++) {
            rr = kit_run_decide(x->d->rate, kit_run_opts_of(x->d->art, x->d->s, KIT_RUN_WHOLE), meet_at,
                                p0, r->len, k ? &rr : NULL);
            if (!rr.has_scan) break;
            if (p0[rr.scan].stop_ok && p0[rr.scan].stretch) rs = r->start + rr.scan;
        }
    }
    for (unsigned k = 0; k < m->npos; k++) {
        const wf_pos *p = &m->p[k];
        if (!p->stop_ok) continue;
        int32_t o = (int32_t)k + WF_LO;
        if (r && p->stretch && o >= r->start && o < r->start + r->len && o != rs)
            continue;                   /* inside R: the run decision's one */
        int row = p->stretch ? T_MASS_STRETCH : T_MASS_SET;
        if (kit_pick_takes(&best, p->mass, row, (int32_t)k + WF_LO))
            best = (kit_pick){ (int)k, (int32_t)k + WF_LO, p->mass };
    }
    m->has_stop = 1;
    m->stop = best.key;
}

static int a_floor_holds(const wf_x *x)
{
    (void)x;
    return 1;
}

static void a_none_choose(wf_x *x)
{
    x->d->a[x->ai].has_stop = 0;
}

static const gate_use use_entry[] = { { MF_ANY, MF_ANY, MF_PH_DEFINE, FM(entry), GATE_ALWAYS } };

/* A Table-A row's contract: keyed on `entry` and `core` (§2.1: every rule
 * keyed on a stated fact, never on a label [rev3 dD2]). */
#define WF_CT_A(name, row, uses, entries, cores) \
    static const gate_contract name = { "wfA", row, NU(uses), { \
        WF_SERVES_LEGACY WF_SERVES_WINDOW \
        [FLD_entry] = (entries), [FLD_core] = (cores), \
    } };
WF_CT_A(ct_a_empty,  "A-empty",  use_nothing, MF_ANY,     MF_ANY)
WF_CT_A(ct_a_parked, "A-parked", use_entry,   CM(PARKED),  CM(CORED))
WF_CT_A(ct_a_model,  "A-model",  use_entry,   CM(RESEED),  CM(CORED))
WF_CT_A(ct_a_mass,   "A-mass",   use_entry,   CM(NOENTRY), CM(CORED))
WF_CT_A(ct_a_floor,  "A-floor",  use_nothing, MF_ANY,     MF_ANY)

typedef struct {
    int  (*holds)(const wf_x *x);
    void (*choose)(wf_x *x);
    const gate_contract *ct;
    const char *path;           /* the decision's path id                    */
    const char *basis;
} wf_arow;

/* TABLE A, first match (window_site.md §2.1, with C-meet's empty-meet floor
 * clause first and the floor row last). A-model's domain is MEASURED (the
 * scan moves, as a singleton: uuid 4.5x, iso-ts 4.8x, stack-frame 7.2x,
 * needleXYZW 17.1x; bignum 0.96-1.02x stayed, offset_k_skip.md §7.3). */
static const wf_arow wf_arows[] = {
    { a_empty_holds,  a_none_choose,   &ct_a_empty,  "empty",
      "C-meet: an empty meet inside a core never holds (window_site.md §2.3 step 1)" },
    { a_parked_holds, a_parked_choose, &ct_a_parked, "parked",
      "role A: the parked scan may skip only bytes that keep the machine parked (today's)" },
    { a_model_holds,  a_model_choose,  &ct_a_model,  "reseed",
      "prefix_k verbatim (§3.2); the domain MEASURED (offset_k_skip.md §7.3)" },
    { a_mass_holds,   a_mass_choose,   &ct_a_mass,   "mass",
      "580/581 (REPORT); pcrec_find_run_rank (parts)" },
    { a_floor_holds,  a_none_choose,   &ct_a_floor,  "floor",
      "no core position constraining a byte: the floor row" },
};
#define WF_NAROWS (sizeof wf_arows / sizeof wf_arows[0])

static const gate_contract *a_ct(size_t i) { return wf_arows[i].ct; }
static int a_holds(size_t i, const void *x) { return wf_arows[i].holds(x); }
static const kit_table wf_atable = { "wfA", WF_NAROWS, a_ct, NULL, NULL, a_holds, NULL };

/* Table A's walk for alternative `ai` of `d` (decide's per-alternative step,
 * traced unless `quiet`): the row taken, then its choose. */
void wf_a_choose(const mf_art *art, const mf_site *s, int quiet, wf_dec *d, unsigned ai)
{
    wf_facts f = { s, &s->alts[ai] };
    gate_in in = { .s = s, .wf = &f };
    gate_tctx tc = { art, "wfA", art->nsites + 1, MF_PH_DEFINE, &in, 0, quiet, 0, NULL };
    gate_verdict why = { 0, 0 };
    wf_x x = { d, ai };
    size_t r = kit_walk(&wf_atable, 0, &in, MF_PH_DEFINE, 0, &x, &tc, &why);
    /* the floor row serves every class: the walk always chooses */
    d->a[ai].arow = r < WF_NAROWS ? r : WF_NAROWS - 1;
    wf_arows[d->a[ai].arow].choose(&x);
}

/* Table A row `arow`'s path id (the reply's `path`). */
const char *wf_a_path(size_t arow) { return wf_arows[arow].path; }

/* 1 iff Table A row `arow` is A-model (C-model's and MARGIN's reading). */
int wf_a_is_model(size_t arow) { return wf_arows[arow].ct == &ct_a_model; }

/* ---- the MARGIN, the choice over alternatives (window_site.md §2.1) -------- */

static int m_one_holds(const wf_x *x)
{
    return x->d->na == 1;
}

/* The two stated alternatives' indices: PARKED's and RESEED's (wf_check). */
static void m_pair(const wf_dec *d, unsigned *pk, unsigned *rs)
{
    *pk = d->a[0].alt->entry == MF_ENTRY_PARKED ? 0 : 1;
    *rs = 1 - *pk;
}

/* MARGIN: a RESEED alternative wins only at less than HALF the least-cost
 * PARKED one, `best * NUM < base * DEN` (prefix_k: `best * MATERIAL_NUM >=
 * base * MATERIAL_DEN` rejects); both priced, the PARKED by A-parked's empty
 * plan and the RESEED by A-model. A tie is the TIE table's. */
static int m_margin_holds(const wf_x *x)
{
    const wf_dec *d = x->d;
    unsigned pk, rs;
    if (d->na != 2) return 0;
    m_pair(d, &pk, &rs);
    if (!d->a[pk].priced || !d->a[rs].priced || !wf_a_is_model(d->a[rs].arow))
        return 0;
    unsigned long long l = d->a[rs].cost * COST(MATERIAL_NUM);
    unsigned long long r = d->a[pk].cost * COST(MATERIAL_DEN);
    return l < r || (l == r && kit_tie_reseeds(T_MARGIN));
}

static int m_parked_holds(const wf_x *x)
{
    return x->d->na == 2;
}

static const gate_use use_alts[] = { { MF_ANY, MF_ANY, MF_PH_DEFINE, FM(alts), GATE_ALWAYS } };
#define WF_CT_M(name, row, alts) \
    static const gate_contract name = { "wfM", row, NU(use_alts), { \
        WF_SERVES_LEGACY \
        [FLD_alts] = (alts), [FLD_entry] = MF_ANY, [FLD_span_start] = MF_ANY, \
        [FLD_core] = MF_ANY, [FLD_verify] = MF_ANY, [FLD_toffer] = MF_ANY, \
        [FLD_wfloor] = MF_ANY, \
    } };
WF_CT_M(ct_m_one,    "M-one",    CM(ONE))
WF_CT_M(ct_m_margin, "MARGIN",   CM(MANY))
WF_CT_M(ct_m_parked, "M-parked", CM(MANY))

enum { M_ONE, M_MARGIN, M_PARKED };
static const struct {
    int (*holds)(const wf_x *x);
    const gate_contract *ct;
    const char *basis;
} wf_mrows[] = {
    [M_ONE]    = { m_one_holds,    &ct_m_one,    "one alternative stated: it" },
    [M_MARGIN] = { m_margin_holds, &ct_m_margin, "ARGUED (offset_k_skip.md §4.5; ipv4's "
                                                 "1.5-1.6x inside the error bars)" },
    [M_PARKED] = { m_parked_holds, &ct_m_parked, "the PARKED alternative: today's baseline" },
};
#define WF_NMROWS (sizeof wf_mrows / sizeof wf_mrows[0])

static const gate_contract *m_ct(size_t i) { return wf_mrows[i].ct; }
static int m_holds(size_t i, const void *x) { return wf_mrows[i].holds(x); }
static const kit_table wf_mtable = { "wfM", WF_NMROWS, m_ct, NULL, NULL, m_holds, NULL };

/* Table M's walk over decision `d` under decide's `in` and `tc`: the
 * chosen alternative `d->ch` (MARGIN: the re-seeding one; M-parked: the
 * parked one; else 0). */
void wf_m_choose(wf_dec *d, const gate_in *in, const gate_tctx *tc)
{
    gate_verdict why = { 0, 0 };
    wf_x x = { d, 0 };
    size_t mr = kit_walk(&wf_mtable, 0, in, MF_PH_DEFINE, 0, &x, tc, &why);
    if (mr == M_MARGIN) {
        unsigned pk, rs;
        m_pair(d, &pk, &rs);
        d->ch = (int)rs;
    } else if (mr == M_PARKED) {
        unsigned pk, rs;
        m_pair(d, &pk, &rs);
        d->ch = (int)pk;
    } else {
        d->ch = 0;
    }
}

/* ---- THE DECISION (phase 1) ------------------------------------------------ */

/* The trace of decision `d`'s candidate list (MF_TRACE builds, a define's
 * decision only): per alternative every position after C-meet, with the
 * stops Table A chose and the plan's own, then F0 and the walked offsets AS
 * STATED in LISTED order (the facts A-model and C-model read; their order is
 * an input), so the records determine KEY's pick (span_pick.md §The shape "The
 * trace"; stage 1 traces no price). M's inputs (A-parked's k0 facts, each
 * alternative's entry, the verify-YES meet at 0) are NOT in the records yet:
 * they come with row 1. */
static void trace_cands(const wf_dec *d, const gate_tctx *tm)
{
    if (!GATE_TRACING || tm->quiet) return;
    gate_tctx tc = *tm;
    tc.table = "wfA";               /* KEY's candidates */
    for (unsigned ai = 0; ai < d->na; ai++) {
        const wf_alt *m = &d->a[ai];
        for (unsigned k = 0; k < m->npos; k++) {
            const wf_pos *p = &m->p[k];
            if (!p->present) continue;
            gate_cand c = { .src = GATE_CAND_POS, .alt = ai, .off = (int32_t)k + WF_LO,
                            .members = kit_pos_count(p->set), .mass = p->mass, .core = p->core,
                            .stop_ok = p->stop_ok, .stretch = p->stretch };
            for (unsigned i = 0; i < m->nwalk; i++) c.walked |= m->walk[i].off == c.off;
            c.key = m->has_stop && m->stop == c.off;
            c.incumbent = c.key && (int)ai == d->ch;
            gate_trace_cand(&tc, &c);
        }
        if (m->f0 >= 0) {
            gate_cand c = { .src = GATE_CAND_F0, .alt = ai, .members = m->f0_members,
                            .mass = m->f0_mass };
            gate_trace_cand(&tc, &c);
        }
        for (unsigned i = 0; i < m->nwalk; i++) {
            gate_cand c = { .src = GATE_CAND_WALK, .alt = ai, .idx = i, .off = m->walk[i].off,
                            .members = m->walk[i].members, .mass = m->walk[i].mass,
                            .scan = m->walk[i].scan };
            gate_trace_cand(&tc, &c);
        }
    }
}

/* Tables A, M and C over window site `s` (wf_check'd) into `d`; the walks are
 * traced unless `quiet`. */
int decide(const mf_art *art, const mf_site *s, int quiet, mf_arena *al, wf_dec *d)
{
    memset(d, 0, sizeof *d);
    d->art = art;
    d->s = s;
    d->rate = kit_byte_rate(art);
    d->na = s->nalt;
    /* the working state, sized by each alternative's extent (never by the
       ceiling), from `al`: the plan holds one alternative's positions */
    wf_pos *pos[MF_WMAX_ALT];
    for (unsigned ai = 0; ai < d->na; ai++) {
        unsigned n = wf_extent(&s->alts[ai]);
        pos[ai] = al->alloc(al->u, n * sizeof *pos[ai]);
        if (!pos[ai]) return -1;
        if (n > d->pcap) d->pcap = n;
    }
    d->poff = al->alloc(al->u, (d->pcap ? d->pcap : 1) * sizeof *d->poff);
    d->pterm = al->alloc(al->u, (d->pcap ? d->pcap : 1) * sizeof *d->pterm);
    if (!d->poff || !d->pterm) return -1;
    for (unsigned ai = 0; ai < d->na; ai++) {
        cands(&s->alts[ai], d->rate, &d->a[ai], pos[ai]);
        wf_a_choose(art, s, quiet, d, ai);
    }
    wf_facts f = { s, NULL };
    gate_in in = { .s = s, .wf = &f };
    gate_tctx tc = { art, "wfM", art->nsites + 1, MF_PH_DEFINE, &in, 0, quiet, 0, NULL };
    wf_m_choose(d, &in, &tc);
    c_plan(d);
    snprintf(d->path, sizeof d->path, "%s%s", wf_a_path(d->a[d->ch].arow),
             d->pinned ? "+pin" : "");
    trace_cands(d, &tc);
    return 0;
}

/* 1 iff the caller's `rows` can hold decision `d`'s plan lists: plan and
 * plan_term, plus plan_test where the ask is `framed`, each of plan_cap >=
 * np entries (an empty plan needs no list). THE STORAGE PRECONDITION: an
 * ask checks it before its first write to `rows`, so a refused ask writes
 * nothing there (memfn.h mf_wdecide; review r27 SEAM-1). */
int rows_hold(const wf_dec *d, const mf_rows *rows, int framed)
{
    if (!rows) return 0;
    if (!d->np) return 1;
    return rows->plan && rows->plan_term && (!framed || rows->plan_test) &&
           d->np <= rows->plan_cap;
}

/* The reply's DECISION GROUP (`alt` .. `path`) from decision `d`, the reply
 * zeroed whole first (padding and the frame part included), its plan lists
 * written into the caller's `rows` (MF_SITE_ABI 30). The caller has checked
 * rows_hold. */
void reply_of(const wf_dec *d, mf_wreply *out, const mf_rows *rows)
{
    const wf_alt *m = &d->a[d->ch];
    memset(out, 0, sizeof *out);
    out->alt = (uint8_t)d->ch;
    out->reseed = (uint8_t)d->reseed;
    out->has_stop = (uint8_t)m->has_stop;
    if (m->has_stop) {
        out->stop = m->stop;
        memcpy(out->stop_set, rd_set(d, &m->p[m->stop - WF_LO]), 32);
    }
    out->nplan = (uint16_t)d->np;
    for (unsigned i = 0; i < d->np; i++) {
        rows->plan[i] = d->poff[i];
        rows->plan_term[i] = d->pterm[i];
    }
    out->plan = rows->plan;
    out->plan_term = rows->plan_term;
    out->pinned = (uint8_t)d->pinned;
    out->run_stated = (uint8_t)d->run_stated;
    if (d->run_stated) {
        out->run_member = d->member;
        out->run_lo = d->run_lo;
        out->run_len = (uint16_t)d->run_len;
    }
    snprintf(out->path, sizeof out->path, "%s", d->path);
}


