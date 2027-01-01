"""onewriter3 (G1, G6, G7, G10): makes words.diff, a second patch on top of onewriter2_evidence/trial.diff.   mk_words.py TRIAL_TREE OUT.diff
finish: the group step's record written again from the words of one_writer_design.md section 2 alone (WORDS=old: the row `end` as revision 2 had it; WORDS=nonl: `has_nl` not asked; WORDS=rev: the ways of a state in reverse order).
state_code.c: a start list without a case; the last pairs asked (WORDS=every: every pair of neighbours, ruling R-2's form that waits). OW_MARK: each row of section 3 leaves a comment in the text."""
import difflib, sys
B, OUT = sys.argv[1:3]; out = []
def edit(path, subs, cut=()):
    a = t = open(B + '/' + path).read()
    for x, y, z in cut: i = t.index(x); t = t[:i] + z + t[t.index(y, i):]
    for x, y in subs: assert t.count(x) == 1, (t.count(x), x); t = t.replace(x, y)
    out.extend(difflib.unified_diff(a.splitlines(1), t.splitlines(1), 'a/' + path, 'b/' + path))
REC = r'''/* WORDS (lane onewriter3): from the words of section 2, not from the trial's code. */
static bool words_is(const char *v) { const char *e = getenv("WORDS"); return e && !strcmp(e, v); }
/* "without `org->has_nl` no class is '\\n''s" */
static int words_nl(const Dfa *d) { return d->org->has_nl || words_is("nonl") ? d->clsmap['\n'] : -1; }
static CodeGo words_step(const Fin *w, const DState *t, int cell)      /* "gives list 0 where nothing is left" */
{
    CodeGo g = { t->tr[cell], pcrec_dfa_step_op(t, cell) };
    if (!writes(w, g.writes)) g.writes = 0;
    return g;
}
static CodeGo words_read(int v) { CodeGo g = { CODE_FAIL, 0 }; if (v != -1) g.to = CODE_READ - v; return g; }   /* "a -1 that is chosen is CODE_FAIL" */
static void words_end(const Fin *w, const DState *t, CodeState *o)
{
    const int ncls = w->d->ncls, nl = words_nl(w->d); const int *read = t->read;
    const bool old = words_is("old");                               /* revision 2: -1 is a reading like any other */
    int set[258], n = 0;
    for (int c = 0; c < ncls + 2; c++) if (read[c] != -1 || old) set[n++] = read[c];
    bool agree = true;
    for (int i = 1; i < n; i++) if (set[i] != set[0]) agree = false;
    if (agree) { o->end = words_read(n ? set[0] : -1); return; }
    o->end = words_read(read[ncls + 1]);
    if (nl != -1 && read[ncls] != read[nl] && (old || (read[ncls] != -1 && read[nl] != -1))) { o->has_end_nl = true; o->end_nl = words_read(read[ncls]); }
    for (int c = 0; c < ncls; c++) {
        int v = read[c];
        if (v == -1 && c == nl && !old) v = read[ncls];
        if (v != -1 || old) pcrec_code_add(w->m, o->end_way, &o->nend_way, words_read(v), c);
    }
    if (o->nend_way == 0) { o->nend_way = 1; o->end_way[0].go = words_read(-1); }
}
static void state_record(const void *who, int s, CodeState *o)
{
    const Fin *w = who; const Dfa *d = w->d; const PcrecMarkRegs *r = &w->f->regs; const DState *t = &d->st[s];
    const int nl = words_nl(d), last = d->ncls;
    if (r->settled[s] >= 0) { o->end = words_read(r->settled[s]); return; }
    const uint8_t *stays = r->incell + (size_t)s * (size_t)pcrec_dfa_ncell(d);
    bool some = false;
    for (int b = 0; b < 256; b++) if (stays[d->clsmap[b]]) { o->stay[b / 8] |= (uint8_t)(1 << b % 8); some = true; }
    if (some && writes(w, r->loop[s])) o->stay_writes = r->loop[s];
    for (int k = 0; k < d->ncls; k++) {
        const int c = words_is("rev") ? d->ncls - 1 - k : k;
        if (stays[c]) continue;
        if (t->tr[c] >= 0) pcrec_code_add(w->m, o->way, &o->nway, words_step(w, t, c), c);
        else if (c == nl && t->tr[last] >= 0) pcrec_code_add(w->m, o->way, &o->nway, words_step(w, t, last), c);
    }
    if (nl != -1 && t->tr[nl] >= 0 && t->tr[last] >= 0 && (t->tr[nl] != t->tr[last] || pcrec_dfa_step_op(t, nl) != pcrec_dfa_step_op(t, last))) { o->has_last_nl = true; o->last_nl = words_step(w, t, last); }
    words_end(w, t, o);
}
'''
START = r'''/* the start: the case "at 0", then "elsewhere" by the byte before; a case that cannot come is left out */
static void start_record(Fin *w, struct CodeW *cw, int fam, const char *ind)
{
    const Dfa *d = w->d; const int *start = d->org->start[fam], *op = w->f->regs.startop[fam];
    CodeWay zero, *way = pcrec_scope_calloc(w->sc, (size_t)d->ncls + 1, sizeof *way); CodeStart c[2]; int n = 0;
    memset(&zero, 0, sizeof zero);
    if (start[0] >= 0) { zero.go = (CodeGo){ start[0], writes(w, op[0]) ? op[0] : 0 }; c[n++] = (CodeStart){ CODE_AT_ZERO, 1, &zero }; }
    c[n] = (CodeStart){ CODE_AT_OTHER, 0, way };
    for (int k = 0; k < d->ncls; k++) { const int a = 1 + d->catom[k]; if (start[a] >= 0) pcrec_code_add(w->m, way, &c[n].nway, (CodeGo){ start[a], writes(w, op[a]) ? op[a] : 0 }, k); }
    if (c[n].nway) n++;
    pcrec_code_start(cw, c, n, ind);
    pcrec_scope_free(w->sc, way);
}
'''
edit('src/gen/emit_finish.c', [], cut=[('static CodeGo step_go(', 'static const char *plus(Fin *w', REC), ('/* the start of family `fam`', "\n/* Refuses the pattern where the walk's text alone", START)])
edit('src/gen/state_code.c', [
 ('    while (n > 1 && c[n - 2].nway == 1 && c[n - 1].nway == 1 && same_go(c[n - 2].way->go, c[n - 1].way->go)) { c[n - 2] = c[n - 1]; n--; }\n',
  '''    const char *how = getenv("WORDS"); const bool every = how && !strcmp(how, "every");
    if (n == 0) { write_go(w, (CodeGo){ CODE_FAIL, 0 }, false, ind); return; }
    for (int i = n - 2; i >= 0; i--) {
        if (c[i].nway != 1 || c[i + 1].nway != 1 || !same_go(c[i].way->go, c[i + 1].way->go)) { if (!every) break; continue; }
        for (int j = i; j + 1 < n; j++) c[j] = c[j + 1];
        n--;
    }
'''),
 ('static void row(const char *t, const char *r) {', 'static W *marked;\nstatic void row(const char *t, const char *r) { if (getenv("OW_MARK")) pcrec_sb_printf(marked->b, "/*@%s %s %s*/", strstr(marked->m->stem, "__groups") ? "group" : "walker", t, r);'),
 ('    pcrec_sb_printf(w->b, "s%d:\\n", n);\n', '    marked = w; pcrec_sb_printf(w->b, "s%d:\\n", n);\n')])
open(OUT, 'w').writelines(out)
