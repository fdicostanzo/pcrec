/* src/gen/emit_finish.c -- [ENG-TDFA] THE FINISH AS C: `<prefix>__groups`, which
 * walks a match the DFA search found from its start to its end and gives the
 * position of each edge of the pattern's moving groups
 * (docs/design/dfa_engine/tag_design.md section 1, "The emitted finish").
 *
 * What it is given is a machine with registers (src/opt/mark_finish.h): each
 * step has a list of register writes, each way to stand at the match's end a
 * reading of the registers. It is written as code (decisions.md D19): a label a
 * state, the registers locals. It is ONE function an artifact, never inlined,
 * and it writes one value for each edge into the caller's `moved`; which slot a
 * value goes to is the success writer's (`group_fill_rows[]`, emit_dfa.c).
 *
 * THE BYTES A WALK CANNOT MEET. [match_start, match_end) is a match, so the walk
 * reaches the end: a byte with no step out of a state never comes there. No test
 * is written for one, and each test below is free to answer either way on it.
 * The end itself is tested in every state all the same, and a state no match can
 * end in traps there: a search and a finish that disagreed would stop, and never
 * read on past the subject.
 *
 * ONLY WHAT A START REACHES is written: the retry's starts lead to states no
 * ordinary walk enters, and an artifact without the retry has none of them. */
#include <string.h>

#include "gen/clskit.h"
#include "opt/mark_finish.h"

/* The steps out of a state that go to one place with one list, and the bytes
 * that take them. */
typedef struct {
    int     to, list, nbyte;
    uint8_t in[256];
} Move;

typedef struct {
    Ctx                   *cx;
    Scope                 *sc;
    const Dfa             *d;
    const PcrecMarkFinish *f;
    const char            *p;        /* the prefix */
    StrBuf                *defs, *b; /* the kit matchers it calls; the body */
    int                    ntest;    /* names of test matchers and tables */
    int                   *queue, nqueue;
    uint8_t               *queued;   /* by state */
    uint8_t               *used;     /* by register: something reads it */
    int                   *out, nout; /* the readings written, in label order */
    uint8_t               *said;     /* by reading: it is in `out` */
    uint8_t                bytes[256];   /* the bytes, by class: class c has */
    int                    first[257];   /* [first[c], first[c + 1]) */
    bool                   lost;     /* a trap was jumped to */
    const char            *cls;      /* the class table, once asked for */
} Fin;

/* ---- tests of a byte ---- */

/* Lists the bytes of each class (`bytes`, `first`). */
static void list_bytes(Fin *w)
{
    const uint8_t *cls = w->d->clsmap;
    int at[256];
    for (int b = 0; b < 256; b++) w->first[cls[b] + 1]++;
    for (int c = 0; c < 256; c++) w->first[c + 1] += w->first[c];
    memcpy(at, w->first, sizeof at);
    for (int b = 0; b < 256; b++) w->bytes[at[cls[b]]++] = (uint8_t)b;
}

/* The fewest intervals that hold every byte of `yes` and none of `no`. */
static int intervals(const uint8_t *yes, const uint8_t *no, PcrecCpRange *iv)
{
    int n = 0;
    bool open = false;
    for (unsigned b = 0; b < 256; b++) {
        if (no[b]) open = false;
        if (!yes[b]) continue;
        if (!open) iv[n++].lo = b;
        iv[n - 1].hi = b;
        open = true;
    }
    if (n && !memchr(no, 1, iv[0].lo)) iv[0].lo = 0;
    if (n && !memchr(no + iv[n - 1].hi, 1, 256 - iv[n - 1].hi)) iv[n - 1].hi = 255;
    return n;
}

/* The class kit's choice for the bytes of `yes` against those of `no`, written
 * `calls` times. */
