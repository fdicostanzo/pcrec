"""tagdesign's model (study code, never product): the groups of a match written by a tagged DFA over the known span [S,E].
Second form (lane tagdesign2, after review r412). It is built the way pcrec builds (src/ir/dfa.c, make_state_t / intern):
  views     a state holds one ordered thread list and accept for each CONTEXT ATOM of the byte at its position (pcrec's `up[u]`),
            one for a last newline (pcrec's `eolvar`) and one for the end of the text (`endvar`);
  no assertion ever waits in a list: every view is closed with the byte at its position known. (The first model let assertions wait,
            and both its wrong answers, r412 F4, came from that.)
  marks     each (view, thread, live mark) is a slot, also where two views have the same list; a step carries, for each slot of the new state, where its value comes from;
  starts    one for S = 0, one an atom of the byte before S, and the same again for the retry that forbids an empty match (F5):
            unpruned, never accepting, in every view;
  loops     a self-loop runs once, at its exit, the list shared by the widest group of its bytes, if that list is no shift (F14).
The parser and the NFA are studies/dfacap_spike/tdfa.py's, the C emitters tagcensus_evidence/gen.py's, both changed below.
IDENT=thread (default) | tag | value: what makes two states one .
PLANT=..: a planted mistake, see PLANTS.
usage: tagmodel.py size FLAGS PATTERN     states, registers, operations; and what pcrec's own interning rule would make (`interned`)"""
import os,sys,time
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(H,'..','tagcensus_evidence'));sys.dont_write_bytecode=True
PLANT=os.environ.get('PLANT','');os.environ['PLANT']='';import gen;os.environ['PLANT']=PLANT      # gen.py has a plant of its own; put back, worker processes import this again
from gen import tdfa,No
CAP=int(os.environ.get('CAP','32000'));RAWCAP=int(os.environ.get('RAWCAP','60000'));IDENT=os.environ.get('IDENT','thread')
PLANTS=dict(drop='register writes left out',late='writes one byte late',nocopy='register copies left out',order='a step\'s copies in the wrong order',
 shift='a shift run once at a loop\'s exit',label='copies left out of the minimizer\'s label',origin='the LAST thread to reach a node gives the marks',
 posview='a position view with the same list is the same view, whatever its marks (r412 F3)',atomview='the same for the views by the byte at the position',
 oneread='one final reading a state, whatever stands at E',ctx='entered as if S were 0',finpart='final readings left out of the first partition',
 loopend='a loop\'s writes forgotten when the loop ends at E',before='final reading taken before the last step\'s writes',retry='the retry entered at the ordinary start',unset0='unset written as 0')
if PLANT and PLANT not in PLANTS:raise SystemExit('no such plant '+PLANT)
CHAR,SPLIT,TAG,ENTER,BACK,ASSERT,MATCH=tdfa.CHAR,tdfa.SPLIT,tdfa.TAG,tdfa.ENTER,tdfa.BACK,tdfa.ASSERT,tdfa.MATCH;NL=frozenset([10]);WORD=tdfa.WORD
# ---- parser: (?m)^ and $, quantified assertions, UTF-8 -----------------------------------------------------------------
def S(a,b):return('set',frozenset(range(a,b+1)))
T=S(0x80,0xbf);C=lambda *x:('cat',list(x))
MULTI=[C(S(0xc2,0xdf),T),C(S(0xe0,0xe0),S(0xa0,0xbf),T),C(S(0xe1,0xec),T,T),C(S(0xed,0xed),S(0x80,0x9f),T),C(S(0xee,0xef),T,T),C(S(0xf0,0xf0),S(0x90,0xbf),T,T),C(S(0xf1,0xf3),T,T,T),C(S(0xf4,0xf4),S(0x80,0x8f),T,T)]
def u8(lo,hi):
    g={}
    for cp in range(lo,hi+1):
        if not 0xd800<=cp<0xe000:b=chr(cp).encode();g.setdefault(b[:-1],set()).add(b[-1])
    return [C(*[S(x,x) for x in p],('set',frozenset(s))) if p else('set',frozenset(s)) for p,s in g.items()]
