"""growth of SPAN rev 5 by row and kind of scan: loads of one search at 2, 4, 8 KiB; SK against PK (KEEP and PAIR on both). New growth: above x4.4 where today is not. rowshape.py's grid (same seed) and the [=:] and class-ended lookbehinds; then the two give-ups"""
import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes5'); sys.dont_write_bytecode=True
from lab5 import *
LD='/home/pcrec/projects/pcrec/worktrees/looklocdes5/docs/dev/lanes/'
src=open(LD+'looklocdes3_evidence/rowshape.py').read()
exec(src[src.index("T={'user='"):src.index('def one(a)')].replace('T={','TX={').replace('in T:','in TX:'))
TX.update({'[=:] ':b'a= h: ','[ab]c':b'ac bc ','key[=:]':b'key=ab '})
ex=[(l+h+m+t,k) for l,k in(('(?<=[=:] )','[=:] '),('(?<=[ab]c)','[ab]c'),('(?<=key[=:])','key[=:]')) for h in('host','e','[0-9]','') for m in('','[a-z ]*','([^;]*)') for t in('d',',','d(?:$|^)')]
J=[(p,c) for p in pats for c in('byte','vm','fpf')]+[(p,'ub') for p in pats if p[1] in('é','clé=','key=')]; q.shuffle(J)
J=[(p,c) for p in named for c in('byte','vm','fpf','ub')]+J[:900]+[(p,c) for p in ex for c in('byte','ub')]; J=list(dict.fromkeys(J))
def one(a):
    (p,lb),c=a; u=TX[lb]; nb=[x for x in('host=','d',',','h','q') if x in p.split(')',1)[1]]; d=(nb[0] if nb else 'd').encode()
    x,y=comp('PK',c,p),comp('SK',c,p)
    if x[0] or y[0]: return a,None,None
    s=st(y)
    if x[1]==y[1]: return a,s,'same C'
    t=[(b'',u,b''),(d+b' ',u,b''),(b'',u,d)]
    try: return a,s,(loads('PK',c,p,t),loads('SK',c,p,t))
    except Exception as e: return a,s,'EXC '+str(e)[:60]
with ThreadPool(4) as t: Q=[r for r in t.map(one,J,4) if r[1]]
cell=collections.defaultdict(lambda:[0,0,0]); f=lambda l:l[2]/max(l[0],1)
for (p,c),s,v in Q:
    k=cell[s['row'],{'byte':'default','ub':'default','vm':'forced VM','fpf':'hybrid'}[c]+'/'+(s['scan'] or '-')]; k[0]+=1
    if v=='same C': continue
    if isinstance(v,str): print(p,c,v); continue
    k[1]+=1; n=[(x,y) for x,y in zip(*v) if f(y)>4.4 and not f(x)>4.4]; k[2]+=bool(n)
    if n: print('NEW GROWTH',p[0],c,s['row'],n)
print('asked',len(Q),'moved',sum(k[1] for k in cell.values()),'texts',3*sum(k[1] for k in cell.values()),'new growth',sum(k[2] for k in cell.values()))
for k,v in sorted(cell.items()): print('  %-16s %-26s asked %d moved %d new %d'%(*k,*v))
E=open(LD+'looklocdes2_evidence/giveup.py').read(); exec(E[E.index('C=[('):E.index('for p,a,b in C')])
for p,a,b_ in C:
    for arm in('N','PK','SK'):
        with tempfile.TemporaryDirectory(dir=K+'tmp') as d:
            open(d+'/rx.c','wb').write(comp(arm,'byte',p)[1]); open(d+'/rx.h','w').write('#include "rx.c"\n'); open(d+'/a.c','w').write(D)
            subprocess.run(['gcc','-O2','-w','-I'+d,d+'/a.c','-o',d+'/a','-lpcre2-8'],check=True); print(p,arm,subprocess.run([d+'/a',p,a,b_],capture_output=True,text=True,timeout=100).stdout.strip(),flush=True)
