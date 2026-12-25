#!/usr/bin/env python3
"""joinplan2: ties every row of the real cand_rows[] to its answers, then forgets some, to see whether the build stops.
Works on a borrowed copy of lane/k262 (4debcc6e8): python3 -B realtable.py COPY OUTDIR. Writes the edited file, then for each plant a
variant, compiled with the Makefile's own flags (so warnings do NOT stop it, as in a plain make). The table is unchanged in meaning: the compiler built from it must write the
same C (compare.sh). Nothing here is the build: names and texts are placeholders."""
import re,subprocess,sys,os
T,OUT=sys.argv[1:3];F=T+'/src/gen/emit_dfa.c'
ORIG=OUT+'/emit_dfa.orig.c'
if not os.path.exists(ORIG):open(ORIG,'w').write(open(F).read())
s=open(ORIG).read()
def sub(a,b,n=1,t=None):
    global s
    c=s.count(a)
    assert c==n,(a,c);s=s.replace(a,b)
# 1. the row type: two answers become fields of the row, and a running number that only the macro writes
sub("""    CandSlot       slot;       /* the question this row answers */
""","""    CandSlot       slot;       /* the question this row answers */
    int            said;       /* this row's number among the rows that stated their answers */
    unsigned char  looks;      /* LOCATE: whose search stands for the needed text, a CLP_* */
    int          (*proves)(Ctx *cx);   /* LOCATE, CLP_OWN: the byte that search looks for */
    unsigned char  walks;      /* LOCATE: the form of machine it walks */
    PfScan         scan;       /* NEXT: what its search tests */
""")
# 2. the forms of a machine: one line each, one argument for each question
sub("static const CandRow cand_rows[] = {\n","""/* THE FORMS OF A MACHINE, one line each: how its walk steps, and who can show that a scan of that form needs a run of bytes. */
static bool proof_not_shown(Ctx *cx, const Nfa *nfa, const unsigned char *const *pos, int len)
{ (void)cx; (void)nfa; (void)pos; (void)len; return false; }
#define MACHINE_FORMS(X)                   \\
    X(BYTES, pcrec_nfa_needs_run)          \\
    X(CHARS, proof_not_shown)              \\
    MORE_FORMS(X)
#define FORM_NAME(n, proof_) FORM_##n,
#define FORM_ROW(n, proof_) [FORM_##n] = { .needs_run = proof_ },
#ifndef MORE_FORMS
#define MORE_FORMS(X)
#endif
enum { FORM_NONE, MACHINE_FORMS(FORM_NAME) FORM_COUNT };
typedef struct { bool (*needs_run)(Ctx *, const Nfa *, const unsigned char *const *, int); } MachineForm;
static const MachineForm machine_forms[FORM_COUNT] = { MACHINE_FORMS(FORM_ROW) };
static const MachineForm *form_of(const Nfa *nfa) { return &machine_forms[nfa->lower.island ? FORM_CHARS : FORM_BYTES]; }

/* A ROW STATES ITS ANSWERS: SAYS_<SLOT>(..) writes the row's slot, one argument for each question asked of that slot, and the row's number.
 * A missing argument is an error of the preprocessor; a row without the macro makes the count below the table wrong. */
#define ROW_SAYS(slot_) .slot = CAND_SLOT_##slot_, .said = __COUNTER__ - SAYS_FIRST
#define SAYS_LOCATE(looks_, proves_, walks_) ROW_SAYS(LOCATE), .looks = looks_, .proves = proves_, .walks = walks_
#define SAYS_NEXT(scan_) ROW_SAYS(NEXT), .scan = scan_
#define SAYS_WINDOW() ROW_SAYS(WINDOW)
#define SAYS_PRESENCE() ROW_SAYS(PRESENCE)
#define SAYS_WIDTH() ROW_SAYS(WIDTH)
#define SAYS_FIRST_() ROW_SAYS(FIRST)
#define SAYS_RETRY() ROW_SAYS(RETRY)
#define SAYS_BOUND() ROW_SAYS(BOUND)
#define SAYS_RECOVER() ROW_SAYS(RECOVER)
#define SAYS_FINISH() ROW_SAYS(FINISH)
enum { SAYS_FIRST = __COUNTER__ + 1 };
static const CandRow cand_rows[] = {
""")
a=s.index("static const CandRow cand_rows[] = {\n");b=s.index("\n};",a)+3
t=s[a:b]
loc={'char-step':'CLP_OWN, NULL, FORM_CHARS','empty':'CLP_SELF, NULL, FORM_NONE','rev-end':'CLP_SELF, NULL, FORM_BYTES','cover':'CLP_SELF, NULL, FORM_NONE',
 'landmark-walk':'CLP_OWN, lmwalk_proves, FORM_BYTES','composite':'CLP_NEXT, NULL, FORM_BYTES'}