static void choose(Fin *w, const uint8_t *yes, const uint8_t *no, int calls, ClsChoice *ch)
{
    PcrecCpRange *iv = pcrec_arena_alloc(&w->cx->arena, 129 * sizeof *iv);
    const int n = intervals(yes, no, iv);
    ClsSelectIn in = { w->cx->opt->tune, pcrec_clskit_deny_of(pcrec_cx_denies(w->cx)),
                       NULL, CLSS_SCAN, calls };
    pcrec_clskit_select(&w->cx->arena, iv, n, &in, ch);
}

/* The text of a test that is true on every byte of `yes` and false on every byte
 * of `no`, neither empty, for the byte expression `byte`: the class kit's
 * (src/gen/clskit.h), of the set or, where only that is a compare, of the rest. */
static const char *test_of(Fin *w, const uint8_t *yes, const uint8_t *no, int calls,
                           const char *byte)
{
    Arena *a = &w->cx->arena;
    ClsChoice ch, not;
    choose(w, yes, no, calls, &ch);
    ClsTest t = pcrec_clskit_test(&ch);
    if (t == CLS_TEST_KIT || t == CLS_TEST_TABLE) {
        choose(w, no, yes, calls, &not);
        const ClsTest u = pcrec_clskit_test(&not);
        if (u == CLS_TEST_RANGE || u == CLS_TEST_FOLD) {
            StrBuf s = pcrec_sb_scratch(a);
            pcrec_sb_puts(&s, "!(");
            pcrec_clskit_emit_inline(&s, &not, byte);
            pcrec_sb_puts(&s, ")");
            return s.p;
        }
    }
    if (t == CLS_TEST_RANGE || t == CLS_TEST_FOLD) {
        StrBuf s = pcrec_sb_scratch(a);
        pcrec_clskit_emit_inline(&s, &ch, byte);
        return s.p;
    }
    const char *name = pcrec_sb_fragf(a, "%s__groups_set%d", w->p, w->ntest++);
    if (t == CLS_TEST_KIT) {
        pcrec_clskit_emit_kit(w->defs, a, name, &ch.kit, 0xFFu);
        return pcrec_clskit_read(a, t, CLST_BYTE256, name, byte);
    }
    int v[256];
    for (int b = 0; b < 256; b++) v[b] = yes[b];
    name = pcrec_tbl_ref(w->cx, name, "unsigned char", v, 256);
    return pcrec_clskit_read(a, t, CLST_BYTE256, name, byte);
}

/* The name of the table of the machine's byte classes. */
static const char *class_table(Fin *w)
{
    if (!w->cls) {
        int v[256];
        for (int b = 0; b < 256; b++) v[b] = w->d->clsmap[b];
        w->cls = pcrec_tbl_ref(w->cx, pcrec_sb_fragf(&w->cx->arena, "%s__groups_class", w->p),
                               "unsigned char", v, 256);
    }
    return w->cls;
}

/* ---- registers ---- */

/* Does list `l` write a register that something reads. */
static bool writes(const Fin *w, int l)
{
    const PcrecMarkRegs *r = &w->f->regs;
    for (int i = r->opoff[l]; i < r->opoff[l + 1]; i += PCREC_MO_CELLS)
        if (w->used[r->op[i]]) return true;
    return false;
}

/* `base` plus the constant `k`, as text. */
static const char *plus(Fin *w, const char *base, int k)
{
    return !k ? base : pcrec_sb_fragf(&w->cx->arena, "%s %c %d", base, k < 0 ? '-' : '+',
                                      k < 0 ? -k : k);
}

/* The name of register `r`. */
static const char *reg(Fin *w, int r)
{
    return pcrec_sb_fragf(&w->cx->arena, "r%d", r);
}

/* Writes list `l`, one line an operation, for a walk that stands at `at`. */
static void write_ops(Fin *w, int l, const char *ind)
{
    const PcrecMarkRegs *r = &w->f->regs;
    for (int i = r->opoff[l]; i < r->opoff[l + 1]; i += PCREC_MO_CELLS) {
        const int *o = r->op + i;
        if (!w->used[o[0]]) continue;
        const char *v = o[1] == PCREC_MO_REG   ? plus(w, reg(w, o[2]), o[3])
                      : o[1] == PCREC_MO_POS   ? plus(w, "at", o[3])
                      : o[1] == PCREC_MO_START ? plus(w, "match_start", o[3])
                      : pcrec_sb_fragf(&w->cx->arena, "%d", o[3]);
        pcrec_sb_printf(w->b, "%sr%d = %s;\n", ind, o[0], v);
    }
}

