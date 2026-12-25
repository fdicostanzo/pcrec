"""trial generator (study code): the second pass of a captures-only pattern as a tagged DFA over a KNOWN span [S,E].
arms(pat,flags,utf8,csrc) -> {'stub','table','code'}: C texts, each = today's C with ONE region changed, the tail of <p>_search_run after the DFA
has given the span. Construction: studies/dfacap_spike/tdfa.py (tagged, realized without copies), one start per context of the byte before S,
Moore's refinement over (final values, target, writes). Inside a known span no byte leads to a dead state, so a dead cell is a don't-care.
PLANT=drop|late: a register write left out | made one byte late (the controls)."""
import os,re,sys
W=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../../..')
sys.path[:0]=[W+'/docs/design/dfa_engine/dfa_captures',W+'/studies/dfacap_spike'];os.environ.setdefault('SPIKE_DIR',W+'/studies/dfacap_spike')
import tdfa,eval_proto as EP
PLANT=os.environ.get('PLANT','')
class No(Exception):pass
CAP=2000
class Mach:
    """nodes 0..n-1; tr[i][c] = (j,ops) or None; ops = ((reg,'pos'|'start',k),..); fin[i] = {next class or 'eof': values}; start: {sig: node}"""
    def __init__(m,pat,flags,utf8):
        ast,nc=tdfa.parse(pat,flags,utf8);nfa=tdfa.TNFA(ast,nc,anchored=True);m.nc=nc
        sigs={}
        for b in [None]+list(range(256)):sigs.setdefault(tdfa.sigof(nfa,b),[]).append(b)
        raw={};fin={};init={}
        m.nregs=0
        for x,(sg,bs) in enumerate(sigs.items()):
            A=EP.CTDFA(nfa,sg);R=tdfa.Realized(A);m.cmap=A.cmap;m.K=K=len(A.classes);m.nregs=max(m.nregs,R.nregs)
            live=lambda s:bool(A.states[s][0][0])
            def vec(sid,ti,reg):
                (keys,vecs),_=A.states[sid];t={}
                for q,c in zip(A.livetags(keys[ti]),vecs[ti]):t[q]='U' if c=='U' else reg(R.kind[(sid,c)])
                return norm(t)
            def norm(t):return tuple(('U','U') if 'U' in(t.get(2*g,'U'),t.get(2*g+1,'U')) else(t[2*g],t[2*g+1]) for g in range(nc+1))
            for s in range(len(A.states)):
                if not live(s):continue
                keys=A.states[s][0][0];cand=vec(s,len(keys)-1,lambda k:k) if keys[-1]==('M',None) else None;f={}
                for c in range(K):
                    d,_=A.step(s,c);ops=tuple(R.ops[(s,c)]);raw[((x,s),c)]=((x,d),ops) if live(d) else None;v=cand
                    if live(d) and A.states[d][0][0][-1]==('M',None):
                        o={r:(b,k) for r,b,k in ops}
                        def after(k):
                            if k[0]=='p':return('p',k[1]-1)
                            if k[0]=='s':return k
                            if k[1] in o:b,q=o[k[1]];return('p',q-1) if b=='pos' else('s',q)
                            return k
                        w=vec(d,len(A.states[d][0][0])-1,after)
                        if w[0][1]==('p',0):v=w           # else a match that ends past E: not this span
                    if v is not None:f[c]=v
                c=A.cmap[10];d,_=A.step(s,c)          # `$` before a last newline: known only when E + 1 == n
                if live(d) and A.eof(d) is not None:
                    o={r:(b,k) for r,b,k in R.ops[(s,c)]};inv={r:q for q,r in enumerate(A.states[d][1])}
                    def late(k):
                        if k[0]=='p':return('p',k[1]-1)
                        if k[0]=='s':return k
                        if k[1] in o:b,q=o[k[1]];return('p',q-1) if b=='pos' else('s',q)
                        return k
                    w=norm({t:'U' if v=='U' else('p',-1) if v=='P' else late(R.kind[(d,inv[v[1]])]) for t,v in A.eof(d).items()})
                    if w[0][1]==('p',0):f['nl']=w
                e=A.eof(s)
                if e is not None:
                    inv={r:c for c,r in enumerate(A.states[s][1])};f['eof']=norm({t:'U' if v=='U' else('p',0) if v=='P' else R.kind[(s,inv[v[1]])] for t,v in e.items()})
                elif cand is not None:f['eof']=cand
                fin[(x,s)]=f
            if live(A.init):init[x]=((x,A.init),tuple(R.init_ops))
            m.sigs=[bs for bs in sigs.values()]
        N=list(fin);blk={}
        key=lambda s:tuple(sorted(((str(c),v) for c,v in fin[s].items())))
        ids={};blk={s:ids.setdefault(key(s),len(ids)) for s in N}
        while 1:
            ids={};nb={}
            for s in N:
                z=(blk[s],)+tuple(None if raw[(s,c)] is None else(blk[raw[(s,c)][0]],raw[(s,c)][1]) for c in range(K));nb[s]=ids.setdefault(z,len(ids))
            same=len(ids)==len(set(blk.values()));blk=nb
            if same:break
        rep={}
        for s in N:rep.setdefault(blk[s],s)
        m.n=len(rep)
        if m.n>CAP:raise No('over %d states'%CAP)
        m.tr=[[None if raw[(rep[i],c)] is None else(blk[raw[(rep[i],c)][0]],raw[(rep[i],c)][1]) for c in range(K)] for i in range(m.n)]
        m.fin=[fin[rep[i]] for i in range(m.n)];m.init={x:(blk[s],o) for x,(s,o) in init.items()}
        if PLANT:
            f=(lambda o:()) if PLANT=='drop' else(lambda o:tuple((r,b,k-1 if b=='pos' else k) for r,b,k in o))
            m.tr=[[None if t is None else(t[0],f(t[1])) for t in r] for r in m.tr]
        # settled: from here on nothing is written and every end reads the same values
        m.settled=[None]*m.n
        for i in range(m.n):
            seen={i};st=[i];ok=True;vs=set()
            while st and ok:
                j=st.pop();vs|=set(m.fin[j].values())
                for t in m.tr[j]:
                    if t is None:continue
                    if t[1]:ok=False;break
                    if t[0] not in seen:seen.add(t[0]);st.append(t[0])
                ok=ok and len(vs)<=1
            if ok and vs:m.settled[i]=next(iter(vs))
        # bytes of a class
        m.by=[[b for b in range(256) if m.cmap[b]==c] for c in range(K)]
