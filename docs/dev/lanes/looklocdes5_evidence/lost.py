"""does SPAN, with KEEP's corrected row, drop a needed byte's test that today's C (KEEP and PAIR on) makes? tested = every memchr byte and rq_set member; a byte the new run compares exactly counts as kept"""
import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes5'); sys.dont_write_bytecode=True
from lab5 import *
s=open(D+'span5cost.py').read(); i=s.index("L=['(?<=key"); exec(s[i:s.index('EV=[')]); M=pickle.load(open(D+'mv.pkl','rb'))
def tested(v):
    t=v[1].decode('latin1'); o={int(x) for x in re.findall(r'memchr\([^;]*?, *(\d+),',t)}
    for m in re.findall(r'rq_set\[\] = \{([^}]*)\}',t): o|={int(x) for x in re.findall(r'\d+',m)}
    return o
def run(v): return {int(x,16) for x in re.findall(r'(?<![\[\-0-9a-f])[0-9a-f]{2}(?![\]\-])',re.sub(r'\[[^\]]*\]',' ',re.sub(r'([0-9a-f]{2})(?=[0-9a-f\[@])',r'\1 ',st(v)['run'].split('@')[0]+' ')))}
for c in('byte','ub'):
    for A,B in(('PK','SK'),('P','SN')):
        L=movers(A,B,c,P+G)+M[c,'PK','SK']; bad=[p for p in L if tested(comp(A,c,p))-tested(comp(B,c,p))-run(comp(B,c,p))]
        print(c,A,'->',B,'movers',len(L),'lose a test',len(bad),bad[:4],flush=True)
L=[p for p in P if comp('OLD','byte',p)[1]!=comp('SK','byte',p)[1]]; print('C differs from rev 4 prototype',len(L),'engine and scan',collections.Counter((st(comp('SK','byte',p))['eng'],st(comp('SK','byte',p))['scan']) for p in L),'same set of tests',sum(tested(comp('OLD','byte',p))==tested(comp('SK','byte',p)) for p in L))
for c in('byte','ub'):
    L=movers('PK','SK',c,P+G)+M[c,'PK','SK']
    for p in L:
        d=tested(comp('PK',c,p))-tested(comp('SK',c,p))-run(comp('SK',c,p))
        if d: print(c,p,'only today',sorted(d),'today',st(comp('PK',c,p))['run'],st(comp('PK',c,p))['mc'],'| after',st(comp('SK',c,p))['run'],st(comp('SK',c,p))['mc'])
