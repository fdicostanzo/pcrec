"""tagdesign's model (study code, never product): the groups of a match written by a tagged DFA over the known span [S,E].
It is tagcensus_evidence/gen.py (same construction, same emitters) with three things added:
  copies    - a register may be copied to another on a step (`(.*),(.*),(.*)` shifts its commas), where gen.py gave up;
  (?m)      - `^` and `$` under m;
  identity  - what makes two states one (see TD); IDENT=value gives the study's.
PLANT=drop|late|nocopy|order|shift: writes left out | one byte late | copies left out | parallel copies run in the wrong order | a shift
collapsed at a loop's exit.
usage: tagmodel.py size FLAGS PATTERN     states, registers, operations"""
import os,sys,time
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(H,'..','tagcensus_evidence'))
PLANT=os.environ.get('PLANT','');os.environ['PLANT']='';import gen;os.environ['PLANT']=PLANT      # gen.py has a plant of its own; put back, worker processes import this again
from gen import tdfa,EP,No
CAP=int(os.environ.get('CAP','32000'));RAWCAP=int(os.environ.get('RAWCAP','60000'))
IDENT=os.environ.get('IDENT','thread');NL=frozenset([10])
# ---- (?m)^ and $ ----------------------------------------------------------------------------------------------------
_atom=tdfa.Parser.atom
def atom(self):
    c=self.p[self.i]
    if self.f['m'] and c==0x5e:                 # start, or after a newline that is not the last byte
        self.i+=1;return('alt',[('bos',),('cat',[('lb',NL,False),('la',tdfa.ALL,False)])])
    if self.f['m'] and c==0x24:
        self.i+=1;return('alt',[('eos',),('la',NL,False)])
    return _atom(self)
tdfa.Parser.atom=atom
# ---- a state's identity ----------------------------------------------------------------------------------------------
class TD(EP.CTDFA):
    """IDENT=thread (default): a state IS its ordered thread list, as in the machine without tags; each (thread, tag) is a slot of its own.
    IDENT=unset: that, and which slots are unset. IDENT=tag: slots of one tag that hold one saved position are one class, and the state
    remembers which (Laurikari's register map). IDENT=value: the study's (equal positions of any two tags are one class)."""
    def intern(self,res,srcmap):
        keys=[];vecs=[];canon={};srcs=[]
        for ti,(key,vals,wr) in enumerate(res):
            keys.append(key);vec=[]
            if self.tagged:
                for t in self.livetags(key):
                    v='P' if t in wr else vals[t]
                    if v=='U' and IDENT!='thread':vec.append('U');continue
                    k={'thread':(ti,t),'unset':(ti,t),'tag':(t,v),'value':v}[IDENT]
                    if k not in canon:canon[k]=len(srcs);srcs.append(v)
                    vec.append(canon[k])
            vecs.append(tuple(vec))
        sk=(tuple(keys),tuple(vecs));sid=self.index.get(sk)
        if sid is None:
            if len(self.states)>=self.max_states:raise tdfa.TooBig()
            sid=len(self.states);self.states.append((sk,list(range(len(srcs)))));self.index[sk]=sid
        self.last_feeds=[('c',v[1]) if isinstance(v,tuple) else(v,) for v in srcs]      # regmap is the identity: a source register IS a class
        if not hasattr(self,'last0'):self.last0=self.last_feeds
        return sid,{}
