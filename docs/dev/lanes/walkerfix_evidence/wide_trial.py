# writes the trial's state_code.c and emit_dfa.c: WIDE=table|hub|number|hub+table.. in the environment, WIDE_N the least number of ways
W='/home/pcrec/projects/pcrec/worktrees/walkerc'; D='/var/tmp/pcrec-pcrec/scratch/walkerfix/wide'
t=open(W+'/src/gen/state_code.c').read()
def sub(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a); t=t.replace(a,b)
sub('#include <string.h>\n','#include <string.h>\n#include <stdlib.h>\n')
sub('    int                nheld;       /*   how many */\n','''    int                nheld;       /*   how many */
    int                nhub, hub[64], now; CodeGo *hubgo[64]; CodeState h; bool numbers;
''')
sub('static const WayForm way_forms[] = {\n','''static bool wide(const char *f) { const char *e = getenv("WIDE"); return e && strstr(e, f); }
static int wide_n(void) { const char *e = getenv("WIDE_N"); return e ? atoi(e) : 5; }
static bool flat(const Ways *c) { if (!c->step || c->n < wide_n()) return false; for (int i = 0; i < c->n; i++) if (c->x[i].go.writes) return false; return true; }
static bool as_table(const Ways *c) { return wide("table") && flat(c); }
static const char *stem;
static bool as_number(const Ways *c) { return wide("number") && flat(c) && strstr(stem, "__walk"); }
static const CodeGo *go_of(CodeWriter *w, const Ways *c, int k)
{
    for (int i = 0; i < c->n; i++) if (pcrec_code_meet(c->x[i].in, w->m->cls[k])) return &c->x[i].go;
    return &c->x[c->most].go;
}
static void write_table(CodeWriter *w, const Ways *c, const char *ind)
{
    StrBuf *b = w->out->b; (void)ind;
    pcrec_sb_printf(b, "    {\\n    static const void *const to[%d] = { ", w->m->ncls);
    for (int k = 0; k < w->m->ncls; k++) pcrec_sb_printf(b, "%s&&%s", k ? ", " : "", label(w, go_of(w, c, k)->to));
    pcrec_sb_printf(b, " };\\n    goto *to[%s[subject[at++]]];\\n    }\\n", class_table(w));
}
static void write_number(CodeWriter *w, const Ways *c, const char *ind)
{
    int v[256] = { 0 }; StrBuf *b = w->out->b; (void)ind;
    for (int k = 0; k < w->m->ncls; k++) { int to = go_of(w, c, k)->to; label(w, to); v[k] = to >= 0 ? to : to == CODE_DONE ? w->m->nstate : w->m->nstate + 1; }
    const char *n = pcrec_tbl_ref(w->m->cx, pcrec_sb_fragf(&w->m->cx->arena, "%s_to%d", w->m->stem, w->ntest++), w->m->nstate > 250 ? "unsigned short" : "unsigned char", v, w->m->ncls);
    pcrec_sb_printf(b, "    next = %s[%s[subject[at++]]];\\n    goto go;\\n", n, class_table(w)); w->numbers = true;
}
static const WayForm way_forms[] = {
''')
sub('    { "switch", any_ways, write_switch },\n','    { "table",  as_table, write_table },\n    { "number", as_number, write_number },\n    { "switch", any_ways, write_switch },\n')
sub('    if (!e->finished) write_ways(w, s->way, s->nway, "at", true, "    ");\n','''    if (e->finished) return;
    if (wide("hub") && s->nway >= wide_n()) { if (write_by_hub(w, n, s)) return; make_hub(w, n, s); }
    write_ways(w, s->way, s->nway, "at", true, "    ");
''')
sub('/* Writes state `n`. */\n','''/* state n's go for each class, .to = CODE_READ where the byte cannot come here (it stays, by the loop) */
static void gos(CodeWriter *w, const CodeState *s, CodeGo *g)
{
    for (int k = 0; k < w->m->ncls; k++) { g[k] = (CodeGo){ CODE_READ, 0 }; for (int i = 0; i < s->nway; i++) if (pcrec_code_meet(s->way[i].in, w->m->cls[k])) { g[k] = s->way[i].go; break; } }
}
static bool write_by_hub(CodeWriter *w, int n, const CodeState *s)
{
    CodeGo *g = pcrec_arena_alloc(&w->m->cx->arena, (size_t)w->m->ncls * sizeof *g); gos(w, s, g); int best = -1, least = 1 << 20; (void)n;
    for (int h = 0; h < w->nhub; h++) { int d = 0; for (int k = 0; k < w->m->ncls; k++) d += g[k].to != CODE_READ && !same_go(g[k], w->hubgo[h][k]); if (d < least) least = d, best = h; }
    int mine = 0; for (int k = 0; k < w->m->ncls; k++) mine += g[k].to != CODE_READ;
    if (best < 0 || least * 2 > s->nway) return false;
    StrBuf *b = w->out->b; const CodeGo *o = w->hubgo[best];
    if (least) {
        uint8_t in[32] = { 0 }, rest[32] = { 0 }; CodeGo one = { 0, 0 }; bool same = true, first = true;
        for (int k = 0; k < w->m->ncls; k++) { if (g[k].to == CODE_READ) continue; if (same_go(g[k], o[k])) { pcrec_code_join(rest, w->m->cls[k]); continue; } pcrec_code_join(in, w->m->cls[k]); if (first) one = g[k], first = false; else same &= same_go(one, g[k]); }
        if (same) write_if(w, test_of(w, in, rest, 1, "subject[at]"), one, true, "    ");
        else {
            pcrec_sb_printf(b, "    switch (%s[subject[at]]) {\\n", class_table(w));
            for (int k = 0; k < w->m->ncls; k++) if (g[k].to != CODE_READ && !same_go(g[k], o[k])) { pcrec_sb_printf(b, "    case %d:", k); write_go_here(w, g[k], true); }
            pcrec_sb_puts(b, "    }\\n");
        }
    }
    pcrec_sb_printf(b, "    goto w%d;\\n", w->hub[best]); return true;
}
/* s, whose ways are about to be written, becomes a hub: the bytes its loop passed are a way back to it */
static void make_hub(CodeWriter *w, int n, CodeState *s)
{
    if (w->nhub == (getenv("WIDE_HUBS") ? atoi(getenv("WIDE_HUBS")) : 1)) return;
    CodeGo *g = pcrec_arena_alloc(&w->m->cx->arena, (size_t)w->m->ncls * sizeof *g); gos(w, s, g);
    if (!none(s->stay)) { if (s->stay_writes) return; for (int k = 0; k < w->m->ncls; k++) if (pcrec_code_meet(s->stay, w->m->cls[k])) { if (g[k].to != CODE_READ && !same_go(g[k], (CodeGo){ n, 0 })) return; g[k] = (CodeGo){ n, 0 }; }
        uint8_t have[32] = { 0 }; for (int i = 0; i < s->nway; i++) pcrec_code_join(have, s->way[i].in); if (!pcrec_code_meet(have, s->stay)) pcrec_code_add(s->way, &s->nway, (CodeGo){ n, 0 }, s->stay); }
    w->hub[w->nhub] = n; w->hubgo[w->nhub++] = g; pcrec_sb_printf(w->out->b, "w%d:\\n", n);
}
/* Writes state `n`. */
''')
sub('static void write_state(CodeWriter *w, int n)\n','static void write_state(CodeWriter *w, int n)\n')
sub('    const CodeState *s = ask(w, n, &w->st);\n    if (write_run','    CodeState *s = &w->st; stem = w->m->stem; ask(w, n, s);\n    if (write_run')
sub('    if (w->nwritten == w->nqueue) {\n','''    if (w->nwritten == w->nqueue) {
        if (w->numbers) {
            pcrec_sb_puts(w->out->b, "go:\\n    switch (next) {\\n");
            for (int i = 0; i < w->nqueue; i++) pcrec_sb_printf(w->out->b, "    case %d: goto s%d;\\n", w->queue[i], w->queue[i]);
            if (w->out->failed) pcrec_sb_printf(w->out->b, "    case %d: goto %s;\\n", w->m->nstate + 1, w->m->fail);
            pcrec_sb_printf(w->out->b, "    default: goto %s;\\n    }\\n", label(w, CODE_DONE)); w->numbers = false;
        }
''')
open(D+'/state_code.c','w').write(t)
e=open(W+'/src/gen/emit_dfa.c').read(); a='"        size_t at = start, last = (size_t)-1;\\n"'; assert e.count(a)==1
e=e.replace(a,'getenv("WIDE") && strstr(getenv("WIDE"), "number") ? "        size_t at = start, last = (size_t)-1; unsigned next;\\n" :\n                     "        size_t at = start, last = (size_t)-1;\\n");\n    pcrec_sb_puts(c, ""')
open(D+'/emit_dfa.c','w').write(e.replace('#include <string.h>','#include <string.h>\n#include <stdlib.h>',1))