_atom=tdfa.Parser.atom
def atom(self):
    c=self.p[self.i]
    if self.f['m'] and c in(0x5e,0x24):self.i+=1;return('mbos',) if c==0x5e else('meos',)
    if self.utf8:
        if c==0x2e:self.i+=1;return('alt',[('set',frozenset(x for x in range(128) if self.f['s'] or x!=10))]+MULTI)
        if c>=0x80 and not self.f['i']:s=self.p[self.i:].decode()[0].encode();self.i+=len(s);return C(*[S(b,b) for b in s])
        if c==0x5b and not self.f['i']:            # plain characters and ranges only; the rest goes to the study's parser
            j=self.p.find(b']',self.i+2);t=self.p[self.i+1:j].decode() if j>0 else '\\'
            if not set(t)&set('\\[') and (t[0]=='^' or max(t)>'\x7f'):
                self.i=j+1;neg=t[0]=='^';t=t[neg:];o=[];k=0
                if neg and max(t)>'\x7f':raise tdfa.Unsupported('utf8 negated class with non-ASCII')
                if neg and '-' in t[1:-1]:raise tdfa.Unsupported('utf8 negated range')
                if neg:return('alt',[('set',frozenset(x for x in range(128) if chr(x) not in t))]+MULTI)
                while k<len(t):
                    if k+2<len(t) and t[k+1]=='-':o+=u8(ord(t[k]),ord(t[k+2]));k+=3
                    else:o+=u8(ord(t[k]),ord(t[k]));k+=1
                return('alt',o)
    return _atom(self)
tdfa.Parser.atom=atom
_quant=tdfa.Parser.quant
def quant(self,a):          # the study's parser refuses a quantifier on an assertion; the loop's own empty-pass rule serves it
    return _quant(self,('cat',[a]) if a[0] in('bos','eos','eosnl','wb','nwb','la','lb','mbos','meos') else a)
tdfa.Parser.quant=quant
class NFA(tdfa.TNFA):
    def check_end_asserts(m):pass            # views decide `$` at its position, so a byte may follow it
    def comp(m,a,nxt):return m.add([ASSERT,a[0],nxt]) if a[0] in('mbos','meos') else tdfa.TNFA.comp(m,a,nxt)
def split(sets):
    """byte classes by membership in `sets`: (classes, class of a byte, membership vectors)"""
    g={}
    for b in range(256):g.setdefault(tuple(b in s for s in sets),[]).append(b)
    v=list(g);m=[0]*256
    for i,k in enumerate(v):
        for b in g[k]:m[b]=i
    return list(g.values()),m,v
# ---- closures ----------------------------------------------------------------------------------------------------------
class Clo:
    def __init__(d,nfa):
        d.nfa=nfa;A=[n for n in nfa.n if n[0]==ASSERT];k=lambda *x:any(n[1] in x for n in A)
        d.has_eol=k('eosnl');d.has_end=k('eos','mbos','meos');cs=[]          # cs: the context sets, in NFA order (what a closure asks of the byte before and at its position)
        for n in A:
            x=WORD if n[1] in('wb','nwb') else NL if n[1] in('mbos','meos') else n[3] if n[1]=='la' else nfa.prevsets[n[3]] if n[1]=='lb' else None
            if x is not None and x not in cs:cs.append(x)
        d.cs=cs;d.atoms,d.atom,vec=split(cs);d.none=len(vec);d.vec=vec+[(False,)*len(cs)]      # atom `none`: no byte on that side
        d.classes,d.cmap,_=split([n[1] for n in nfa.n if n[0]==CHAR]+cs+([NL] if d.has_eol or d.has_end else []))
        d.use=[{i for i,n in enumerate(nfa.n) if n[0]==CHAR and n[1]&frozenset(a)} for a in d.atoms];d.memo={}
    def close(d,pre,left,u,eol=False,end=False,free=False):
        """one view: ordered [(node or 'M', index in pre, marks crossed)]. left: atom before (none: S = 0); u: atom at the position.
        free: the retry's start, unpruned and never accepting"""
        key=(pre,left,u,eol,end,free);r=d.memo.get(key)
        if r is None:r=d.memo[key]=d.walk(*key)
        return r
    def walk(d,pre,left,u,eol,end,free):
        N=d.nfa.n;out=[];got=set();seen=set();L=d.vec[left];R=d.vec[u];labs=left==d.none;ci=d.cs.index
        for q,x in enumerate(pre):
            st=[(x,frozenset(),frozenset())]
            while st:
                i,ctx,wr=st.pop()
                if(i,ctx) in seen:continue
                if len(seen)>200000:raise tdfa.TooBig('nested empty loops: over 200,000 closure steps')      # the empty-pass sets; pcrec builds these
                seen.add((i,ctx));n=N[i];k=n[0]
                if k==CHAR:
                    if i not in got:got.add(i);out.append((i,q,wr))
                elif k==MATCH:
                    if not free:out.append(('M',q,wr));return out
                elif k==TAG:st.append((n[2],ctx,wr|{n[1]}))
                elif k==SPLIT:st+=[(j,ctx,wr) for j in reversed(n[1])]
                elif k==ENTER:st.append((n[2],ctx|{n[1]},wr))
                elif k==BACK:
                    l,en,ex,gr=n[1:5]
                    if l in ctx:st.append((ex,ctx,wr))         # this pass matched empty: leave the loop (PCRE's rule)
                    else:st+=[(ex,ctx,wr),(en,ctx,wr)] if gr else [(en,ctx,wr),(ex,ctx,wr)]
                else:
                    a=n[1]
                    if a=='bos':ok=labs
                    elif a=='eos':ok=end
                    elif a=='eosnl':ok=eol or end
                    elif a=='mbos':ok=labs or(L[ci(NL)] and not end)
                    elif a=='meos':ok=end or R[ci(NL)]
                    elif a in('wb','nwb'):w=ci(WORD);ok=(L[w]!=R[w])==(a=='wb')
                    elif a=='la':ok=R[ci(n[3])]!=n[4]
                    else:ok=L[ci(d.nfa.prevsets[n[3]])]!=n[4]
                    if ok:st.append((n[2],ctx,wr))
        return out