def ranges(s):
    s=sorted(s);o=[]
    for b in s:
        if o and o[-1][1]==b-1:o[-1][1]=b
        else:o.append([b,b])
    return o
class Tab:
    def __init__(t):t.d={}
    def test(t,yes,no,e):
        """a C test on byte e, true on `yes`, false on `no`; bytes in neither are free"""
        if not no:return '1'
        best=None
        for neg,(a,b) in((0,(yes,no)),(1,(no,yes))):
            lo,hi=min(a),max(a)
            if not any(lo<=x<=hi for x in b):best=(neg,lo,hi);break
        if best:
            neg,lo,hi=best;x=f'{e} == {lo}' if lo==hi else f'(unsigned)({e} - {lo}) <= {hi-lo}u';return f'!({x})' if neg else f'({x})'
        k=tuple(int(b in yes) for b in range(256));return f'{t.d.setdefault(k,"set%d"%len(t.d))}[{e}]'
    def text(t):return ''.join(f'static const unsigned char {n}[256] = {{{",".join(map(str,k))}}};\n' for k,n in t.d.items())
def val(v):return 'PCREC_UNSET' if v=='U' else f'(ptrdiff_t)(E - {v[1]})' if v[0]=='p' else f'(ptrdiff_t)(S + {v[1]})' if v[0]=='s' else f'r{v[1]}'
def ops(o,ind):return ''.join(f'{ind}r{r} = (ptrdiff_t)({"p" if b=="pos" else "S"} {"-" if b=="pos" else "+"} {k});\n' for r,b,k in o)
def assign(v,ind):return ''.join(f'{ind}c[{g}][0] = {val(a)}; c[{g}][1] = {val(b)};\n' for g,(a,b) in enumerate(v) if g)+f'{ind}return;\n'
def final(m,i,ind):
    f=m.fin[i];vs=list(dict.fromkeys(f.values()))
    if not vs:return f'{ind}__builtin_unreachable();\n'
    if len(vs)==1:return assign(vs[0],ind)
    o=''
    if 'eof' in f:o+=f'{ind}if (E == n) {{\n{assign(f["eof"],ind+"  ")}{ind}}}\n'
    if 'nl' in f and f['nl']!=f.get(m.cmap[10]):o+=f'{ind}if (E + 1 == n && b[E] == 10) {{\n{assign(f["nl"],ind+"  ")}{ind}}}\n'
    g={}
    for c in range(m.K):
        if c in f:g.setdefault(f[c],[]).append(c)
    g=sorted(g.items(),key=lambda x:-len(x[1]))
    if not g:return o+f'{ind}__builtin_unreachable();\n'
    if len(g)==1:return o+assign(g[0][0],ind)
    o+=f'{ind}switch (cls[b[E]]) {{\n'
    for v,cs in g[1:]:o+=''.join(f'{ind}case {c}:\n' for c in cs)+assign(v,ind+'  ')
    return o+f'{ind}default:\n{assign(g[0][0],ind+"  ")}{ind}}}\n'