/* ---- the walk ---- */

/* The label of state `s`, which is then written. */
static const char *state_label(Fin *w, int s)
{
    if (!w->queued[s]) {
        w->queued[s] = 1;
        w->queue[w->nqueue++] = s;
    }
    return pcrec_sb_fragf(&w->cx->arena, "s%d", s);
}

/* The label of reading `v`; for -1, no match ends here, the trap's. */
static const char *reading_label(Fin *w, int v)
{
    if (v < 0) {
        w->lost = true;
        return "lost";
    }
    if (!w->said[v]) {
        w->said[v] = 1;
        w->out[w->nout++] = v;
    }
    return pcrec_sb_fragf(&w->cx->arena, "end%d", v);
}

/* Adds the bytes of class `c` to the move to `to` by `list` among `m[0..*n)`. */
static void add_move(const Fin *w, Move *m, int *n, int to, int list, int c)
{
    int i = 0;
    while (i < *n && (m[i].to != to || m[i].list != list)) i++;
    if (i == *n) {
        memset(&m[i], 0, sizeof m[i]);
        m[i].to = to;
        m[i].list = list;
        ++*n;
    }
    for (int k = w->first[c]; k < w->first[c + 1]; k++) m[i].in[w->bytes[k]] = 1;
    m[i].nbyte += w->first[c + 1] - w->first[c];
}

/* Marks the bytes of class `c` in `set`. */
static void add_class(const Fin *w, uint8_t *set, int c)
{
    for (int k = w->first[c]; k < w->first[c + 1]; k++) set[w->bytes[k]] = 1;
}

/* Writes how the walk goes on by `m`: its list, then the jump to its state; or,
 * where `ends`, the jump to the reading it names. */
static void write_jump(Fin *w, const Move *m, bool ends, const char *ind)
{
    if (ends) {
        pcrec_sb_printf(w->b, "%sgoto %s;\n", ind, reading_label(w, m->to));
        return;
    }
    if (m->list >= 0) write_ops(w, m->list, ind);
    pcrec_sb_printf(w->b, "%sgoto %s;\n", ind, state_label(w, m->to));
}

/* Writes the choice among the `n` moves `m` by the byte at `at`, which `step`
 * says is stepped over: the move most bytes take needs no test. Two are one
 * test; more are a switch over the class. */
static void write_moves(Fin *w, Move *m, int n, const char *at, bool step, bool ends,
                        const char *ind)
{
    int most = 0;
    for (int i = 1; i < n; i++)
        if (m[i].nbyte > m[most].nbyte) most = i;
    const char *in = pcrec_sb_fragf(&w->cx->arena, "%s    ", ind);
    const char *byte = pcrec_sb_fragf(&w->cx->arena, "subject[%s]", at);
    if (n == 2) {
        const Move *x = &m[!most];
        pcrec_sb_printf(w->b, "%sif (%s) {\n", ind, test_of(w, x->in, m[most].in, 1, byte));
        if (step) pcrec_sb_printf(w->b, "%sat++;\n", in);
        write_jump(w, x, ends, in);
        pcrec_sb_printf(w->b, "%s}\n", ind);
    } else if (n > 2) {
        pcrec_sb_printf(w->b, "%sswitch (%s[subject[%s%s]]) {\n", ind, class_table(w), at,
                        step ? "++" : "");
        for (int i = 0; i < n; i++) {
            if (i == most) continue;
            pcrec_sb_puts(w->b, ind);
            for (int c = 0; c < w->d->ncls; c++)
                if (m[i].in[w->bytes[w->first[c]]]) pcrec_sb_printf(w->b, "case %d: ", c);
            pcrec_sb_puts(w->b, "\n");
            write_jump(w, &m[i], ends, in);
        }
        pcrec_sb_printf(w->b, "%sdefault:\n", ind);
        write_jump(w, &m[most], ends, in);
        pcrec_sb_printf(w->b, "%s}\n", ind);
        return;
    }
    if (step) pcrec_sb_printf(w->b, "%sat++;\n", ind);
    write_jump(w, &m[most], ends, ind);
}