ids=lambda l:(tuple(o[0] for o in l if o[0]!='M'),any(o[0]=='M' for o in l))
def interned(nfa,marks):
    """how many states pcrec's own rule interns (make_state_t, intern): lists by atom, an EOL and an END state where a view differs, a full row for
    every state. marks: two position views are one only if every usable thread also comes from the same place with the same marks crossed (r412 F3)"""
    d=Clo(nfa);nu=range(len(d.atoms));ix={};st=[]
    def put(up,e,z):
        k=(up,e,z)
        if k not in ix:
            if len(st)>=RAWCAP:raise tdfa.TooBig()
            ix[k]=len(st);st.append(up)
        return ix[k]
    def make(pre,left):
        b=[d.close(pre,left,u) for u in nu];e=[d.close(pre,left,u,True) for u in nu] if d.has_eol else b;z=[d.close(pre,left,u,True,True) for u in nu] if d.has_end else e
        if not any(b+e+z):return
        us=lambda v:[[(n,q,wr if n=='M' else wr&nfa.live[n]) for n,q,wr in l if n=='M' or n in d.use[u]] for u,l in enumerate(v)]
        dif=lambda x,y:x is not y and([*map(ids,x)]!=[*map(ids,y)] or marks and us(x)!=us(y));up=lambda v:tuple(map(ids,v))
        E=put(up(e),-1,-1) if dif(b,e) else -1;Z=put(up(z),-1,-1) if dif(e,z) else -1;put(up(b),E,Z)
    for l in[d.none]+list(nu):make((nfa.start,),l)
    i=0
    while i<len(st):
        for c in d.classes:
            u=d.atom[c[0]];make(tuple(nfa.n[x][2] for x in st[i][u][0] if c[0] in nfa.n[x][1]),u)
        i+=1
    return len(st)
