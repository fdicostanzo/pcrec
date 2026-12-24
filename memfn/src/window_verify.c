/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text, except the C-model rows, which transcribe pcrec 7050f8652's src/opt/prefix_k.c selection (the greedy verify pick, its exchange sort, the materiality test), relicensed 0BSD by its author (D145 addendum 1) (memfn/PROVENANCE.md).
 *
 * memfn/src/window_verify.c — TABLE C, the verify plan (window_site.md §2.3), and its searcher c_plan.
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"
#include "window.h"

/* ---- TABLE C: the verify plan (window_site.md §2.3) ------------------------
 *
 * Its rows in step order, each applied where it holds, in listed order within
 * a step, over the chosen alternative and its stop; C-floor or C-yes, C-model
 * or C-none, C-table or C-own hold exclusively. Four rows are not applied by
 * this list: C-meet by `merge` in the candidate builder `cands` (BEFORE Table
 * A, which reads the meet; so before C-member, which runs after M), and
 * C-table/C-own by `plan_of` (phase 2, where the hooks say whether pcrec
 * names its tables), and C-text by the test's renderer. C-bound is the subtraction after each adder (two rows:
 * its set is the adder's), where the design lists it first as the rule. */

/* 1 iff offset `off` is in the plan so far. */
int in_plan(const wf_dec *d, int32_t off)
{
    for (unsigned i = 0; i < d->np; i++) if (d->poff[i] == off) return 1;
    return 0;
}

/* THE PLAN IS A SET until C-asc: `plan_drop` swaps the last entry into the
 * hole, so the order between steps is the adders' and the drops' accident
 * (BASE sorted at a different point). Every reader between them is order-free
 * (`in_plan`, `tested_elsewhere`, `in_pinned`); C-run and C-asc order it. */
static void plan_add(wf_dec *d, int32_t off)
{
    if (!in_plan(d, off) && d->np < d->pcap) d->poff[d->np++] = off;
}

static void plan_drop(wf_dec *d, int32_t off)
{
    for (unsigned i = 0; i < d->np; i++)
        if (d->poff[i] == off) { d->poff[i] = d->poff[--d->np]; return; }
}

static const wf_alt *chosen(const wf_dec *d) { return &d->a[d->ch]; }

/* The run member's reader of consecutive 32-byte sets (`src`): position j. */
const uint8_t *sets_at(const void *src, unsigned j, uint8_t buf[32])
{
    (void)buf;
    return (const uint8_t *)src + 32u * j;
}

/* R's MEMBER and STRETCH (the reply owns both, §2.3 [rev3.2 n4]), keyed on
 * R's stated verify (wsc3 rulings 3-4):
 *   verify NO   R is a filter the plan may skip in part (the DFA prefilter's
 *               pinned run, stated as its walk-proven positions): the member
 *               is the least-mass EXACT position (one member), ties per the
 *               TIE table's stretch row, and the stretch the maximal run of
 *               exact positions around it (today's run-pinned compare); no
 *               exact position, no member;
 *   verify YES  R must hold whole (a pre-check part's run): the member and
 *               the stretch are THE RUN DECISION's (kit_run_decide, R whole:
 *               the cheapest position of all of R (kit_find_cost),
 *               the same tie, pcrec_find_run_scan_index's rule, the part's
 *               scan and `@idx`; a masked part is one compare today).
 * The verify-NO member is this site's own decision (span_runs_sheet.md
 * §2.5): it asks the run decision's EXACT_AROUND mode with the stretch
 * row's tie stated here, so the lever leaves it behind (kit_run_member's one
 * caller is kit_run_decide). */
/* R's MEMBER OPTIONS, the one home of the member's tie (run_member asks
 * them; translate ranks a pinned R's term under the same tie, so the
 * ranking's first answer is the member): verify NO, the EXACT_AROUND mode,
 * its tie the stretch row stated here (the lever leaves this site's decision
 * behind, §2.5); verify YES, the whole run, the art's tie. */