/* Writes what a walk that stands at the match's end in state `s` reads: by the
 * text's end, the last newline, or the class of the next byte. */
static void write_end(Fin *w, int s, const char *ind)
{
    const Dfa *d = w->d;
    const int *read = d->st[s].read;
    int one = -1;
    bool same = true;
    for (int c = 0; c < d->ncls + 2; c++) {
        if (read[c] < 0) continue;
        if (one < 0) one = read[c];
        same &= read[c] == one;
    }
    if (same) {
        pcrec_sb_printf(w->b, "%sgoto %s;\n", ind, reading_label(w, one));
        return;
    }
    pcrec_sb_printf(w->b, "%sif (at == subject_length) goto %s;\n", ind,
                    reading_label(w, read[d->ncls + 1]));
    const int nl = d->org->has_nl ? d->org->nlcls : -1, last = read[d->ncls];
    if (nl >= 0 && last >= 0 && read[nl] >= 0 && last != read[nl])
        pcrec_sb_printf(w->b, "%sif (at + 1 == subject_length && subject[at] == '\\n') goto %s;\n",
                        ind, reading_label(w, last));
    Move *m = pcrec_scope_malloc(w->sc, (size_t)d->ncls * sizeof *m);
    int n = 0;
    for (int c = 0; c < d->ncls; c++) {
        const int v = c == nl && read[c] < 0 ? last : read[c];
        if (v >= 0) add_move(w, m, &n, v, -1, c);
    }
    if (n) write_moves(w, m, n, "at", false, true, ind);
    else   pcrec_sb_printf(w->b, "%sgoto %s;\n", ind, reading_label(w, -1));
    pcrec_scope_free(w->sc, m);
}

/* A step a walk takes whatever the byte. */
typedef struct {
    int to, list;   /* `list` 0: it writes nothing that is read */
    int end;        /* what a walk that ends before it reads, -1: none does */
} OneWay;

/* Is there one way on from state `s`: every byte takes one step, by one list, and
 * all that can end there read alike? Then that way in `*x`. A state that can loop
 * has two. */
static bool one_way(const Fin *w, int s, OneWay *x)
{
    const Dfa *d = w->d;
    const DState *t = &d->st[s];
    if (w->f->regs.settled[s] >= 0) return false;
    *x = (OneWay){ .to = -1, .list = 0, .end = -1 };
    for (int c = 0; c < d->ncls + 2; c++) {
        if (t->read[c] < 0) continue;
        if (x->end >= 0 && t->read[c] != x->end) return false;
        x->end = t->read[c];
    }
    for (int c = 0; c < pcrec_dfa_ncell(d); c++) {
        if (t->tr[c] < 0) continue;
        const int l = pcrec_dfa_step_op(t, c), list = writes(w, l) ? l : 0;
        if (t->tr[c] == s || (x->to >= 0 && (t->tr[c] != x->to || list != x->list)))
            return false;
        x->to = t->tr[c];
        x->list = list;
    }
    return x->to >= 0;
}

/* Writes the steps from state `s` on that no byte decides as ONE step over all of
 * their bytes, where there are two or more; false: there are not. A literal is
 * such a run, `.{9}` another. As a state each, gcc's work on the function grows
 * with the square of their number (review r418 F1).
 *
 * The run stops at a state with a choice, a loop or another reading at the match's
 * end, and behind a step that writes: a walk that enters the run half way, from
 * another branch, then writes no list a second time. */