# ---- the finish's machine ----------------------------------------------------------------------------------------------
class St:__slots__=('ent','ns','cv')
class Fin(Clo):
    """a state: for every view (the atoms, then a last newline `nl`, then the end `eof`) the list of (node or 'M', its slots by live mark).
    Every view has slots of its own, so two views with one list and other marks cost no state (r412 F3); what they have in common the analysis finds.
    Entries that no byte of their view can use have no slots."""
    def __init__(d,nfa,retry=False):
        Clo.__init__(d,nfa);d.st=[];d.ix={};d.live=[sorted(x) for x in nfa.live];d.all=range(nfa.ntags);nu=len(d.atoms);d.nl,d.eof=nu,nu+1;d.edges=[];d.tr={}
        u0=[('U',)*nfa.ntags];d.init={(l,f):d.make((nfa.start,),u0,l,f) for f in([False,True] if retry else [False]) for l in range(nu+1)}
        d.raw=len(d.st);i=0
        while i<len(d.st):
            for c in list(range(len(d.classes)))+['nl']:
                b=10 if c=='nl' else d.classes[c][0]
                if c=='nl' and not(d.has_eol or d.has_end):continue
                v=d.nl if c=='nl' else d.atom[b];pre=[];src=[]
                for n,s in d.st[i].ent[v]:
                    if n!='M' and b in nfa.n[n][1]:
                        x=['U']*nfa.ntags;pre.append(nfa.n[n][2]);src.append(x)
                        for t,k in zip(d.live[n],s):x[t]=('c',k)
                j,f=d.make(tuple(pre),src,d.atom[b],False,d.st[i].cv)
                if j is not None:d.edges.append((i,c,j,f));d.tr[(i,c)]=j
            i+=1
        d.raw=len(d.st)
    def make(d,pre,src,left,free,scv=()):
        """-> (state or None, what each slot is fed: 'P' the position, 'U', ('c',slot of the old state)). IDENT=thread: a state IS its lists.
        tag, value: also which slots of one mark (of any marks) hold one saved position, which is the published register map"""
        if not pre:return None,()
        nu=len(d.atoms);V=[d.close(pre,left,u,False,False,free) for u in range(nu)]+[d.close(pre,left,d.atom[10],True,False,free),d.close(pre,left,d.none,True,True,free)]
        if PLANT=='origin' and not free:
            for v,l in enumerate(V):
                last={}
                for q in range(len(pre)):
                    for n,_,wr in d.close((pre[q],),left,*[(u,) for u in range(nu)][v] if v<nu else(d.atom[10],True) if v==nu else(d.none,True,True)):last[n]=(q,wr)
                V[v]=[(n,)+last.get(n,(q,wr)) for n,q,wr in l]
        if not any(V):return None,()
        feeds=[];ent=[];tg=[]
        for v,l in enumerate(V):
            x=[];twin=next((w for w in range(v) if ids(V[w])==ids(l) and PLANT==('atomview' if v<nu else 'posview')),None)
            for i,(n,q,wr) in enumerate(l):
                if n!='M' and n not in(d.use[v] if v<nu else d.use[d.atom[10]] if v==nu else()):x.append((n,()));continue
                L=d.all if n=='M' else d.live[n]
                if twin is not None and len(ent[twin][i][1])==len(L):x.append((n,ent[twin][i][1]));continue
                x.append((n,tuple(range(len(feeds),len(feeds)+len(L)))));feeds+=['P' if t in wr else src[q][t] for t in L];tg+=L
            ent.append(x)
        cv=()
        if IDENT!='thread':
            canon={};o=[]
            for t,f in zip(tg,feeds):c='U' if f=='U' else 'P' if f=='P' else scv[f[1]];o.append(c if c=='U' else canon.setdefault((t if IDENT=='tag' else 0,c),len(canon)))
            cv=tuple(o)
        k=(tuple(map(ids,V)),cv);s=d.ix.get(k)
        if s is None:
            if len(d.st)>=RAWCAP:raise tdfa.TooBig()
            s=d.ix[k]=len(d.st);x=St();x.ent=ent;x.ns=len(feeds);x.cv=cv;d.st.append(x)
        return s,feeds
