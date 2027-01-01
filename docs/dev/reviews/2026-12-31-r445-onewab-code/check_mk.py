import json
S='/var/tmp/pcrec-pcrec/scratch/crit-onewab-code/borrow.9113eeb3/'
F='src/gen/state_code.c'
src=open(S+F).read()
E=[]
def e(b,a,c=1):
    assert src.count(b)==c,(b,src.count(b)); E.append([F,c,b,a])
e('struct CodeWriter {\n','''#include <stdlib.h>
/* PLANT: X(n): is mutant n on (CHK=",n,m,")? */
static bool X(int n)
{
    static const char *v; static bool read;
    if (!read) v = getenv("CHK"), read = true;
    char k[16]; snprintf(k, sizeof k, ",%d,", n);
    return v && strstr(v, k);
}

struct CodeWriter {
''')
# check_go
e('g.to < m->nstate\n','(X(1) || g.to < m->nstate)\n')
e('? m->fail != NULL','? (X(2) || m->fail != NULL)')
e('? m->done != NULL','? (X(3) || m->done != NULL)')
e('g.to <= CODE_READ && CODE_READ - g.to < m->nreading;','(X(5) || g.to <= CODE_READ) && (X(4) || CODE_READ - g.to < m->nreading);')
e('    check_list(w, s, g.writes);','    if (!X(6)) check_list(w, s, g.writes);')
e('if (l < 0 || l >= w->m->nlist)','if ((!X(7) && l < 0) || (!X(8) && l >= w->m->nlist))')
# check_ways
e('        check_go(w, s, x[i].go);','        if (!X(14)) check_go(w, s, x[i].go);')
e('if (meet(x[i].in, x[j].in)) refuse','if (!X(9) && meet(x[i].in, x[j].in)) refuse')
e("if (n == 2 && has(x[i].in, '\\n') && count(x[i].in, 0, 255) == 1) continue;","if (X(10) || ((X(11) || n == 2) && (X(12) || has(x[i].in, '\\n')) && (X(13) || count(x[i].in, 0, 255) == 1))) continue;")
e('    check_ways(w, s, t->way, t->nway);','    if (!X(15)) check_ways(w, s, t->way, t->nway);')
e('    check_ways(w, s, t->end_way, t->nend_way);','    if (!X(16)) check_ways(w, s, t->end_way, t->nend_way);')
e('if (meet(t->way[i].in, t->stay))','if (!X(17) && meet(t->way[i].in, t->stay))')
e('    check_go(w, s, t->end);','    if (!X(18)) check_go(w, s, t->end);')
e('if (t->has_end_nl) check_go','if (!X(19) && t->has_end_nl) check_go')
e('if (t->has_last_nl) check_go','if (!X(20) && t->has_last_nl) check_go')
e('    check_list(w, s, t->writes);','    if (!X(21)) check_list(w, s, t->writes);')
e('    check_list(w, s, t->stay_writes);','    if (!X(22)) check_list(w, s, t->stay_writes);')
e('if (t->stay_writes && none(t->stay))','if (!X(23) && t->stay_writes && none(t->stay))')
e('(t->has_last_nl || t->writes))','((!X(24) && t->has_last_nl) || (!X(25) && t->writes)))')
# stay forms
e('{ return none(s->stay); }','{ return !X(30) && none(s->stay); }')
e('{ return !s->nway && !s->stay_writes; }','{ return (X(33) || !s->nway) && (X(32) || !s->stay_writes) && !X(31); }')
e('static bool stays_always_writes(const CodeState *s) { return !s->nway; }','static bool stays_always_writes(const CodeState *s) { return !X(34) && (X(36) || !s->nway); }')
e('{ return s->stay_writes != 0; }','{ return !X(35) && s->stay_writes != 0; }')
# end forms
e('return !s->nend_way && !s->has_end_nl && !s->has_last_nl && s->end.writes == s->writes;','return (X(40) || !s->nend_way) && (X(41) || !s->has_end_nl) && (X(42) || !s->has_last_nl) && (X(43) || s->end.writes == s->writes);')
e('static bool end_only(const CodeState *s) { return !s->nway; }','static bool end_only(const CodeState *s) { return !X(44) && !s->nway; }')
e('return end_alone(s) && s->nway == 1 && !s->way->go.writes && s->way->go.to < 0 &&\n           s->way->go.to == s->end.to;','return !X(38) && (X(45) || end_alone(s)) && (X(46) || s->nway == 1) && (X(47) || !s->way->go.writes) && (X(48) || s->way->go.to < 0) &&\n           (X(49) || s->way->go.to == s->end.to);')
e('{ "after-writes", end_alone, ','{ "after-writes", end_alone_x, ')
e('static bool end_any(','static bool end_alone_x(const CodeState *s) { return !X(39) && end_alone(s); }\nstatic bool end_any(')
# write_end
e('if (!s->nend_way && !s->has_end_nl) {','if ((X(50) || !s->nend_way) && (X(51) || !s->has_end_nl)) {')
e('{ s->has_end_nl, last_newline(w)','{ s->has_end_nl && !X(52), last_newline(w)')
e('if (first[i].go.writes)','if (!X(53) && first[i].go.writes)')
# ways
e('{ return c->n == 1; }','{ return !X(60) && c->n == 1; }')
e('{ return c->n == 2; }','{ return !X(61) && c->n == 2; }')
e('if (step && (g.to >= 0 || g.writes))','if (step && ((!X(64) && g.to >= 0) || (!X(63) && g.writes) || X(65)))')
# plain
e('return t->nway == 1 && t->way->go.to >= 0 && t->way->go.to != s && none(t->stay) &&','return (X(70) ? t->nway >= 1 : t->nway == 1) && (X(71) || t->way->go.to >= 0) && (X(72) || t->way->go.to != s) && (X(73) || none(t->stay)) &&')
e('!t->writes && !t->end.writes && !t->nend_way && !t->has_end_nl &&','(X(74) || !t->writes) && (X(75) || !t->end.writes) && (X(76) || !t->nend_way) && (X(77) || !t->has_end_nl) &&')
e('(!t->has_last_nl || same_go(t->last_nl, t->way->go))','(X(78) || !t->has_last_nl || (X(79) ? t->last_nl.to == t->way->go.to : !X(37) && same_go(t->last_nl, t->way->go)))')
e('while (n < w->m->nstate && !last.writes &&','while ((X(80) || n < w->m->nstate) && (X(81) || !last.writes) &&')
e('(!n || t->end.to == end)','(!n || X(82) || t->end.to == end)')
e('if (n < 2) return false;','if (n < (X(83) ? 1 : X(84) ? 3 : 2)) return false;')
# start
e('    if (!n) {\n','    if (!n && !X(90)) {\n')
e('c[n - 2].nway == 1 && c[n - 1].nway == 1 &&','(X(92) || c[n - 2].nway == 1) && (X(93) || c[n - 1].nway == 1) &&')
e('same_go(c[n - 2].way->go, c[n - 1].way->go)','(X(95) ? c[n - 2].way->go.writes == c[n - 1].way->go.writes : X(94) ? c[n - 2].way->go.to == c[n - 1].way->go.to : same_go(c[n - 2].way->go, c[n - 1].way->go))')
e('        n--;\n','        n--;\n        if (X(96)) break;\n')
e('c[i].where == CODE_AT_ZERO ? "0"','(X(97) || c[i].where == CODE_AT_ZERO) ? "0"')
e('        c[n - 2] = c[n - 1];\n','        if (!X(98)) c[n - 2] = c[n - 1];\n')
# intervals, adds
e('if (n && !count(no, 0, iv[0].lo))','if (n && (X(100) || !count(no, 0, iv[0].lo)))')
e('if (n && !count(no, iv[n - 1].hi, 255))','if (n && (X(101) || !count(no, iv[n - 1].hi, 255)))')
e('return a.to == b.to && a.writes == b.writes;','return a.to == b.to && (X(103) || a.writes == b.writes);')
json.dump(E,open('/var/tmp/pcrec-pcrec/scratch/crit-onewab-code/check/multi.json','w'))