static bool write_run(Fin *w, int s)
{
    OneWay x, last = { .to = s, .list = 0, .end = -1 };
    int n = 0;
    while (n < w->d->n && !last.list && one_way(w, last.to, &x) && (!n || x.end == last.end)) {
        last = x;
        n++;
    }
    if (n < 2) return false;
    pcrec_sb_printf(w->b, "    if (match_end - at < %d) goto %s;\n    at += %d;\n", n,
                    reading_label(w, last.end), n);
    write_ops(w, last.list, "    ");
    pcrec_sb_printf(w->b, "    goto %s;\n", state_label(w, last.to));
    return true;
}

/* Writes state `s`: its loop, the match's end, its steps. */
static void write_state(Fin *w, int s)
{
    const Dfa *d = w->d;
    const PcrecMarkRegs *r = &w->f->regs;
    const DState *t = &d->st[s];
    const int ncell = pcrec_dfa_ncell(d), nl = d->org->has_nl ? d->org->nlcls : -1;
    const uint8_t *in = r->incell + (size_t)s * (size_t)ncell;
    pcrec_sb_printf(w->b, "s%d:\n", s);
    if (r->settled[s] >= 0) {
        pcrec_sb_printf(w->b, "    goto %s;\n", reading_label(w, r->settled[s]));
        return;
    }
    if (write_run(w, s)) return;
    Move *m = pcrec_scope_malloc(w->sc, (size_t)(d->ncls + 1) * sizeof *m);
    uint8_t stay[256] = { 0 }, leave[256] = { 0 };
    int n = 0;
    bool loops = false;
    /* the last newline has a step of its own, unlike any other newline's */
    const bool own = nl >= 0 && t->tr[d->ncls] >= 0 && t->tr[nl] >= 0 &&
                     (t->tr[d->ncls] != t->tr[nl] ||
                      pcrec_dfa_step_op(t, d->ncls) != pcrec_dfa_step_op(t, nl));
    for (int c = 0; c < d->ncls; c++) {
        if (r->loop[s] >= 0 && in[c]) {
            loops = true;
            add_class(w, stay, c);
            continue;
        }
        const int from = c == nl && t->tr[c] < 0 ? d->ncls : c;
        if (t->tr[from] < 0) continue;
        const int l = pcrec_dfa_step_op(t, from);
        add_move(w, m, &n, t->tr[from], writes(w, l) ? l : 0, c);
        add_class(w, leave, c);
    }
    if (loops) {
        const bool ops = writes(w, r->loop[s]);
        const char *test = n ? test_of(w, stay, leave, ops ? 2 : 1, "subject[at]") : NULL;
        if (!ops && !n) {
            pcrec_sb_puts(w->b, "    at = match_end;\n");
        } else if (!ops) {
            pcrec_sb_printf(w->b, "    while (at < match_end && %s) at++;\n", test);
        } else {
            pcrec_sb_printf(w->b, "    if (at < match_end%s%s) {\n", n ? " && " : "", n ? test : "");
            if (n) pcrec_sb_printf(w->b, "        do at++; while (at < match_end && %s);\n", test);
            else   pcrec_sb_puts(w->b, "        at = match_end;\n");
            write_ops(w, r->loop[s], "        ");
            pcrec_sb_puts(w->b, "    }\n");
        }
    }
    if (!n) {
        write_end(w, s, "    ");
        pcrec_scope_free(w->sc, m);
        return;
    }
    pcrec_sb_puts(w->b, "    if (at == match_end) {\n");
    write_end(w, s, "        ");
    pcrec_sb_puts(w->b, "    }\n");
    if (own) {
        const Move x = { .to = t->tr[d->ncls], .list = pcrec_dfa_step_op(t, d->ncls) };
        pcrec_sb_puts(w->b, "    if (at + 1 == subject_length && subject[at] == '\\n') {\n"
                             "        at++;\n");
        write_jump(w, &x, false, "        ");
        pcrec_sb_puts(w->b, "    }\n");
    }
    write_moves(w, m, n, "at", true, false, "    ");
    pcrec_scope_free(w->sc, m);
}