def head(m,tabs,body):
    regs=''.join(f'  ptrdiff_t r{r} = 0;\n' for r in range(m.nregs))
    c='static const unsigned char cls[256] = {'+','.join(map(str,m.cmap))+'};\n'
    return c+tabs.text()+'static __inline__ __attribute__((always_inline)) void tagged_finish(const unsigned char *b, size_t n, size_t S, size_t E, ptrdiff_t (*c)[2])\n{\n  size_t p = S;\n'+regs+\
      '  (void)n; (void)cls;\n  c[0][0] = (ptrdiff_t)S; c[0][1] = (ptrdiff_t)E;\n'+body+'}\n'
def entry(m,go):
    """go(node,ops): C text that enters; one text a context of the byte before S"""
    g={}
    for x,bs in enumerate(m.sigs):
        if x in m.init:g.setdefault(m.init[x],[]).extend(bs)
    if len(g)==1:return '  '+go(*next(iter(g)))
    o='';its=list(g.items());none=[k for k,b in its if None in b]
    if none:o+=f'  if (S == 0) {{ {go(*none[0])} }}\n'
    its=[(k,[x for x in b if x is not None]) for k,b in its];its=[x for x in its if x[1]]
    if len(its)>1:
        o+='  switch (b[S - 1]) {\n'
        for k,b in sorted(its,key=lambda x:len(x[1]))[:-1]:o+=''.join(f'  case {l} ... {h}:\n' if l<h else f'  case {l}:\n' for l,h in ranges(b))+f'    {go(*k)}\n'
        o+='  }\n';its=sorted(its,key=lambda x:len(x[1]))[-1:]
    return o+('  '+go(*its[0][0]) if its else '')
def loop_of(m,i):
    """(self-loop classes that share one write list, that list) or None; a loop is a scan only if every self class writes the same"""
    g={}
    for c in range(m.K):
        t=m.tr[i][c]
        if t and t[0]==i:g.setdefault(t[1],[]).append(c)
    return (next(iter(g.values())),next(iter(g))) if len(g)==1 else None
def bytes_of(m,cs):return {b for c in cs for b in m.by[c]}
def code(m):
    if len({x for x in m.init.values()})==0:raise No('no start')
    T=Tab();seen=[];q=[];o=''
    def go(j,op):
        if j not in q:q.append(j)
        return ops(op,'').replace('\n',' ')+f'goto L{j};'
    o+=entry(m,go)+'\n'
    for i in q:
        o+=f' L{i}: __attribute__((unused));\n'
        if m.settled[i] is not None:o+=assign(m.settled[i],'  ');continue
        live=[c for c in range(m.K) if m.tr[i][c]];lp=loop_of(m,i);rest=live
        if lp:
            L,w=lp;rest=[c for c in live if c not in L];t=T.test(bytes_of(m,L),bytes_of(m,rest),'b[p]')
            if w:o+=f'  if (p < E && {t}) {{ do p++; while (p < E && {t});\n{ops(w,"    ")}  }}\n'
            elif t=='1':o+='  p = E;\n'
            else:o+=f'  while (p < E && {t}) p++;\n'
        o+=f'  if (p == E) {{\n{final(m,i,"    ")}  }}\n'
        g={}
        for c in rest:g.setdefault(m.tr[i][c],[]).append(c)
        g=sorted(g.items(),key=lambda x:-len(bytes_of(m,x[1])))
        if not g:o+='  __builtin_unreachable();\n';continue
        if len(g)==1:o+=f'  p++; {go(*g[0][0])}\n'
        elif len(g)==2:
            t=T.test(bytes_of(m,g[1][1]),bytes_of(m,g[0][1]),'b[p]');o+=f'  if ({t}) {{ p++; {go(*g[1][0])} }}\n  p++; {go(*g[0][0])}\n'
        else:
            o+='  switch (cls[b[p++]]) {\n'
            for k,cs in g[1:]:o+=''.join(f'  case {c}:' for c in cs)+f' {go(*k)}\n'
            o+=f'  default: {go(*g[0][0])}\n  }}\n'
    return head(m,T,o)
