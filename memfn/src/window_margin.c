/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (memfn/PROVENANCE.md).
 *
 * memfn/src/window_margin.c — TABLE M, the MARGIN, the choice over alternatives (window_site.md §2.1), and its searcher wf_m_choose.
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"
#include "window.h"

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
