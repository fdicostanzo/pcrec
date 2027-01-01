/* TRIAL (lane onewriter): the attempt scan's states in another form, by the environment variable OW_FORM. */
typedef struct { Ctx *cx; const Dfa *d; const char *p; StrBuf *defs, *b; int ntest; char form; struct { uint8_t yes[256]; ClsTest t; const char *name; } *set; } Ow;
typedef struct { int to, nbyte; uint8_t in[256]; } OwMove;
static int ow_iv(const uint8_t *yes, const uint8_t *no, PcrecCpRange *iv)
{
    int n = 0; bool open = false;
    for (unsigned b = 0; b < 256; b++) {
        if (no[b]) open = false;
        if (!yes[b]) continue;
        if (!open) iv[n++].lo = b;
        iv[n - 1].hi = b; open = true;
    }
    if (n && !memchr(no, 1, iv[0].lo)) iv[0].lo = 0;
    if (n && !memchr(no + iv[n - 1].hi, 1, 256 - iv[n - 1].hi)) iv[n - 1].hi = 255;
    return n;
}
static void ow_choose(Ow *w, const uint8_t *yes, const uint8_t *no, int calls, ClsChoice *ch)
{
    PcrecCpRange *iv = pcrec_arena_alloc(&w->cx->arena, 129 * sizeof *iv);
    const int n = ow_iv(yes, no, iv);
    ClsSelectIn in = { w->cx->opt->tune, pcrec_clskit_deny_of(pcrec_cx_denies(w->cx)), NULL, CLSS_SCAN, calls };
    pcrec_clskit_select(&w->cx->arena, iv, n, &in, ch);
}
static const char *ow_test(Ow *w, const uint8_t *yes, const uint8_t *no, int calls, const char *byte)
{
    Arena *a = &w->cx->arena; ClsChoice ch, not;
    if (!memchr(no, 1, 256)) return "1";
    ow_choose(w, yes, no, calls, &ch);
    ClsTest t = pcrec_clskit_test(&ch);
    if (t == CLS_TEST_KIT || t == CLS_TEST_TABLE) {
        ow_choose(w, no, yes, calls, &not);
        const ClsTest u = pcrec_clskit_test(&not);
        if (u == CLS_TEST_RANGE || u == CLS_TEST_FOLD) {
            StrBuf s = pcrec_sb_scratch(a);
            pcrec_sb_puts(&s, "!("); pcrec_clskit_emit_inline(&s, &not, byte); pcrec_sb_puts(&s, ")");
            return s.p;
        }
    }
    if (t == CLS_TEST_RANGE || t == CLS_TEST_FOLD) {
        StrBuf s = pcrec_sb_scratch(a); pcrec_clskit_emit_inline(&s, &ch, byte); return s.p;
    }
    if (!w->set) w->set = pcrec_arena_alloc(a, 4096 * sizeof *w->set);      /* one matcher a set */
    for (int i = 0; i < w->ntest; i++) if (!memcmp(w->set[i].yes, yes, 256)) return pcrec_clskit_read(a, w->set[i].t, CLST_BYTE256, w->set[i].name, byte);
    const char *name = pcrec_sb_fragf(a, "%s__ow_set%d", w->p, w->ntest);
    if (w->ntest < 4096) { memcpy(w->set[w->ntest].yes, yes, 256); w->set[w->ntest].t = t; w->set[w->ntest++].name = name; }
    if (t == CLS_TEST_KIT) { pcrec_clskit_emit_kit(w->defs, a, name, &ch.kit, 0xFFu); return pcrec_clskit_read(a, t, CLST_BYTE256, name, byte); }
    pcrec_sb_printf(w->defs, "static const unsigned char %s[256] = {", name);
    for (int b = 0; b < 256; b++) pcrec_sb_printf(w->defs, "%d,", yes[b]);
    pcrec_sb_puts(w->defs, "};\n");
    return pcrec_clskit_read(a, t, CLST_BYTE256, name, byte);
}
static void ow_go(Ow *w, int to, bool step, const char *ind)
{
    if (to < 0) { pcrec_sb_printf(w->b, "%sgoto %s_dead;\n", ind, w->p); return; }
    if (step) pcrec_sb_printf(w->b, "%sscan_position++;\n", ind);
    pcrec_sb_printf(w->b, "%sgoto %s_s%d;\n", ind, w->p, to);
}
/* the choice among the ways `m` by `byte`; S: two are one test, more a switch over the class; C: up to five are tests */
static void ow_moves(Ow *w, OwMove *m, int n, const char *byte, bool step, const char *ind)
{
    const Dfa *d = w->d;
    if (n > (w->form == 'C' ? 5 : 2)) {
        int most = 0; for (int i = 1; i < n; i++) if (m[i].nbyte > m[most].nbyte) most = i;
        pcrec_sb_printf(w->b, "%sswitch (%s_byte_class[%s]) {\n", ind, w->p, byte);
        for (int i = 0; i < n; i++) {
            if (i == most) continue;
            for (int c = 0; c < d->ncls; c++) {
                bool has = false; for (int b = 0; b < 256; b++) has |= m[i].in[b] && d->clsmap[b] == c;
                if (has) pcrec_sb_printf(w->b, "%scase %d:\n", ind, c);
            }
            ow_go(w, m[i].to, step, pcrec_sb_fragf(&w->cx->arena, "%s    ", ind));
        }
        pcrec_sb_printf(w->b, "%sdefault:\n", ind); ow_go(w, m[most].to, step, pcrec_sb_fragf(&w->cx->arena, "%s    ", ind));
        pcrec_sb_printf(w->b, "%s}\n", ind); return;
    }
    for (int left = n; left > 0; left--) {        /* fewest bytes first, the most needs no test */
        int x = -1; for (int i = 0; i < n; i++) if (m[i].nbyte >= 0 && (x < 0 || m[i].nbyte < m[x].nbyte)) x = i;
        if (left == 1) { ow_go(w, m[x].to, step, ind); return; }
        uint8_t no[256] = { 0 };
        for (int i = 0; i < n; i++) if (i != x && m[i].nbyte >= 0) for (int b = 0; b < 256; b++) no[b] |= m[i].in[b];
        pcrec_sb_printf(w->b, "%sif (%s) {\n", ind, ow_test(w, m[x].in, no, 1, byte));
        ow_go(w, m[x].to, step, pcrec_sb_fragf(&w->cx->arena, "%s    ", ind));
        pcrec_sb_printf(w->b, "%s}\n", ind); m[x].nbyte = -1;
    }
}
static int ow_group(OwMove *m, const int *tr, const uint8_t *cls, const uint8_t *skip)
{
    int n = 0;
    for (int b = 0; b < 256; b++) {
        if (skip && skip[b]) continue;
        int to = tr[cls[b]] < 0 ? -1 : tr[cls[b]], i = 0;
        while (i < n && m[i].to != to) i++;
        if (i == n) { memset(&m[n], 0, sizeof *m); m[n++].to = to; }
        m[i].in[b] = 1; m[i].nbyte++;
    }
    return n;
}
static void ow_step(Ow *w, int view, const uint8_t *skip, const char *ind)
{
    if (w->form == 'L') { pcrec_sb_printf(w->b, "%sgoto *%s_targets_%d[%s_byte_class[subject[scan_position++]]];\n", ind, w->p, view, w->p); return; }
    OwMove *m = pcrec_arena_alloc(&w->cx->arena, 257 * sizeof *m);
    ow_moves(w, m, ow_group(m, w->d->st[view].tr, w->d->clsmap, skip), "subject[scan_position]", true, ind);
}
static void ow_nlstep(Ow *w, int view, const char *ind)
{
    if (w->form == 'L') ow_step(w, view, NULL, ind);
    else ow_go(w, w->d->st[view].tr[w->d->clsmap['\n']], true, ind);
}
static void ow_state(Ow *w, int i, int unl)
{
    const Dfa *d = w->d; const DState *st = &d->st[i]; const AccValueKind *avk = acc_kind_of(d); StrBuf *c = w->b; const char *p = w->p;
    const bool wsplit = dfa_has_clsacc(d) && state_acc_varies(d, st), ends = st_emit_endvar(st) >= 0 || st->eolvar >= 0;
    uint8_t stay[256], leave[256]; int ns = 0;
    pcrec_sb_printf(c, "%s_s%d: __attribute__((unused));\n", p, i);
    for (int b = 0; b < 256; b++) {
        const int cl = d->clsmap[b];
        stay[b] = st->tr[cl] == i && !(b == '\n' && st->eolvar >= 0) && !(wsplit && avk->cell(d, i, upc_of_class(d, cl)));
        leave[b] = !stay[b]; ns += stay[b];
    }
    if (ns) {
        const int cell = wsplit ? 0 : avk->cell(d, i, UPC_PLAIN);
        const bool rec = cell && ends;
        const char *t = ow_test(w, stay, leave, rec ? 2 : 1, "subject[scan_position]");
        if (rec) pcrec_sb_printf(c, "        if (scan_position < subject_length && %s) {\n            do scan_position++; while (scan_position < subject_length && %s);\n"
                                    "            last_accept_position = scan_position - %d;\n        }\n", t, t, avk->att_record == avk_att_record_dist ? cell : 1);
        else pcrec_sb_printf(c, "        while (scan_position < subject_length && %s) scan_position++;\n", t);
    }
    if (wsplit || st_emit_endvar(st) >= 0) {
        const int endview = st_emit_endvar(st) >= 0 ? st_emit_endvar(st) : st->eolvar >= 0 ? st->eolvar : i;
        pcrec_sb_puts(c, "        if (scan_position == subject_length) {\n");
        att_record(c, d, endview, UPC_PLAIN, "            ");
        pcrec_sb_printf(c, "            goto %s_done;\n        }\n", p);
    } else if (st->eolvar >= 0) {
        pcrec_sb_puts(c, "        if (scan_position == subject_length) {\n");
        att_record(c, d, st->eolvar, UPC_PLAIN, "            ");
        pcrec_sb_printf(c, "            goto %s_done;\n        }\n", p);
    }
    if (st->eolvar >= 0) {
        pcrec_sb_puts(c, "        if (scan_position + 1 == subject_length && subject[scan_position] == '\\n') {\n");
        att_record(c, d, st->eolvar, unl, "            ");
        ow_nlstep(w, st->eolvar, "            ");
        pcrec_sb_puts(c, "        }\n");
    }
    if (wsplit) {
        pcrec_sb_printf(c, "        { unsigned forward_class = %s_byte_class[subject[scan_position]];\n", p);
        avk->att_wide(c, p, i * d->ncls);
        pcrec_sb_puts(c, "        }\n");
    } else {
        att_record(c, d, i, UPC_PLAIN, "        ");
        if (!ends) pcrec_sb_printf(c, "        if (scan_position >= subject_length) goto %s_done;\n", p);
    }
    ow_step(w, i, ns ? stay : NULL, "        ");
}
static void ow_seed(Ow *w, const int *s, const char *ind)
{
    int tr[256]; OwMove *m = pcrec_arena_alloc(&w->cx->arena, 257 * sizeof *m);
    for (int cl = 0; cl < w->d->ncls; cl++) tr[cl] = s[upc_of_class(w->d, cl)];
    ow_moves(w, m, ow_group(m, tr, w->d->clsmap, NULL), "subject[start - 1]", false, ind);
}
static void ow_start(Ow *w, bool seed, bool gseed, bool gtbl)
{
    const Dfa *d = w->d; StrBuf *c = w->b;
    if (!gseed && !seed && !pcrec_dfa_boundary_start(d)) { ow_go(w, d->s0, false, "        "); return; }
    pcrec_sb_puts(c, "        if (start == 0) {\n"); ow_go(w, d->s0, false, "            "); pcrec_sb_puts(c, "        }\n");
    if (gseed) {
        pcrec_sb_puts(c, "        if (start == search_from) {\n");
        if (gtbl) ow_seed(w, d->s1g, "            "); else ow_go(w, d->s1g[UPC_PLAIN], false, "            ");
        pcrec_sb_puts(c, "        }\n");
    }
    if (seed) ow_seed(w, d->s1u, "        "); else ow_go(w, d->s1u[UPC_PLAIN], false, "        ");
}
