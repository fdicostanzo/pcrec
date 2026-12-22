"""KEEP, corrected rule: movers by kind, price on files, generated movers dense/real/growth/answers, named cells, F2's witness, the two switches"""
import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes5'); sys.dont_write_bytecode=True
from lab5 import *
import lab5
LD='/home/pcrec/projects/pcrec/worktrees/looklocdes5/docs/dev/lanes/'
M=pickle.load(open(D+'mv.pkl','rb')); F=['a_english','a_csource','a_apache','d_synthlog','json','s_byte_keyvalue','s_byte_randprint']
for c in('byte','ub','utf8','vm','fpf','ubvm','ubfpf'):
    m=M.get((c,'N','K')) or movers('N','K',c,C); print(c,'movers',len(m),collections.Counter('lone test' if st(comp('N',c,p))['why']=='dominated' else 'in front of the run' for p in m),flush=True)
def price(c,ms,fs,l):
    with ThreadPool(4) as t: q=t.map(lambda x:(x,cost('N',c,x[0],x[1]),cost('K',c,x[0],x[1])),[(p,f) for p in ms for f in fs],2)
    r=sorted((x[2][0]/x[1][0],x[0]) for x in q); print(l,c,'patterns',len(ms),'cells',len(r),'mean x%.4f slower %d faster %d worst x%.2f'%(gm([x[0] for x in r]),sum(x[0]>1.05 for x in r),sum(x[0]<.95 for x in r),r[-1][0]),r[-1][1],'answers differ',sum(x[1][1]!=x[2][1] for x in q),flush=True); return q
for c in('byte','utf8','ub'): price(c,M[c,'N','K'],[T+f for f in F],'corpus movers')
os.environ['DRAW']='1'; src=open(LD+'looklocdes4_evidence/gen.py').read(); src=src[src.index("H=[('(?<=key"):src.index('mode,c,A,B=')]
PP={}
for dr in('1','2'):
    os.environ['DRAW']=dr; g={'os':os}; exec(src,g); PP[dr]=g['P']