# ---- what each slot is worth, and registers ----------------------------------------------------------------------------
POS,START,UNSET=0,1,2
class Alloc:
    """One analysis: in every state, which slots stand at a constant distance from each other on EVERY path (greatest fixpoint, by partition
    refinement with offsets). The position, the start and `unset` (-1) are three slots like the others. A slot tied to one of them needs no register (the
    fixed-place case); the others need one register a tied set. Slots no reading depends on are dropped first. Registers: a set and the set it comes from share
    one where no state holds both, loops first; what is left over is a copy on that step. States are served first in, first out; `visits` counts slots
    looked at, `formula` is steps x slots. kind[(s,k)] = ('p',k): pos-k | ('s',k): start+k | 'U' | ('r',reg,k): reg+k"""
    def __init__(R,A,reads):
        need={s:set(x) for s,x in reads.items()};inn={}
        for e in A.edges:inn.setdefault(e[2],[]).append(e)
        work=list(need)
        while work:
            d=work.pop()
            for s,y,_,f in inn.get(d,()):
                n={f[k][1] for k in need[d] if f[k][0]=='c'}-need[s]
                if n:need[s]|=n;work.append(s)
        num={s:{k:i+3 for i,k in enumerate(sorted(x))} for s,x in need.items()}
        def fd(s,d,f):return tuple((POS,0) if f[k]=='P' else(UNSET,0) if f[k]=='U' else(num[s][f[k][1]],0) for k in sorted(need[d]))
        edges=[(s,y,d,fd(s,d,f)) for s,y,d,f in A.edges];P={};R.visits=R.formula=0
        def canon(l):                   # l: node -> (key, offset) ; out: node -> (lowest node of its set, offset from it)
            first={};o=[]
            for i,(k,v) in enumerate(l):
                if k not in first:first[k]=(i,v)
                j,w=first[k];o.append((j,v-w))
            return tuple(o)
        def meet(d,n):
            R.visits+=len(n)
            if d in P:n=[((a,x,v-w),v) for (a,v),(x,w) in zip(n,P[d])]
            n=canon(n)
            if P.get(d)!=n:
                P[d]=n
                if d not in inq:inq.add(d);work.append(d)
        work=[];inq=set();ini={}
        for x,(d,f) in A.init.items():
            if d is not None:ini[x]=(d,fd(None,d,f));meet(d,[(0,0),(0,0),(UNSET,0)]+list(ini[x][1]))
        out={}
        for e in dict.fromkeys((s,d,f) for s,y,d,f in edges):out.setdefault(e[0],[]).append(e[1:]);R.formula+=len(e[2])+3
        while work:
            s=work.pop(0);inq.discard(s);ps=P[s]
            for d,f in out.get(s,()):
                r,v=ps[POS];n=[(r,v+1),ps[START],ps[UNSET]]
                for q,o in f:r,v=ps[q];n.append((r,v+(1 if q==POS else 0)))
                meet(d,n)
        # registers: a node is (state, lowest slot of a set that no fixed slot is in). weighted union: value(node)=value(root)+pot
        node=[(s,i) for s in P for i,(j,_) in enumerate(P[s]) if i>2 and i==j];par={k:(k,0) for k in node};mem={k:{k[0]} for k in node}
        def find(x):
            p=[]
            while par[x][0]!=x:p.append(x);x=par[x][0]
            for y in reversed(p):q,v=par[y];par[y]=(x,v+(par[q][1] if q!=x else 0))
            return x
        def fp(x):r=find(x);return r,(par[x][1] if x!=r else 0)
        mv={}
        for s,y,d,f in edges:
            for i,(j,_) in enumerate(P[d]):
                if i>2 and i==j:
                    q,o=f[i-3];r,v=P[s][q]
                    if r>2:k=((s,r),(d,i),v+o);mv[k]=0 if s==d else 1 if d<=s else 2
        for (a,b,off),_ in sorted(mv.items(),key=lambda x:(x[1],x[0])):      # value(b) after = value(a) before + off
            (ra,pa),(rb,pb)=fp(a),fp(b)
            if ra!=rb and not(mem[ra]&mem[rb]):par[rb]=(ra,pa+off-pb);mem[ra]|=mem.pop(rb)
        at={}
        for k in node:at.setdefault(k[0],[]).append(find(k))
        adj={}
        for rs in at.values():
            for a in rs:adj.setdefault(a,set()).update(x for x in rs if x!=a)
        aff={}
        for a,b,_ in mv:
            a,b=find(a),find(b)
            if a!=b:aff.setdefault(a,[]).append(b);aff.setdefault(b,[]).append(a)
        col={}
        for a in sorted(adj,key=lambda x:(-len(adj[x]),x)):
            used={col[x] for x in adj[a] if x in col};want=[col[x] for x in aff.get(a,()) if x in col and col[x] not in used]
            col[a]=want[0] if want else next(i for i in range(10**6) if i not in used)
        R.nregs=max(col.values(),default=-1)+1
        def kind(s,i,o=0):
            j,v=P[s][i];v+=o
            if j==POS:return('p',-v)
            if j==START:return('s',v)
            if j==UNSET:return'U'
            r,p=fp((s,j));return('r',col[r],p+v)
        R.kind=lambda s,k:kind(s,num[s][k])
        def ops(d,f,src):
            w=set()
            for i,(j,_) in enumerate(P[d]):
                if i>2 and i==j:
                    r,p=fp((d,i));q,o=f[i-3];k=src(q,o)              # the register holds value(node)-p
                    if k=='U':w.add((col[r],'unset',(0 if PLANT=='unset0' else -1)-p))
                    elif k[0]=='p':w.add((col[r],'pos',k[1]+p))       # k is in terms of the position after the step
                    elif k[0]=='s':w.add((col[r],'start',k[1]-p))
                    elif (k[1],k[2]-p)!=(col[r],0):w.add((col[r],'reg',(k[1],k[2]-p)))
            return tuple(sorted(w,key=str))
        def step(s):
            def g(q,o):
                k=('p',0) if q==POS else kind(s,q,o);return k if k=='U' or q==POS or k[0]!='p' else('p',k[1]+1)
            return g
        R.ops={(s,y):ops(d,f,step(s)) for s,y,d,f in edges}
        R.init={x:(d,ops(d,f,lambda q,o:('p',0) if q==POS else 'U')) for x,(d,f) in ini.items()}
