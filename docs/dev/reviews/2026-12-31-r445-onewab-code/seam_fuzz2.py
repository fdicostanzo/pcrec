import sys;sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/crit-onewab-code/seam')
from m import *
def rmach(R):
    cmap=R.choice([(0,1,2,3,4),(0,1,2,3,3),(0,0,1,2,3),(0,0,1,2,2),(0,1,1,2,1),(0,1,2,2,0)])
    ncl=max(cmap)+1;cs=[sum(1<<i for i in range(5) if cmap[i]==c) for c in range(ncl)]
    ns=R.randint(1,5);nr=R.randint(0,3)
    lists=[[]]+[[(R.randrange(3),R.choice([REG,CONST,POS,POS,START]),R.randrange(3),R.randint(-2,2)) for _ in range(R.randint(1,3))] for _ in range(4)]
    L=lambda p=.4:R.randint(1,4) if R.random()<p else 0
    over=lambda:R.choice([FAIL,DONE,DONE]+[READ(v) for v in range(nr)])
    st=[]
    for i in range(ns):
        s=St();style=R.random()
        s.end=(over(),L())
        if R.random()<.12: 
            st.append(s);continue
        k=R.choice([1,1,2,2,3,4]) if style>.2 else 1
        gos=[]
        for _ in range(k):gos.append((R.randrange(ns) if R.random()<.7 else over(),L(.35 if style>.2 else .1)))
        gos=list(dict.fromkeys(gos));ways={};stay=0
        loop=R.random()<.5 and style>.2;total=R.random()<.6
        for c in cs:
            q=R.random()
            if loop and q<.4: stay|=c
            elif not total and q<.5: pass
            else:
                g=R.choice(gos);ways[g]=ways.get(g,0)|c
        w=[[v,*g] for g,v in ways.items()]
        # newline out of its class: from the loop into a way (or beside one other way)
        ncl_=cs[cmap[3]]
        if ncl_!=N and R.random()<.5:
            if stay&N:
                stay&=~N;g=R.choice(gos+[(i,0)])
                if not any(x[1:]==list(g) for x in w) : w.append([N,*g])
                elif len(w)==0: pass
                else:
                    x=[x for x in w if x[1:]==list(g)][0];x[0]|=N
            elif len(w)==1 and w[0][0]&N and w[0][0]!=N and tuple(w[0][1:])!=(i,0):
                w[0][0]&=~N;w.append([N,i,0])
        s.stay=stay;s.way=w
        if stay and R.random()<.5:s.sw=L(1)
        if w:
            if R.random()<.4:s.writes=L(1)
            if R.random()<.3:s.end=(s.end[0],s.writes)
            if R.random()<.15 and len(w)==1 and w[0][1]<0:s.end=(w[0][1],s.writes);w[0][2]=0
            if R.random()<.3 and style>.2:s.last_nl=(R.choice([over(),R.randrange(ns)]),L())
        if R.random()<.3 and style>.2:
            if R.random()<.5:s.end_nl=(over(),L())
            gs=list(dict.fromkeys((over(),L(.3)) for _ in range(R.randint(1,3))));e={}
            for c in cs:
                if R.random()<.85:g=R.choice(gs);e[g]=e.get(g,0)|c
            s.end_way=[[v,*g] for g,v in e.items()]
            if not s.end_way: s.end_way=[[cs[0],FAIL,0]]
        if s.last_nl and not any(x[0]&N for x in s.way): s.last_nl=None
        if style<=.2: s.writes=0;s.last_nl=None;s.end=(DONE if R.random()<.8 else FAIL,0);s.end_way=[];s.end_nl=None
        st.append(s)
    def go():return (R.randrange(ns) if R.random()<.9 else over(),L(.3))
    start=[]
    for wh in range(3):
        if R.random()<.7:
            ways=[[0,*go()]]
            if wh and R.random()<.4:
                gs=list(dict.fromkeys(go() for _ in range(3)));e={}
                for c in cs:
                    if R.random()<.9:g=R.choice(gs);e[g]=e.get(g,0)|c
                ways=[[v,*g] for g,v in e.items()] or ways
            start.append((wh,ways))
    if len(start)==3 and R.random()<.3:start[1]=(1,[list(start[0][1][0])])
    return dict(cmap=cmap,nread=nr,lists=lists,st=st,start=start)
seed,nm,L=int(sys.argv[1]),int(sys.argv[2]),4
TX=[bytes(t) for n in range(L+1) for t in itertools.product(CH,repeat=n)]
tot=und=bad=0;ref={};shown=0
for ty in ('ptrdiff_t','__SIZE_TYPE__'):
    R=random.Random(seed);ms=[rmach(R) for _ in range(nm)]
    so,rf=build(ms,f'fz{seed}_{ty[:4]}',ty);
    if so is None: continue
    for v in rf.values():ref[v.split(':')[-1]]=ref.get(v.split(':')[-1],0)+1
    for k,m in enumerate(ms):
        if k in rf: continue
        rr=random.Random(k);wrong=0
        for t in rr.sample(TX,150)+TX[:31]:
            end=rr.randint(0,len(t)) if rr.random()<.5 else len(t);s=0 if rr.random()<.5 else rr.randint(0,end);f=rr.randint(0,s)
            try:w=run(m,t,end,s,f)
            except Undef:und+=1;continue
            g=call(so,k,t,end,s,f);tot+=1
            if g[0]!=w[0] or g[1]!=w[1]:
                wrong+=1
                if wrong==1 and shown<4:shown+=1;print('WRONG',ty,k,t,end,s,f,'got',g,'want',w)
        bad+=wrong>0
print('asked',tot,'undefined',und,'machines wrong',bad,'refused',ref)
