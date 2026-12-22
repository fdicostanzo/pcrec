"""ansgrow.py: answers against libpcre2 (every start offset) and growth, for S6 (final SPAN) on its movers, the price rule's movers, and generated shapes."""
import sys,os,pickle,random,collections; Z='/var/tmp/pcrec-pcrec/scratch/looklocdes3/'; sys.path[:0]=[Z,Z+'k/kit/']; import kit,keep,pair,growk
from concurrent.futures import ThreadPoolExecutor
B={'N':dict(PROTO_DENY='1'),'S':dict(PROTO_PAIR='2',PROTO_R8='2',PROTO_KEEP='1')}
def moved(p,c):
    a=[subprocess_c(B[k],c,p) for k in 'NS']; return a[0] is not None and a[0]!=a[1]
def subprocess_c(env,c,p):
    import subprocess
    q=p if isinstance(p,bytes) else p.encode('utf8','surrogateescape')
    if b'\0' in q: return None
    r=subprocess.run([pair.P,'--features','all','-p','rx']+growk.CF[c]+['-o','-','--pattern',q],capture_output=True,env=dict(os.environ,**env)); return r.stdout if r.returncode==0 else None
q=random.Random(1250)
CI=[f'(?<={a}){b}{c}{d}' for a in('[ab]c','x[yz]','(?i:ab)','(?i:k)=','[=:] ','é','[éè]') for b in('host','e','(?i:key)','[0-9]','done') for c in('','\\w*','(\\w)\\1') for d in('',';','(?=x)')]
LAN=['(?i)'+w for l in 'cs pl tr de es'.split() for w in pair.words(l,lambda x:not x.isascii(),12,1260)[0]]
pop=[(p,'byte') for p in keep.C+q.sample(CI,60)+q.sample(keep.G,60)]+[(p,'ub') for p in q.sample(CI,60)+LAN]+[(p,'ubfpf') for p in q.sample(CI,30)]+[(p,'fpf') for p in q.sample(CI,30)]
bm=[r for r in pickle.load(open(Z+'bymov2.pkl','rb'))]; pop+=[(r[0],'byte') for r in bm if r[1][0]]+[(r[0],'ub') for r in bm if r[2][0]]
with ThreadPoolExecutor(2) as ex: M=[x for x,m in zip(pop,ex.map(lambda x:moved(*x),pop)) if m]
print('asked',len(pop),'moved',len(M),collections.Counter(c for _,c in M),flush=True)
def one(x):
    p,c=x
    try: a=kit.ans('L3','S6',c,p,iters=300)
    except Exception as e: a='EXC '+str(e)[:80]
    return x,a
with ThreadPoolExecutor(2) as ex: R=list(ex.map(one,M))
ok=[a for _,a in R if a.startswith('rc=0')]; print('answers: patterns ok',len(ok),'cells',sum(int(a.split()[1]) for a in ok),'hits',sum(int(a.split()[2]) for a in ok))
for x,a in R:
    if not a.startswith('rc=0'): print('  ',x,a[:200])
