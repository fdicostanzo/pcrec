import os,subprocess,json
C='/var/tmp/pcrec-pcrec/scratch/crit-tagt2/checks';S='/var/tmp/pcrec-pcrec/scratch/crit-tagt2/subject'
f={}
def rd(p):
    if p not in f:f[p]=open(S+'/'+p).read()
    return f[p]
T={}
def m(n,p,old,new,why):
    t=rd(p);assert t.count(old)==1,(n,p,old,t.count(old));f[p]=t.replace(old,new.replace('@','(pcrec_mut()==%d)'%n));T[n]=why
E='src/gen/emit_finish.c';D='src/gen/emit_dfa.c';B='src/gen/emit_comb.c';P='src/gen/emit_compound.c';N='src/gen/entries.c';K='src/core/compile.c';L='src/opt/select_engine.c';G='src/opt/mark_regs.c';F='src/opt/mark_finish.c'
t=rd('src/core/internal.h')
f['src/core/internal.h']=t.replace('#include "pcrec.h"\n','#include <stdlib.h>\n#include "pcrec.h"\nstatic inline int pcrec_mut(void) { static int v = -1; if (v < 0) { const char *e = getenv("PCREC_MUT"); v = e ? atoi(e) : 0; } return v; }\n',1)
m(1,E,'if (n && !memchr(no, 1, iv[0].lo))','if (n && (@ || !memchr(no, 1, iv[0].lo)))','intervals: the first always runs down to byte 0')
m(2,E,'if (n && !memchr(no + iv[n - 1].hi, 1, 256 - iv[n - 1].hi))','if (n && (@ || !memchr(no + iv[n - 1].hi, 1, 256 - iv[n - 1].hi)))','intervals: the last always runs up to byte 255')
m(3,E,'pcrec_sb_puts(&s, "!(");','pcrec_sb_puts(&s, @ ? "(" : "!(");','the compare of the rest is not negated')
m(4,E,'v[b] = yes[b];','v[b] = @ ? !no[b] : yes[b];','table: free bytes answer yes (harmless)')
m(5,E,'v[b] = w->d->clsmap[b];','v[b] = @ && b >= 128 ? 0 : w->d->clsmap[b];','class table: bytes from 128 on are class 0')
m(6,E,'if (w->used[r->op[i]]) return true;','if (@ || w->used[r->op[i]]) return true;','a list that writes no read register counts as writing (size)')
m(7,E,'if (w->used[r->op[i]]) return true;' if 0 else '    return false;\n}\n\n/* `base` plus','    return false;\n}\n\n/* `base` plus','x')
del T[7]
m(8,E,'"%s %c %d", base, k < 0 ?','"%s %c %d", base, (k < 0) != @ ?','plus: sign of the constant swapped')
m(9,E,'plus(w, reg(w, o[2]), o[3])','plus(w, reg(w, o[2]), @ ? 0 : o[3])','copy: its constant lost')
m(10,E,'plus(w, "at", o[3])','plus(w, "at", @ ? 0 : o[3])','position: its constant lost')
m(11,E,'plus(w, "match_start", o[3])','plus(w, "match_start", @ ? 0 : o[3])','start: its constant lost')
m(12,E,'"%d", o[3]);\n        pcrec_sb_printf(w->b, "%sr%d','"%d", @ ? 0 : o[3]);\n        pcrec_sb_printf(w->b, "%sr%d','unset written as 0')
m(13,E,'pcrec_sb_puts(&b, "lost:\\n    __builtin_trap();\\n")','pcrec_sb_puts(&b, @ ? "lost:\\n    return;\\n" : "lost:\\n    __builtin_trap();\\n")','the trap is a plain return')
m(14,E,'m[i].to != to || m[i].list != list','m[i].to != to || (!@ && m[i].list != list)','moves joined without comparing the list')
m(15,E,'m[i].to != to || (!','(!(pcrec_mut()==15) && m[i].to != to) || (!','moves joined without comparing the state')
m(16,E,'step ? "++" : "");','step && !@ ? "++" : "");','switch: the byte is not stepped over')
m(17,E,'if (step) pcrec_sb_printf(w->b, "%sat++;\\n", in);','if (step && !@) pcrec_sb_printf(w->b, "%sat++;\\n", in);','two moves: the tested one does not step')
m(18,E,'if (step) pcrec_sb_printf(w->b, "%sat++;\\n", ind);','if (step && !@) pcrec_sb_printf(w->b, "%sat++;\\n", ind);','the untested move does not step')
m(19,E,'c < d->ncls + 2; c++) {\n        if (read[c] < 0) continue;','c < d->ncls + (@ ? 0 : pcrec_mut()==20 ? 1 : 2); c++) {\n        if (read[c] < 0) continue;','one end reading: only the bytes looked at');T[20]="one end reading: the text's end not looked at"
m(21,E,'c == nl && read[c] < 0 ? last : read[c]','!@ && c == nl && read[c] < 0 ? last : read[c]','end: a newline that only the last one can be has no move')

