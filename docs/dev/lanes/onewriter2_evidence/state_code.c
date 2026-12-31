/* TRIAL (lane onewriter2): see state_code.h */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "gen/state_code.h"
#include "opt/mark_regs.h"

char ow_drop;
typedef struct { ClsTest t; int n; PcrecCpRange iv[129]; const char *name; } Kit;
typedef struct CodeW {
    const CodeMachine *m; CodeOut *out; StrBuf *b;
    int *queue, nqueue, done; uint8_t *queued;
    int *reading; uint8_t *said;
    CodeState st, next;
    const char *cls;
    int ntest, nkit; Kit *kit[512];
    struct { uint8_t yes[256]; const char *text; } *plant; int nplant;
} W;
#define HAS(set, b) ((set)[(b) >> 3] >> ((b) & 7) & 1)
static int count(const uint8_t *set) { int n = 0; for (int b = 0; b < 256; b++) n += HAS(set, b); return n; }
static void widen(const uint8_t *set, uint8_t *out) { for (int b = 0; b < 256; b++) out[b] |= HAS(set, b); }

/* ---- a test of a byte: true on `yes`, false on `no`, either on the rest ---- */
static int intervals(const uint8_t *yes, const uint8_t *no, PcrecCpRange *iv)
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
static int choose(W *w, const uint8_t *yes, const uint8_t *no, int calls, PcrecCpRange *iv, ClsChoice *ch)
{
    Ctx *cx = w->m->cx; const int n = intervals(yes, no, iv);
    ClsSelectIn in = { cx->opt->tune, pcrec_clskit_deny_of(pcrec_cx_denies(cx)), NULL, CLSS_SCAN, calls };
    pcrec_clskit_select(&cx->arena, iv, n, &in, ch); return n;
}
static const char *test_of(W *w, const uint8_t *yes, const uint8_t *no, int calls, const char *byte)
{
    Arena *a = &w->m->cx->arena; ClsChoice ch, not;
    PcrecCpRange *iv = pcrec_arena_alloc(a, 129 * sizeof *iv), *iw = pcrec_arena_alloc(a, 129 * sizeof *iw);
    const int n = choose(w, yes, no, calls, iv, &ch);
    const ClsTest t = pcrec_clskit_test(&ch);
    if (t == CLS_TEST_KIT || t == CLS_TEST_TABLE) {
        choose(w, no, yes, calls, iw, &not);
        const ClsTest u = pcrec_clskit_test(&not);
        if (u == CLS_TEST_RANGE || u == CLS_TEST_FOLD) {
            StrBuf s = pcrec_sb_scratch(a);
            pcrec_sb_puts(&s, "!("); pcrec_clskit_emit_inline(&s, &not, byte); pcrec_sb_puts(&s, ")"); return s.p;
        }
    }
    if (t == CLS_TEST_RANGE || t == CLS_TEST_FOLD) { StrBuf s = pcrec_sb_scratch(a); pcrec_clskit_emit_inline(&s, &ch, byte); return s.p; }
    if (t == CLS_TEST_KIT) {
        /* one matcher for all places whose matcher ACCEPTS the same: the same intervals */
        for (int i = 0; w->m->unit_c && i < w->nkit; i++) {
            bool same = w->kit[i]->n == n && !memcmp(w->kit[i]->iv, iv, (size_t)n * sizeof *iv);
            if (ow_drop == '8') { same = true; for (int b = 0; b < 256; b++) same &= w->plant[i].yes[b] == yes[b]; }
            if (same) return pcrec_clskit_read(a, t, CLST_BYTE256, w->kit[i]->name, byte);
        }
        const char *name = pcrec_sb_fragf(a, "%s_set%d", w->m->stem, w->ntest++);
        if (w->nkit < 512) {
            Kit *k = w->kit[w->nkit] = pcrec_arena_alloc(a, sizeof *k); k->n = n; k->name = name; memcpy(k->iv, iv, (size_t)n * sizeof *iv);
            if (!w->plant) w->plant = pcrec_arena_alloc(a, 512 * sizeof *w->plant);
            memcpy(w->plant[w->nkit++].yes, yes, 256);
        }
        pcrec_clskit_emit_kit(w->out->defs, a, name, &ch.kit, 0xFFu);
        return pcrec_clskit_read(a, t, CLST_BYTE256, name, byte);
    }
    const char *name = pcrec_sb_fragf(a, "%s_set%d", w->m->stem, w->ntest++);
    int v[256]; for (int b = 0; b < 256; b++) v[b] = yes[b];
    return pcrec_clskit_read(a, t, CLST_BYTE256, pcrec_tbl_ref(w->m->cx, name, "unsigned char", v, 256), byte);
}
static const char *class_table(W *w)
{
    if (!w->cls) {
        int v[256]; for (int b = 0; b < 256; b++) v[b] = w->m->cls[b];
        w->cls = pcrec_tbl_ref(w->m->cx, pcrec_sb_fragf(&w->m->cx->arena, "%s_class", w->m->stem), "unsigned char", v, 256);
    }
    return w->cls;
}

