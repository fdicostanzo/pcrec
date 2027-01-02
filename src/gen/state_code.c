/* src/gen/state_code.c -- THE ONE WRITER OF A DFA WRITTEN AS CODE (state_code.h).
 *
 * Three first-match tables say how a state is written, each a row of the design's
 * section 3 (docs/design/dfa_engine/one_writer_design.md): `stay_forms[]` the bytes
 * that lead back to it, `end_forms[]` what stands between those and its ways,
 * `way_forms[]` the choice among the ways. Two forms stand outside them: a line of
 * steps no byte decides, which spans states, is asked before them (`write_run`); and
 * a start enters a state that is a jump by the table and nothing else by the address
 * of its label (`enters_by_address`).
 *
 * No row and no test here names a compiler (D252). ONLY WHAT IS JUMPED TO IS
 * WRITTEN: a state gets its label when the first jump to it is. */
#include <stdio.h>
#include <string.h>

#include "gen/clskit.h"
#include "gen/state_code.h"
#include "core/findings.h"
#include "opt/mark_regs.h"

/* What a line of steps asks of a state (`write_run`), kept from the state's first
 * record on: a line can be entered at each of its states, and a record costs a set
 * of bytes a way. */
typedef struct {
    bool   known, plain;    /* its record was asked for; it is one step (`plain`), */
    int    end;             /*   with this end */
    CodeGo go;              /*   and this way on */
} Step;

/* A kit matcher that is written, by the intervals it was made from. */
typedef struct Matcher Matcher;
struct Matcher {
    Matcher            *next;
    const PcrecCpRange *iv;
    int                 n;
    const char         *name;
};

/* A way that writes, as a table of labels reaches it: its list, then the jump, behind a
 * label of its own. One serves every state. */
typedef struct WriteStop WriteStop;
struct WriteStop {
    WriteStop *next;
    CodeGo     go;
};

struct CodeWriter {
    const CodeMachine *m;
    CodeOut           *out;
    int               *queue, nqueue, nwritten;     /* the states jumped to */
    uint8_t           *queued;                      /* by state */
    int               *reading;                     /* `out->reading`, to write */
    uint8_t           *said;                        /* by reading */
    CodeState          st, next;    /* the state being written; one a line runs on to */
    Step              *step;                        /* by state */
    const char        *cls;         /* the class table, once a `switch` or a jump by a table asked for it */
    int                ntest;       /* names of matchers and tables */
    Matcher           *matcher;     /* the kit matchers, the last one first */
    int                now;         /* the state being written */
    bool               table;       /*   its ways are the row `table`'s */
    WriteStop         *stop;        /* the ways that write a table has reached, the last one first */
    bool               asked, list; /* `survey` was asked: is it a list of words; */
    bool               wide;        /* .. by the number of ways, for words whose letters are several bytes; */
    bool               large;       /* .. does it choose in more states than gcc takes as `switch`es and tests */
    bool               checked;     /* `--harness=state-records` */
    uint8_t           *held;        /*   by state: its record was held to the header */
    int                nheld;       /*   how many */
};

/* ---- sets of bytes ---- */

/* Is byte `b` in `set`? */
static bool has(const uint8_t set[32], unsigned b)
{
    return set[b >> 3] >> (b & 7) & 1;
}

/* How many of the bytes `lo..hi` are in `set`. */
static int count(const uint8_t set[32], unsigned lo, unsigned hi)
{
    int n = 0;
    for (unsigned b = lo; b <= hi; b++) n += has(set, b);
    return n;
}

bool pcrec_code_meet(const uint8_t x[32], const uint8_t y[32])
{
    for (int i = 0; i < 32; i++)
        if (x[i] & y[i]) return true;
    return false;
}

/* Is no byte in `set`? */
static bool none(const uint8_t set[32])
{
    return !pcrec_code_meet(set, set);
}

void pcrec_code_join(uint8_t set[32], const uint8_t in[32])
{
    for (int i = 0; i < 32; i++) set[i] |= in[i];
}

const uint8_t (*pcrec_code_classes(Arena *a, const uint8_t *clsmap, int ncls))[32]
{
    uint8_t (*cls)[32] = pcrec_arena_alloc(a, (size_t)ncls * sizeof *cls);
    for (int b = 0; b < 256; b++) cls[clsmap[b]][b >> 3] |= (uint8_t)(1u << (b & 7));
    return (const uint8_t (*)[32])cls;
}

/* ---- records ---- */

/* Do `a` and `b` go one way? */
static bool same_go(CodeGo a, CodeGo b)
{
    return a.to == b.to && a.writes == b.writes;
}

void pcrec_code_add(CodeWay *way, int *n, CodeGo go, const uint8_t in[32])
{
    int i = 0;
    while (i < *n && !same_go(way[i].go, go)) i++;
    if (i == *n) way[(*n)++] = (CodeWay){ .go = go };
    pcrec_code_join(way[i].in, in);
}

/* Refuses the record of state `s`, or of the start where `s` is negative, as every
 * check below names it. */
static _Noreturn void refuse(const CodeWriter *w, int s, const char *why)
{
    Ctx *cx = w->m->cx;
    pcrec_ctx_fail(cx, 0, "internal error: the record of %s of %s: %s",
                   s < 0 ? "the start" : pcrec_sb_fragf(&cx->arena, "state %d", s), w->m->stem, why);
}

/* Holds a write list of state `s` to the lists there are. */
static void check_list(const CodeWriter *w, int s, int l)
{
    if (l < 0 || l >= w->m->nlist) refuse(w, s, "a write list there is none of");
}

/* Does every byte take one of the ways `x[0..n)`, or is it in `stay`? */
static bool every_byte(const CodeWay *x, int n, const uint8_t stay[32])
{
    uint8_t all[32];
    memcpy(all, stay, sizeof all);
    for (int i = 0; i < n; i++) pcrec_code_join(all, x[i].in);
    return count(all, 0, 255) == 256;
}

/* Holds a jump of state `s` to the places there are. */
static void check_go(const CodeWriter *w, int s, CodeGo g)
{
    const CodeMachine *m = w->m;
    const bool there = g.to >= 0           ? g.to < m->nstate
                     : g.to == CODE_FAIL   ? m->fail != NULL
                     : g.to == CODE_DONE   ? m->done != NULL
                     : g.to <= CODE_READ && CODE_READ - g.to < m->nreading;
    if (!there) refuse(w, s, "a jump to a place there is none of");
    check_list(w, s, g.writes);
}

/* Holds the ways `x[0..n)` of state `s` to what state_code.h promises: no byte takes
 * two of them, and no class is in two, for a `switch` is over classes. */
