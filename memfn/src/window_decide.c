/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (memfn/PROVENANCE.md).
 *
 * memfn/src/window_decide.c — THE DECISION (phase 1): decide, the one walker over Tables A, M and C through their searchers; rows_hold; reply_of.
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"
#include "window.h"

/* ---- THE DECISION (phase 1) ------------------------------------------------ */

/* The trace of decision `d`'s candidate list (MF_TRACE builds, a define's
 * decision only): per alternative every position after C-meet, with the
 * stops Table A chose and the plan's own, then F0 and the walked offsets AS
 * STATED in LISTED order (the facts A-model and C-model read; their order is
 * an input), so the records determine KEY's pick (span_pick.md §The shape "The
 * trace"; stage 1 traces no form's price). M's inputs (A-parked's k0 facts, each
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
                            .members = kit_pos_count(p->set), .mass = p->cost, .core = p->core,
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
        cands(&s->alts[ai], d->rate, kit_find_price(s), &d->a[ai], pos[ai]);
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
