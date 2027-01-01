/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (memfn/PROVENANCE.md).
 *
 * memfn/src/window_test.c — THE CANDIDATE TEST text (wf_test_to), shared by E-find and the floor.
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"
#include "window.h"


/* One plan entry's test into `t`: a C-run stretch (E-find's `grp`) as ONE run
 * compare at its first position, through the sink (runcmp.c writes C-string
 * literals, so the text so far goes to `o` first and `t` starts again); the
 * stored ONE-CLASS stretch *si where it begins at `i`, by its chosen row's
 * render column; else the position alone. The entries tested, or -1 after
 * kit_fail. */
static int entry_test(wf_rc *rc, kb *t, mf_sink *o, unsigned i, unsigned *si)
{
    const struct wf_plan *w = rc->w;
    mf_art *art = rc->art;
    if (w->grp[i] >= 0) {               /* C-run: every position core        */
        if (!o) return kit_fail(art, "window family: a run compare with no sink");
        kb base;
        kb_init(&base, art->a);
        kb_printf(&base, "%s + ", rc->S);
        wf_at(&base, rc->C, w->off[i]);
        if (base.oom || wf_put(art, o, t)) return kit_fail(art, "window family: out of memory");
        if (run_cmp_render(art, &w->runs->term[w->grp[i]], base.p, 0, o)) return -1;
        kb_init(t, art->a);
        return 1;
    }
    if (*si < w->nstr && w->str[*si].i == i) {
        const struct wf_stretch *st = &w->str[(*si)++];
        return wf_span_render(rc, t, st) ? -1 : (int)st->k;
    }
    return wf_pos_test(rc, t, i) ? -1 : 1;
}

/* THE CANDIDATE TEST at C into `t`: the bound's lower half (where `lower`;
 * E-find raises C past it once, before its loop: wf_raise), then every plan
 * position but the lone index `w->skip` (-1: none), in ascending offset within
 * each of two passes: THE TEXT FIRST (C-text), the C-run compares, then the
 * rest (the byte in front of a match, a class beside the run). Denied
 * (`no-text-first`), one pass takes every entry in ascending offset.
 * The order is a speed and never an answer: the bound was tested before, so
 * every byte read here lies inside the subject. The run's compare refuses
 * nearly every false hit in one branch; tested first, a class or the byte in
 * front costs a branch or two at every hit and spoils the guess of the run's
 * (docs/dev/lanes/pairwhy_report.md, cell B). The floor forms no run compare
 * (its `grp` is -1 throughout) and passes no sink. */
/* 1 iff the test leaves plan entry i to another entry (or the search) in
 * pass `pass`: the ONE skip rule wf_test_to and wf_test_is_true read. */
static int wf_entry_skipped(const struct wf_plan *w, unsigned i, int pass)
{
    int run = w->grp[i] >= 0;
    return (int)i == w->skip || (run && i && w->grp[i - 1] == w->grp[i]) ||
           (w->text_first && run != (pass == 0));
}

static int wf_test_to(wf_rc *rc, kb *t, mf_sink *o, int lower)
{
    const struct wf_plan *w = rc->w;
    kb_puts(t, "(");
    int first = !(lower && wf_lower(rc, t));
    unsigned si = 0;                    /* the next stored stretch           */
    for (int pass = w->text_first ? 0 : 1; pass < 2; pass++)
        for (unsigned i = 0; i < w->n;) {
            if (wf_entry_skipped(w, i, pass)) {
                i++;
                continue;
            }
            if (!first) kb_puts(t, " && ");
            first = 0;
            int k = entry_test(rc, t, o, i, &si);
            if (k < 0) return -1;
            i += (unsigned)k;
        }
    kb_puts(t, first ? "1)" : ")");
    return 0;
}

/* 1 iff C-find's test (wf_test_to at lower = 0) writes no entry: its text is
 * `(1)`, the candidate is a match wherever the search stops (w = d = 0). Read
 * by the walk-loop define (R-69 v2, P2: such a site's loop is the one-arm
 * #else walk under every compiler, walk_bound.md rev 4). */
int wf_test_is_true(const struct wf_plan *w)
{
    for (int pass = w->text_first ? 0 : 1; pass < 2; pass++)
        for (unsigned i = 0; i < w->n; i++)
            if (!wf_entry_skipped(w, i, pass)) return 0;
    return 1;
}

/* The floor's test and its loop condition (the bound's upper half). */
static int wf_test(wf_rc *rc, kb *t, kb *cond)
{
    rc->used |= PARAM_N | PARAM_LO;
    wf_bound(rc, cond);
    return wf_test_to(rc, t, NULL, 1);
}

/* C-find, E-find's check renderer row: the test less the position `w->skip`
 * the search proved, its run compares through sink `o`. */
int c_find_test(wf_rc *rc, kb *t, kb *cond, mf_sink *o)
{
    (void)cond;
    return wf_test_to(rc, t, o, 0);
}

/* C-floor, E-generic's check renderer row: the floor's test, which also
 * writes the bound into `cond` (the for header's). */
int c_floor_test(wf_rc *rc, kb *t, kb *cond, mf_sink *o)
{
    (void)o;
    return wf_test(rc, t, cond);
}
