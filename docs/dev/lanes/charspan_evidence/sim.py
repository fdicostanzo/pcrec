"""point 4: the proposed tables, walked as tables (rows are data: name, condition, what it gives) over the corpus patterns that have a class with characters
over 0x7F (census4.tsv of the paused design: pattern, --ucp, summed byte cost, today's form) and a generated set.
usage: sim.py CENSUS OUT.tsv [N generated]"""
import gc,sys,os,random,collections,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cs
CAP=4000                       # states of one machine: over it the build declines (a stand-in for the tree's caps)
LINE={'min-size':12,'size':12,'balanced':68,'speed':227,'max-speed':None}      # rev 4's proposal, not ruled
def cost(iv):                  # states of one character's minimal byte automaton (D227 add. 1), from a set of code points
    memo={}
    def nd(t):return memo.setdefault(t,len(memo)+1)
    def sub(base,k):
        if k==0:return -1 if base in iv else 0
        t=tuple(sub(base+(i<<(6*(k-1))),k-1) for i in range(64))
        return nd(t) if any(t) else 0
    for lo,hi,k in((0x80,0x7ff,1),(0x800,0xffff,2),(0x10000,0x10ffff,3)):
        for b in range(lo>>(6*k),(hi>>(6*k))+1):
            sub(b<<(6*k),k)
    return 1+len(memo)
def facts(p,ucp,known=None):
    f={'pattern':p,'ucp':ucp,'cost':known};t0=time.time()
    try:tree=cs.P(p[6:] if p.startswith('(*UCP)') else p,ucp or p.startswith('(*UCP)')).tree
    except cs.No as e:f['no']=str(e);return f
    except Exception as e:f['no']='parser: '+str(e)[:40];return f
    K=cs.Kinds(tree);f['tree']=tree;f['kinds']=K.charkinds;f['planes']=len(K.planes)
    if known is None:
        c=[0]
        def g(t,m):
            if t[0]=='c':
                h=frozenset(x for x in t[1] if x>127)
                if h:
                    z=hash(h)
                    if z not in CM:CM[z]=cost(h)
                    c[0]+=m*CM[z]
            elif t[0] in('cat','alt'):[g(x,m) for x in t[1]]
            elif t[0]=='rep':g(t[1],m*(t[3] if t[3] is not None else max(1,t[2])))
        g(tree,1);f['cost']=c[0]
    # facts today's tables already read
    ctx=[];cs.walk(tree,lambda t:ctx.append(t) if t[0]=='k' else None)
    f['forced']=any(t[3]=='wb' and any(x>127 for x in t[1]) for t in ctx)
    f['anchor']=any(t[3] in('bot','bolm') for t in ctx);f['look']=any(t[3] in('prev','next') for t in ctx)
    if f['planes']>8:f['over']='sets';return f
    try:
        F,sd,one=cs.machine(tree,K,cap=CAP);F,sd=cs.minimize(F,sd,one);f['fwd']=len(F);f['one']=one
        R=[]
        if not one:R,rs,_=cs.machine(tree,K,rev=True,cap=CAP);R,rs=cs.minimize(R,rs,False)
        f['rev']=len(R)
    except cs.TooMany:f['over']='states';return f
    r0=F[sd[K.END]]
    f['pinned']=len(set(sd))==1 and all(x[1] for a,x in enumerate(r0) if a!=K.BADC)
    ch=range(K.charkinds)
    f['landing']=one and not f['pinned'] and len(set(sd))==1 and all(r0[a][0]==sd[0] and not r0[a][3] or r0[a][3] and (r0[a][0]<0 or (all(x[1] for x in F[r0[a][0]]) )) for a in ch)
    W=[];cs.walk(tree,lambda t:W.append(t) if t[0]=='c' else None)
    def fix(t):
        if t[0]=='c':
            w=set(1 if x<128 else 2 if x<0x800 else 3 if x<0x10000 else 4 for x in t[1]);return w.pop() if len(w)==1 else None
        if t[0]=='k':return 0
        if t[0]=='cat':q=[fix(x) for x in t[1]];return None if None in q else sum(q)
        if t[0]=='alt':q=set(fix(x) for x in t[1]);return q.pop() if len(q)==1 else None
        q=fix(t[1]);return q*t[2] if q is not None and t[2]==t[3] else None
    f['fixed']=fix(tree) is not None
    f['loops']=sum(1 for r,i in zip(F,range(len(F))) if any(x[0]==i for x in r[:K.charkinds]))
    f['states']=f['fwd']+f['rev'];f['sec']=time.time()-t0
    return f