for dr in('1','2'):
    for c in('byte','ub'):
        P=PP[dr]; mv=movers('N','K',c,list(P)); random.Random(7).shuffle(mv); print('generated draw',dr,c,len(P),'moved',len(mv),'refused',sum(comp('K',c,p)[0]!=0 for p in mv))
        for nm in('tight','spaced'):
            r=[]
            with ThreadPool(4) as t:
                def one(p):
                    tx=P[p]+b'\n'+(b'mnopr uvw 3\n'*4 if nm=='spaced' else b''); f=K+'tmp/dn_'+hashlib.sha256(tx).hexdigest()[:16]
                    if not os.path.exists(f): z=tmp(f); open(z,'wb').write(tx*(65536//len(tx))); os.rename(z,f)
                    a,k=cost('N',c,p,f),cost('K',c,p,f); return k[0]/a[0],p,int(a[1].split()[0]),a[1]!=k[1]
                r=[x for x in t.map(one,mv[:300],2) if x[2]>100]
            r.sort(); print('  ',nm,'cells',len(r),'mean x%.4f'%gm([x[0] for x in r]),'worst x%.2f %s'%r[-1][:2],'answers differ',sum(x[3] for x in r),flush=True)
        if dr=='1':
            for f in('a_english','a_csource','a_apache','s_byte_keyvalue'): price(c,mv[:150],[T+f],f)
        def gr(p):
            e=P[p]; t=[(b'',e[:-1]+b' ',b''),(b'',e[:-1]+b' ',e[-1:]),(b'',e[:4],e[-1:]+b'#'),(b'',e+b' ',b'!')]
            return p,loads('N',c,p,t),loads('K',c,p,t)
        S=mv[:75]
        with ThreadPool(4) as t: G=t.map(gr,S,1)
        f=lambda l:l[2]/max(l[0],1); new=[(p,x,y) for p,X,Y in G for x,y in zip(X,Y) if f(y)>4.4*2 and not f(x)>4.4*2 or f(y)>4.4 and not f(x)>4.4]
        print('   growth texts',4*len(S),'new',len(new),new[:3],collections.Counter(st(comp('N',c,p))['scan'] or 'none' for p in S),flush=True)
        with ThreadPool(4) as t: Q=t.map(lambda p:ans('K',c,p,150),mv[:60],2)
        ok=[q for q in Q if q.startswith('rc=0')]; print('   answers',len(ok),'of',len(Q),'cells',sum(int(q.split()[1]) for q in ok),[q[:60] for q in Q if not q.startswith('rc=0')][:3],flush=True)
for c in('byte','utf8','ub'):
    with ThreadPool(4) as t: Q=t.map(lambda p:ans('K',c,p,200),M[c,'N','K'],2)
    ok=[q for q in Q if q.startswith('rc=0')]; print('corpus answers',c,len(ok),'of',len(Q),'cells',sum(int(q.split()[1]) for q in ok),[q[:60] for q in Q if not q.startswith('rc=0')][:3],flush=True)
p='(?<=key=)[a-z]+[^#]*zbcdefghijklmnopqrs[^#]*z(?:$|^)'
print('F2 witness utf8',loads('N','utf8',p,[(b'',b'key=ab ',b'')]),loads('K','utf8',p,[(b'',b'key=ab ',b'')]))
for p,u,s in(('(?<=key=)[a-z]+[^#]*d(?:$|^)',b'key=ab ',b''),('(?<=key=)[a-z]+[^#]*d(?:$|^)',b'key=ab ',b'#d'),('(?<=key=)[a-z]+[^#]*d[^#]*;(?:$|^)',b'key=ab ;',b'')):
    print('K199',p,u,s,{a:[round(ins(a,'byte',p,u,s,n,1)[0]*n/1e6,2) for n in(4096,16384,65536)] for a in('N','K')})
for c,p,u,A in(('byte','(?<=key=)[a-z ]*,',b'key=on ',('N','K')),('byte','(?i:t)e +y',b'te ',('N','P','PK')),('byte','(?<=id=)[a-z ]*,',b'id=on ',('N','SN','SK')),('byte','(?<=key=)on[a-z ]*,',b'key=on ',('N','SN','SK')),('byte','(?<=ref=)[;#]up[a-z ]*,',b'ref=#up ',('N','SN','SK')),('ub','(?<=id=)[a-z ]*,',b'id=on ',('N','SN','SK'))): print('fault',c,p,{a:round(ins(a,c,p,u)[0],3) for a in A})
Z=[('(?<=key=)[a-z ]*,','s_byte_keyvalue'),('(?<=key=)[a-z ]*,','a_english'),('foo\\d*,','a_english'),('q=[^&]*&','a_english'),('(?<=ab|b)\\d*e','a_csource'),('(?<=ab|b)a','json')]
for p,f in Z: x,y=cost('N','byte',p,T+f),cost('K','byte',p,T+f); print('named',p,f,round(x[0],3),round(y[0],3),'x%.3f'%(y[0]/x[0]))
for u in(b'foo12,',b'foo12,'+b'mnopr uvw 3\n'*4): f=K+'tmp/nm_'+hashlib.sha256(u).hexdigest()[:9]; open(f,'wb').write(u*(1048576//len(u))); print('dense foo\\d*,',u[:12],round(cost('K','byte','foo\\d*,',f)[0]/cost('N','byte','foo\\d*,',f)[0],3))
# the switch alone, and with no-fd-pres-g1, against srcN (the same tree without the row)
lab5.ARM['T']=(R+'srcN/build/pcrec' if os.path.exists(R+'srcN/build/pcrec') else R+'bin/N',{},[])
print('base',lab5.ARM['T'][0])
s=lambda t:re.sub(rb'(?m)^.*(FINDINGS|RX_MEMFN_OPTS|memfn=).*$',b'',t)
for c in CFG:
    for x in((),('--memfn=no-fd-pres-g1',)):
        def d(p):
            a=comp('T',c,p,x)
            k=comp('N',c,p) if not x else comp('Nx',c,p)
            return p if a[0]!=k[0] or a[0]==0 and s(a[1])!=s(k[1]) else None
        lab5.ARM['Nx']=(S,{'PROTO_DENY':'1'},['--memfn=no-lone-byte,no-fd-pres-g1'])
        L=C if c in('byte','utf8','ub') else C[::3]
        with ThreadPool(4) as t: r=[p for p in t.map(d,L,8) if p is not None]
        print('switch',c,x,'asked',len(L),'differ from the tree without the row',len(r),r[:2],flush=True)