/* ---- a write list, a jump ---- */
static const char *plus(W *w, const char *base, int k)
{ return !k ? base : pcrec_sb_fragf(&w->m->cx->arena, "%s %c %d", base, k < 0 ? '-' : '+', k < 0 ? -k : k); }
static void write_list(W *w, int l, const char *ind)
{
    const CodeMachine *m = w->m;
    for (const int *o = m->op + m->opoff[l]; o < m->op + m->opoff[l + 1]; o += PCREC_MO_CELLS) {
        const char *v = o[1] == PCREC_MO_REG ? plus(w, m->reg[o[2]], o[3]) : o[1] == PCREC_MO_POS ? plus(w, "at", o[3])
                      : o[1] == PCREC_MO_START ? plus(w, m->match_start, o[3]) : pcrec_sb_fragf(&m->cx->arena, "%d", o[3]);
        if (!ind) pcrec_sb_printf(w->b, " %s = %s;", m->reg[o[0]], v);
        else pcrec_sb_printf(w->b, "%s%s = %s;\n", ind, m->reg[o[0]], v);
    }
}
static const char *label(W *w, int to)
{
    Arena *a = &w->m->cx->arena;
    if (to >= 0) {
        if (!w->queued[to]) { w->queued[to] = 1; w->queue[w->nqueue++] = to; }
        return pcrec_sb_fragf(a, "s%d", to);
    }
    if (to == CODE_FAIL) { w->out->failed = true; return w->m->fail; }
    if (to == CODE_DONE) { w->out->finished = true; return w->m->done; }
    const int v = CODE_READ - to;
    if (!w->said[v]) { w->said[v] = 1; w->reading[w->out->nreading++] = v; }
    return pcrec_sb_fragf(a, "end%d", v);
}
/* `step`: the byte is stepped over first; not written where nothing reads the position any more */
static void write_go(W *w, CodeGo g, bool step, const char *ind)
{
    if (!ind) {                                  /* on the line that is open */
        if (step && (g.to >= 0 || g.writes)) pcrec_sb_puts(w->b, " at++;");
        write_list(w, g.writes, NULL); pcrec_sb_printf(w->b, " goto %s;", label(w, g.to)); return;
    }
    if (step && (g.to >= 0 || g.writes)) pcrec_sb_printf(w->b, "%sat++;\n", ind);
    write_list(w, g.writes, ind);
    pcrec_sb_printf(w->b, "%sgoto %s;\n", ind, label(w, g.to));
}

/* `if (cond)` and the go, on one line in unit C's text */
static void write_if(W *w, const char *cond, CodeGo g, bool step, const char *ind)
{
    const bool bare = !g.writes && !(step && g.to >= 0);
    pcrec_sb_printf(w->b, "%sif (%s)%s", ind, cond, bare ? "" : " {"); write_go(w, g, step, NULL); pcrec_sb_puts(w->b, bare ? "\n" : " }\n");
}