def seq(o):
    """a parallel assignment as an ordered list; a cycle takes the spare register 't'"""
    if PLANT=='order':return sorted(o,key=lambda x:x[1]=='reg')
    cp=[x for x in o if x[1]=='reg'];out=[]
    while cp:
        rd={x[2][0] for x in cp if x[2][0]!=x[0]};free=[x for x in cp if x[0] not in rd]
        if free:out+=free;cp=[x for x in cp if x not in free]
        else:
            x=cp[0];out.append(('t','reg',(x[0],0)));cp=[(a,b,('t',c[1]) if c[0]==x[0] else c) for a,b,c in cp]
    return out+[x for x in o if x[1]!='reg']
is_shift=lambda o:bool({x[2][0] for x in o if x[1]=='reg'}&{x[0] for x in o})
def loops(m,i):
    """self-loop classes of state i by the list they write"""
    g={}
    for c in range(m.K):
        t=m.tr[i][c]
        if t and t[0]==i and not(m.nlt[i] is not None and c==m.cmap[10]):g.setdefault(t[1],[]).append(c)
    return g
def loop_of(m,i):
    """the widest group of self-loop bytes that share one list, if running that list once, at the exit, says what running it each time says: no register is
    both read and written by it (`r1 = r2; r2 = p` is a shift)"""
    g=[(len(gen.bytes_of(m,cs)),cs,w) for w,cs in loops(m,i).items() if PLANT=='shift' or not is_shift(w)]
    return max(g)[1:] if g else None