kit_run_opts member_opts(const wf_dec *d, const mf_wspan *r)
{
    return r->verify == MF_VERIFY_NO ? (kit_run_opts){ KIT_RUN_EXACT_AROUND, T_MASS_STRETCH, 0,
                                                       kit_find_price(d->s) }
                                     : kit_run_opts_of(d->art, d->s, KIT_RUN_WHOLE);
}

static void run_member(wf_dec *d)
{
    const wf_alt *m = chosen(d);
    d->run_stated = m->run >= 0;
    if (!d->run_stated) return;
    const mf_wspan *r = &m->alt->spans[m->run];
    unsigned lo, hi;
    int bj;
    kit_run_reply rr = kit_run_decide(d->rate, member_opts(d, r), sets_at, r->set, r->len, NULL);
    if (!rr.has_scan) {                 /* no (exact) position: no member */
        d->run_stated = 0;
        return;
    }
    bj = rr.scan;
    lo = rr.ver_lo;
    hi = (unsigned)rr.ver_lo + rr.ver_len;
    d->member = r->start + bj;
    d->run_lo = r->start + (int32_t)lo;
    d->run_len = (int)(hi - lo);
}

static int in_pinned(const wf_dec *d, int32_t o)
{
    return d->pinned && o >= d->run_lo && o < d->run_lo + d->run_len;
}

static int c_floor_holds(const wf_dec *d) { return !chosen(d)->has_stop; }
static int c_stop_holds(const wf_dec *d)  { return chosen(d)->has_stop; }
static int c_model_holds(const wf_dec *d)
{
    return chosen(d)->has_stop && wf_a_is_model(chosen(d)->arow);
}
static int c_none_holds(const wf_dec *d)  { return chosen(d)->has_stop && !c_model_holds(d); }
static int c_always(const wf_dec *d)      { (void)d; return 1; }

/* C-floor: the FLOOR row's plan, a byte loop over every position of the
 * chosen alternative's spans; on a PARKED alternative that reads R, so the
 * plan re-seeds wherever a verify-NO span is stated (§3.5) */
static void c_floor(wf_dec *d)
{
    const wf_alt *m = chosen(d);
    for (unsigned i = 0; i < m->alt->nspan; i++)
        if (m->alt->spans[i].verify == MF_VERIFY_NO && m->alt->entry == MF_ENTRY_PARKED)
            d->reseed = 1;
    for (unsigned k = 0; k < m->npos; k++)
        if (m->p[k].present) plan_add(d, (int32_t)k + WF_LO);
}

/* C-yes: every verify-YES position (on a RESEED alternative, F0 at 0). */
static void c_yes(wf_dec *d)
{
    const wf_alt *m = chosen(d);
    for (unsigned k = 0; k < m->npos; k++)
        if (m->p[k].present && m->p[k].yes) plan_add(d, (int32_t)k + WF_LO);
}

/* C-bound: minus every position the adder just before it put in whose meet is
 * the full set (it tests nothing; the hoisted bound is its only role,
 * `plan_of`): `yes` the verify-YES meet (after C-yes), else the meet the plan
 * reads (after C-floor). Two rows below, one per adder, so no apply re-derives
 * which adder ran. */
static void bound_by(wf_dec *d, int yes)
{
    const wf_alt *m = chosen(d);
    for (unsigned i = d->np; i-- > 0;) {
        const wf_pos *p = &m->p[d->poff[i] - WF_LO];
        if (kit_pos_full(yes ? p->yset : rd_set(d, p))) plan_drop(d, d->poff[i]);
    }
}

static void c_bound_yes(wf_dec *d)   { bound_by(d, 1); }
static void c_bound_floor(wf_dec *d) { bound_by(d, 0); }

/* C-model: A-model's greedy picks (prefix_k's `sel[]`). */
static void c_model(wf_dec *d)
{
    const wf_alt *m = chosen(d);
    for (unsigned i = 0; i < m->npick; i++) plan_add(d, m->pick[i]);
}

static void c_none(wf_dec *d) { (void)d; }