CM={}
# ---------------------------------------------------------------- THE TABLES: (row, condition on facts and dial, gives)
STEP=[('settled',     lambda f,d:f['today'] in('empty','cover'),'byte'),            # a LOCATE row already answered without walking characters
      ('forced',      lambda f,d:f['forced'],'character'),
      ('start-anchored',lambda f,d:f['anchor'],'byte'),
      ('declined',    lambda f,d:f.get('over'),'byte'),
      ('wide-class',  lambda f,d:LINE[d] is not None and f['cost']>LINE[d],'character'),
      ('byte-step',   lambda f,d:True,'byte')]
RECOVER=[('pinned',         lambda f,d:f['pinned'],0),('end-minus-width',lambda f,d:f['fixed'],0),('landing',lambda f,d:f['landing'],0),
         ('one-start',      lambda f,d:f['one'],0),('reverse-pass',lambda f,d:True,0)]
CODE={'min-size':4,'size':4,'balanced':16,'speed':16,'max-speed':16}      # pick.txt: past 16 states code gains nothing over rows and is larger
REPR=[('state-code',     lambda f,d:f['states']<=CODE[d],0),('premultiplied',lambda f,d:d!='min-size' and f['states']*(f['kinds']+3)<65535,0),('indexed',lambda f,d:True,0)]
EDGE=[('self-loop',lambda f,d:f['loops']>0,0),('table-walk',lambda f,d:True,0)]
KIND=[('char-kinds',lambda f,d:f['planes']<=8,0),('site',lambda f,d:True,0)]
def pick(T,f,d):
    for n,c,g in T:
        if c(f,d):return n,g
CLS=[r'\p{L}',r'\p{Lu}',r'\p{Ll}',r'\p{N}',r'\p{P}',r'[^\p{L}]',r'\p{Greek}',r'[\p{L}\d_]',r'[а-я]',r'[à-ö]',r'\p{Han}',r'[éèê]',r'\P{Lu}',r'[^@]',r'.',r'(?i:ж)',r'\p{Sc}']
LIT=['@',':','-',' ','é','foo','x','->','ж',r'\d',r'[.?!]','[a-z]',r'\n']
def gen(r):
    o=''
    for i in range(r.choice([1,1,2,2,3])):
        a=r.choice(CLS)+r.choice(['','+','+','*','{2,5}','?','+?','{2,30}','{3}','{0,8}'])
        if r.random()<.2:a='(?:%s%s)%s'%(a,r.choice(LIT),r.choice(['+','{2,4}','*','{3,8}']))
        o+=(r.choice(LIT) if r.random()<.45 else '')+a
    if r.random()<.5:o+=r.choice(LIT)
    x=r.random()
    if x<.06:o='^'+o
    elif x<.14:o=r.choice([r'(?<=@)',r'(?<!\p{L})',r'\b'])+o
    if x>.9:o+=r.choice(['$',r'\z',r'\b',r'(?=@)'])
    if .8<x<.88:o+='|'+r.choice(CLS)+r.choice(LIT)
    return o
if __name__=='__main__':
    pop=[];seen=set()
    for l in open(sys.argv[1]):
        if l[0]=='#':continue
        q=l.rstrip('\n').split('\t')
        if int(q[2])>0 and (q[1],q[-1]) not in seen and '\\x0a' not in q[-1][:0]:seen.add((q[1],q[-1]));pop.append((q[0],q[-1],'ucp' in q[1],int(q[2]),q[4]))
    cs.STAND={};r=random.Random(11);n=int(sys.argv[3]) if len(sys.argv)>3 else 400;g=set()
    while len(g)<n:
        u=r.random()<.25;g.add((gen(r),u))
    pop+=[('generated',p,u,None,'-') for p,u in sorted(g)]
    out=open(sys.argv[2],'w');no=collections.Counter();t0=time.time()
    for j,(s,p,u,c,today) in enumerate(pop):
        if j%8==0:gc.collect()
        try:f=facts(p,u,c)
        except (RecursionError,MemoryError) as e:no[s,'limit of the simulation']+=1;continue
        if 'no' in f:no[s,f['no'].split(' ')[0]]+=1;continue
        f['today']=today.split('/')[0]
        row=[s,p,'ucp' if u else'-',str(f['cost']),today,str(f['kinds']),str(f['planes']),str(f.get('fwd','over')),str(f.get('rev','')),'one' if f.get('one') else'many',f.get('over') or'-']
        for d in LINE:row.append(pick(STEP,f,d)[0])
        if not f.get('over'):
            for T in(RECOVER,REPR,EDGE,KIND):row.append(pick(T,f,'balanced')[0])
        out.write('\t'.join(row)+'\n');out.flush()
    print('with a stand-in property',sum(cs.STAND.values()));print('patterns',len(pop),'not taken by the simulation\'s parser:',sum(no.values()),dict(no),'%.0fs'%(time.time()-t0))