# ---- what each slot is worth, and registers ----------------------------------------------------------------------------
POS,START,UNSET=0,1,2
class Alloc:
    """One analysis: in every state, which slots stand at a constant distance from each other on EVERY path (greatest fixpoint, by
    partition refinement with offsets). The position, the start and `unset` (-1) are three slots like the others. A slot tied to one of
    them needs no register (this is the fixed-place case); the others need one register a tied set. Registers: a set and the set
    it comes from share one where no state holds both, loops first; what is left over is a copy on that step.
    kind[(s,c)] = ('p',k): pos-k | ('s',k): start+k | 'U' | ('r',reg,k): reg+k"""
    def __init__(R,A):
        R.dfa=A;S=A.states;live=[s for s in range(len(S)) if S[s][0][0]];edges=[]
        for (s,y),(d,_) in A.trans.items():
            if S[d][0][0]:edges.append((s,y,d,tuple((POS,1) if f[0]=='P' else(POS,0) if f[0]=='Q' else(UNSET,0) if f[0]=='U' else(f[1]+3,0) for f in A.feeds[(s,y)])))
        ini=A.last0;P={}
        def canon(l):                   # l: node -> (key, offset) ; out: node -> (lowest node of its set, offset from it)
            first={};o=[]
            for i,(k,v) in enumerate(l):
                if k not in first:first[k]=(i,v)
                j,w=first[k];o.append((j,v-w))
            return tuple(o)
        P[A.init]=canon([(0,0),(0,0),(1,0)]+[(0,0) if f[0]=='P' else(1,0) for f in ini])
        out={}
        for e in dict.fromkeys(edges):out.setdefault(e[0],{})[(e[2],e[3])]=1
        work=[A.init];inq={A.init}
        while work:
            s=work.pop();inq.discard(s);ps=P[s]
            for d,f in out.get(s,()):
                r,v=ps[POS];n=[(r,v+1),ps[START],ps[UNSET]]
                for q,o in f:r,v=ps[q];n.append((r,v+o))
                if d in P:n=[((a,x,v-w),v) for (a,v),(x,w) in zip(n,P[d])]
                n=canon(n)
                if P.get(d)!=n:
                    P[d]=n
                    if d not in inq:inq.add(d);work.append(d)
        R.P=P
        # registers: a node is (state, lowest slot of a set that no fixed slot is in). weighted union: value(node)=value(root)+pot
        node=[(s,i) for s in live for i,(j,_) in enumerate(P[s]) if i>2 and i==j];par={k:(k,0) for k in node};mem={k:{k[0]} for k in node}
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
        R.nregs=max(col.values(),default=-1)+1;R.kind={}
        def kind(s,i,o=0):
            j,v=P[s][i];v+=o
            if j==POS:return('p',-v)
            if j==START:return('s',v)
            if j==UNSET:return'U'
            r,p=fp((s,j));return('r',col[r],p+v)
        for s in live:
            for c in range(len(S[s][1])):R.kind[(s,c)]=kind(s,c+3)
        R.ops={};
        for (s,y) in A.trans:R.ops[(s,y)]=()
        for s,y,d,f in edges:
            w=set()
            for i,(j,_) in enumerate(P[d]):
                if i>2 and i==j:
                    r,p=fp((d,i));q,o=f[i-3];k=kind(s,q,o)              # the register holds value(node)-p
                    if k=='U':w.add((col[r],'unset',-1-p))
                    elif k[0]=='p':w.add((col[r],'pos',k[1]+1+p))          # k is in terms of the position before the step
                    elif k[0]=='s':w.add((col[r],'start',k[1]-p))
                    elif (k[1],k[2]-p)!=(col[r],0):w.add((col[r],'reg',(k[1],k[2]-p)))
            R.ops[(s,y)]=tuple(sorted(w,key=str))
        w=set()
        for i,(j,_) in enumerate(P[A.init]):
            if i>2 and i==j:
                r,p=fp((A.init,i));w.add((col[r],'pos',p) if ini[i-3][0]=='P' else(col[r],'unset',-1-p))
        R.init_ops=tuple(sorted(w,key=str))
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
def pm(k):return '' if not k else ' + %d'%k if k>0 else ' - %d'%-k
def ops(o,ind):
    return ''.join(ind+f'r{r} = '+(f'r{k[0]}{pm(k[1])}' if b=='reg' else str(k) if b=='unset' else '(ptrdiff_t)p'+pm(-k) if b=='pos' else '(ptrdiff_t)S'+pm(k))+';\n' for r,b,k in seq(o))
def val(v):return 'PCREC_UNSET' if v=='U' else '(ptrdiff_t)E'+pm(-v[1]) if v[0]=='p' else '(ptrdiff_t)S'+pm(v[1]) if v[0]=='s' else f'r{v[1]}{pm(v[2])}'
gen.ops=ops;gen.val=val
_head=gen.head
def head(m,tabs,body):
    c=_head(m,tabs,body);return c.replace('  size_t p = S;\n','  size_t p = S;\n  ptrdiff_t rt = 0; (void)rt;\n',1)
gen.head=head
_loop=gen.loop_of
def loop_of(m,i):
    """a self-loop runs its writes ONCE, at the exit: right only where the list read once says what it says read many times,
    that is where no copy reads a register the same list writes (`r1 = r2; r2 = p` is a shift). PLANT=shift drops the condition."""
    l=_loop(m,i)
    if l and PLANT!='shift' and {x[2][0] for x in l[1] if x[1]=='reg'}&{x[0] for x in l[1]}:return None
    return l
gen.loop_of=loop_of
def back(o,k):
    """the value `k` read after a step with writes o, said in terms of before it"""
    if k=='U' or k[0]=='s':return k
    if k[0]=='p':return('p',k[1]-1)
    if k[1] in o:
        b,q=o[k[1]];z=k[2]
        return('p',q-1-z) if b=='pos' else('s',q+z) if b=='start' else 'U' if b=='unset' and q+z==-1 else('c',q+z) if b=='unset' else('r',q[0],q[1]+z)
    return k