/* 1 iff the plan tests offset `o` through a span OTHER than R: a C-model
 * pick, or another verify-YES span constraining a byte there (C-yes). */
static int tested_elsewhere(const wf_dec *d, int32_t o)
{
    const wf_alt *m = chosen(d);
    if (!in_plan(d, o)) return 0;
    for (unsigned i = 0; i < m->npick; i++)
        if (m->pick[i] == o) return 1;
    for (unsigned i = 0; i < m->alt->nspan; i++) {
        const mf_wspan *sp = &m->alt->spans[i];
        if ((int)i == m->run || sp->verify != MF_VERIFY_YES || o < sp->start ||
            o >= sp->start + sp->len)
            continue;
        if (!kit_pos_full(sp->set[o - sp->start])) return 1;
    }
    return 0;
}

/* C-pin: R becomes ONE compare where it is stated (two or more positions),
 * the stop IS its member, and the plan does not already test all of it
 * through the other spans (`[code]`: pf_run_applies_common requires the
 * member to EQUAL the scan; its clause 4 asks whether the model's own
 * selection tests the run, so R's own verify-YES positions do not count).
 * On a PARKED alternative the plan then reads R: it re-seeds. */
static void c_pin(wf_dec *d)
{
    const wf_alt *m = chosen(d);
    if (!m->has_stop || !d->run_stated || d->run_len < 2 || m->stop != d->member) return;
    const mf_wspan *r = &m->alt->spans[m->run];
    int all = 1;
    for (unsigned j = 0; j < r->len; j++)
        if (r->start + (int32_t)j != m->stop && !tested_elsewhere(d, r->start + (int32_t)j))
            all = 0;
    if (all) return;
    d->pinned = 1;
    if (m->alt->entry == MF_ENTRY_PARKED) d->reseed = 1;
    for (int j = 0; j < d->run_len; j++) plan_add(d, d->run_lo + j);
}

/* C-stop: minus the stop's own position (B finds its set, the position's
 * own), except inside a pinned stretch (C-pin keeps it whole). */
static void c_stop(wf_dec *d)
{
    if (!in_pinned(d, chosen(d)->stop)) plan_drop(d, chosen(d)->stop);
}

/* C-asc: ascending offset (today's). */
static void c_asc(wf_dec *d)
{
    for (unsigned i = 1; i < d->np; i++)
        for (unsigned j = i; j > 0 && d->poff[j] < d->poff[j - 1]; j--) {
            int32_t t = d->poff[j]; d->poff[j] = d->poff[j - 1]; d->poff[j - 1] = t;
        }
}

/* C-run: the compare each plan position belongs to, in plan order. A pinned
 * stretch is ONE compare, of exactly its positions; otherwise a maximal
 * stretch of consecutive one-member or cube positions inside ONE stated span
 * of two or more positions, never through a position a one-position span
 * covers ([rev3.1 W2]: ofs_test_model's one term per selected offset).
 * Grouping reads adjacency, so it orders first (C-asc is idempotent). */
_Static_assert(MF_WPLAN_MAX <= UINT16_MAX, "a plan's compare index (< np <= MF_WPLAN_MAX) is a uint16_t: pterm, mf_wreply.plan_term");
static void c_run(wf_dec *d)
{
    const wf_alt *m = chosen(d);
    uint16_t term = 0;
    c_asc(d);
    for (unsigned i = 0; i < d->np; i++) {
        if (i && d->poff[i] == d->poff[i - 1] + 1) {
            int32_t o = d->poff[i];
            int join;
            if (in_pinned(d, o) || in_pinned(d, o - 1)) {
                join = in_pinned(d, o) && in_pinned(d, o - 1);
            } else {
                const wf_pos *p = &m->p[o - WF_LO], *q = &m->p[o - 1 - WF_LO];
                int a, b;
                join = !p->one_pos && !q->one_pos &&
                       kit_pos_shape(rd_set(d, p), &a, &b) && kit_pos_shape(rd_set(d, q), &a, &b);
                int same = 0;       /* both inside ONE stated span of >= 2 */
                for (unsigned k = 0; join && !same && k < m->alt->nspan; k++) {
                    const mf_wspan *sp = &m->alt->spans[k];
                    same = sp->len >= 2 && o - 1 >= sp->start && o < sp->start + sp->len;
                }
                join = join && same;
            }
            if (join) {
                d->pterm[i] = d->pterm[i - 1];
                continue;
            }
        }
        d->pterm[i] = term++;
    }
}