gen.loop_of=loop_of
class Mach:
    """the finish, minimized. nodes 0..n-1; tr[i][c]=(j,ops)|None; nlt[i]: None, or (step or None) a last newline takes instead; fin[i]={class|'eof'|'nl': values};
    init {context: (node,ops)}, context = atom of the byte before S (or `none`), init2 the same for the retry"""
    def __init__(m,pat,flags='',utf8=False,tagged=True,retry=True,loops_only=False):
        ast,nc=tdfa.parse(pat,flags,utf8)
        if not tagged:ast,nc=tdfa.strip_caps(ast),0        # the same pattern without its groups, through the same minimizer
        nfa=NFA(ast,nc,anchored=True);m.nc=nc;m.nfa=nfa;m.nullable=any(o[0]=='M' for v in[Clo(nfa)] for l in range(len(v.atoms)+1) for u in range(len(v.atoms)+1) for o in v.close((nfa.start,),l,u,True,u==v.none))
        A=Fin(nfa,retry and m.nullable);m.cmap=A.cmap;m.K=K=len(A.classes);m.raw=len(A.st);N=range(m.raw)
        acc=lambda s,v:next((k for n,k in A.st[s].ent[v] if n=='M'),None);R=Alloc(A,{s:[k for v in range(A.eof+1) for k in acc(s,v) or()] for s in N});m.nregs=R.nregs;m.visits,m.formula=R.visits,R.formula
        def vec(s,v):
            k=acc(s,v)
            if k is None:return None
            t=[R.kind(s,x) for x in k];return tuple(('U','U') if 'U' in(t[2*g],t[2*g+1]) else(t[2*g],t[2*g+1]) for g in range(nc+1))
        cl=lambda c:A.atom[A.classes[c][0]];fin={};raw={};nlc=A.cmap[10];haspos=A.has_eol or A.has_end
        for s in N:
            f={c:vec(s,cl(c)) for c in range(K)};f['eof']=vec(s,A.eof)
            if haspos:f['nl']=vec(s,A.nl)
            fin[s]={c:v for c,v in f.items() if v is not None}
            for c in list(range(K))+['nl']:j=A.tr.get((s,c));raw[(s,c)]=None if j is None else(j,R.ops[(s,c)])
        key=lambda s:tuple(sorted(((str(c),0 if PLANT=='finpart' else v) for c,v in fin[s].items())));lab=(lambda o:tuple(x for x in o if x[1]!='reg')) if PLANT=='label' else(lambda o:o)
        ids_={};blk={s:ids_.setdefault(key(s),len(ids_)) for s in N}
        while 1:
            ids_={};nb={}
            for s in N:
                z=(blk[s],)+tuple(None if raw[(s,c)] is None else(blk[raw[(s,c)][0]],lab(raw[(s,c)][1])) for c in list(range(K))+['nl']);nb[s]=ids_.setdefault(z,len(ids_))
            same=len(ids_)==len(set(blk.values()));blk=nb
            if same:break
        rep={}
        for s in N:rep.setdefault(blk[s],s)
        m.n=len(rep)
        if m.n>CAP:raise No('over %d states'%CAP)
        g=lambda i,c:None if raw[(rep[i],c)] is None else(blk[raw[(rep[i],c)][0]],raw[(rep[i],c)][1])
        m.tr=[[g(i,c) for c in range(K)] for i in range(m.n)];m.nlt=[(g(i,'nl') or False) if haspos and g(i,'nl')!=g(i,nlc) else None for i in range(m.n)]
        m.fin=[fin[rep[i]] for i in range(m.n)];ini=lambda f:{l:(blk[s],o) for (l,q),(s,o) in R.init.items() if q==f};m.init,m.init2=ini(False),ini(True)
        m.sigs=list(A.atoms)+[[None]]
        if PLANT in('drop','late','nocopy'):
            f={'drop':lambda o:tuple(x for x in o if x[1]=='reg'),'late':lambda o:tuple((r,b,k-1 if b=='pos' else k) for r,b,k in o),'nocopy':lambda o:tuple(x for x in o if x[1]!='reg')}[PLANT]
            q=lambda t:t if not t else(t[0],f(t[1]));m.tr=[[q(t) for t in r] for r in m.tr];m.nlt=[q(t) for t in m.nlt]
        if PLANT=='oneread':
            for f in m.fin:
                v=f.get('eof') or next(iter(f.values()),None)
                for c in f:f[c]=v
        if PLANT=='ctx':m.init={l:m.init.get(A.none,x) for l,x in m.init.items()}
        if PLANT=='retry':m.init2=dict(m.init)
        m.settled=[None]*m.n
        for i in range(m.n):                  # from here on nothing is written and every end reads the same values
            seen={i};st=[i];ok=True;vs=set()
            while st and ok:
                j=st.pop();vs|=set(m.fin[j].values())
                for t in m.tr[j]+[m.nlt[j]]:
                    if not t:continue
                    if t[1]:ok=False;break
                    if t[0] not in seen:seen.add(t[0]);st.append(t[0])
                ok=ok and len(vs)<=1
            if ok and vs and all(v=='U' or v[0]!='p' for p in vs for g in p[1:] for v in g):m.settled[i]=next(iter(vs))
        m.by=[[b for b in range(256) if m.cmap[b]==c] for c in range(K)]
    def facts(m):
        t=[(i,x) for i,r in enumerate(m.tr) for x in r+[m.nlt[i]] if x];w=[len([o for o in x[1] if o[1]!='reg']) for _,x in t];c=[len([o for o in x[1] if o[1]=='reg']) for _,x in t]
        return dict(states=m.n,raw=m.raw,regs=m.nregs,classes=m.K,steps=len(t),opsteps=sum(1 for a,b in zip(w,c) if a+b),writes=sum(w),copies=sum(c),maxops=max([a+b for a,b in zip(w,c)]+[0]),**m.reach())
    def reach(m):
        """what of the design this machine has: states with a loop whose writes run once, a self-step that is a shift, a step with a copy, a reading that depends on the view"""
        lo=[loop_of(m,i) for i in range(m.n)];return dict(loop=sum(1 for l in lo if l and l[1]),shift=sum(any(is_shift(w) for w in loops(m,i)) for i in range(m.n)),copy=sum(any(x and any(o[1]=='reg' for o in x[1]) for x in r) for r in m.tr),view=sum(len(set(f.values()))>1 for f in m.fin),start2=len(m.init2))
# ---- C -----------------------------------------------------------------------------------------------------------------
def pm(k):return '' if not k else ' + %d'%k if k>0 else ' - %d'%-k
def ops(o,ind):
    return ''.join(ind+f'r{r} = '+(f'r{k[0]}{pm(k[1])}' if b=='reg' else str(k) if b=='unset' else '(ptrdiff_t)p'+pm(-k) if b=='pos' else '(ptrdiff_t)S'+pm(k))+';\n' for r,b,k in seq(o))
