"""r64rev3: writes the R6 PROTOTYPE patch (walk_vector.md rev 3 §3.2 H6): one
level-block writer and one token writer in levels.c, called by FUNC
(ofsskip.c), vany (vany.c) and V (window_vform.c). Never kit text; a
prototype to make the 0-byte claim checkable.
Usage: python3 -I r6_make_patch.py TREE OUT.patch   (TREE: a pcrec checkout)"""
import os, subprocess, sys, tempfile

tree, outp = sys.argv[1], sys.argv[2]
files = ['kit.h', 'levels.c', 'ofsskip.c', 'vany.c', 'window_vform.c']
tmp = tempfile.mkdtemp(prefix='r6.')
for side in 'ab':
    os.makedirs(os.path.join(tmp, side, 'memfn', 'src'))
    for f in files:
        with open(os.path.join(tree, 'memfn', 'src', f)) as s, \
             open(os.path.join(tmp, side, 'memfn', 'src', f), 'w') as d:
            d.write(s.read())
B = os.path.join(tmp, 'b', 'memfn', 'src')

def sub(fn, old, new, count=1):
    p = os.path.join(B, fn)
    t = open(p).read()
    assert t.count(old) == count, (fn, old[:70], t.count(old))
    open(p, 'w').write(t.replace(old, new))

sub('kit.h', '#define ofs_fn_fits      MF_NS(ofs_fn_fits)',
'''/* r64rev3 PROTOTYPE (walk_vector.md rev 3 §3.2 H6): THE LEVEL BLOCK, one
 * writer for every per-site function with level bodies: opens the sink's
 * bracket at level `lv`, reports the level's header bit into *includes, has
 * `text` write the block's functions (each ending "}\\n"), writes the blank
 * line and closes the bracket. 0, or -1 where `text` failed. */
typedef int (*kit_lvl_text)(const void *ctx, mf_sink *o);
#define kit_level_block MF_NS(kit_level_block)
int kit_level_block(mf_sink *o, uint32_t *includes, unsigned lv, kit_lvl_text text,
                    const void *ctx);
/* THE TOKEN, one writer: `<form>@<stamp>[+<stamp>..]` for levels lv[0..n),
 * top-down, comma-joined onto forms (match_api.md §6.3.10). */
#define kit_note_form MF_NS(kit_note_form)
void kit_note_form(kb *forms, const char *form, const unsigned *lv, unsigned n);
#define ofs_fn_fits      MF_NS(ofs_fn_fits)''')

p = os.path.join(B, 'levels.c')
t = open(p).read() + '''
/* kit.h (r64rev3 prototype). */
int kit_level_block(mf_sink *o, uint32_t *includes, unsigned lv, kit_lvl_text text,
                    const void *ctx)
{
    o->simd_open(o->u, (int)lv);
    *includes |= kit_level(lv)->includes;
    if (text(ctx, o)) return -1;
    o->puts(o->u, "\\n");
    o->simd_close(o->u);
    return 0;
}

void kit_note_form(kb *forms, const char *form, const unsigned *lv, unsigned n)
{
    kb_printf(forms, "%s%s@", forms->len ? "," : "", form);
    for (unsigned j = 0; j < n; j++)
        kb_printf(forms, "%s%s", j ? "+" : "", kit_level(lv[j])->stamp);
}
'''
open(p, 'w').write(t)

sub('ofsskip.c', '''static void fn_note_form(mf_art *art, const fn_row *const *rung, unsigned nr)
{
    kb_printf(&art->forms, "%s%s@", art->forms.len ? "," : "", rung[0]->decl->form);
    for (unsigned j = 0; j < nr; j++)
        kb_printf(&art->forms, "%s%s", j ? "+" : "", kit_level(rung[j]->decl->level)->stamp);
}''', '''static void fn_note_form(mf_art *art, const fn_row *const *rung, unsigned nr)
{
    unsigned lv[MF_NLEVEL];
    for (unsigned j = 0; j < nr; j++) lv[j] = rung[j]->decl->level;
    kit_note_form(&art->forms, rung[0]->decl->form, lv, nr);
}''')
sub('ofsskip.c', '''static int fn_level_block(mf_art *art, const mf_hooks *h, const fn_in *x,
                          const fn_row *r, const char *name, const char *fall,
                          mf_sink *o)
{
    o->simd_open(o->u, (int)r->decl->level);
    art->includes |= kit_level(r->decl->level)->includes;
    if (fn_head(art, h, x->p, name, o) || r->decl->render(art, h, x, r->decl, fall, o))
        return -1;
    o->puts(o->u, "\\n");
    o->simd_close(o->u);
    return 0;
}''', '''typedef struct { mf_art *art; const mf_hooks *h; const fn_in *x; const fn_row *r;
                 const char *name, *fall; } fn_blk_ctx;
static int fn_blk_text(const void *ctx, mf_sink *o)
{
    const fn_blk_ctx *c = ctx;
    return fn_head(c->art, c->h, c->x->p, c->name, o) ||
           c->r->decl->render(c->art, c->h, c->x, c->r->decl, c->fall, o) ? -1 : 0;
}
static int fn_level_block(mf_art *art, const mf_hooks *h, const fn_in *x,
                          const fn_row *r, const char *name, const char *fall,
                          mf_sink *o)
{
    fn_blk_ctx c = { art, h, x, r, name, fall };
    return kit_level_block(o, &art->includes, r->decl->level, fn_blk_text, &c);
}''')

