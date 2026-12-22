import sys,pickle,random,math,os; Z='/var/tmp/pcrec-pcrec/scratch/looklocdes3/'; sys.path.insert(0,Z); import keep,pair,growk
from concurrent.futures import ThreadPoolExecutor
g=lambda v:math.exp(sum(map(math.log,v))/len(v)) if v else 0
R=[r for r in pickle.load(open(Z+'keep.pkl','rb'))['generated','byte'] if r[3]]; q=random.Random(1240); S=q.sample(R,60)
X='/var/tmp/pcrec-pcrec/scratch/looklocdes2/t/'; F=[X+f for f in sys.argv[1:]]
js=Z+'t/json'
if not os.path.exists(js): open(js,'wb').write(open('/home/pcrec/projects/pcrec/docs/dev/optloop/wf/wf_census.json','rb').read()[:1<<20])
F.append(js)
def one(r):
    p=r[0]; o={}; b=int(r[6])
    E={a:pair.exe(keep.comp('byte',keep.A[a],p)[0]) for a in 'NSK'}
    for f in F:
        n=os.path.getsize(f); v={}
        for a,e in E.items(): z=pair.ins(e,f,0)[0]; x,t=pair.ins(e,f,2); v[a]=((x-z)/2/n,t)
        o[f]=v
    # one text without the byte, dense in the lookbehind and head; one search's loads
    lb=p[4:p.index(')')].encode(); hd=p[p.index(')')+1:].split('[')[0].split('\\')[0].split('.')[0].encode() or b'acc'
    gr={a:growk.loads(pair.P,'byte',keep.A[a],p,[(b'',lb+hd+b' ',b''),(b'',lb,b''),(b'',lb+hd+b' ',bytes([b]))])[1] for a in 'NSK'}
    return p,o,gr
with ThreadPoolExecutor(4) as ex: O=list(ex.map(one,S))
pickle.dump(O,open(Z+'keepcost.pkl','wb'))
print('answers differ',sum(len({v[1] for v in x.values()})>1 for _,o,_ in O for x in o.values()))
for f in F:
    for a,b in(('S','N'),('K','N'),('K','S')):
        v=[max(o[f][a][0],1e-3)/max(o[f][b][0],1e-3) for _,o,_ in O]; print(f.split('/')[-1].ljust(12),a,'over',b,'lose %d gain %d mean x%.3f worst x%.2f'%(sum(x>1.05 for x in v),sum(x<.95 for x in v),g(v),max(v)))
for i,t in enumerate(('lookbehind+head, byte absent','lookbehind alone','lookbehind+head, byte at the end')):
    for a in 'NSK':
        L=[gr[a][i] for _,_,gr in O]; print(t,a,'worst growth 4n x%.1f'%max(l[2]/max(l[0],1) for l in L),'median loads at 8 KiB',sorted(l[2] for l in L)[len(L)//2],'max',max(l[2] for l in L))
