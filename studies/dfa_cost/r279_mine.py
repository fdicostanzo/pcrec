"""r279_mine.py -- review r279's own analysis of the timed run, written from RULE.md alone. Copied from the critic's mine.py; only the paths changed.
Run through r279_more.py. Reads results/ beside this file and the file named by $TRACE (output of `sweep.sh trace`)."""
import csv,os,statistics as S,collections
B=os.path.dirname(os.path.abspath(__file__))+'/results/'
raw=collections.defaultdict(list)
import gzip
for l in gzip.open(B+"time_all.tsv.gz","rt"):
    f=l.rstrip('\n').split('\t'); 
    if f[0]!='TIME':continue
    raw[(f[1],f[2].replace('.sub',''),f[3],f[4],f[5])].append((float(f[6]),float(f[7]),float(f[8]),float(f[9])))
M={r['name']:r for r in csv.DictReader(open(B+'machines.tsv'),delimiter='\t')}
T={}
for l in open(os.environ['TRACE']):
    f=l.rstrip('\n').split('\t')
    if f[0]!='TRACE': continue
    T[tuple(f[1:5])]=(int(f[5]),64*float(f[6]))
keys=sorted({k[:4] for k in raw})
print('points',len(keys),'launches',{len(v) for v in raw.values()})
W={};C={};H={};dW={};dC={};dH={}
for k in keys:
    a,b=[raw[k+(x,)] for x in 'AB']
    for i,(V,d) in enumerate(((W,dW),(C,dC),(H,dH))):
        ma,mb=S.median(x[i] for x in a),S.median(x[i] for x in b)
        V[k]=S.median([x[i] for x in a+b]); d[k]=abs(ma-mb)/min(ma,mb)
for n,d in (('warm',dW),('cold',dC),('hot-short',dH)): print(n,'void',sum(x>.05 for x in d.values()),'of',len(d))
fam=lambda k:M[k[0]]['family']; cells=lambda k:int(M[k[0]]['cells'])
ords=[k for k in keys if k[0] in M]
base={}
for k in ords:
    b=(fam(k),k[1],k[2],k[3])
    if b not in base or cells(k)<cells(base[b]): base[b]=k
def ratio(V,k): return V[k]/V[base[(fam(k),k[1],k[2],k[3])]]
def shipped(n):
    c,s=int(M[n]['cells']),int(M[n]['states']); return 'P16' if c<=65535 else 'I16' if s<=32000 else 'I32'
def cut(pts,size,st):
    best=None
    for t in [0]+sorted({size[k] for k in pts}):
        w=sum((size[k]>t)!=st[k] for k in pts)
        if best is None or w<best[0]: best=(w,t)
    return best
def rule34(V,d,label,pts,novoid):
    pts=[k for k in pts if not(novoid and (d[k]>.05 or d[base[(fam(k),k[1],k[2],k[3])]]>.05))]
    st={k:ratio(V,k)>=1.5 for k in pts}; bad=sum(ratio(V,k)>=3 for k in pts)
    sz={'cells':{k:cells(k) for k in pts},'tbytes':{k:T[k][0] for k in pts},'touched':{k:T[k][1] for k in pts}}
    r={n:cut(pts,s,st) for n,s in sz.items()}
    wc,t=r['cells']; ab={k[0] for k in pts if cells(k)>t}
    ty={k[0]:st[k] for k in pts if '.typical' in k[1]}
    print(label,'novoid' if novoid else 'all','n',len(pts),'stutter',sum(st.values()),'bad',bad,{n:(w,t,round(100*w/len(pts),1)) for n,(w,t) in r.items()},'above: typical',sum(ty.get(x,0) for x in ab),'of',len(ab))
sets={'shipped':[k for k in ords if k[3]=='asis' and k[2]==shipped(k[0])],'P16':[k for k in ords if k[2:]==('P16','asis')],'I16':[k for k in ords if k[2:]==('I16','asis')],'I32':[k for k in ords if k[2:]==('I32','asis')],'P32':[k for k in ords if k[2:]==('P32','asis')],'P32A':[k for k in ords if k[2:]==('P32A','asis')],'dense asis':[k for k in ords if k[3]=='asis' and k[2] in('P16','I16','I32','P32','P16A','P32A')]}
for V,d,n in((W,dW,'WARM'),(C,dC,'COLD'),(H,dH,'HOTSHORT')):
    for s,p in sets.items():
        for nv in(True,False):
            try: rule34(V,d,n+' '+s,p,nv)
            except Exception as e: print(n,s,nv,'ERR',repr(e))
# rule 2 for syn
for F in('P32A','P32'):
    s=[(int(k[0].split('_')[1]),k) for k in keys if k[0].startswith('syn_') and k[2]==F and k[0].split('_')[1]==k[0].split('_')[2]]; s.sort()
    c=[W[k] for _,k in s]; print(F,[(K,T.get(k,(0,0)),round(W[k],3),round(W[k]/c[0],2),round(W[k]/c[max(0,i-1)],3)) for i,(K,k) in enumerate(s)])
for k in keys:
    if k[0].startswith('syn_') and k[0].split('_')[1]!=k[0].split('_')[2]: print('fix',k[0],k[2],T.get(k),round(W[k],3),round(dW[k],3),'cold',C[k])
print('--- ordinary, shipped + I32/P32A ratios')
for n in M:
    if not any(k[0]==n for k in ords): continue
    o=[]
    for kind in('hot','typical','adversarial'):
        k=(n,f"{M[n]['family']}.{kind}.test",shipped(n),'asis')
        o.append(f"{W[k]:.2f}ns x{ratio(W,k):.2f} c{C[k]:.0f} x{ratio(C,k):.2f} h{H[k]:.0f}x{ratio(H,k):.2f} tb{T[k][1]/1024:.0f}K")
    print(n,M[n]['cells'],shipped(n),' | '.join(o))
print('--- step across 65535: I16/P16')
for k in ords:
    if k[2:]==('I16','asis') and k[:2]+('P16','asis') in W: 
        q=k[:2]+('P16','asis'); print(k[0],k[1],round(W[k]/W[q],2),'cold',round(C[k]/C[q],2))
