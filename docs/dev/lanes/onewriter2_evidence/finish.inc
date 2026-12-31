/* TRIAL (lane onewriter2): the group step as a customer of state_code.c. */
typedef struct {
    Ctx *cx; Scope *sc; const Dfa *d; const PcrecMarkFinish *f; const char *p;
    StrBuf *b; uint8_t *used; CodeMachine *m;
} Fin;

/* Does list `l` write a register that something reads. */
static bool writes(const Fin *w, int l)
{
    const PcrecMarkRegs *r = &w->f->regs;
    for (int i = r->opoff[l]; i < r->opoff[l + 1]; i += PCREC_MO_CELLS)
        if (w->used[r->op[i]]) return true;
    return false;
}
static CodeGo step_go(const Fin *w, const DState *t, int cell)
{
    const int l = pcrec_dfa_step_op(t, cell);
    return (CodeGo){ t->tr[cell], ow_drop != 'h' && writes(w, l) ? l : 0 };
}
static CodeGo read_go(int v) { return (CodeGo){ v < 0 ? CODE_FAIL : CODE_READ - v, 0 }; }
/* the end of a match at state `t`, by what stands behind it */
static void end_record(const Fin *w, const DState *t, CodeState *o)
{
    const Dfa *d = w->d; const int *read = t->read; int one = -1; bool same = true;
    for (int c = 0; c < d->ncls + 2; c++) {
        if (read[c] < 0) continue;
        if (one < 0) one = read[c];
        same &= read[c] == one;
    }
    o->end = read_go(same ? one : read[d->ncls + 1]);
    if (same) return;
    const int nl = d->org->has_nl ? d->org->nlcls : -1, last = read[d->ncls];
    o->has_end_nl = nl >= 0 && last >= 0 && read[nl] >= 0 && last != read[nl];
    o->end_nl = read_go(last);
    for (int c = 0; c < d->ncls; c++) {
        const int v = c == nl && read[c] < 0 ? last : read[c];
        if (v >= 0) pcrec_code_add(w->m, o->end_way, &o->nend_way, read_go(v), c);
    }
    if (!o->nend_way) { o->nend_way = 1; o->end_way->go = read_go(-1); }
}
static void state_record(const void *who, int s, CodeState *o)
{
    const Fin *w = who; const Dfa *d = w->d; const PcrecMarkRegs *r = &w->f->regs; const DState *t = &d->st[s];
    const int ncell = pcrec_dfa_ncell(d), nl = d->org->has_nl ? d->org->nlcls : -1;
    const uint8_t *in = r->incell + (size_t)s * (size_t)ncell;
    if (r->settled[s] >= 0) { o->end = read_go(r->settled[s]); return; }
    for (int c = 0; c < d->ncls; c++) {
        if (r->loop[s] >= 0 && in[c]) {
            for (int b = 0; b < 256; b++) if (d->clsmap[b] == c) o->stay[b >> 3] |= (uint8_t)(1u << (b & 7));
            o->stay_writes = writes(w, r->loop[s]) ? r->loop[s] : 0; continue;
        }
        const int from = c == nl && t->tr[c] < 0 ? d->ncls : c;
        if (t->tr[from] >= 0) pcrec_code_add(w->m, o->way, &o->nway, step_go(w, t, from), c);
    }
    o->has_last_nl = nl >= 0 && t->tr[d->ncls] >= 0 && t->tr[nl] >= 0 && (t->tr[d->ncls] != t->tr[nl] || pcrec_dfa_step_op(t, d->ncls) != pcrec_dfa_step_op(t, nl));
    if (o->has_last_nl) o->last_nl = step_go(w, t, d->ncls);
    end_record(w, t, o);
}
static const char *plus(Fin *w, const char *base, int k)
{ return !k ? base : pcrec_sb_fragf(&w->cx->arena, "%s %c %d", base, k < 0 ? '-' : '+', k < 0 ? -k : k); }

/* the start of family `fam` (0 the ordinary one, 1 the retry): by the byte before the match */
static void start_record(Fin *w, struct CodeW *cw, int fam, const char *ind)
{
    const Dfa *d = w->d; const int *start = d->org->start[fam], *op = w->f->regs.startop[fam];
    CodeWay *way = pcrec_scope_calloc(w->sc, (size_t)d->ncls + 1, sizeof *way), zero = { .go = { start[0], start[0] >= 0 && writes(w, op[0]) ? op[0] : 0 } };
    CodeStart c[2] = { { CODE_AT_ZERO, 1, &zero }, { CODE_AT_OTHER, 0, way } };
    for (int k = 0; k < d->ncls; k++)
        if (start[1 + d->catom[k]] >= 0) pcrec_code_add(w->m, way, &c[1].nway, (CodeGo){ start[1 + d->catom[k]], op[1 + d->catom[k]] }, k);
    if (start[0] >= 0) c[0].way->go.writes = op[0];
    if (start[0] < 0 && !c[1].nway) { zero.go = (CodeGo){ CODE_FAIL, 0 }; pcrec_code_start(cw, c, 1, ind); }
    else if (!c[1].nway) pcrec_code_start(cw, c, 1, ind);
    else if (start[0] < 0) pcrec_code_start(cw, c + 1, 1, ind);
    else pcrec_code_start(cw, c, 2, ind);
    pcrec_scope_free(w->sc, way);
}