/* ---- way_forms[]: the choice among the ways by the byte at `at` ---- */
static void write_ways(W *w, const CodeWay *x, int n, const char *at, bool step, const char *ind)
{
    Arena *a = &w->m->cx->arena; int most = 0;
    for (int i = 1; i < n; i++) if (count(x[i].in) > count(x[most].in)) most = i;
    const char *in = pcrec_sb_fragf(a, "%s    ", ind);
    if (n == 1) { write_go(w, x->go, step, ind); return; }
    if (n == 2) {
        uint8_t yes[256] = { 0 }, no[256] = { 0 }; widen(x[!most].in, yes); widen(x[most].in, no);
        const char *t = test_of(w, yes, no, 1, pcrec_sb_fragf(a, "subject[%s]", at));
        if (w->m->unit_c) { write_if(w, t, x[!most].go, step, ind); write_go(w, x[most].go, step, ind); return; }
        pcrec_sb_printf(w->b, "%sif (%s) {\n", ind, t);
        write_go(w, x[!most].go, step, in);
        pcrec_sb_printf(w->b, "%s}\n", ind);
        write_go(w, x[most].go, step, ind); return;
    }
    pcrec_sb_printf(w->b, "%sswitch (%s[subject[%s%s]]) {\n", ind, class_table(w), at, step ? "++" : "");
    for (int i = 0; i < n; i++) {
        if (i == most) continue;
        pcrec_sb_puts(w->b, ind);
        for (int c = 0; c < w->m->ncls; c++)
            for (int b = 0; b < 256; b++) if (w->m->cls[b] == c && HAS(x[i].in, b)) { pcrec_sb_printf(w->b, "case %d: ", c); break; }
        if (w->m->unit_c) { w->b->len--; write_go(w, x[i].go, false, NULL); pcrec_sb_puts(w->b, "\n"); continue; }
        pcrec_sb_puts(w->b, "\n"); write_go(w, x[i].go, false, in);
    }
    if (w->m->unit_c) { pcrec_sb_printf(w->b, "%sdefault:", ind); write_go(w, x[most].go, false, NULL); pcrec_sb_printf(w->b, "\n%s}\n", ind); return; }
    pcrec_sb_printf(w->b, "%sdefault:\n", ind); write_go(w, x[most].go, false, in);
    pcrec_sb_printf(w->b, "%s}\n", ind);
}
/* the range's end: by the text's end, the last newline, the byte that follows */
static void write_end(W *w, const CodeState *s, const char *ind)
{
    const int nend = ow_drop == 'e' ? 0 : s->nend_way;
    if (!nend && !s->has_end_nl) { write_go(w, s->end, false, ind); return; }
    const char *in = pcrec_sb_fragf(&w->m->cx->arena, "%s    ", ind), *te = ow_drop == 'f' ? w->m->end : w->m->text_end;
    const char *cond[2] = { pcrec_sb_fragf(&w->m->cx->arena, "at == %s", te), pcrec_sb_fragf(&w->m->cx->arena, "at + 1 == %s && subject[at] == '\\n'", te) };
    for (int i = 0; i < 1 + s->has_end_nl; i++) {
        const CodeGo g = i ? s->end_nl : s->end;
        if (w->m->unit_c) { write_if(w, cond[i], g, false, ind); continue; }
        if (!g.writes) { pcrec_sb_printf(w->b, "%sif (%s) goto %s;\n", ind, cond[i], label(w, g.to)); continue; }
        pcrec_sb_printf(w->b, "%sif (%s) {\n", ind, cond[i]); write_go(w, g, false, in); pcrec_sb_printf(w->b, "%s}\n", ind);
    }
    if (nend) write_ways(w, s->end_way, nend, "at", false, ind); else write_go(w, s->end, false, ind);
}