static void check_ways(const CodeWriter *w, int s, const CodeWay *x, int n)
{
    for (int i = 0; i < n; i++) {
        check_go(w, s, x[i].go);
        for (int j = 0; j < i; j++) {
            if (pcrec_code_meet(x[i].in, x[j].in)) refuse(w, s, "a byte takes two ways");
            for (int c = 0; c < w->m->ncls; c++)
                if (pcrec_code_meet(x[i].in, w->m->cls[c]) &&
                    pcrec_code_meet(x[j].in, w->m->cls[c]))
                    refuse(w, s, "a class takes two ways");
        }
    }
}

/* Holds what state `s` does at the range's end to the same: it ends the walk. */
static void check_end(const CodeWriter *w, int s, CodeGo g)
{
    check_go(w, s, g);
    if (g.to >= 0) refuse(w, s, "an end goes to a state");
}

/* Holds state `s`'s record to what state_code.h promises. The writer would write
 * a program from a record that breaks it, a wrong one. */
static void check_state(CodeWriter *w, int s, const CodeState *t)
{
    bool nl_leaves = false;
    check_ways(w, s, t->way, t->nway);
    check_ways(w, s, t->end_way, t->nend_way);
    for (int i = 0; i < t->nway; i++) {
        if (pcrec_code_meet(t->way[i].in, t->stay)) refuse(w, s, "a byte stays and takes a way");
        nl_leaves |= has(t->way[i].in, '\n');
    }
    check_end(w, s, t->end);
    if (t->has_end_nl) check_end(w, s, t->end_nl);
    for (int i = 0; i < t->nend_way; i++) check_end(w, s, t->end_way[i].go);
    if (t->has_last_nl) {
        check_go(w, s, t->last_nl);
        if (!nl_leaves) refuse(w, s, "the last newline has a step and no newline takes a way");
    }
    check_list(w, s, t->writes);
    check_list(w, s, t->stay_writes);
    if (t->stay_writes && none(t->stay)) refuse(w, s, "it writes behind a loop it has not");
    if (w->m->every_byte && !every_byte(t->way, t->nway, t->stay)) refuse(w, s, "a byte has no way");
    w->nheld += !w->held[s];
    w->held[s] = 1;
}

/* Holds the cases `c[0..n)` of a start to the same. */
static void check_start(const CodeWriter *w, const CodeStart *c, int n)
{
    static const uint8_t no_byte[32];
    const int start = -1;
    if (!n) check_go(w, start, (CodeGo){ CODE_FAIL, 0 });
    for (int i = 0; i < n; i++) {
        if (!c[i].nway) refuse(w, start, "a case has no way");
        check_ways(w, start, c[i].way, c[i].nway);
        if (c[i].where == CODE_AT_ZERO && c[i].nway > 1)
            refuse(w, start, "a case asks the byte before the text");
        if (w->m->every_byte && c[i].nway > 1 && !every_byte(c[i].way, c[i].nway, no_byte))
            refuse(w, start, "a byte has no way");
        if (c[i].where == CODE_AT_FROM && !w->m->from)
            refuse(w, start, "a case asks for a place that has no name");
        if (c[i].where == CODE_AT_OTHER && i < n - 1)
            refuse(w, start, "a case stands behind the one for every other place");
    }
}

/* Is there one step on from state `s`, record `t`, whatever the byte, and one end
 * whatever follows, with nothing written on the way there? */
static bool plain(const CodeState *t, int s)
{
    return t->nway == 1 && t->way->go.to >= 0 && t->way->go.to != s && none(t->stay) &&
           !t->writes && !t->end.writes && !t->nend_way && !t->has_end_nl &&
           (!t->has_last_nl || same_go(t->last_nl, t->way->go));
}

/* The record of state `s`, in `*t`. */
static const CodeState *ask(CodeWriter *w, int s, CodeState *t)
{
    const size_t room = (size_t)(w->m->ncls + 1) * sizeof(CodeWay);
    *t = (CodeState){ .way = memset(t->way, 0, room), .end_way = memset(t->end_way, 0, room) };
    w->m->state(w->m->who, s, t);
    if (w->checked) check_state(w, s, t);
    if (!w->step[s].known) {
        w->step[s] = (Step){ .known = true, .plain = plain(t, s), .end = t->end.to };
        if (t->nway) w->step[s].go = t->way->go;
    }
    return t;
}

/* ---- tests of a byte ---- */

/* The fewest intervals that hold every byte of `yes` and none of `no`. */
static int intervals(const uint8_t yes[32], const uint8_t no[32], PcrecCpRange *iv)
{
    int n = 0;
    bool open = false;
    for (unsigned b = 0; b < 256; b++) {
        if (has(no, b)) open = false;
        if (!has(yes, b)) continue;
        if (!open) iv[n++].lo = b;
        iv[n - 1].hi = b;
        open = true;
    }
    if (n && !count(no, 0, iv[0].lo)) iv[0].lo = 0;
    if (n && !count(no, iv[n - 1].hi, 255)) iv[n - 1].hi = 255;
    return n;
}

/* The class kit's choice for the bytes of `yes` against those of `no`, written
 * `calls` times, from the intervals `iv`, whose number it returns. */
static int choose(const CodeWriter *w, const uint8_t yes[32], const uint8_t no[32], int calls,
                  PcrecCpRange iv[129], ClsChoice *ch)
{
    Ctx *cx = w->m->cx;
    const int n = intervals(yes, no, iv);
    ClsSelectIn in = { cx->opt->tune, pcrec_clskit_deny_of(pcrec_cx_denies(cx)),
                       NULL, CLSS_SCAN, calls };
    pcrec_clskit_select(&cx->arena, iv, n, &in, ch);
    return n;
}

/* The name of the kit matcher `kit` of the intervals `iv[0..n)`, written where there is none yet.
 * One matcher serves every place that gives the kit the same INTERVALS. The same
 * bytes that must pass are not enough: the intervals hold bytes that cannot come
 * at one place and can at another. */
static const char *kit_matcher(CodeWriter *w, const PcrecCpRange *iv, int n, const ClsKit *kit)
{
    Arena *a = &w->m->cx->arena;
    for (const Matcher *k = w->matcher; k; k = k->next)
        if (k->n == n && !memcmp(k->iv, iv, (size_t)n * sizeof *iv)) return k->name;
    Matcher *k = pcrec_arena_alloc(a, sizeof *k);
    PcrecCpRange *own = pcrec_arena_alloc(a, (size_t)n * sizeof *own);
    memcpy(own, iv, (size_t)n * sizeof *own);
    *k = (Matcher){ w->matcher, own, n, pcrec_sb_fragf(a, "%s_set%d", w->m->stem, w->ntest++) };
    w->matcher = k;
    pcrec_clskit_emit_kit(w->out->defs, a, k->name, kit, 0xFFu);
    return k->name;
}

/* The text of a test that is true on every byte of `yes` and false on every byte
 * of `no`, neither empty, for the byte expression `byte`: the class kit's
 * (src/gen/clskit.h), of the set or, where only that is a compare, of the rest. */