/* Writes the jump to the state a walk of family `fam` starts in (0 the ordinary
 * one, 1 the retry after an empty match), by the byte before the match. */
static void write_start(Fin *w, int fam, const char *ind)
{
    const Dfa *d = w->d;
    const int *start = d->org->start[fam], *op = w->f->regs.startop[fam];
    Move *m = pcrec_scope_malloc(w->sc, (size_t)(d->natoms + 1) * sizeof *m);
    int n = 0;
    for (int c = 0; c < d->ncls; c++) {
        const int k = 1 + d->catom[c];
        if (start[k] >= 0) add_move(w, m, &n, start[k], op[k], c);
    }
    if (start[0] >= 0) {
        const Move none = { .to = start[0], .list = op[0] };
        bool same = n == 1 && m[0].to == none.to && m[0].list == none.list;
        if (!n) {
            write_jump(w, &none, false, ind);
        } else if (!same) {
            const char *in = pcrec_sb_fragf(&w->cx->arena, "%s    ", ind);
            pcrec_sb_printf(w->b, "%sif (at == 0) {\n", ind);
            write_jump(w, &none, false, in);
            pcrec_sb_printf(w->b, "%s}\n", ind);
        }
    }
    if (n) write_moves(w, m, n, "at - 1", false, false, ind);
    else if (start[0] < 0) pcrec_sb_printf(w->b, "%sgoto %s;\n", ind, reading_label(w, -1));
    pcrec_scope_free(w->sc, m);
}

/* Refuses the pattern where the walk's text alone is over a limit on the emitted
 * text: no rung of the size ladder shortens the walk, so no other attempt could
 * ship (review r418 F2). What is written so far is a lower bound of the artifact's
 * code, and so of its source. */
static void stop_if_too_long(const Fin *w)
{
    static const struct { int id; const char *option; } limits[] = {
        { PCREC_LIMIT_ID(PCREC_MAX_VM_EMIT_CODE_BYTES), "--max-emit-code-bytes" },
        { PCREC_LIMIT_ID(PCREC_MAX_EMIT_BYTES),         "--max-emit-bytes" },
    };
    for (size_t i = 0; i < sizeof limits / sizeof *limits; i++) {
        const unsigned long long cap = pcrec_limit_value(w->cx, limits[i].id);
        if (w->b->len > cap)
            pcrec_mark_finish_refuse(w->cx, w->f,
                pcrec_sb_fragf(&w->cx->arena, "the code that finds them is over a limit "
                               "(%llu bytes, %s)", cap, limits[i].option));
    }
}

/* Writes reading `v`: the value of each edge, then the return. */
static void write_reading(Fin *w, int v)
{
    const PcrecMarkRegs *r = &w->f->regs;
    pcrec_sb_printf(w->b, "end%d:\n", v);
    for (int i = r->valoff[v], e = 0; i < r->valoff[v + 1]; i += PCREC_MV_CELLS, e++) {
        const int *c = r->val + i;
        const char *t = c[PCREC_MV_KIND] == PCREC_MV_UNSET ? "PCREC_UNSET"
                      : c[PCREC_MV_KIND] == PCREC_MV_END   ? plus(w, "match_end", -c[PCREC_MV_K])
                      : c[PCREC_MV_KIND] == PCREC_MV_START ? plus(w, "match_start", c[PCREC_MV_K])
                      : plus(w, reg(w, c[PCREC_MV_SRC]), c[PCREC_MV_K]);
        pcrec_sb_printf(w->b, "    moved[%d] = %s;\n", e, t);
    }
    pcrec_sb_puts(w->b, "    return;\n");
}

/* Marks the registers that something a start of the families `first..last`
 * reaches reads: a reading, or a write of a register that is read. */