rows=re.split(r'(?m)^(?=    \{ \.c = )',t);n=0
for i,r in enumerate(rows):
    m=re.search(r'\.slot = CAND_SLOT_([A-Z]+)',r)
    if not m:continue
    sl=m[1];nm=re.search(r'\{ "([^"]+)"',r)[1];n+=1
    if sl=='LOCATE':arg=loc[nm]
    elif sl=='NEXT':
        q=re.search(r',?\s*\.scan = (PF_SCAN_[A-Z]+)',r);arg=q[1];r=r[:q.start()]+r[q.end():];r=r.replace('.u.pf = {,','.u.pf = {').replace('.u.pf = { }','.u.pf = { 0 }')
    else:arg=''
    r=r.replace(m[0],'SAYS_%s(%s)'%('FIRST_' if sl=='FIRST' else sl,arg),1)
    r=re.sub(r',?\s*\.presence = CLP_[A-Z]+','',r);r=re.sub(r'(,?)\s*\.proves = lmwalk_proves','',r);r=re.sub(r',\s*,',',',r)
    rows[i]=r
s=s[:a]+''.join(rows)+"\n_Static_assert(sizeof cand_rows / sizeof cand_rows[0] == __COUNTER__ - SAYS_FIRST,\n               \"a row of cand_rows[] does not state its answers: write SAYS_<SLOT>(..) in it\");"+s[b:]
# 3. the readers
sub('if (l->presence == CLP_OWN && l->proves) cs->byte = l->proves(cx);','if (l->looks == CLP_OWN && l->proves) cs->byte = l->proves(cx);')
sub('if (l->presence != CLP_NEXT) return l->presence;','if (l->looks != CLP_NEXT) return l->looks;')
sub('const CandLocate *l = &CAND_READ(CAND_SLOT_PRESENCE, CAND_SLOT_LOCATE, &ls,\n                                         "req-presence")->u.locate;','const CandRow *l = CAND_READ(CAND_SLOT_PRESENCE, CAND_SLOT_LOCATE, &ls, "req-presence");')
sub('cand_locate_of(cx)->u.locate.presence','cand_locate_of(cx)->looks')
sub('cand_locate_of(cx)->u.locate.proves','cand_locate_of(cx)->proves')
s=re.sub(r'->u\.pf\.scan\b','->scan',s)
sub('    unsigned char presence;\n    int        (*proves)(Ctx *cx);\n','')
sub('    PfScan scan;\n','')
sub('static bool scan_proves_needed(Ctx *cx)\n{','typedef struct { bool (*needs_run)(Ctx *, const Nfa *, const unsigned char *const *, int); } MachineForm;\nstatic const MachineForm *form_of(const Nfa *nfa);\nstatic bool scan_proves_needed(Ctx *cx)\n{')
sub('} MachineForm;\nstatic const MachineForm machine_forms','static const MachineForm machine_forms') if False else None
s=s.replace('typedef struct { bool (*needs_run)(Ctx *, const Nfa *, const unsigned char *const *, int); } MachineForm;\nstatic const MachineForm machine_forms','static const MachineForm machine_forms')
sub('!pcrec_nfa_needs_run(cx, &j->nfa, run->pos, run->whole_len)','!form_of(&j->nfa)->needs_run(cx, &j->nfa, run->pos, run->whole_len)')
sub('!pcrec_nfa_needs_run(cx, &j->nfa, pos, 1)','!form_of(&j->nfa)->needs_run(cx, &j->nfa, pos, 1)')
print('rows tied',n)
good=s
def cc(name,txt,*fl):
    p=OUT+'/v_%s.c'%re.sub(r'\W+','_',name);open(p,'w').write(txt)
    r=subprocess.run(['nice','-n','19','gcc','-std=gnu11','-O0','-Wall','-Wextra','-I',T+'/src','-I',T+'/lib','-I',T+'/shared','-I',T+'/memfn/include','-I',T+'/memfn/src','-I',T,*fl,'-c',p,'-o',OUT+'/v.o'],capture_output=True,text=True)
    e=[l for l in r.stderr.split('\n') if ' error: ' in l]
    print('%-62s rc=%d %s%s'%(name,r.returncode,'(%d warnings) '%r.stderr.count(' warning: ') if ' warning: ' in r.stderr else '',re.sub(r'^\S+?:(\d+):\d+: ',r'',e[0])[:150] if e else ''),flush=True);return r.returncode