m(22,E,'"%sif (at + 1 == subject_length && subject[at] == \'\\\\n\') goto %s;\\n"','@ ? "%sif (at + 1 == subject_length) goto %s;\\n" : pcrec_mut()==23 ? "%sif (subject[at] == \'\\\\n\') goto %s;\\n" : "%sif (at + 1 == subject_length && subject[at] == \'\\\\n\') goto %s;\\n"','end before the last byte read as before the last newline');T[23]='end before any newline read as before the last one'
m(24,E,'pcrec_sb_puts(w->b, "    if (at + 1 == subject_length && subject[at] == \'\\\\n\') {\\n"\n                             "        at++;\\n");','pcrec_sb_puts(w->b, @ ? "    if (at + 1 == subject_length) {\\n        at++;\\n" : pcrec_mut()==25 ? "    if (subject[at] == \'\\\\n\') {\\n        at++;\\n" : "    if (at + 1 == subject_length && subject[at] == \'\\\\n\') {\\n"\n                             "        at++;\\n");','the step over the last byte taken as over the last newline');T[25]='the step over any newline taken as over the last one'
m(26,E,'pcrec_dfa_step_op(t, d->ncls) != pcrec_dfa_step_op(t, nl)','(!@ && pcrec_dfa_step_op(t, d->ncls) != pcrec_dfa_step_op(t, nl))','own newline step: lists not compared')
m(27,E,'(t->tr[d->ncls] != t->tr[nl] ||','((!@ && t->tr[d->ncls] != t->tr[nl]) ||','own newline step: targets not compared')
m(28,E,'const int from = c == nl && t->tr[c] < 0 ? d->ncls : c;','const int from = !@ && c == nl && t->tr[c] < 0 ? d->ncls : c;','a newline only the last one may be: no step')
m(29,E,'    if (r->settled[s] >= 0) {\n        pcrec_sb_printf','    if (r->settled[s] >= 0 && !@) {\n        pcrec_sb_printf','no early end')
m(30,E,'        if (r->settled[q[i]] >= 0) {','        if (r->settled[q[i]] >= 0 && pcrec_mut()!=29 && !@) {','registers after an early end are kept (size)')
m(31,E,'c < d->ncls + 2; c++)\n            if (t->read[c] >= 0) READS','c < d->ncls + (@ ? 0 : pcrec_mut()==32 ? 1 : 2); c++)\n            if (t->read[c] >= 0) READS','used: only the readings at a byte');T[32]="used: the reading at the text's end not looked at"
m(33,E,'        for (int c = 0; c < ncell; c++)\n            if (t->tr[c] >= 0) {','        for (int c = 0; c < (@ ? d->ncls : ncell); c++)\n            if (t->tr[c] >= 0) {','used: the last newline step not looked at')
m(34,E,'for (int f = first; f <= last; f++)','for (int f = @ ? last : first; f <= (pcrec_mut()==35 ? first : last); f++)','used: only the retry starts');T[35]='used: only the ordinary starts'
m(36,E,'*first = cx->job->comp_shell ? 1 : 0;','*first = cx->job->comp_shell && !@ ? 1 : 0;','a compound writes the ordinary start too (size)')
m(37,E,'add_move(w, m, &n, start[k], op[k], c);','add_move(w, m, &n, start[k], @ ? op[0] : op[k], c);','start: every start takes the list of offset 0')
m(38,E,'m[0].to == none.to && m[0].list == none.list','(@ || m[0].to == none.to) && (pcrec_mut()==39 || m[0].list == none.list)','start at 0: the state not compared');T[39]='start at 0: the list not compared'
m(40,E,'else if (start[0] < 0) pcrec_sb_printf','else if (start[0] < 0 && !@) pcrec_sb_printf','a family with no start falls into the next code')
m(41,E,'plus(w, "match_start", c[PCREC_MV_K])','plus(w, "match_start", @ ? 0 : c[PCREC_MV_K])','reading: constant from the start lost')
m(42,E,'plus(w, reg(w, c[PCREC_MV_SRC]), c[PCREC_MV_K])','plus(w, reg(w, c[PCREC_MV_SRC]), @ ? 0 : c[PCREC_MV_K])','reading: constant of a register lost')
m(43,E,'pcrec_attr_text(PCREC_ATTR_NOINLINE)','@ ? "" : pcrec_attr_text(PCREC_ATTR_NOINLINE)','the finish may be inlined')
m(44,E,'ind, 2 * f->nmoving, ind,','ind, 2 * f->nmoving - @, ind,','moved[] one element short')
m(45,E,'if (nl >= 0 && last >= 0 && read[nl] >= 0 && last != read[nl])','if (nl >= 0 && last >= 0 && (@ || read[nl] >= 0) && last != read[nl])','end: a needless last-newline test')
m(46,E,'const char *test = n ? test_of(w, stay, leave, ops ? 2 : 1,','const char *test = n ? test_of(w, stay, leave, @ ? 1 : ops ? 2 : 1,','loop test priced as one use')
m(47,E,'reading_label(w, read[d->ncls + 1])','reading_label(w, @ && read[d->ncls + 1] < 0 ? one : read[d->ncls + 1])',"no match can end at the text's end: a reading instead of the trap")
m(48,E,'if (r->loop[s] >= 0 && in[c]) {','if (r->loop[s] >= 0 && in[c] && !@) {','no collapsed loop')
m(49,E,'if (one < 0) one = read[c];\n        same &= read[c] == one;','if (one < 0) one = read[c];\n        same &= read[c] == one || @;','one end reading whatever stands at E')
m(50,D,'"    if (found == 1 && capture_spans) {\\n"','(@ ? "    if (capture_spans) {\\n" : "    if (found == 1 && capture_spans) {\\n")','x') if 0 else None
m(50,D,'                       "    if (found == 1 && capture_spans) {\\n",','                       "    if (%s) {\\n",','x')
m(51,D,'"    int found = %s__span(subject, subject_length, search_from, capture_spans%s);\\n"','"    int found = %s__span(subject, subject_length, search_from, capture_spans%s);\\n"','x')
f[D]=f[D].replace('cx->opt->prefix, pcrec_vars_arg_text(cx));\n    emit_group_fill(','cx->opt->prefix, pcrec_vars_arg_text(cx), pcrec_mut()==50 ? "capture_spans" : pcrec_mut()==51 ? "found == 1" : "found == 1 && capture_spans");\n    emit_group_fill(',1)
T[50]='groups looked for where there is no match';T[51]='a NULL array is not tested'
m(52,D,'(ent == PCREC_ENTRY_SPAN || !cx->job->finish)','(@ || ent == PCREC_ENTRY_SPAN || !cx->job->finish)','__find too is kept out of line')
m(53,D,'.match_own = shell || cx->job->finish ||','.match_own = shell || (cx->job->finish && !@) ||','match-here: the shape does not know it has a body of its own')
m(54,D,'.moving = !shell && cx->job->finish,','.moving = !shell && cx->job->finish && !@,','the shape does not know that groups move')
m(55,D,'.match_span = !shell && cx->job->finish &&','.match_span = !shell && !@ && cx->job->finish &&','the shape does not know match-here calls __span')
m(56,D,'.ret = "(ptrdiff_t)(last_accept_position - search_from)", .ind = "    ",\n        .subject = "subject", .length = "subject_length"','.ret = "(ptrdiff_t)(last_accept_position - search_from)", .ind = "    ",\n        .subject = "subject", .length = @ ? "last_accept_position" : "subject_length"',"the retry's finish told that the text ends at the match's end")
m(57,B,'.subject = "ctx->subject", .length = "ctx->len"','.subject = "ctx->subject", .length = @ ? "(ctx->pos + rx_len)" : "ctx->len"',"match-here's finish told that the text ends at the match's end")
m(58,D,'.end = pcrec_span_slot(cx, "capture_spans", 0, true),\n        .subject = "subject", .length = "subject_length"','.end = pcrec_span_slot(cx, "capture_spans", 0, true),\n        .subject = "subject", .length = @ ? "capture_spans[0][1]" : "subject_length"',"the search's finish told that the text ends at the match's end")
m(59,B,'if (cx->job->finish) emit_span_match_def(cx, c);','if (cx->job->finish && !@) emit_span_match_def(cx, c);','match-here looks for groups it does not report')
m(60,B,'if (cx->job->finish) emit_anchored_match_caps_def(cx, c);','if (cx->job->finish && !@) emit_anchored_match_caps_def(cx, c);','match_caps by the search form')
T[61]="match-here: an error code of the search returned as 'no match'"
rd(B);i=f[B].index('static void emit_span_match_def');h,t2=f[B][:i],f[B][i:]
a='        "    if (found < 0) return (ptrdiff_t)found;\\n"\n';b='- capture_spans[0][0];\\n"\n        "}\\n", cx->opt->prefix);'
assert a in t2 and b in t2;t2=t2.replace(a,'        "%s"\n',1).replace(b,b[:-2]+', pcrec_mut()==61 ? "" : "    if (found < 0) return (ptrdiff_t)found;\\n");',1);f[B]=h+t2
i=f[B].index('static void emit_span_match_def');h,t2=f[B][:i],f[B][i:]
o='    pcrec_emit_startpos_guard(cx, c, "    ", "ctx->pos", "ctx->subject", "ctx->len", true);\n';assert o in t2
f[B]=h+t2.replace(o,'    if (pcrec_mut()!=62)\n    '+o,1);T[62]='match-here: a start inside a character is not refused'
m(63,P,'sh->facts[0].moving && !caps ? "_span"','sh->facts[0].moving && (@ || !caps) ? "_span"','a compound match_caps asks for the match alone')
m(64,K,'pf->moving = cx.job->finish && !cx.job->comp_shell;','pf->moving = cx.job->finish && (@ || !cx.job->comp_shell);','facts of a compound with a finish of its own')
m(65,K,'return cx->job->fit.caps_verdict == CAPV_MOVING; }','return !@ && cx->job->fit.caps_verdict == CAPV_MOVING; }','--emit-ir: no row for moving groups')
m(66,F,' ||\n        pcrec_fact_never_matches(cx) == PF_NEVER_MACHINE)',' ||\n        (!@ && pcrec_fact_never_matches(cx) == PF_NEVER_MACHINE))','a finish is built for a pattern no text matches')
m(67,F,'    else if (pcrec_is_part(cx))','    else if (pcrec_is_part(cx) && !@)','a part whose finish is declined refuses the pattern')
m(68,L,'          !cx->span && (others & ENGM_VM)))) {','          (@ || !cx->span) && (pcrec_mut()==69 || (others & ENGM_VM))))) {','an & with moving groups goes to the DFA');T[69]='a character-stepped pattern with moving groups goes to the DFA'
m(70,L,'no ? no : PCREC_FIN_NO_SEARCH','no && !@ ? no : PCREC_FIN_NO_SEARCH','every refusal says the search is over a limit')
m(71,L,'if (!pcrec_capv_tracked(caps)) return NULL;','if (@ ? caps != CAPV_LIVE : !pcrec_capv_tracked(caps)) return NULL;','& refusal: MOVING is not a reason')
m(72,L,'if (!node_why && pcrec_capv_tracked(caps_verdict))\n            pcrec_ctx_fail','if (!node_why && (@ ? caps_verdict == CAPV_LIVE : pcrec_capv_tracked(caps_verdict)))\n            pcrec_ctx_fail','character-stepped refusal: MOVING is not a reason')
m(73,N,'static const PartRef pr_dfa_span[] = {\n    { PCREC_ENTRY_MATCH,       sh_tie, ','static bool sh_tie73(const PcrecEntryShape *s) { return sh_tie(s) && pcrec_mut()!=73; }\nstatic const PartRef pr_dfa_span[] = {\n    { PCREC_ENTRY_MATCH,       sh_tie73, ','__span: its call of match-here not named')
m(74,N,'return s->search_match && !s->moving; }','return s->search_match && (@ || !s->moving); }','the search named as calling match-here itself')
m(75,N,'static bool sh_match_span(const PcrecEntryShape *s) { return s->match_span; }','static bool sh_match_span(const PcrecEntryShape *s) { return s->match_span && !@; }','match-here: its call of __span not named')
m(76,N,'return s->moving && !s->find; }','return s->moving && (@ || !s->find); }','the wrapper named as calling __span')
m(77,G,'        while (used[c] == x) c++;','        if (@) c = g->r->nreg; else while (used[c] == x) c++;','a register of its own for every set')
m(78,G,'            charge(g, t->nnode);\n            for (int k = 0; k < t->nnode; k++) {\n                const int c = nd','            if (!@) charge(g, t->nnode);\n            for (int k = 0; k < t->nnode; k++) {\n                const int c = nd','colouring charges nothing')
m(79,G,'if (c >= 0) used[c] = x;','if (c >= 0 && !(@ && y != x)) used[c] = x;',"colouring looks at one state's sets only")
m(80,E,'if (r->val[j_] == PCREC_MV_REG)','if (!(@) && r->val[j_] == PCREC_MV_REG)','no register counts as read (control: must be red)')
m(81,E,'if (most' if 0 else 'if (m[i].nbyte > m[most].nbyte) most = i;','if ((m[i].nbyte > m[most].nbyte) != @) most = i;','the move fewest bytes take goes untested (size)')
os.makedirs(C+'/a',exist_ok=True)
import difflib
out=''
for p in f:
    o=open(S+'/'+p).read()
    if o!=f[p]:out+=''.join(difflib.unified_diff(o.splitlines(1),f[p].splitlines(1),'a/'+p,'b/'+p))
T={k:v for k,v in T.items() if v!='x'}
open(C+'/mut.patch','w').write(out);json.dump(T,open(C+'/mut.json','w'),indent=0);print(len(T))
