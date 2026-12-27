#!/usr/bin/env python3
"""r64rev31 AGG-1 prototype: V's level choice (window_vform.c vs_level_of) as a
kit_walk over its rows. Usage: v_walk_make_patch.py TREE (edits TREE/memfn/src
in place; run on a git-archive copy, never on a worktree)."""
import pathlib
import sys

P = pathlib.Path(sys.argv[1]) / "memfn" / "src"


def sub(f, a, b):
    p = P / f
    t = p.read_text()
    assert t.count(a) == 1, (f, a[:60])
    p.write_text(t.replace(a, b))


sub("window.h", """    const char           *opts;         /* the site's --memfn= words (mf_site
                                           .opts): the V level table's deny  */
""", """    const mf_site        *site;         /* the site (its --memfn= words: the
                                           V level rows' denies, kit_walk)   */
    uint32_t              handle;       /* its handle (the V walk's trace)    */
""")
sub("window_text.c", "    rc->opts = art->sites[handle - 1].site.opts;\n",
    "    rc->site = &art->sites[handle - 1].site;\n    rc->handle = handle;\n")
sub("window_vform.c", """struct vs_level {
    unsigned        level;
    vs_block_writer writer;
    const char     *deny;
};
static const struct vs_level v_levels[] = {
    { LV_X86_W32, vs_nib_b, NULL },   /* x86 V has no SIMD-layer deny today (neon_v.md §14 F-4) */
    { LV_A64_Q16, vs_tbl_b, "span-vector-q16" },   /* R-48 (neon_v.md §5) */
};

/* The V level table's searcher: the first row whose level the art admits
 * and whose deny `opts` does not deny, or NULL. */
static const struct vs_level *vs_level_of(const mf_art *art, const char *opts)
{
    for (size_t i = 0; i < sizeof v_levels / sizeof v_levels[0]; i++) {
        const struct vs_level *r = &v_levels[i];
        if (art->levels >> r->level & 1 && (!r->deny || !kit_opt_denied(opts, r->deny))) return r;
    }
    return NULL;
}
""", """struct vs_level {
    unsigned             level;
    vs_block_writer      writer;
    const char          *deny;
    const gate_contract *ct;
};
/* PROTOTYPE (r64rev31, AGG-1): each level row carries the V span rows' own
 * contract shape (window_span.c WF_CT_S), so a row cannot decline where the
 * span row was chosen. */
#define VS_CT(name, row) \\
    static const gate_contract name = { "wfV", row, NU(use_nothing), { \\
        WF_SERVES_LEGACY WF_SERVES_WINDOW [FLD_entry] = MF_ANY, [FLD_core] = MF_ANY, \\
    } };
VS_CT(ct_v_w32, "V-w32")
VS_CT(ct_v_q16, "V-q16")
static const struct vs_level v_levels[] = {
    { LV_X86_W32, vs_nib_b, NULL, &ct_v_w32 },   /* x86 V has no SIMD-layer deny today (neon_v.md §14 F-4) */
    { LV_A64_Q16, vs_tbl_b, "span-vector-q16", &ct_v_q16 },   /* R-48 (neon_v.md §5) */
};
#define VS_NLV (sizeof v_levels / sizeof v_levels[0])
static const gate_contract *vlv_ct(size_t i) { return v_levels[i].ct; }
static int vlv_holds(size_t i, const void *x)
{
    const mf_art *art = x;
    return art->levels >> v_levels[i].level & 1;
}
static const char *vlv_opt(size_t i) { return v_levels[i].deny; }
static const kit_table v_level_table = { "wfV", VS_NLV, vlv_ct, NULL, NULL, vlv_holds, vlv_opt };

/* The V level table's searcher: kit_walk over its rows (deny, gate, the
 * art admits the level), or NULL. */
static const struct vs_level *vs_level_of(const wf_rc *rc)
{
    gate_in in = { .s = rc->site, .art = rc->art };
    gate_tctx tc = { rc->art, "wfV", rc->handle, MF_PH_DEFINE, &in, 1, 0, 0, NULL };
    gate_verdict why = { 0, 0 };
    size_t i = kit_walk(&v_level_table, 0, &in, MF_PH_DEFINE, rc->art->denies, rc->art, &tc,
                        &why);
    return i < VS_NLV ? &v_levels[i] : NULL;
}
""")
sub("window_vform.c", "vs_level_of(art, rc->opts)", "vs_level_of(rc)")