static const struct {
    int         step;
    const char *row;
    int       (*holds)(const wf_dec *d);
    void      (*apply)(wf_dec *d);      /* NULL: applied where the doc says */
    const char *rule;
} wf_crows[] = {
    { 0, "C-meet",  c_always,      NULL,
      "positions at one offset, across spans, are ONE position: their sets' intersection "
      "over the spans the plan may read (`merge`, in the candidate builder `cands`, BEFORE "
      "Table A: not applied by this list)" },
    { 1, "C-member", c_always,     run_member,
      "THE RUN MEMBER first, an output of the plan (mf_wreply.run_member): R's cheapest "
      "position and its stretch (kit_run_decide for a verify-YES run, ties per its options "
      "(T_MASS_STRETCH, T_RUN_LEFT under the lever run-tie-left); its EXACT_AROUND mode "
      "for a verify-NO one, ties per T_MASS_STRETCH; wsc3 rulings 3-4)" },
    { 2, "C-floor", c_floor_holds, c_floor,
      "the floor row (no stop): every position of the chosen alternative's spans" },
    { 2, "C-bound(floor)", c_floor_holds, c_bound_floor,
      "a FULL-SET position is never a plan test: its only role is the hoisted core bound "
      "(`plan_of`; window_site.md F3, end_back a core position): minus C-floor's over the "
      "meet the plan reads (the design lists C-bound first, as the rule; it is applied "
      "here as the subtraction after its adder)" },
    { 2, "C-yes",   c_stop_holds,  c_yes,   "every verify-YES position" },
    { 2, "C-bound(yes)", c_stop_holds, c_bound_yes,
      "the same rule after C-yes, over the verify-YES meet" },
    { 2, "C-model", c_model_holds, c_model,
      "on a RESEED alternative: plus prefix_k's greedy pick among the walked offsets" },
    { 2, "C-none",  c_none_holds,  c_none,  "otherwise no verify-NO position" },
    { 3, "C-pin",   c_stop_holds,  c_pin,
      "R becomes ONE compare when stated, the stop IS its member and the plan does not "
      "already test all of it through the other spans; the stretch is the exact run around "
      "the member (verify NO) or R whole (verify YES; wsc3 rulings 3-4)" },
    { 4, "C-stop",  c_stop_holds,  c_stop,
      "minus the stop's own position, except inside a pinned stretch" },
    { 5, "C-run",   c_always,      c_run,
      "a maximal stretch of consecutive one-member or cube positions inside ONE stated span "
      "is one compare; never across a one-position span" },
    { 6, "C-table", c_always,      NULL,
      "an offered table, pcrec's name (`plan_of`, phase 2: the hooks name it)" },
    { 6, "C-own",   c_always,      NULL,    "else the kit's own set test (`plan_of`)" },
    { 7, "C-asc",   c_always,      c_asc,   "ascending offset (today's)" },
    { 8, "C-text",  c_always,      NULL,
      "the TEXT's order, over C-asc's: the run compares first, then the other positions; the "
      "deny `text-first` leaves C-asc's (`wf_test_to`, phase 2)" },
};
#define WF_NCROWS (sizeof wf_crows / sizeof wf_crows[0])

/* T-VERIFY (span_pick.md §The tables): the step list read in order, every
 * holding row applying, the run member first. */
void c_plan(wf_dec *d)
{
    d->np = 0;
    d->pinned = 0;
    d->reseed = chosen(d)->alt->entry == MF_ENTRY_RESEED;
    for (size_t i = 0; i < WF_NCROWS; i++)
        if (wf_crows[i].apply && wf_crows[i].holds(d)) wf_crows[i].apply(d);
}