def val(v):return 'PCREC_UNSET' if v=='U' else '(ptrdiff_t)E'+pm(-v[1]) if v[0]=='p' else '(ptrdiff_t)S'+pm(v[1]) if v[0]=='s' else f'r{v[1]}{pm(v[2])}'
gen.ops=ops;gen.val=val
_entry=gen.entry
def entry(m,go):
    if not m.init2:return _entry(m,go)
    a=_entry(m,go);k=m.init;m.init=m.init2;b=_entry(m,go);m.init=k;return '  if (ne) {\n'+b+'\n  }\n'+a
gen.entry=entry
_head=gen.head
def head(m,tabs,body):
    c=_head(m,tabs,body).replace('  size_t p = S;\n','  size_t p = S;\n  ptrdiff_t rt = 0; (void)rt; (void)ne;\n',1);return c.replace('ptrdiff_t (*c)[2])\n{','ptrdiff_t (*c)[2], int ne)\n{',1)
gen.head=head
def code(m):
    """the finish as code: a label a state, registers as locals. ne: the retry's start"""
    if not m.init:raise No('no start')
    T=gen.Tab();q=[];o='';B=lambda cs:gen.bytes_of(m,cs);e='&& p < E ' if PLANT=='loopend' else ''
    def go(j,op):
        if j not in q:q.append(j)
        return ops(op,'').replace('\n',' ')+f'goto L{j};'
    o+=entry(m,go)+'\n'
    for i in q:
        o+=f' L{i}: __attribute__((unused));\n'
        if m.settled[i] is not None:o+=gen.assign(m.settled[i],'  ');continue
        live=[c for c in range(m.K) if m.tr[i][c]];lp=loop_of(m,i);rest=live
        if lp:
            L,w=lp;rest=[c for c in live if c not in L];t=T.test(B(L),B(rest)|(set(m.by[m.cmap[10]]) if m.nlt[i] is not None else set()),'b[p]')
            if w and e:o+=f'  if (p < E && {t}) {{ do p++; while (p < E && {t});\n    if (p < E) {{\n{ops(w,"    ")}  }} }}\n'
            elif w:o+=f'  if (p < E && {t}) {{ do p++; while (p < E && {t});\n{ops(w,"    ")}  }}\n'
            elif t=='1':o+='  p = E;\n'
            else:o+=f'  while (p < E && {t}) p++;\n'
        o+=f'  if (p == E) {{\n{gen.final(m,i,"    ")}  }}\n'
        if m.nlt[i]:o+=f'  if (p + 1 == n && b[p] == 10) {{ p++; {go(*m.nlt[i])} }}\n'
        g={}
        for c in rest:g.setdefault(m.tr[i][c],[]).append(c)
        g=sorted(g.items(),key=lambda x:-len(B(x[1])))
        if not g:o+='  __builtin_unreachable();\n';continue
        if len(g)==1:o+=f'  p++; {go(*g[0][0])}\n'
        elif len(g)==2:
            t=T.test(B(g[1][1]),B(g[0][1]),'b[p]');o+=f'  if ({t}) {{ p++; {go(*g[1][0])} }}\n  p++; {go(*g[0][0])}\n'
        else:
            o+='  switch (cls[b[p++]]) {\n'
            for k,cs in g[1:]:o+=''.join(f'  case {c}:' for c in cs)+f' {go(*k)}\n'
            o+=f'  default: {go(*g[0][0])}\n  }}\n'
    return gen.head(m,T,o)
_table=gen.table
def table(m):
    if any(x is not None for x in m.nlt):raise No('a step on a last newline: code form only')
    class Both(dict):
        def values(d):return list(dict.values(d))+list(m.init2.values())          # gen.table starts its walk from every start
    k=m.init;m.init=Both(k)
    try:return _table(m)
    finally:m.init=k
gen.code=code;gen.table=table
if __name__=='__main__':
    t=time.time();p=sys.argv[3].encode('latin-1')
    try:
        m=Mach(p,sys.argv[2],retry=not os.environ.get('NORETRY'));f=m.facts();u=Mach(p,sys.argv[2],tagged=False,retry=not os.environ.get('NORETRY')).facts() if IDENT=='thread' else {}
        q=dict(plain_states=u['states'],plain_raw=u['raw'],interned=interned(m.nfa,False),interned_marks=interned(m.nfa,True),visits=m.visits,formula=m.formula) if u else {}
        print(' '.join('%s=%s'%x for x in {**f,**q}.items()),'%.1fs'%(time.time()-t))
    except (No,tdfa.Unsupported,tdfa.TooBig) as e:print(type(e).__name__,e,'%.1fs'%(time.time()-t))