sub('vany.c', '''static void vany_level(mf_sink *o, const char *fn, unsigned lv, const char *fall,
                       const uint8_t *m, unsigned k)
{
    const mf_level *l = kit_level(lv);
    const vany_ops *v = &ops_of[lv];
    char suffix[32];
    snprintf(suffix, sizeof suffix, "__%s", l->stamp);
    o->simd_open(o->u, (int)lv);
    vany_head(o, fn, suffix);''', '''typedef struct { const char *fn; unsigned lv; const char *fall; const uint8_t *m; unsigned k; } vany_blk;
static int vany_blk_text(const void *ctx, mf_sink *o)
{
    const vany_blk *c = ctx;
    const char *fn = c->fn, *fall = c->fall;
    const uint8_t *m = c->m;
    const unsigned lv = c->lv, k = c->k;
    const mf_level *l = kit_level(lv);
    const vany_ops *v = &ops_of[lv];
    char suffix[32];
    snprintf(suffix, sizeof suffix, "__%s", l->stamp);
    vany_head(o, fn, suffix);''')
sub('vany.c', '''               "    return n;\\n"
               "}\\n\\n", l->vw);
    o->simd_close(o->u);
}''', '''               "    return n;\\n"
               "}\\n", l->vw);
    return 0;
}
static void vany_level(mf_sink *o, const char *fn, unsigned lv, const char *fall,
                       const uint8_t *m, unsigned k, uint32_t *includes)
{
    vany_blk c = { fn, lv, fall, m, k };
    (void)kit_level_block(o, includes, lv, vany_blk_text, &c);
}''')
sub('vany.c', 'vany_level(o, fn, lv, fall, m, nm);', 'vany_level(o, fn, lv, fall, m, nm, includes);')

sub('window_vform.c', '''    kit_out(o, "    return %s(p + (%u - %u)%s);\\n}\\n\\n", blk, k, b, args);''',
                      '''    kit_out(o, "    return %s(p + (%u - %u)%s);\\n}\\n", blk, k, b, args);''')
sub('window_vform.c', '''int wf_span_v_define(wf_rc *rc, const struct wf_stretch *st, mf_sink *out)
{''', '''typedef struct { wf_rc *rc; const struct wf_stretch *st; const struct vs_level *row;
                 const char *stamp; unsigned b; const char *top; } vs_blk;
static int vs_blk_text(const void *ctx, mf_sink *o)
{
    vs_blk *c = (vs_blk *)ctx;
    c->top = vs_span_fn(o, c->rc, c->st, c->row, c->stamp, c->b);
    return c->top ? 0 : -1;
}

int wf_span_v_define(wf_rc *rc, const struct wf_stretch *st, mf_sink *out)
{''')
sub('window_vform.c', '''        stamp = L->stamp;
        out->simd_open(out->u, (int)row->level);
        art->includes |= L->includes;
        top = vs_span_fn(out, rc, st, row, stamp, b);
        out->simd_close(out->u);
        if (!top) return -1;''', '''        stamp = L->stamp;
        vs_blk c = { rc, st, row, stamp, b, NULL };
        if (kit_level_block(out, &art->includes, row->level, vs_blk_text, &c)) return -1;
        top = c.top;''')
sub('window_vform.c', '''    if (top)
        kb_printf(&art->forms, "%s%s@%s", art->forms.len ? "," : "", WF_SPAN_VECTOR_ID, stamp);''',
'''    if (top) kit_note_form(&art->forms, WF_SPAN_VECTOR_ID, &row->level, 1);''')

r = subprocess.run(['diff', '-ru', 'a', 'b'], cwd=tmp, capture_output=True, text=True)
open(outp, 'w').write(r.stdout)
print('patch lines', r.stdout.count('\n'))