static void find_used(Fin *w, int first, int last)
{
    const Dfa *d = w->d;
    const PcrecMarkRegs *r = &w->f->regs;
    const int ncell = pcrec_dfa_ncell(d);
    uint8_t *list = pcrec_scope_calloc(w->sc, (size_t)r->nlist, 1);
    uint8_t *seen = pcrec_scope_calloc(w->sc, (size_t)d->n, 1);
    int *q = pcrec_scope_malloc(w->sc, (size_t)d->n * sizeof *q), nq = 0;
#define REACH(S) do { if (!seen[S]) { seen[S] = 1; q[nq++] = (S); } } while (0)
#define READS(V) do { for (int j_ = r->valoff[V]; j_ < r->valoff[(V) + 1]; j_ += PCREC_MV_CELLS) \
        if (r->val[j_] == PCREC_MV_REG) w->used[r->val[j_ + PCREC_MV_SRC]] = 1; } while (0)
    for (int f = first; f <= last; f++)
        for (int k = 0; k <= d->natoms; k++)
            if (d->org->start[f][k] >= 0) {
                REACH(d->org->start[f][k]);
                list[r->startop[f][k]] = 1;
            }
    for (int i = 0; i < nq; i++) {
        const DState *t = &d->st[q[i]];
        if (r->settled[q[i]] >= 0) {
            READS(r->settled[q[i]]);
            continue;
        }
        for (int c = 0; c < d->ncls + 2; c++)
            if (t->read[c] >= 0) READS(t->read[c]);
        for (int c = 0; c < ncell; c++)
            if (t->tr[c] >= 0) {
                REACH(t->tr[c]);
                list[pcrec_dfa_step_op(t, c)] = 1;
            }
    }
#undef READS
#undef REACH
    /* and what is copied into one of those: the copies by the register they
     * write, each looked at once */
    int *by = pcrec_scope_calloc(w->sc, (size_t)r->nreg + 3, sizeof *by), ncopy = 0;
    for (int l = 0; l < r->nlist; l++)
        for (int i = r->opoff[l]; list[l] && i < r->opoff[l + 1]; i += PCREC_MO_CELLS)
            if (r->op[i + 1] == PCREC_MO_REG) by[r->op[i] + 2]++, ncopy++;
    for (int i = 2; i < r->nreg + 3; i++) by[i] += by[i - 1];
    int *from = pcrec_scope_malloc(w->sc, (size_t)(ncopy + 1) * sizeof *from);
    for (int l = 0; l < r->nlist; l++)
        for (int i = r->opoff[l]; list[l] && i < r->opoff[l + 1]; i += PCREC_MO_CELLS)
            if (r->op[i + 1] == PCREC_MO_REG) from[by[r->op[i] + 1]++] = r->op[i + 2];
    int *todo = pcrec_scope_malloc(w->sc, (size_t)(r->nreg + 1) * sizeof *todo), n = 0;
    for (int i = 0; i <= r->nreg; i++)
        if (w->used[i]) todo[n++] = i;
    for (int i = 0; i < n; i++)
        for (int k = by[todo[i]]; k < by[todo[i] + 1]; k++)
            if (!w->used[from[k]]) {
                w->used[from[k]] = 1;
                todo[n++] = from[k];
            }
    pcrec_scope_free(w->sc, todo);
    pcrec_scope_free(w->sc, from);
    pcrec_scope_free(w->sc, by);
    pcrec_scope_free(w->sc, q);
    pcrec_scope_free(w->sc, seen);
    pcrec_scope_free(w->sc, list);
}

/* The families of starts this artifact's callers use: 0 the ordinary one, which
 * a compound leaves to its parts; 1 the retry's, where there is a retry. */
static void families(Ctx *cx, int *first, int *last)
{
    *first = cx->job->comp_shell ? 1 : 0;
    *last = pcrec_entry_emitted(cx, PCREC_ENTRY_RETRY) ? 1 : 0;
}