static const char *test_of(CodeWriter *w, const uint8_t yes[32], const uint8_t no[32],
                           int calls, const char *byte)
{
    Arena *a = &w->m->cx->arena;
    ClsChoice ch, not;
    PcrecCpRange iv[129], rest[129];
    const int n = choose(w, yes, no, calls, iv, &ch);
    ClsTest t = pcrec_clskit_test(&ch);
    if (t == CLS_TEST_KIT || t == CLS_TEST_TABLE) {
        choose(w, no, yes, calls, rest, &not);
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
    if (t == CLS_TEST_KIT)
        return pcrec_clskit_read(a, t, CLST_BYTE256, kit_matcher(w, iv, n, &ch.kit), byte);
    const char *name = pcrec_sb_fragf(a, "%s_set%d", w->m->stem, w->ntest++);
    int v[256];
    for (unsigned b = 0; b < 256; b++) v[b] = has(yes, b);
    name = pcrec_tbl_ref(w->m->cx, name, "unsigned char", v, 256);
    return pcrec_clskit_read(a, t, CLST_BYTE256, name, byte);
}

/* The name of the table of the machine's byte classes. */
static const char *class_table(CodeWriter *w)
{
    if (!w->cls) {
        int v[256] = { 0 };
        for (int c = 0; c < w->m->ncls; c++)
            for (unsigned b = 0; b < 256; b++)
                if (has(w->m->cls[c], b)) v[b] = c;
        w->cls = pcrec_tbl_ref(w->m->cx, pcrec_sb_fragf(&w->m->cx->arena, "%s_class", w->m->stem),
                               "unsigned char", v, 256);
    }
    return w->cls;
}

/* The test that the byte at `at` is the text's last, a '\n'. */
static const char *last_newline(const CodeWriter *w)
{
    return pcrec_sb_fragf(&w->m->cx->arena, "at + 1 == %s && subject[at] == '\\n'",
                          w->m->text_end);
}

/* ---- writes and jumps ---- */

const char *pcrec_code_plus(Arena *a, const char *base, int k)
{
    return !k ? base : pcrec_sb_fragf(a, "%s %c %d", base, k < 0 ? '-' : '+', k < 0 ? -k : k);
}

/* Writes list `l`, each operation between `before` and `after`, for a walk that
 * stands at `at`. */
static void write_list(CodeWriter *w, int l, const char *before, const char *after)
{
    const CodeMachine *m = w->m;
    Arena *a = &m->cx->arena;
    for (int i = m->opoff[l]; i < m->opoff[l + 1]; i += PCREC_MO_CELLS) {
        const int *o = m->op + i;
        const char *v = o[1] == PCREC_MO_REG   ? pcrec_code_plus(a, m->reg[o[2]], o[3])
                      : o[1] == PCREC_MO_POS   ? pcrec_code_plus(a, "at", o[3])
                      : o[1] == PCREC_MO_START ? pcrec_code_plus(a, m->start, o[3])
                      : pcrec_sb_fragf(a, "%d", o[3]);
        pcrec_sb_printf(w->out->b, "%s%s = %s;%s", before, m->reg[o[0]], v, after);
    }
}

/* Writes list `l`, one line an operation at indent `ind`. */
static void write_ops(CodeWriter *w, int l, const char *ind)
{
    write_list(w, l, ind, "\n");
}

/* The label of `to`: a state or a reading is then written, and the customer is told
 * of CODE_FAIL and CODE_DONE. */
static const char *label(CodeWriter *w, int to)
{
    Arena *a = &w->m->cx->arena;
    if (to >= 0) {
        if (!w->queued[to]) {
            w->queued[to] = 1;
            w->queue[w->nqueue++] = to;
        }
        return pcrec_sb_fragf(a, "s%d", to);
    }
    if (to == CODE_FAIL) {
        w->out->failed = true;
        return w->m->fail;
    }
    if (to == CODE_DONE) {
        w->out->done = true;
        return w->m->done;
    }
    const int v = CODE_READ - to;
    if (!w->said[v]) {
        w->said[v] = 1;
        w->reading[w->out->nreading++] = v;
    }
    return pcrec_sb_fragf(a, "end%d", v);
}

/* Does jump `g` step over the byte at `at`, where its place takes one? Not where
 * nothing reads the position any more. */
static bool steps(CodeGo g, bool step)
{
    return step && (g.to >= 0 || g.writes);
}

/* Writes jump `g`, each statement between `before` and `after`: over the byte at
 * `at` where `step`; its list; the `goto`. */
static void write_jump(CodeWriter *w, CodeGo g, bool step, const char *before, const char *after)
{
    if (steps(g, step)) pcrec_sb_printf(w->out->b, "%sat++;%s", before, after);
    write_list(w, g.writes, before, after);
    pcrec_sb_printf(w->out->b, "%sgoto %s;%s", before, label(w, g.to), after);
}

/* Writes jump `g` on lines of its own at indent `ind`. */
static void write_go(CodeWriter *w, CodeGo g, bool step, const char *ind)
{
    write_jump(w, g, step, ind, "\n");
}

/* Writes jump `g` on the line that is open, and ends the line. */
static void write_go_here(CodeWriter *w, CodeGo g, bool step)
{
    write_jump(w, g, step, " ", "");
    pcrec_sb_puts(w->out->b, "\n");
}

/* Writes jump `g` under the condition `cond`, on one line: in braces if it is more
 * than a `goto`. */
static void write_if(CodeWriter *w, const char *cond, CodeGo g, bool step, const char *ind)
{
    const bool more = g.writes || steps(g, step);
    pcrec_sb_printf(w->out->b, "%sif (%s)%s", ind, cond, more ? " {" : "");
    write_jump(w, g, step, " ", "");
    pcrec_sb_puts(w->out->b, more ? " }\n" : "\n");
}

/* ---- the choice among ways ---- */

/* Some ways, and the byte that chooses: the one at `at`, stepped over where `step`,
 * or another. */
typedef struct {
    const CodeWay *x;
    int            n, most;     /* the way most bytes take, which needs no test */
    const char    *at;
    bool           step;
} Ways;

/* What the bytes of `set` make up of a text, by this compile's byte rates; without
 * any, by their number (the seam's own answer, findings.h). */
static uint32_t mass(const CodeWriter *w, const uint8_t set[32])
{
    return pcrec_find_pos_mass(pcrec_find_byte_rate(w->m->cx), set);
}

/* Do this compile's byte rates tell bytes apart? Not without any, nor with flat ones. */
static bool rates_tell(const CodeWriter *w)
{
    return pcrec_find_tells(pcrec_find_byte_rate(w->m->cx));
}

/* What makes a state's next step hard to guess, in numbers (`spread`). Both are
 * measured on lists of words (docs/dev/lanes/wordcause_report.md, "What would mend
 * it"): a loop before the choice costs 0.4 cycles a byte where the likeliest way
 * takes 0.92 of the bytes, nothing at 0.95, and gains from 0.98 on; patterns of two
 * and three ways lose by the table, lists have seven and more.
 * PCREC_WORDLIST_MIN_WAYS, PCREC_WORDLIST_MAX_WAY_PERCENT (limits.def). */

/* On how many ways does a walk in `s` go on, the one to state `but` left out (-1: none
 * is), where none of them writes? 0: one does. */
static int ways_but(const CodeState *s, int but)
{
    int on = 0;
    if (s->stay_writes) return 0;
    for (int i = 0; i < s->nway; i++) {
        if (s->way[i].go.writes) return 0;
        on += s->way[i].go.to >= 0 && s->way[i].go.to != but;
    }
    return on;
}

/* On how many ways does a walk in `s` go on? */
static int ways_on(const CodeState *s) { return ways_but(s, -1); }

/* Does no single way on from `s`, the bytes that stay included, take nearly all of the
 * bytes the walk goes on with? Where no rates tell bytes apart nobody knows of such a one:
 * 245 of the 256 byte values going one way says nothing of 245 of 256 bytes of a text. */
static bool none_likely(const CodeWriter *w, const CodeState *s)
{
    if (!rates_tell(w)) return true;
    uint64_t most = mass(w, s->stay), all = most;
    for (int i = 0; i < s->nway; i++) {
        if (s->way[i].go.to < 0) continue;
        const uint64_t m = mass(w, s->way[i].in);
        all += m;
        if (m > most) most = m;
    }
    return most * 100 <= all * PCREC_WORDLIST_MAX_WAY_PERCENT;
}

/* Is the next step of `s` hard to guess: many ways on, and none of them a likely one? */
static bool spread(const CodeWriter *w, const CodeState *s)
{
    return ways_on(s) >= PCREC_WORDLIST_MIN_WAYS && none_likely(w, s);
}

/* Adds state `to` to the list `todo[0..*n)` unless it is there. */
static void reach(int to, uint8_t *seen, int *todo, int *n)
{
    if (to < 0 || seen[to]) return;
    seen[to] = 1;
    todo[(*n)++] = to;
}

/* Adds to `todo[0..*n)` every state a walk comes to from one of them: by a byte, and with
 * `last` by the text's last newline too, behind which the text is over. */
static void reach_all(CodeWriter *w, bool last, uint8_t *seen, int *todo, int *n)
{
    for (int i = 0; i < *n; i++) {
        const CodeState *s = ask(w, todo[i], &w->next);
        for (int k = 0; k < s->nway; k++) reach(s->way[k].go.to, seen, todo, n);
        if (last && s->has_last_nl) reach(s->last_nl.to, seen, todo, n);
    }
}

/* Does `s` have many ways on to states that have a choice themselves, two ways on or
 * more? `on[t]` is the number of ways on of state t. In a list of words the other ways
 * lead into other words. The ways of one character written in several bytes do not
 * count: behind its first byte there is one way on. */
static bool many_choices(const CodeState *s, const int *on)
{
    int n = 0;
    if (ways_on(s) < PCREC_WORDLIST_MIN_WAYS) return false;
    for (int i = 0; i < s->nway; i++) n += s->way[i].go.to >= 0 && on[s->way[i].go.to] > 1;
    return n >= PCREC_WORDLIST_MIN_WAYS;
}

/* The state of `todo[0..n)` a walk stands in most: of those where bytes stay the one that
 * most steps lead back to, `into[s]` of them; -1: bytes stay in none. In a search for words
 * behind a free run that is the run. It is the start itself unless something fixed stands
 * in front. */
static int home_of(const int *todo, int n, const int *into, const uint8_t *stays)
{
    int home = -1;
    for (int i = 0; i < n; i++)
        if (stays[todo[i]] && (home < 0 || into[todo[i]] > into[home])) home = todo[i];
    return home;
}

/* Do the words behind the free run `s` begin with a byte of no ASCII letter: is each of
 * its ways to a state other than `s` one of bytes from 0x80 on? */
static bool begins_wide(const CodeState *s, int self)
{
    for (int i = 0; i < s->nway; i++)
        if (s->way[i].go.to >= 0 && s->way[i].go.to != self && count(s->way[i].in, 0, 0x7F)) return false;
    return ways_but(s, self) > 0;
}

/* Is the machine, whose walk comes to the states `todo[0..all)`, a search for many words at once:
 * is the next step hard to guess in more than half of its states, and in the one it stands
 * in most (`home_of`) likewise?
 *
 * It is asked of the whole walk, for a state alone does not tell: a filter over lines
 * (`.*&.*ERROR.*&~.*healthcheck.*`) has two such states among 29, and a table for
 * those made it up to 18 % dearer. HALF is a place in a gap and no fine number: of
 * the 18,827 patterns of docs/dev/lanes/walkmend_evidence/states.txt the lists have
 * 97 to 100 % such states, every other pattern with byte rates 28 % or less.
 *
 * WHY THE HOME TOO: in words of two or three first letters the states inside the words
 * have five ways on, for the way back counts as one, and the free run itself, where nearly
 * every byte of a text is read, has two or three. The tables then stand where the walk is
 * not: with three letters they cost 2.4 % more cycles, with four they cost none, and on
 * long texts they gain (job 121, docs/dev/lanes/walkfix_report.md). So the home needs
 * PCREC_WORDLIST_MIN_FIRST ways to OTHER states: its way back, a newline's, is no letter.
 *
 * Where no rates tell bytes apart (`-e utf8`, which has none, or flat ones) the number
 * of ways is all there is, and it does not do: under utf8 `.` alone has seven, so that
 * `^.*healthcheck` has five or more in 65 % of its states. There a QUARTER of the states
 * (PCREC_WORDLIST_MIN_CHOICES_PERCENT) must have many ways to states with a choice of their own. Of the walks with many ways
 * in half of their states, those of one word behind a free run have no such state and
 * two words have 11 % at most; eight words and more have 29 % and up, letters of two
 * bytes included (docs/dev/lanes/walkutf_report.md). The home is not asked there: under
 * utf8 that of `.` always has many ways, and that of words in two-byte letters has one or
 * two, which go to hundreds of letters.
 *
 * WORDS WHOSE LETTERS ARE SEVERAL BYTES (`begins_wide`), with rates: those count the first
 * byte of such a letter for rare, and half of the states stand inside a letter. They are
 * judged as without rates, by the states that have many ways to choices, and then jump by
 * the number of ways too (`wide`): 5 % fewer cycles on texts of such words, 16 % on others
 * (job 122, docs/dev/lanes/walkfix_report.md). Words in capitals or digits, rare as well,
 * are no list here: by the table they cost 26 to 54 % more on ordinary texts, where the
 * free run's loop passes nearly every byte.
 *
 * The rates are asked for last, since an artifact names the rates it was made with. */
static bool word_list(CodeWriter *w, Scope *sc, const int *todo, int all)
{
    const size_t room = (size_t)w->m->nstate + 1;
    int *on = pcrec_scope_calloc(sc, room, sizeof *on);
    int *into = pcrec_scope_calloc(sc, room, sizeof *into);
    uint8_t *stays = pcrec_scope_calloc(sc, room, 1);
    int many = 0, hard = 0, choices = 0;
    for (int i = 0; i < all; i++) {
        const CodeState *s = ask(w, todo[i], &w->next);
        on[todo[i]] = ways_on(s);
        many += on[todo[i]] >= PCREC_WORDLIST_MIN_WAYS;
        stays[todo[i]] = !none(s->stay);
        for (int k = 0; k < s->nway; k++)
            if (s->way[k].go.to >= 0) into[s->way[k].go.to]++;
    }
    for (int i = 0; i < all; i++) choices += many_choices(ask(w, todo[i], &w->next), on);
    const bool words = choices * 100 > all * PCREC_WORDLIST_MIN_CHOICES_PERCENT;
    const bool tells = (many * 2 > all || words) && rates_tell(w);
    for (int i = 0; tells && i < all; i++) hard += spread(w, ask(w, todo[i], &w->next));
    const int home = tells ? home_of(todo, all, into, stays) : -1;
    const CodeState *h = home >= 0 ? ask(w, home, &w->next) : NULL;
    if (h && (ways_but(h, home) < PCREC_WORDLIST_MIN_FIRST || !none_likely(w, h))) hard = 0;
    w->wide = h && words && begins_wide(h, home);
    return tells ? hard * 2 > all || w->wide : many * 2 > all && words;
}

/* Does `s` jump by the table because the machine is a list of words? */
static bool listed(const CodeWriter *w, const CodeState *s)
{
    return w->list && (w->wide ? ways_on(s) >= PCREC_WORDLIST_MIN_WAYS : spread(w, s));
}

/* Looks at the whole walk from the start `c[0..n)`, once: is it a list of words, and is it
 * too large for `switch`es and tests?
 *
 * TOO LARGE is a question of gcc's time alone. Each state more that ends in a `switch`
 * costs gcc 14 and 15 more than the one before it, and a test does the same to every gcc,
 * only later: `^(?:\d{1,400}[;,])*` took gcc 15 half a minute, 3,000 for 400 all its memory.
 * Where every choice is a jump by a table it takes a second. A mixture does not do: one
 * table among 1,760 `switch`es cost more than none. So beyond PCREC_WALK_MAX_SWITCHES or
 * PCREC_WALK_MAX_TESTS (limits.def) EVERY choice is a table, and likewise where the text
 * with `switch`es is over a limit on size (`CodeMachine.tables`), for a table's contents are
 * no code. The loops over the bytes that stay are kept, unlike in a list of words: most
 * bytes of a usual text are read there (docs/dev/lanes/walkfin_report.md). */
static void survey(CodeWriter *w, const CodeStart *c, int n)
{
    Scope sc = pcrec_scope_open(&w->m->cx->arena);
    const size_t room = (size_t)w->m->nstate + 1;
    uint8_t *seen = pcrec_scope_calloc(&sc, room, 1);
    int *todo = pcrec_scope_calloc(&sc, room, sizeof *todo), all = 0;
    for (int i = 0; i < n; i++)
        for (int k = 0; k < c[i].nway; k++) reach(c[i].way[k].go.to, seen, todo, &all);
    reach_all(w, false, seen, todo, &all);
    w->list = word_list(w, &sc, todo, all);
    reach_all(w, true, seen, todo, &all);
    int switches = 0, tests = 0;
    for (int i = 0; i < all; i++) {
        const CodeState *s = ask(w, todo[i], &w->next);
        switches += s->nway > 2 && !listed(w, s);
        tests += s->nway == 2;
    }
    w->large = w->m->tables || switches > PCREC_WALK_MAX_SWITCHES || tests > PCREC_WALK_MAX_TESTS;
    pcrec_scope_close(&sc);
}

/* Does `s` jump by the table? Every reader of that asks here. */
static bool by_table(const CodeWriter *w, const CodeState *s)
{
    return listed(w, s) || (w->large && s->nway > 1);
}

static bool one_way(const CodeWriter *w, const Ways *c) { (void)w; return c->n == 1; }
static bool two_ways(const CodeWriter *w, const Ways *c) { (void)w; return c->n == 2; }
static bool in_table(const CodeWriter *w, const Ways *c) { return c->step && w->table; }
static bool any_ways(const CodeWriter *w, const Ways *c) { (void)w; (void)c; return true; }

/* Row `one`: no test. */
static void write_one(CodeWriter *w, const Ways *c, const char *ind)
{
    write_go(w, c->x->go, c->step, ind);
}

/* Row `test`: a test of the way of fewer bytes, then the other. */
static void write_test(CodeWriter *w, const Ways *c, const char *ind)
{
    const CodeWay *few = &c->x[!c->most], *most = &c->x[c->most];
    const char *byte = pcrec_sb_fragf(&w->m->cx->arena, "subject[%s]", c->at);
    write_if(w, test_of(w, few->in, most->in, 1, byte), few->go, c->step, ind);
    write_go(w, most->go, c->step, ind);
}

/* What stands behind the label of the place `g` goes to, for the label of its write:
 * nothing where it writes nothing. */
static const char *write_suffix(const CodeWriter *w, CodeGo g)
{
    return g.writes ? pcrec_sb_fragf(&w->m->cx->arena, "_w%d", g.writes) : "";
}

/* Writes the place a table sends `g` to, where `g` writes and no table has gone there
 * before. */
static void write_stop(CodeWriter *w, CodeGo g)
{
    const WriteStop *q = w->stop;
    while (q && !same_go(q->go, g)) q = q->next;
    if (q || !g.writes) return;
    WriteStop *own = pcrec_arena_alloc(&w->m->cx->arena, sizeof *own);
    *own = (WriteStop){ w->stop, g };
    w->stop = own;
    pcrec_sb_printf(w->out->b, "%s%s:", label(w, g.to), write_suffix(w, g));
    write_go_here(w, g, false);
}

/* Row `table`: the address of the way's label, by the byte's class. WHY beside a
 * `switch`, in a walk of any size (`survey` has the reason in a large one): gcc makes of that a table of distances, and an addition, a load more and
 * a test of the range stand between the byte and its jump. In a list of words every
 * second to third jump is guessed wrong, and each wrong guess waits for them. Without
 * the row, or without the loop's going (`stays_few`), lists on texts that come once
 * are 11 to 20 % dearer (docs/dev/lanes/wordcause_report.md). */
static void write_table(CodeWriter *w, const Ways *c, const char *ind)
{
    StrBuf *b = w->out->b;
    pcrec_sb_printf(b, "%s{\n%s    static const void *const to[%d] = { ", ind, ind, w->m->ncls);
    for (int k = 0; k < w->m->ncls; k++) {
        int i = 0;
        while (i < c->n && !pcrec_code_meet(c->x[i].in, w->m->cls[k])) i++;
        const CodeGo g = c->x[i < c->n ? i : c->most].go;
        pcrec_sb_printf(b, "%s&&%s%s", k ? ", " : "", label(w, g.to), write_suffix(w, g));
    }
    pcrec_sb_printf(b, " };\n%s    goto *to[%s[subject[%s++]]];\n%s}\n", ind, class_table(w),
                    c->at, ind);
    for (int i = 0; i < c->n; i++) write_stop(w, c->x[i].go);
    w->out->tables = true;
}

/* Row `switch`: over the byte's class. */
static void write_switch(CodeWriter *w, const Ways *c, const char *ind)
{
    StrBuf *b = w->out->b;
    pcrec_sb_printf(b, "%sswitch (%s[subject[%s%s]]) {\n", ind, class_table(w), c->at,
                    c->step ? "++" : "");
    for (int i = 0; i < c->n; i++) {
        if (i == c->most) continue;
        const char *gap = "";
        pcrec_sb_puts(b, ind);
        for (int k = 0; k < w->m->ncls; k++) {
            if (!pcrec_code_meet(c->x[i].in, w->m->cls[k])) continue;
            pcrec_sb_printf(b, "%scase %d:", gap, k);
            gap = " ";
        }
        write_go_here(w, c->x[i].go, false);
    }
    pcrec_sb_printf(b, "%sdefault:", ind);
    write_go_here(w, c->x[c->most].go, false);
    pcrec_sb_printf(b, "%s}\n", ind);
    w->out->switches += c->step;
}

typedef struct {
    const char *name;
    bool      (*when)(const CodeWriter *w, const Ways *c);
    void      (*write)(CodeWriter *w, const Ways *c, const char *ind);
} WayForm;
static const WayForm way_forms[] = {
    { "one",    one_way,  write_one },
    { "table",  in_table, write_table },
    { "test",   two_ways, write_test },
    { "switch", any_ways, write_switch },
};

/* Writes the choice among the `n` ways `x` by the byte `at` names, stepped over
 * where `step`. */
static void write_ways(CodeWriter *w, const CodeWay *x, int n, const char *at, bool step,
                       const char *ind)
{
    Ways c = { x, n, 0, at, step };
    for (int i = 1; i < n; i++)
        if (count(x[i].in, 0, 255) > count(x[c.most].in, 0, 255)) c.most = i;
    PCREC_FIRST_ROW(way_forms, r, r->when(w, &c))->write(w, &c, ind);
}

/* ---- the bytes that stay ---- */

/* Row `way`: at most so many bytes stay, beside at least so many ways. */
#ifndef FEW_BYTES    /* docs/dev/lanes/walkerfix_evidence/variants.sh tries others */
enum { FEW_BYTES = 2, MANY_WAYS = 5 };
#endif

/* The test that a byte stays in `s`, which has ways on, written `calls` times. */
static const char *stay_test(CodeWriter *w, const CodeState *s, int calls)
{
    uint8_t leave[32] = { 0 };
    for (int i = 0; i < s->nway; i++) pcrec_code_join(leave, s->way[i].in);
    return test_of(w, s->stay, leave, calls, "subject[at]");
}

static bool stays_never(const CodeWriter *w, const CodeState *s) { (void)w; return none(s->stay); }
static bool stays_always(const CodeWriter *w, const CodeState *s) { (void)w; return !s->nway && !s->stay_writes; }
static bool stays_always_writes(const CodeWriter *w, const CodeState *s) { (void)w; return !s->nway; }
static bool stays_writes(const CodeWriter *w, const CodeState *s) { (void)w; return s->stay_writes != 0; }
/* Are the bytes that stay in `s` one of its ways, where `table` says whether it jumps
 * by the table? In a list of words whatever stays is a way, for the loop
 * in front of the jump makes two guesses of one: where the run ends, and which byte
 * ended it. Elsewhere by number:
 *
 * Few bytes stay beside many ways: the `switch` that tells the ways apart reads the
 * byte anyway, and can send it back here as one way more. A loop in front of it is a
 * test of its own at every visit, and pays only where the byte comes again and again:
 * a wide set does, one letter and its other case, in a list of words, do not. Not where
 * a way holds a byte of a class that stays (a '\n' that leaves): a `switch` is over
 * classes. The two numbers are counted, not derived, on lists of words and 80 other
 * patterns (docs/dev/lanes/walkerfix_report.md, "The few-byte row"). */
static bool stay_is_way(const CodeWriter *w, const CodeState *s, bool table)
{
    if (!table && (count(s->stay, 0, 255) > FEW_BYTES || s->nway < MANY_WAYS)) return false;
    for (int c = 0; c < w->m->ncls; c++)
        if (pcrec_code_meet(s->stay, w->m->cls[c]))
            for (int i = 0; i < s->nway; i++)
                if (pcrec_code_meet(s->way[i].in, w->m->cls[c])) return false;
    return true;
}
static bool stays_few(const CodeWriter *w, const CodeState *s) { return stay_is_way(w, s, listed(w, s)); }

/* The way of `s` back to itself, or NULL. */
static const CodeWay *way_back(const CodeWriter *w, const CodeState *s)
{
    for (int i = 0; i < s->nway; i++)
        if (s->way[i].go.to == w->now) return &s->way[i];
    return NULL;
}

/* A byte leaves the loop only to come back: the '\n' of a state that has a step of
 * its own for the text's last one. Each time it does, the end of the loop is guessed
 * wrong, about 20 cycles; before the text's last byte it can stay in the loop
 * (`write_loop_back`), which costs a few cycles a visit.
 *
 * So what decides is how often it comes back before the walk goes on to another
 * state. Where the walk cannot, the row pays at every weight of the byte that was
 * tried, from 0.01 of the bytes that stay. Where there is ONE way on, it pays if the
 * byte weighs a fifth of that way (PCREC_NEWLINE_LOOP_PERCENT, limits.def): at 0.17
 * of it one class of four still loses 12 %, at 0.22 none loses and three gain 17 to
 * 24 %. Two ways on and more were not measured, and keep the loop; so does one way on
 * where no rates tell bytes apart (`-e utf8`, flat rates). (docs/dev/lanes/walkmend_report.md, "The newline
 * share".) Without the row `^\s*$\n` takes 273 cycles in place of 96 on texts of
 * 50 bytes that match. */
static bool stays_and_back(const CodeWriter *w, const CodeState *s)
{
    const CodeWay *back = way_back(w, s), *on = NULL;
    if (!back || back->go.writes || s->writes) return false;
    for (int i = 0; i < s->nway; i++) {
        if (s->way[i].go.to < 0 || &s->way[i] == back) continue;
        if (on) return false;
        on = &s->way[i];
    }
    return !on || (rates_tell(w) &&
                   (uint64_t)mass(w, back->in) * 100 >= (uint64_t)mass(w, on->in) * PCREC_NEWLINE_LOOP_PERCENT);
}
static bool stays_any(const CodeWriter *w, const CodeState *s) { (void)w; (void)s; return true; }

/* Rows `none` and `way`. */
static void write_no_loop(CodeWriter *w, const CodeState *s) { (void)w; (void)s; }

/* Row `all`: no other byte can come. */
static void write_all(CodeWriter *w, const CodeState *s)
{
    (void)s;
    pcrec_sb_printf(w->out->b, "    at = %s;\n", w->m->end);
}

/* Row `all-writes`. */
static void write_all_writes(CodeWriter *w, const CodeState *s)
{
    StrBuf *b = w->out->b;
    pcrec_sb_printf(b, "    if (at < %s) {\n        at = %s;\n", w->m->end, w->m->end);
    write_ops(w, s->stay_writes, "        ");
    pcrec_sb_puts(b, "    }\n");
}

/* Row `loop-writes`: the list runs once, and only where a byte stayed. */
static void write_loop_writes(CodeWriter *w, const CodeState *s)
{
    StrBuf *b = w->out->b;
    const char *test = stay_test(w, s, 2);
    pcrec_sb_printf(b, "    if (at < %s && %s) {\n", w->m->end, test);
    pcrec_sb_printf(b, "        do at++; while (at < %s && %s);\n", w->m->end, test);
    write_ops(w, s->stay_writes, "        ");
    pcrec_sb_puts(b, "    }\n");
}

/* Row `loop-back`: the loop with the bytes that come back, up to the last byte but
 * one; then the last byte, which only stays if it is one of `stay`. The tests behind
 * the loop are the same as after row `loop`, and still have a way for a byte that
 * comes back: the range may end before the text does. */
static void write_loop_back(CodeWriter *w, const CodeState *s)
{
    StrBuf *b = w->out->b;
    const CodeWay *back = way_back(w, s);
    const char *end = w->m->end;
    uint8_t both[32], leave[32] = { 0 };
    memcpy(both, s->stay, sizeof both);
    pcrec_code_join(both, back->in);
    for (int i = 0; i < s->nway; i++)
        if (&s->way[i] != back) pcrec_code_join(leave, s->way[i].in);
    if (none(leave))
        pcrec_sb_printf(b, "    if (at + 1 < %s) at = %s - 1;\n", end, end);
    else
        pcrec_sb_printf(b, "    while (at + 1 < %s && %s) at++;\n", end,
                        test_of(w, both, leave, 1, "subject[at]"));
    pcrec_sb_printf(b, "    if (at < %s && %s) at++;\n", end, stay_test(w, s, 1));
}

/* Row `loop`. */
static void write_loop(CodeWriter *w, const CodeState *s)
{
    pcrec_sb_printf(w->out->b, "    while (at < %s && %s) at++;\n", w->m->end,
                    stay_test(w, s, 1));
}

typedef struct {
    const char *name;
    bool      (*when)(const CodeWriter *w, const CodeState *s);
    void      (*write)(CodeWriter *w, const CodeState *s);
    bool        way;            /* the bytes are one more of the state's ways, back to it */
} StayForm;
static const StayForm stay_forms[] = {
    { "none",        stays_never,         write_no_loop,     false },
    { "all",         stays_always,        write_all,         false },
    { "all-writes",  stays_always_writes, write_all_writes,  false },
    { "loop-writes", stays_writes,        write_loop_writes, false },
    { "way",         stays_few,           write_no_loop,     true },
    { "loop-back",   stays_and_back,      write_loop_back,   false },
    { "loop",        stays_any,           write_loop,        false },
};

/* ---- between the loop and the ways ---- */

/* Does a walk that stands at the range's end in `s` go one way, whatever follows? */
static bool one_end(const CodeState *s)
{
    return !s->nend_way && !s->has_end_nl;
}

/* Writes what a walk that stands at the range's end in `s` does: by the text's end,
 * the last newline, the byte that follows. */
static void write_end(CodeWriter *w, const CodeState *s, const char *ind)
{
    if (one_end(s)) {
        write_go(w, s->end, false, ind);
        return;
    }
    const struct { bool on; const char *cond; CodeGo go; } first[] = {
        { true, pcrec_sb_fragf(&w->m->cx->arena, "at == %s", w->m->text_end), s->end },
        { s->has_end_nl, last_newline(w), s->end_nl },
    };
    for (int i = 0; i < 2; i++) {
        if (first[i].on) write_if(w, first[i].cond, first[i].go, false, ind);
    }
    if (s->nend_way) write_ways(w, s->end_way, s->nend_way, "at", false, ind);
    else             write_go(w, s->end, false, ind);
}

/* Is the end of `s` one jump whatever stands there, which writes what `s` writes
 * before a byte: one write serves both? */
static bool end_alone(const CodeState *s)
{
    return one_end(s) && !s->has_last_nl && s->end.writes == s->writes;
}

/* The test that the walk stands at the range's end. */
static const char *at_end(const CodeWriter *w)
{
    return pcrec_sb_fragf(&w->m->cx->arena, "at == %s", w->m->end);
}

static bool end_only(const CodeState *s) { return !s->nway; }
static bool end_is_the_way(const CodeState *s)
{
    return end_alone(s) && s->nway == 1 && !s->way->go.writes && s->way->go.to < 0 &&
           s->way->go.to == s->end.to;
}
static bool end_any(const CodeState *s) { (void)s; return true; }

/* Row `only`: no byte can follow. */
static void write_end_only(CodeWriter *w, const CodeState *s)
{
    write_end(w, s, "    ");
}

/* Row `with-the-way`: the walk is over here, byte or none. */
static void write_end_with_way(CodeWriter *w, const CodeState *s)
{
    write_go(w, s->end, false, "    ");
}

/* Row `after-writes`: the write once, for the end and the byte. */
static void write_end_after(CodeWriter *w, const CodeState *s)
{
    write_ops(w, s->writes, "    ");
    write_if(w, at_end(w), (CodeGo){ s->end.to, 0 }, false, "    ");
}

/* Row `tested`: the end, the last newline, and only then what `s` writes before a
 * byte, which neither of them may see. */
static void write_end_tested(CodeWriter *w, const CodeState *s)
{
    if (one_end(s)) {
        write_if(w, at_end(w), s->end, false, "    ");
    } else {
        pcrec_sb_printf(w->out->b, "    if (%s) {\n", at_end(w));
        write_end(w, s, "        ");
        pcrec_sb_puts(w->out->b, "    }\n");
    }
    if (s->has_last_nl) write_if(w, last_newline(w), s->last_nl, true, "    ");
    write_ops(w, s->writes, "    ");
}

typedef struct {
    const char *name;
    bool      (*when)(const CodeState *s);
    void      (*write)(CodeWriter *w, const CodeState *s);
    bool        finished;       /* nothing of the state comes behind it */
} EndForm;
static const EndForm end_forms[] = {
    { "only",         end_only,       write_end_only,     true },
    { "with-the-way", end_is_the_way, write_end_with_way, true },
    { "after-writes", end_alone,      write_end_after,    false },
    { "tested",       end_any,        write_end_tested,   false },
};

/* ---- states ---- */

/* The step of state `s` as a line of steps sees it. */
static const Step *step_of(CodeWriter *w, int s)
{
    if (!w->step[s].known) ask(w, s, &w->next);
    return &w->step[s];
}

/* Writes the steps from state `s` on that no byte decides as ONE step over all of
 * their bytes, where there are two or more; false: there are not. A literal is
 * such a run, `.{9}` another. As a state each, gcc's work on the function grows
 * with the square of their number (review r418 F1).
 *
 * The run stops at a state with a choice, a loop or another end, and behind a step
 * that writes: a walk that enters the run half way, from another branch, then
 * writes no list a second time. Each state of a line that is jumped to walks the
 * rest of it, a few instructions a step: the square of the states, which the limit
 * on a machine's states bounds. */
static bool write_run(CodeWriter *w, int s)
{
    const Step *k = step_of(w, s);
    const int end = k->end;
    CodeGo last = { s, 0 };
    int n = 0;
    while (n < w->m->nstate && !last.writes && k->plain && k->end == end) {
        last = k->go;
        n++;
        k = step_of(w, last.to);
    }
    if (n < 2) return false;
    pcrec_sb_printf(w->out->b, "    if (%s - at < %d) goto %s;\n    at += %d;\n", w->m->end, n,
                    label(w, end), n);
    write_go(w, last, false, "    ");
    return true;
}

/* Writes state `n`. */
static void write_state(CodeWriter *w, int n)
{
    pcrec_sb_printf(w->out->b, "s%d:\n", n);
    const CodeState *s = ask(w, n, &w->st);
    if (write_run(w, n)) return;
    w->now = n;
    w->table = by_table(w, s);
    const StayForm *f = PCREC_FIRST_ROW(stay_forms, r, r->when(w, s));
    f->write(w, s);
    if (f->way) pcrec_code_add(w->st.way, &w->st.nway, (CodeGo){ n, 0 }, s->stay);
    const EndForm *e = PCREC_FIRST_ROW(end_forms, r, r->when(s));
    e->write(w, s);
    if (!e->finished) write_ways(w, s->way, s->nway, "at", true, "    ");
}

bool pcrec_code_next(CodeWriter *w)
{
    if (w->nwritten == w->nqueue) {
        if (w->checked)
            fprintf(stderr, "STATERECORDS %s states=%d checked=%d every=%d\n", w->m->stem,
                    w->nwritten, w->nheld, w->m->every_byte);
        return false;
    }
    write_state(w, w->queue[w->nwritten++]);
    return true;
}

/* Is the last case `c` of a start one jump into a state that is a jump by the table and
 * nothing else? It is then entered by an address: a plain `goto` makes gcc join the
 * entry's jump and the state's, at a `jmp` more for every byte that stays. */
static bool enters_by_address(CodeWriter *w, const CodeStart *c)
{
    if (c->nway != 1 || c->way->go.to < 0 || c->way->go.writes) return false;
    const CodeState *s = ask(w, c->way->go.to, &w->next);
    if (!one_end(s) || s->end.to != CODE_DONE || s->end.writes || none(s->stay)) return false;
    return listed(w, s) && stay_is_way(w, s, true);
}

/* A case is dropped where the one behind it goes the same way, both without asking
 * the byte before; from the last one back, up to the first that does not. */
void pcrec_code_start(CodeWriter *w, CodeStart *c, int n, const char *ind)
{
    if (w->checked) check_start(w, c, n);
    if (!n) {
        write_go(w, (CodeGo){ CODE_FAIL, 0 }, false, ind);
        return;
    }
    while (n > 1 && c[n - 2].nway == 1 && c[n - 1].nway == 1 &&
           same_go(c[n - 2].way->go, c[n - 1].way->go)) {
        c[n - 2] = c[n - 1];
        n--;
    }
    const char *in = pcrec_sb_fragf(&w->m->cx->arena, "%s    ", ind);
    if (!w->asked) survey(w, c, n);
    w->asked = true;
    for (int i = 0; i < n; i++) {
        if (i == n - 1 && enters_by_address(w, &c[i])) {
            const int to = c[i].way->go.to;
            pcrec_sb_printf(w->out->b, "%sgoto *(at == %s ? &&%s : &&%s);\n", ind, w->m->end,
                            label(w, CODE_DONE), label(w, to));
            w->out->tables = true;
            continue;
        }
        if (i == n - 1) {
            write_ways(w, c[i].way, c[i].nway, "at - 1", false, ind);
            continue;
        }
        const char *cond = pcrec_sb_fragf(&w->m->cx->arena, "at == %s",
                                          c[i].where == CODE_AT_ZERO ? "0" : w->m->from);
        if (c[i].nway == 1) {
            write_if(w, cond, c[i].way->go, false, ind);
            continue;
        }
        pcrec_sb_printf(w->out->b, "%sif (%s) {\n", ind, cond);
        write_ways(w, c[i].way, c[i].nway, "at - 1", false, in);
        pcrec_sb_printf(w->out->b, "%s}\n", ind);
    }
}

CodeWriter *pcrec_code_open(const CodeMachine *m, CodeOut *out)
{
    Arena *a = &m->cx->arena;
    CodeWriter *w = pcrec_arena_alloc(a, sizeof *w);
    const size_t room = (size_t)(m->ncls + 1) * sizeof(CodeWay);
    w->m = m;
    w->out = out;
    w->queue = pcrec_arena_alloc(a, (size_t)m->nstate * sizeof *w->queue);
    w->queued = pcrec_arena_alloc(a, (size_t)m->nstate);
    w->reading = pcrec_arena_alloc(a, (size_t)(m->nreading + 1) * sizeof *w->reading);
    w->said = pcrec_arena_alloc(a, (size_t)m->nreading + 1);
    w->step = pcrec_arena_alloc(a, (size_t)m->nstate * sizeof *w->step);
    w->held = pcrec_arena_alloc(a, (size_t)m->nstate);
    w->st.way = pcrec_arena_alloc(a, room);
    w->st.end_way = pcrec_arena_alloc(a, room);
    w->next.way = pcrec_arena_alloc(a, room);
    w->next.end_way = pcrec_arena_alloc(a, room);
    w->checked = pcrec_harness_lever_on(pcrec_harness_of(m->cx), LEVER_STATE_RECORDS);
    out->reading = w->reading;
    out->nreading = 0;
    out->failed = out->done = out->tables = false;
    return w;
}
