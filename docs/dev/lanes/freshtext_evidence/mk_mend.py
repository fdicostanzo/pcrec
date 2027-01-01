"""freshtext: writes wordcause's mend as a patch of src/gen/state_code.c (a TRIAL: applied in a borrowed tree only).   mk_mend.py STATE_CODE_C OUT_C
Row `table` of way_forms[], the weighed condition of stay_forms[]'s row `way`, the entry by an address. Where the condition has no answer (no byte rates) or is not met, today's text."""
import sys
t = open(sys.argv[1]).read()
def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
sub('#include "gen/state_code.h"\n', '#include "gen/state_code.h"\n#include "core/findings.h"\n')
sub('    int                nheld;       /*   how many */\n', '    int                nheld;       /*   how many */\n    bool               table;       /* the ways of the state being written are `spread` */\n')
sub('''/* Row `one`: no test. */
''', '''/* THE WEIGHED CONDITION (trial, wordcause_report.md "What would mend it"). Has `s` five ways or more on which the walk goes on, none of which
 * writes, and does no single one of them, the bytes that stay included, take more than 0.9 of the bytes the walk goes on with, by the byte rates of this compile? No rates: no. */
static bool spread(const CodeWriter *w, const CodeState *s)
{
    PcrecFindOffer o;
    pcrec_find_offer(w->m->cx, PCREC_FQ_BYTE_RATE, &o);
    const uint32_t *rate = o.payload;
    if (!rate || s->stay_writes) return false;
    unsigned long long all = 0, most = 0;
    int on = 0;
    for (int i = -1; i < s->nway; i++) {
        if (i >= 0 && s->way[i].go.writes) return false;
        if (i >= 0 && s->way[i].go.to < 0) continue;
        const unsigned long long m = pcrec_find_pos_mass(rate, i < 0 ? s->stay : s->way[i].in);
        on += i >= 0;
        all += m;
        if (m > most) most = m;
    }
    return on >= 5 && most * 10 <= all * 9;
}

/* Row `table`: a table of label addresses by the byte's class. */
static bool in_table(const CodeWriter *w, const Ways *c) { return c->step && w->table; }
static void write_table(CodeWriter *w, const Ways *c, const char *ind)
{
    StrBuf *b = w->out->b;
    pcrec_sb_printf(b, "%s{\\n%s    static const void *const to[%d] = { ", ind, ind, w->m->ncls);
    for (int k = 0; k < w->m->ncls; k++) {
        int i = 0;
        while (i < c->n && !pcrec_code_meet(c->x[i].in, w->m->cls[k])) i++;
        pcrec_sb_printf(b, "%s&&%s", k ? ", " : "", label(w, c->x[i < c->n ? i : c->most].go.to));
    }
    pcrec_sb_printf(b, " };\\n%s    goto *to[%s[subject[%s++]]];\\n%s}\\n", ind, class_table(w), c->at, ind);
}

/* Row `one`: no test. */
''')
sub('    PCREC_FIRST_ROW(way_forms, r, r->when(&c))->write(w, &c, ind);', '    if (in_table(w, &c)) { write_table(w, &c, ind); return; }       /* the trial\'s row, before `switch` */\n    PCREC_FIRST_ROW(way_forms, r, r->when(&c))->write(w, &c, ind);')
sub('    if (count(s->stay, 0, 255) > FEW_BYTES || s->nway < MANY_WAYS) return false;\n', '    if (!w->table && (count(s->stay, 0, 255) > FEW_BYTES || s->nway < MANY_WAYS)) return false;\n')
sub('    if (write_run(w, n)) return;\n', '    if (write_run(w, n)) return;\n    w->table = spread(w, s);\n')
sub('    for (int i = 0; i < n; i++) {\n        if (i == n - 1) {\n', '''    for (int i = 0; i < n; i++) {
        if (i == n - 1 && c[i].nway == 1 && c[i].way->go.to >= 0 && !c[i].way->go.writes) {       /* the entry by an address: gcc then does not make the entry's jump and the first state's one */
            const CodeState *s = ask(w, c[i].way->go.to, &w->next);
            if (spread(w, s) && one_end(s) && s->end.to == CODE_DONE && !s->end.writes && !none(s->stay)) {
                w->table = true;
                const bool loops = !stays_few(w, s);
                w->table = false;
                if (!loops) {
                    const char *done = label(w, CODE_DONE);
                    pcrec_sb_printf(w->out->b, "%sgoto *(at == %s ? &&%s : &&%s);\\n", ind, w->m->end, done, label(w, c[i].way->go.to));
                    continue;
                }
            }
        }
        if (i == n - 1) {
''')
open(sys.argv[2], 'w').write(t)