if __name__=='__main__':
    cc('the table as it is, untied, a new row with three fields',open(ORIG).read().replace('static const CandRow cand_rows[] = {\n','static const CandRow cand_rows[] = {\n    { .c = { "new-row", 0, cand_always }, .slot = CAND_SLOT_LOCATE, .routes = CR_DFA },\n',1))
    if cc('tied, nothing forgotten',good):sys.exit(1)
    H='static const CandRow cand_rows[] = {\n'
    def plant(row):return good.replace(H,H+'    '+row+'\n',1)
    cc('a new row that answers everything',plant('{ .c = { "new-row", 0, cand_always }, SAYS_LOCATE(CLP_NEXT, NULL, FORM_BYTES), .routes = CR_DFA },'))
    cc('a new row, no answers at all',plant('{ .c = { "new-row", 0, cand_always }, .slot = CAND_SLOT_LOCATE, .routes = CR_DFA },'))
    cc('a new row, not even a slot',plant('{ .c = { "new-row", 0, cand_always }, .routes = CR_DFA },'))
    cc('a new row, one answer left out',plant('{ .c = { "new-row", 0, cand_always }, SAYS_LOCATE(CLP_NEXT, NULL), .routes = CR_DFA },'))
    cc('a new row, one answer left blank',plant('{ .c = { "new-row", 0, cand_always }, SAYS_LOCATE(CLP_NEXT, , FORM_BYTES), .routes = CR_DFA },'))
    cc('a new row that answers for another slot',plant('{ .c = { "new-row", 0, cand_always }, SAYS_NEXT(CLP_NEXT, NULL, FORM_BYTES), .routes = CR_DFA },'))
    q=good.replace('#define SAYS_FINISH() ROW_SAYS(FINISH)','#define SAYS_FINISH(fills_) ROW_SAYS(FINISH), .looks = fills_')
    assert q!=good;cc('a new question to the FINISH rows, no row answers it',q)
    q=good.replace('X(CHARS, proof_not_shown)              \\','X(CHARS, proof_not_shown)              \\\n    X(NEWFORM)                              \\')
    assert q!=good;cc('a new form of machine, its answer left out',q)
    q=good.replace('X(CHARS, proof_not_shown) ','X(CHARS, )                ')
    assert q!=good;cc('a form of machine, its answer left blank',q)
    old=good.replace('SAYS_LOCATE(CLP_NEXT, NULL, FORM_BYTES)','.slot = CAND_SLOT_LOCATE');assert old!=good
    cc('an old row goes back to the bare form',old)
    open(F,'w').write(good)