static void row(const char *t, const char *r) { static int on = -1; if (on < 0) on = getenv("OW_ROWS") != NULL; if (on) fprintf(stderr, "row %s %s\n", t, r); }
static bool same_go(CodeGo a, CodeGo b) { return a.to == b.to && a.writes == b.writes; }
static bool none(const uint8_t *set) { for (int i = 0; i < 32; i++) if (set[i]) return false; return true; }
static CodeState *ask(W *w, int s, CodeState *st)
{
    CodeWay *a = st->way, *b = st->end_way;
    memset(st, 0, sizeof *st); st->way = a; st->end_way = b;
    memset(a, 0, sizeof *a * (size_t)(w->m->ncls + 1)); memset(b, 0, sizeof *b * (size_t)(w->m->ncls + 1));
    w->m->state(w->m->who, s, st); return st;
}
/* one step whatever the byte, one end whatever follows */
static bool plain(const CodeState *t, int s)
{
    return t->nway == 1 && t->way->go.to >= 0 && t->way->go.to != s && none(t->stay) && !t->writes && !t->end.writes && !t->nend_way && !t->has_end_nl
        && (!t->has_last_nl || same_go(t->last_nl, t->way->go));
}
/* the row `run`: two or more plain states in line, one step over all of their bytes */
static bool write_run(W *w, int s)
{
    const CodeState *t = &w->st; int n = 0, end = 0; CodeGo last = { .to = s };
    while (n < w->m->nstate && !last.writes && plain(t, last.to) && (!n || t->end.to == end || ow_drop == 'g')) {
        end = n && ow_drop == 'g' ? end : t->end.to; last = t->way->go; n++; t = ask(w, last.to, &w->next);
    }
    if (n < 2) return false;
    row("way", "run");
    pcrec_sb_printf(w->b, "    if (%s - at < %d) goto %s;\n    at += %d;\n", w->m->end, n, label(w, end), n);
    write_go(w, last, false, "    "); return true;
}
static void write_stay(W *w, const CodeState *s)       /* stay_forms[] */
{
    if (none(s->stay)) { row("stay", "none"); return; }
    row("stay", s->nway ? s->stay_writes ? "loop-writes" : "loop" : s->stay_writes ? "all-writes" : "all");
    const char *end = w->m->end; const int ops = ow_drop == 'c' && !s->nway ? 0 : s->stay_writes;
    uint8_t yes[256] = { 0 }, no[256] = { 0 }; widen(s->stay, yes);
    for (int i = 0; i < s->nway; i++) widen(s->way[i].in, no);
    const char *t = s->nway ? test_of(w, yes, no, ops ? 2 : 1, "subject[at]") : NULL;
    if (!t && !ops) pcrec_sb_printf(w->b, "    at = %s;\n", end);
    else if (!ops) pcrec_sb_printf(w->b, "    while (at < %s && %s) at++;\n", end, t);
    else {
        pcrec_sb_printf(w->b, "    if (at < %s%s%s) {\n", end, t ? " && " : "", t ? t : "");
        if (t) pcrec_sb_printf(w->b, "        do at++; while (at < %s && %s);\n", end, t); else pcrec_sb_printf(w->b, "        at = %s;\n", end);
        write_list(w, ops, "        "); pcrec_sb_puts(w->b, "    }\n");
    }
}
static void write_state(W *w, int n)
{
    pcrec_sb_printf(w->b, "s%d:\n", n);
    const CodeState *s = ask(w, n, &w->st);
    if (write_run(w, n)) return;
    write_stay(w, s);
    /* end_forms[] */
    if (!s->nway) { row("end", "only"); write_end(w, s, "    "); return; }
    const bool alone = !s->nend_way && !s->has_end_nl && !s->has_last_nl && s->end.writes == s->writes;
    if (alone || ow_drop == 'a') write_list(w, s->writes, "    ");
    if (alone && s->nway == 1 && !s->way->go.writes && s->way->go.to < 0 && s->way->go.to == s->end.to) { row("end", "with-the-way"); pcrec_sb_printf(w->b, "    goto %s;\n", label(w, s->end.to)); return; }
    row("end", alone ? "after-writes" : "tested"); row("way", s->nway == 1 ? "one" : s->nway == 2 ? "test" : "switch");
    if (w->m->unit_c && (alone || (!s->nend_way && !s->has_end_nl))) write_if(w, pcrec_sb_fragf(&w->m->cx->arena, "at == %s", w->m->end), alone ? (CodeGo){ s->end.to, 0 } : s->end, false, "    ");
    else {
    pcrec_sb_printf(w->b, "    if (at == %s) {\n", w->m->end);
    if (alone) pcrec_sb_printf(w->b, "        goto %s;\n", label(w, s->end.to)); else write_end(w, s, "        ");
    pcrec_sb_puts(w->b, "    }\n");
    }
    if (s->has_last_nl) {
        const char *t = pcrec_sb_fragf(&w->m->cx->arena, "at + 1 == %s && subject[at] == '\\n'", ow_drop == 'f' ? w->m->end : w->m->text_end);
        if (w->m->unit_c) write_if(w, t, s->last_nl, true, "    ");
        else {
        pcrec_sb_printf(w->b, "    if (%s) {\n", t);
        write_go(w, s->last_nl, true, "        "); pcrec_sb_puts(w->b, "    }\n"); }
    }
    if (!alone && ow_drop != 'a') write_list(w, s->writes, "    ");
    write_ways(w, s->way, s->nway, "at", true, "    ");
}
void pcrec_code_body(W *w, StrBuf *b) { w->b = b; }
bool pcrec_code_next(W *w)
{
    if (w->done == w->nqueue) return false;
    write_state(w, w->queue[w->done++]); return true;
}
void pcrec_code_start(W *w, CodeStart *c, int n, const char *ind)
{
    static const char *const at[] = { "at == 0", "at == " };
    while (n > 1 && c[n - 2].nway == 1 && c[n - 1].nway == 1 && same_go(c[n - 2].way->go, c[n - 1].way->go)) { c[n - 2] = c[n - 1]; n--; }
    const char *in = pcrec_sb_fragf(&w->m->cx->arena, "%s    ", ind);
    for (int i = 0; i < n; i++) {
        const bool last = i == n - 1;
        if (!last && w->m->unit_c && c[i].nway == 1) { write_if(w, pcrec_sb_fragf(&w->m->cx->arena, "%s%s", at[c[i].where], c[i].where == CODE_AT_FROM ? w->m->from : ""), c[i].way->go, false, ind); continue; }
        if (!last) pcrec_sb_printf(w->b, "%sif (%s%s) {\n", ind, at[c[i].where], c[i].where == CODE_AT_FROM ? w->m->from : "");
        write_ways(w, c[i].way, c[i].nway, "at - 1", false, last ? ind : in);
        if (!last) pcrec_sb_printf(w->b, "%s}\n", ind);
    }
}
void pcrec_code_add(const CodeMachine *m, CodeWay *way, int *n, CodeGo go, int cls)
{
    int i = 0; while (i < *n && !same_go(way[i].go, go)) i++;
    if (i == *n) { memset(&way[i], 0, sizeof way[i]); way[(*n)++].go = go; }
    for (int b = 0; b < 256; b++) if (m->cls[b] == cls) way[i].in[b >> 3] |= (uint8_t)(1u << (b & 7));
}
W *pcrec_code_open(const CodeMachine *m, Scope *sc, CodeOut *out)
{
    W *w = pcrec_scope_calloc(sc, 1, sizeof *w); w->m = m; w->out = out; w->b = out->b;
    const char *e = getenv("OW_DROP"); ow_drop = e ? *e : 0;
    w->queue = pcrec_scope_malloc(sc, (size_t)(m->nstate + 1) * sizeof(int)); w->queued = pcrec_scope_calloc(sc, (size_t)m->nstate + 1, 1);
    out->reading = w->reading = pcrec_scope_malloc(sc, (size_t)(m->nreading + 1) * sizeof(int)); w->said = pcrec_scope_calloc(sc, (size_t)m->nreading + 1, 1);
    for (int i = 0; i < 2; i++) {
        CodeState *s = i ? &w->next : &w->st; const size_t n = (size_t)(m->ncls + 1);
        s->way = pcrec_scope_malloc(sc, n * sizeof(CodeWay)); s->end_way = pcrec_scope_malloc(sc, n * sizeof(CodeWay));
    }
    return w;
}
