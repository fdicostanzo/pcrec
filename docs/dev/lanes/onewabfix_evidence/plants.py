"""one-line plants in src/gen/state_code.c against state_code_check alone: each clause of the record check, and the writer's
conditions no customer reaches.   plants.py TREE OUT"""
import os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
T,O=sys.argv[1:3]
SRC=open(T+'/src/gen/state_code.c').read()
P=[
('go: a state past the last','g.to < m->nstate','true'),
('go: fail has no name','m->fail != NULL','true'),
('go: done has no name','m->done != NULL','true'),
('go: a reading past the last','CODE_READ - g.to < m->nreading','true'),
('go: between done and the readings','g.to <= CODE_READ && CODE_READ','CODE_READ'),
('go: its list','    check_list(w, s, g.writes);\n',''),
('list: negative','l < 0 || l >=','l >='),
('list: past the last','l < 0 || l >= w->m->nlist','l < 0'),
('ways: go','        check_go(w, s, x[i].go);\n',''),
('ways: byte','if (meet(x[i].in, x[j].in)) refuse','if (false) refuse'),
('ways: class','if (meet(x[i].in, w->m->cls[c]) && meet(x[j].in, w->m->cls[c]))','if (false)'),
('ways: newline exception back','            for (int c = 0; c < w->m->ncls; c++)\n                if (meet(x[i].in, w->m->cls[c]) &&',"            if (n == 2 && has(x[i].in, '\\n') && count(x[i].in, 0, 255) == 1) continue;\n            for (int c = 0; c < w->m->ncls; c++)\n                if (meet(x[i].in, w->m->cls[c]) &&"),
('state: ways','    check_ways(w, s, t->way, t->nway);\n',''),
('state: end ways','    check_ways(w, s, t->end_way, t->nend_way);\n',''),
('state: stays and leaves','if (meet(t->way[i].in, t->stay)) refuse','if (false) refuse'),
('state: newline leaves','if (!nl_leaves) refuse','if (false) refuse'),
('state: any way will do for the newline',"nl_leaves |= has(t->way[i].in, '\\n')",'nl_leaves = true'),
('state: last_nl go','        check_go(w, s, t->last_nl);\n',''),
('state: end','    check_end(w, s, t->end);\n',''),
('state: end_nl','    if (t->has_end_nl) check_end(w, s, t->end_nl);\n',''),
('state: end_way to a state','    for (int i = 0; i < t->nend_way; i++) check_end(w, s, t->end_way[i].go);\n',''),
('end: go','static void check_end(const CodeWriter *w, int s, CodeGo g)\n{\n    check_go(w, s, g);\n','static void check_end(const CodeWriter *w, int s, CodeGo g)\n{\n'),
('end: to a state','if (g.to >= 0) refuse','if (false) refuse'),
('state: writes','    check_list(w, s, t->writes);\n',''),
('state: stay_writes','    check_list(w, s, t->stay_writes);\n',''),
('state: loop it has not','if (t->stay_writes && none(t->stay)) refuse','if (false) refuse'),
('start: none','    if (!n) check_go(w, start, (CodeGo){ CODE_FAIL, 0 });\n','    (void)start;\n'),
('start: no way','if (!c[i].nway) refuse','if (false) refuse'),
('start: ways','        check_ways(w, start, c[i].way, c[i].nway);\n',''),
('start: byte before the text','c[i].where == CODE_AT_ZERO && c[i].nway > 1','false'),
('start: no name','c[i].where == CODE_AT_FROM && !w->m->from','false'),
('start: behind other','c[i].where == CODE_AT_OTHER && i < n - 1','false'),
('start: first case alone','    for (int i = 0; i < n; i++) {\n        if (!c[i].nway)','    for (int i = 0; i < (n > 0); i++) {\n        if (!c[i].nway)'),
('start: unchecked','    if (w->checked) check_start(w, c, n);\n','    (void)check_start;\n'),
('only state 0','    if (w->checked) check_state(w, s, t);\n','    if (w->checked && !s) check_state(w, s, t);\n'),
('not what a line looks at','    if (w->checked) check_state(w, s, t);\n','    if (w->checked && t != &w->next) check_state(w, s, t);\n'),
('line: writes','           !t->writes && !t->end.writes','           !t->end.writes'),
('line: end.writes','           !t->writes && !t->end.writes','           !t->writes'),
('line: behind a write','&& !last.writes && k->plain','&& k->plain'),
('with-the-way: one way','end_alone(s) && s->nway == 1 &&','end_alone(s) &&'),
('with-the-way: without writes','&& !s->way->go.writes && s->way','&& s->way'),
('end: its writes','        if (first[i].go.writes)\n','        if (false)\n'),
('end: end_nl ignored','{ s->has_end_nl, last','{ false, last'),
('end: ways ignored','    if (s->nend_way) write_ways(w, s->end_way, s->nend_way, "at", false, ind);\n    else             write_go','    write_go'),
('end: text end','"at == %s", w->m->text_end), s->end','"at == %s", w->m->end), s->end'),
('last newline: text end',"                          w->m->text_end);","                          w->m->end);"),
('tested: writes first','    if (s->has_last_nl) write_if(w, last_newline(w), s->last_nl, true, "    ");\n    write_ops(w, s->writes, "    ");\n','    write_ops(w, s->writes, "    ");\n    if (s->has_last_nl) write_if(w, last_newline(w), s->last_nl, true, "    ");\n'),
('alone: equal writes',' && s->end.writes == s->writes;',';'),
('alone: last_nl','!s->has_end_nl && !s->has_last_nl &&','!s->has_end_nl &&'),
]
def one(k):
    name,a,b=P[k]; d='%s/p%d'%(O,k); os.makedirs(d,exist_ok=True)
    if SRC.count(a)!=1: return name,'ANCHOR %d'%SRC.count(a)
    open(d+'/state_code.c','w').write(SRC.replace(a,b))
    r=subprocess.run(['gcc','-std=gnu11','-O1','-w','-I'+T+'/src','-I'+T+'/lib','-o',d+'/scc',T+'/tests/core/state_code_check.c',d+'/state_code.c','-Wl,--allow-multiple-definition',T+'/build/libpcrec.a','-lm'],capture_output=True,text=True)
    if r.returncode: return name,'BUILD '+r.stderr[:300]
    try: r=subprocess.run(['python3','-I',T+'/tests/core/state_code_check.py',d+'/scc',d],capture_output=True,text=True,timeout=300)
    except subprocess.TimeoutExpired: return name,'TIMEOUT'
    f=[x[:150] for x in (r.stdout+r.stderr).splitlines() if x.startswith('FAIL')]
    return name,'red %d: %s'%(len(f),f[0][18:]) if f else 'GREEN rc=%d'%r.returncode
with ThreadPoolExecutor(3) as X:
    for n,v in X.map(one,range(len(P))): print('%-40s %s'%(n,v),flush=True)