def table(m):
    T=Tab();N=[];q=[]
    def nd(x):
        if x not in q:q.append(x)
        return x
    st=[nd(x) for x in m.init.values()]
    if not st:raise No('no start')
    for i,w in q:
        if m.settled[i] is None:
            for t in m.tr[i]:
                if t:nd(t)
        if len(q)>CAP:raise No('over %d Moore states'%CAP)
    def lp(x):
        l=loop_of(m,x[0]);return l if l and l[1]==x[1] else None      # the loop comes back to THIS copy
    spec=lambda x:bool(x[1]) or m.settled[x[0]] is not None or lp(x) is not None
    order=[x for x in q if not spec(x)]+[x for x in q if spec(x)];K=m.K;idx={x:i*K for i,x in enumerate(order)};fl=sum(not spec(x) for x in q)*K
    if len(order)*K>=65535:raise No('table over 65,534 cells')
    cells=[]
    for x in order:cells+=[idx[t] if t else 0 for t in m.tr[x[0]]] if m.settled[x[0]] is None else [0]*K
    o=f'  static const unsigned short next[{len(cells)}] = {{{",".join(map(str,cells))}}};\n  unsigned s;\n'
    o+=entry(m,lambda j,w:f's = {idx[(j,w)]}; goto {"special" if spec((j,w)) else "walk"};')+'\n walk: __attribute__((unused));\n'
    o+=f'  while (p < E) {{\n    s = next[s + cls[b[p++]]];\n    if (s < {fl}u) continue;\n   special: __attribute__((unused));\n    switch (s) {{\n'
    for x in order:
        if not spec(x):continue
        i,w=x;o+=f'    case {idx[x]}:\n';l=lp(x)
        if l and m.settled[i] is None:
            rest=[c for c in range(K) if m.tr[i][c] and c not in l[0]];t=T.test(bytes_of(m,l[0]),bytes_of(m,rest),'b[p]')
            o+='      p = E;\n' if t=='1' else f'      while (p < E && {t}) p++;\n'
        o+=ops(w,'      ')+(assign(m.settled[i],'      ') if m.settled[i] is not None else '      break;\n')
    o+='    }\n  }\n  switch (s) {\n'
    for x in order:
        if m.settled[x[0]] is None:o+=f'  case {idx[x]}:\n{final(m,x[0],"    ")}'
    return head(m,T,o+'  }\n  __builtin_unreachable();\n')
RUN=re.compile(r'(rx_search_run\([^;{]*\)\n\{\n.*?)(    rx_run_state_init\(run\);\n.*?\n)(\}\n)',re.S)
def cut(c,helper,call):
    r=RUN.search(c)
    if r and 'window_end' not in r[1]:        # the search kept only the start: keep the end it was given too (same call, same window)
        a='        attempt_position = (size_t)window[0][0];\n'
        if r[1].count(a)!=1:raise No('search body of another shape')
        c=c[:r.start(1)]+r[1].replace(a,a+'        window_end = (size_t)window[0][1];\n').replace('    size_t attempt_position;\n','    size_t attempt_position, window_end;\n',1)+c[r.end(1):];r=RUN.search(c)
    if not r or 'rx_match_anchored(' not in r[2] or 'window_end' not in r[1] or 'rx_match_anchored(' in r[1]:raise No('search body of another shape')
    c2=c[:r.start(2)]+call+c[r.end(2):];p=re.search(r'^static[^\n;]*\n?[^\n;]*\brx_search_run\(',c2,re.M)
    return c2[:p.start()]+helper+c2[p.start():]
def arms(pat,flags,utf8,c):
    s='    if (capture_spans) { capture_spans[0][0] = (ptrdiff_t)attempt_position; capture_spans[0][1] = (ptrdiff_t)window_end; }\n    return 1;\n'
    o={'stub':cut(c,'',s)};info={}
    try:
        m=Mach(pat,flags,utf8);o['m']=m;t='    if (capture_spans) tagged_finish(subject, subject_length, attempt_position, window_end, capture_spans);\n    return 1;\n'
        o['table']=cut(c,table(m),t);o['code']=cut(c,code(m),t)
    except (No,tdfa.Unsupported,tdfa.TooBig,tdfa.NotCopyFree,RecursionError) as e:o['why']=type(e).__name__+' '+str(e)
    return o
if __name__=='__main__':
    m=Mach(sys.argv[1].encode(),'',False);print(table(m));print(code(m))
