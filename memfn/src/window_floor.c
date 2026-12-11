/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (memfn/PROVENANCE.md).
 *
 * memfn/src/window_floor.c — THE FLOOR ROW (E-generic): its text, its contract and its arm wf_floor_arm.
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"
#include "window.h"

/* The floor's search as one statement expression over the hooks: E-generic's
 * skeleton, its check rendered first (§2.6.0), its resume its stream row's. */
int wf_floor_expr(wf_rc *rc, mf_sink *o, int want_value)
{
    kb t, cond, e;
    kb_init(&t, rc->art->a);
    kb_init(&cond, rc->art->a);
    kb_init(&e, rc->art->a);
    if (rc->w->chk->test(rc, &t, &cond, NULL)) return -1;
    wf_open(rc, &e, rc->used & PARAM_S, rc->used & PARAM_FL);
    wf_cand(rc, &e);
    kb_printf(&e, "for (; %s; ", cond.p);
    rc->w->strm->next(rc, &e);
    kb_printf(&e, ") if %s { %s = 1; break; } ", t.p, rc->F);
    wf_close(rc, &e, want_value);
    return wf_put(rc->art, o, &e);
}
static const char *const wf_param_decl[] = {
    "const unsigned char *%s", "size_t %s", "size_t %s", "size_t %s", "size_t %s",
};

/* The floor's define: on a FUNC site, its `static inline size_t` function
 * (the candidate loop, its parameters the hooks its text reads). */
static int wf_floor_define(mf_art *art, uint32_t handle, const mf_hooks *h, mf_sink *out)
{
    site_rec *r = &art->sites[handle - 1];
    if (r->site.form != MF_FORM_FUNC) return 0;
    if (!h || !h->fn_name)
        return kit_fail(art, "window floor: a FUNC site needs the fn_name hook");
    const char *fn = h->fn_name(h->u, r->site.pred.fn_ref);
    if (!fn || !*fn)
        return kit_fail(art, "window floor: fn_name gave no name for fn_ref %u",
                        r->site.pred.fn_ref);
    wf_rc rc;
    wf_rc_init(&rc, art, handle, h);
    rc.used = PARAM_MISS;
    kb t, cond, f;
    kb_init(&t, art->a);
    kb_init(&cond, art->a);
    kb_init(&f, art->a);
    if (rc.w->chk->test(&rc, &t, &cond, NULL)) return -1;
    const char *pname[] = { rc.S, rc.N, rc.LO, rc.FL, rc.MISS };
    kb_printf(&f, "static inline size_t %s(", fn);
    int any = 0;
    for (unsigned i = 0; i < 5; i++) {
        if (!(rc.used & (1u << i))) continue;
        if (any) kb_puts(&f, ", ");
        kb_printf(&f, wf_param_decl[i], pname[i]);
        any = 1;
    }
    kb_printf(&f, ")\n{\n    for (size_t %s = %s; %s; ", rc.C, rc.LO, cond.p);
    rc.w->strm->next(&rc, &f);
    kb_printf(&f, ")\n        if %s return %s;\n    return %s;\n}\n\n", t.p, rc.C, rc.MISS);
    r->fn = fn;
    r->params = rc.used;
    return kit_flush(art, &f, out, "mf_define");
}

/* The floor's use: its search in the statement frame, or on a FUNC site the
 * call of the function its define wrote. */
static int wf_floor_use(mf_art *art, uint32_t handle, const mf_hooks *h, mf_sink *out)
{
    site_rec *r = &art->sites[handle - 1];
    if (wf_need(art, h, r)) return -1;
    if (r->site.form != MF_FORM_FUNC) {
        wf_rc rc;
        wf_rc_init(&rc, art, handle, h);
        return wf_frame(&rc, &r->site, "window floor", rc.w->skel->expr, out);
    }
    kb b;
    kb_init(&b, art->a);
    const char *arg[] = { h->s, h->n, h->lo, h->floor, kit_miss(h) };
    const char *hook[] = { "s", "n", "lo", "floor", "miss" };
    kb_printf(&b, "%s(", r->fn);
    int any = 0;
    for (unsigned i = 0; i < 5; i++) {
        if (!(r->params & (1u << i))) continue;
        if (!arg[i])
            return kit_fail(art, "window floor: the call needs the `%s` hook", hook[i]);
        if (any) kb_puts(&b, ", ");
        kb_printf(&b, i == 0 ? "(const unsigned char *)(%s)" : "(%s)", arg[i]);
        any = 1;
    }
    kb_puts(&b, ")");
    return kit_flush(art, &b, out, "mf_use");
}

/* The floor's contract: what wf_floor_use/define read. It serves every class
 * of every field it does not read; it cannot tell a moved candidate from an
 * unmoved one, so a stated `moved` declines it (the generic row's reading). */
static const gate_use wf_floor_uses[] = {
    { CM(STMT) | CM(FUNC), CM(ASSIGN) | CM(ON_MISS) | CM(RETURN), MF_PH_USE,
      FM(s) | FM(n) | FM(lo), GATE_ALWAYS },
    { CM(STMT), CM(ASSIGN), MF_PH_USE, FM(result) | FM(miss), GATE_ALWAYS },
    { CM(STMT), CM(ON_MISS), MF_PH_USE, FM(on_miss), GATE_ALWAYS },
    { CM(FUNC), CM(RETURN), MF_PH_USE, FM(miss), GATE_ALWAYS },
    { CM(FUNC), MF_ANY, MF_PH_DEFINE, FM(fn_name) | FM(fn_ref), GATE_ALWAYS },
    /* an expression floor's F: the three-way guard and the lower bound */
    { MF_ANY, MF_ANY, MF_PH_USE, FM(floor), GATE_WHEN(CM(W_EXPR), wfloor) },
};
const gate_contract wf_floor_ct = { "wfE", "E-generic", NU(wf_floor_uses), {
    WF_SERVES_FRAME WF_SERVES_REST WF_SERVES_WINDOW
    [FLD_entry] = MF_ANY, [FLD_core] = MF_ANY,
    [FLD_moved] = 0,                    /* the generic row's reading (PR-2, R2) */
} };

const arm wf_floor_arm = {
    "wf-floor",
    0,
    wf_family_applies,
    wf_floor_define,
    wf_floor_use,
    &wf_floor_ct,
    NULL,           /* no deny: the family's total fallback (no REPORT site;
                       no byte of a default artifact, wsc6's sweep) */
    1,              /* C-table: an offered table, named by `table_name` */
    0,              /* its compares are its own: no header */
    0,              /* plain loops: no C-library call */
    ARM_TESTS_EVERY,
};
