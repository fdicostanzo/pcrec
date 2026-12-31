import json
S='/var/tmp/pcrec-pcrec/scratch/crit-onewab-code/borrow.9113eeb3/'
E=[]
def e(f,b,a,c=1):
    n=open(S+f).read().count(b); assert n==c,(b,n); E.append([f,c,b,a])
XF='''#include <stdlib.h>
#include <string.h>
#include <stdio.h>
static __attribute__((unused)) bool X(int n)
{
    static const char *v; static bool read;
    if (!read) v = getenv("CHK"), read = true;
    char k[16]; snprintf(k, sizeof k, ",%d,", n);
    return v && strstr(v, k);
}
'''
F='src/gen/state_code.c'; G='src/opt/scanedge.c'; M='src/opt/mark_regs.c'; N='src/gen/emit_finish.c'
e(F,'struct CodeWriter {\n',XF+'\nstruct CodeWriter {\n')
e(F,'    if (w->checked) check_state(w, s, t);','    if (w->checked && !(X(201) && s) && !(X(202) && t != &w->st)) check_state(w, s, t);')
e(F,'"at + 1 == %s && subject[at] == \'\\\\n\'",\n                          w->m->text_end);','"at + 1 == %s && subject[at] == \'\\\\n\'",\n                          X(208) ? w->m->end : w->m->text_end);')
e(F,'"at == %s", w->m->text_end), s->end }','"at == %s", X(209) ? w->m->end : w->m->text_end), s->end }')
e(F,'"    if (at == %s) {\\n", w->m->end);','"    if (at == %s) {\\n", X(210) ? w->m->text_end : w->m->end);')
e(F,'    else             write_go(w, s->end, false, ind);','    else             write_go(w, X(206) ? s->end_nl : s->end, false, ind);')
e(F,'    if (s->has_last_nl) write_if(w, last_newline(w), s->last_nl, true, "    ");\n    write_ops(w, s->writes, "    ");','    if (X(211)) write_ops(w, s->writes, "    ");\n    if (s->has_last_nl) write_if(w, last_newline(w), s->last_nl, !X(212), "    ");\n    if (!X(211)) write_ops(w, s->writes, "    ");')
e(F,'    pcrec_sb_printf(b, "    if (at < %s) {\\n        at = %s;\\n", w->m->end, w->m->end);\n','    pcrec_sb_printf(b, "    if (at < %s) {\\n        at = %s;\\n", w->m->end, X(213) ? w->m->text_end : w->m->end);\n')
e(G,'t >= d->n || pcrec_dfa_stays(d, p, cls)) continue;','t >= d->n || (!X(221) && pcrec_dfa_stays(d, p, cls))) continue;')
e(G,'                pcrec_dfa_stays(d, s, cls) || indeg','                (!X(222) && pcrec_dfa_stays(d, s, cls)) || indeg')
e(G,'        if (pcrec_dfa_stays(d, s, cls)) {','        if (!X(223) && pcrec_dfa_stays(d, s, cls)) {')
src=open(S+G).read(); k=src.index('static '); 
line=src[k:src.index('\n',k)+1]
if src.count(line)==1: e(G,line,XF+line)
else: raise SystemExit('anchor '+line)
e(M,'/* Does state `s` stay on class `c` by list `l`?',XF+'/* Does state `s` stay on class `c` by list `l`?')
e(M,'           (!o->has_nl || c != o->nlcls || pcrec_dfa_stays_same(d, s, d->ncls, l));','           (X(225) || !o->has_nl || c != o->nlcls || (X(226) ? pcrec_dfa_stays(d, s, d->ncls) : pcrec_dfa_stays_same(d, s, d->ncls, l)));')
json.dump(E,open('/var/tmp/pcrec-pcrec/scratch/crit-onewab-code/check/multi2.json','w'))