void pcrec_emit_finish_call(Ctx *cx, StrBuf *c, const PcrecSuccess *s, const char *ind)
{
    const PcrecMarkFinish *f = cx->job->finish;
    int first, last;
    families(cx, &first, &last);
    if (!s->subject || !s->length)
        pcrec_ctx_fail(cx, 0, "internal error: a success site writes moving groups "
                       "and names no subject to find them in");
    pcrec_sb_printf(c,
        "%sptrdiff_t moved[%d];\n"
        "%s%s__groups(%s, (ptrdiff_t)%s, (ptrdiff_t)%s, (ptrdiff_t)%s, moved%s);\n",
        ind, 2 * f->nmoving, ind, cx->opt->prefix, s->subject, s->length, s->start, s->end,
        first == last ? "" : s->retry ? ", 1" : ", 0");
}

void pcrec_emit_finish(Ctx *cx, StrBuf *c)
{
    const PcrecMarkFinish *f = cx->job->finish;
    const Dfa *d = &cx->job->fdfa;
    int first, last;
    families(cx, &first, &last);
    const bool retry = first < last;     /* it has to be told which */
    Scope sc = pcrec_scope_open(&cx->arena);
    StrBuf defs = pcrec_sb_scratch(&cx->arena), b = pcrec_sb_scratch(&cx->arena);
    int *queue = pcrec_scope_malloc(&sc, (size_t)d->n * sizeof(int));
    uint8_t *queued = pcrec_scope_calloc(&sc, (size_t)d->n, 1);
    uint8_t *used = pcrec_scope_calloc(&sc, (size_t)f->regs.nreg + 1, 1);
    int *out = pcrec_scope_malloc(&sc, (size_t)(f->regs.nreading + 1) * sizeof(int));
    uint8_t *said = pcrec_scope_calloc(&sc, (size_t)f->regs.nreading + 1, 1);
    Fin w = { .cx = cx, .sc = &sc, .d = d, .f = f, .p = cx->opt->prefix,
              .defs = &defs, .b = &b, .queue = queue, .queued = queued,
              .used = used, .out = out, .said = said };
    list_bytes(&w);
    find_used(&w, first, last);

    if (retry) {
        pcrec_sb_puts(&b, "    if (retry) {\n");
        write_start(&w, 1, "        ");
        pcrec_sb_puts(&b, "    }\n");
    }
    write_start(&w, first, "    ");
    for (int i = 0; i < w.nqueue; i++) {
        write_state(&w, w.queue[i]);
        stop_if_too_long(&w);
    }
    for (int i = 0; i < w.nout; i++) write_reading(&w, w.out[i]);
    stop_if_too_long(&w);
    if (w.lost) pcrec_sb_puts(&b, "lost:\n    __builtin_trap();\n");

    pcrec_tbl_emit(cx, c);
    if (defs.len) pcrec_sb_puts(c, defs.p);
    pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
    pcrec_sb_puts(c,
        "/* The groups whose place moves with the text. The search found a match,\n"
        "   [match_start, match_end); this walks it once more and gives the position\n"
        "   of each edge of those groups, two to a group. It is one function for all\n"
        "   its callers, whose code the search would otherwise share registers with. */\n");
    pcrec_sb_cmt_close(c);
    pcrec_sb_printf(c,
        "static %svoid %s__groups(const unsigned char *subject, ptrdiff_t subject_length,\n"
        "                         ptrdiff_t match_start, ptrdiff_t match_end, ptrdiff_t *moved%s)\n"
        "{\n"
        "    ptrdiff_t at = match_start;\n",
        pcrec_attr_text(PCREC_ATTR_NOINLINE), cx->opt->prefix, retry ? ", int retry" : "");
    for (int i = 0; i <= f->regs.nreg; i++)
        if (w.used[i]) pcrec_sb_printf(c, "    ptrdiff_t r%d;\n", i);
    pcrec_sb_puts(c, "    (void)subject; (void)subject_length; (void)match_end; (void)moved; (void)at;\n");
    pcrec_sb_puts(c, b.p);
    pcrec_sb_puts(c, "}\n\n");
    cx->job->finish_len = b.len;
    pcrec_scope_close(&sc);
}