class Mach:
    """gen.py's Mach over Alloc. nodes 0..n-1; tr[i][c]=(j,ops)|None; fin[i]={next class|'eof'|'nl': values}; init {context: (node,ops)}"""
    def __init__(m,pat,flags='',utf8=False,tagged=True):
        ast,nc=tdfa.parse(pat,flags,utf8)
        if not tagged:ast,nc=tdfa.strip_caps(ast),0        # the same pattern without its groups, through the same minimizer
        nfa=tdfa.TNFA(ast,nc,anchored=True);m.nc=nc;m.nfa=nfa
        sigs={}
        for b in [None]+list(range(256)):sigs.setdefault(tdfa.sigof(nfa,b),[]).append(b)
        used=any(n[0]==tdfa.ASSERT and n[1] in('wb','nwb','lb','bos') for n in nfa.n)
        if not used:sigs={None:[None]+list(range(256))}
        raw={};fin={};init={};m.nregs=0;m.raw=0;m.unt=0
        for x,(sg,bs) in enumerate(sigs.items()):
            A=TD(nfa,sg,max_states=RAWCAP);R=Alloc(A);m.cmap=A.cmap;m.K=K=len(A.classes);m.nregs=max(m.nregs,R.nregs);m.raw+=len(A.states)
            live=lambda s:bool(A.states[s][0][0])
            def norm(t):return tuple(('U','U') if 'U' in(t.get(2*g,'U'),t.get(2*g+1,'U')) else(t[2*g],t[2*g+1]) for g in range(nc+1))
            def vec(sid,ti,reg):
                (keys,vecs),_=A.states[sid];t={}
                for q,c in zip(A.livetags(keys[ti]),vecs[ti]):t[q]='U' if c=='U' else reg(R.kind[(sid,c)])
                return norm(t)
            for s in range(len(A.states)):
                if not live(s):continue
                keys=A.states[s][0][0];cand=vec(s,len(keys)-1,lambda k:k) if keys[-1]==('M',None) else None;f={}
                for c in range(K):
                    d,_=A.step(s,c);op=R.ops[(s,c)];raw[((x,s),c)]=((x,d),op) if live(d) else None;v=cand
                    if live(d) and A.states[d][0][0][-1]==('M',None):
                        o={r:(b,k) for r,b,k in op};w=vec(d,len(A.states[d][0][0])-1,lambda k:back(o,k))
                        if w[0][1]==('p',0):v=w           # else a match that ends past E: not this span
                    if v is not None:f[c]=v
                c=A.cmap[10];d,_=A.step(s,c)          # `$` before a last newline: known only when E + 1 == n
                if live(d) and A.eof(d) is not None:
                    o={r:(b,k) for r,b,k in R.ops[(s,c)]};inv={r:q for q,r in enumerate(A.states[d][1])}
                    w=norm({t:'U' if v=='U' else('p',-1) if v=='P' else back(o,R.kind[(d,inv[v[1]])]) for t,v in A.eof(d).items()})
                    if w[0][1]==('p',0):f['nl']=w
                e=A.eof(s)
                if e is not None:
                    inv={r:c for c,r in enumerate(A.states[s][1])};f['eof']=norm({t:'U' if v=='U' else('p',0) if v=='P' else R.kind[(s,inv[v[1]])] for t,v in e.items()})
                elif cand is not None:f['eof']=cand
                fin[(x,s)]=f
            if live(A.init):init[x]=((x,A.init),tuple(R.init_ops))
        m.sigs=list(sigs.values())
        N=list(fin);key=lambda s:tuple(sorted(((str(c),v) for c,v in fin[s].items())))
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
        if PLANT in('drop','late','nocopy'):
            f={'drop':lambda o:tuple(x for x in o if x[1]=='reg'),'late':lambda o:tuple((r,b,k-1 if b=='pos' else k) for r,b,k in o),'nocopy':lambda o:tuple(x for x in o if x[1]!='reg')}[PLANT]
            m.tr=[[None if t is None else(t[0],f(t[1])) for t in r] for r in m.tr]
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
            if ok and vs and all(v=='U' or v[0]!='p' for p in vs for g in p[1:] for v in g):m.settled[i]=next(iter(vs))
        m.by=[[b for b in range(256) if m.cmap[b]==c] for c in range(K)]
    def facts(m):
        t=[(i,x) for i,r in enumerate(m.tr) for x in r if x];w=[len([o for o in x[1] if o[1]!='reg']) for _,x in t];c=[len([o for o in x[1] if o[1]=='reg']) for _,x in t]
        return dict(states=m.n,raw=m.raw,regs=m.nregs,classes=m.K,cells=m.n*m.K,steps=len(t),opsteps=sum(1 for a,b in zip(w,c) if a+b),writes=sum(w),copies=sum(c),maxops=max([a+b for a,b in zip(w,c)]+[0]))
def untagged(pat,flags='',utf8=False):
    """the match-here machine of the same pattern with no tags (raw states, one start context)"""
    ast,nc=tdfa.parse(pat,flags,utf8);nfa=tdfa.TNFA(ast,nc,anchored=True);A=TD(nfa,None,tagged=False,max_states=RAWCAP);return sum(1 for s in A.states if s[0][0])
if __name__=='__main__':
    t=time.time();p=sys.argv[3].encode('latin-1')
    try:
        try:u=untagged(p,sys.argv[2])
        except tdfa.TooBig:u='>%d'%RAWCAP
        m=Mach(p,sys.argv[2]);print(' '.join('%s=%s'%x for x in m.facts().items()),'untagged_raw=%s'%u,'%.1fs'%(time.time()-t))
    except (No,tdfa.Unsupported,tdfa.TooBig) as e:print(type(e).__name__,e,'%.1fs'%(time.time()-t))
