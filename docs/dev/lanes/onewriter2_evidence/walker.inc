/* TRIAL (lane onewriter2): the walker as a customer of state_code.c. The list `1 + k` is `last = at - k`. */
typedef struct { const Dfa *d; const CodeMachine *m; int unl; } Walk;
static struct { const char *start, *b; } ow_text;
/* the write of an end in `view` before a byte of context `atom`, for a walk that has taken `past` bytes since */
static int walk_end(const Dfa *d, int view, int atom, int past)
{
    const AccValueKind *avk = acc_kind_of(d); const int cell = avk->cell(d, view, atom);
    return !cell ? 0 : 1 + (avk->dist && ow_drop != 'd' ? cell - 1 : 0) + (ow_drop == '9' ? 0 : past);
}
static int walk_to(int t) { return t >= 0 ? t : ow_drop == 'b' ? CODE_FAIL : CODE_DONE; }
static void walk_state(const void *who, int s, CodeState *o)
{
    const Walk *w = who; const Dfa *d = w->d; const DState *t = &d->st[s];
    const bool split = state_acc_varies(d, t); const int endv = st_emit_endvar(t), nl = '\n';
    o->end = (CodeGo){ CODE_DONE, walk_end(d, endv >= 0 ? endv : t->eolvar >= 0 ? t->eolvar : s, UPC_PLAIN, 0) };
    if (t->eolvar >= 0) {
        o->has_last_nl = true;
        o->last_nl = (CodeGo){ walk_to(d->st[ow_drop == '5' ? s : t->eolvar].tr[d->clsmap[nl]]), walk_end(d, ow_drop == '5' ? s : t->eolvar, w->unl, 1) };
    }
    if (!split) o->writes = walk_end(d, s, UPC_PLAIN, 0);
    bool stays = false, own_nl = false;
    for (int c = 0; c < d->ncls; c++) {
        const int due = split ? walk_end(d, s, upc_of_class(d, c), 1) : 0;
        if ((t->tr[c] == s || (ow_drop == '1' && t->tr[c] >= 0)) && (!due || ow_drop == '2')) {
            for (int b = 0; b < 256; b++) if (d->clsmap[b] == c) o->stay[b >> 3] |= (uint8_t)(1u << (b & 7));
            stays = true; own_nl |= c == d->clsmap[nl]; continue;
        }
        pcrec_code_add(w->m, o->way, &o->nway, (CodeGo){ walk_to(t->tr[c]), due }, c);
    }
    if (own_nl && o->has_last_nl && ow_drop != '3') {     /* '\n' may be the last one: a way of its own */
        o->stay[nl >> 3] &= (uint8_t)~(1u << (nl & 7));
        CodeWay *x = &o->way[o->nway++]; memset(x, 0, sizeof *x); x->in[nl >> 3] = (uint8_t)(1u << (nl & 7)); x->go.to = s;
        stays = false; for (int i = 0; i < 32; i++) stays |= o->stay[i] != 0;
    }
    /* the loop passes over the state's own write; where an end behind it writes none, that write is due */
    if (stays && o->writes && (!o->end.writes || (o->has_last_nl && !o->last_nl.writes)) && ow_drop != '4') o->stay_writes = o->writes + 1;
}
static void walk_family(const Walk *w, const int *s, bool varies, CodeStart *c)
{
    if (!varies) { c->nway = 1; c->way->go = (CodeGo){ walk_to(s[UPC_PLAIN]), 0 }; return; }
    for (int k = 0; k < w->d->ncls; k++) pcrec_code_add(w->m, c->way, &c->nway, (CodeGo){ walk_to(s[upc_of_class(w->d, k)]), 0 }, k);
}
/* `gseed`, `gtbl`: emit_attempt's folded values; `one`: its bound's */
static void walk_write(Ctx *cx, const Dfa *d, StrBuf *defs, StrBuf *start, StrBuf *b, bool seed, bool gseed, bool gtbl, int one)
{
    Scope sc = pcrec_scope_open(&cx->arena); int most = 1;
    for (int s = 0; s < d->n; s++) for (int u = 0; u < d->natoms; u++) { const int e = walk_end(d, s, u, 1); if (e > most) most = e; }
    int *op = pcrec_scope_malloc(&sc, (size_t)(most + 1) * PCREC_MO_CELLS * sizeof(int)), *off = pcrec_scope_malloc(&sc, (size_t)(most + 3) * sizeof(int));
    off[0] = off[1] = 0;
    for (int k = 0; k <= most; k++) { const int x[PCREC_MO_CELLS] = { 0, PCREC_MO_POS, 0, -k }; memcpy(op + k * PCREC_MO_CELLS, x, sizeof x); off[k + 2] = (k + 1) * PCREC_MO_CELLS; }
    static const char *const reg[] = { "last" };
    Walk w = { d, NULL, upc_of_newline(d) }; CodeOut out = { .defs = defs, .b = start };
    CodeMachine m = { .cx = cx, .nstate = d->n, .cls = d->clsmap, .ncls = d->ncls, .op = op, .opoff = off, .reg = reg, .end = "subject_length", .text_end = "subject_length",
                      .match_start = "start", .from = "search_from", .fail = "done", .done = "done", .stem = pcrec_sb_fragf(&cx->arena, "%s__walk", cx->opt->prefix), .share_kit = true, .state = walk_state, .who = &w };
    w.m = &m;
    struct CodeW *cw = pcrec_code_open(&m, &sc, &out);
    if (ow_drop == 'b') m.fail = "none";
    CodeWay zero = { .go = { walk_to(d->s0), 0 } }, *way = pcrec_scope_calloc(&sc, 2 * ((size_t)d->ncls + 1), sizeof *way);
    CodeStart c[3] = { { CODE_AT_ZERO, 1, &zero }, { CODE_AT_FROM, 0, way }, { CODE_AT_OTHER, 0, way + d->ncls + 1 } }; int n = 1;
    if (one != CAND_ONE_ZERO && gseed && ow_drop != '6') { walk_family(&w, d->s1g, gtbl, &c[1]); n = 2; }
    if (one == CAND_ONE_NONE || n == 1) if (one != CAND_ONE_ZERO) { walk_family(&w, d->s1u, seed, &c[2]); if (n == 1) c[1] = c[2]; n++; }
    pcrec_code_start(cw, c, n, "        ");
    /* the states follow into `b` */
    pcrec_code_body(cw, b); while (pcrec_code_next(cw)) ;
    pcrec_scope_close(&sc);
}
