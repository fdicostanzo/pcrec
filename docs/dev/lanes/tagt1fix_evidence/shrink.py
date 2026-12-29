import sys,os,itertools,random
sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/tagt1fix')
import ask, finish_pops as P
from concurrent.futures import ProcessPoolExecutor
S='/var/tmp/pcrec-pcrec/scratch/tagt1fix';H=S+'/out.05265ee7/pcrec-harness'
r=random.Random(3)
def subsof(al,utf):
    return [''.join(x).encode() for k in range(6) for x in itertools.product(al,repeat=k)]+[''.join(r.choice(al) for _ in range(r.randrange(6,16))).encode() for _ in range(600)]
def red(a):
    p,m,utf,al=a
    subs=subsof(al,utf)
    os.environ['PCREC_MUT']='0'
    try: x=ask.F.one((p,'',p.encode(),utf,subs))
    except Exception: return False
    if x[3] or 'wrong' in x[4]: return False
    os.environ['PCREC_MUT']=str(m)
    y=ask.F.one((p,'',p.encode(),utf,subs))
    return bool(y[3] or 'wrong' in y[4])
def shrink(ex,p,m,utf,al):
    if not red((p,m,utf,al)): return None
    while True:
        c={p[:i]+p[j:] for i in range(len(p)) for j in range(i+1,min(len(p),i+14)+1)}
        c|={p[:i]+x+p[i+1:] for i in range(len(p)) for x in 'ab.' if p[i] not in 'ab.()?:|*+{},'}
        c|={p[:i]+p[i+1:j]+p[j+1:] for i in range(len(p)) if p[i]=='(' for j in range(i+1,len(p)) if p[j]==')'}
        c|={p[:i]+p[i+3:j]+p[j+1:] for i in range(len(p)) if p[i:i+3]=='(?:' for j in range(i+3,len(p)) if p[j]==')'}
        c=sorted(c,key=lambda q:(len(q),q))
        q=None
        for i in range(0,len(c),64):
            b=c[i:i+64]
            hit=[x for x,y in zip(b,ex.map(red,[(x,m,utf,al) for x in b])) if y]
            if hit: q=hit[0]; break
        if not q or (len(q),q)>=(len(p),p) : return p
        p=q
if __name__=='__main__':
    ask.setup(H,S+'/w5')
    pats={n:(p.decode(),u) for n,f,p,u,s in itertools.islice(P.anchored(7,40,True),40)}
    big={x[0]:x[2].decode() for x in P.big28(mut=1)}
    with ProcessPoolExecutor(8,initializer=ask.setup,initargs=(H,S+'/w5')) as ex:
        for p,al,ms in ((pats['a7.14'][0],'abé😀',(23,24)),(pats['a7.14'][0].replace('😀','c').replace('[é-ü]','b'),'abc',(23,24,27,29)),('(.(a.|a)){0,3}b','ab',(23,24,27,29)),(r'^(.*) - (.*) "(.*) (.*)" "(.*)"$',' -"',(21,)),(r'^(.*) - (.*) - (.*)$',' -',(21,)),(r'^(.*)ab(.*)ba(.*)ab(.*)$','ab',(21,))):
            for m in ms: print(p,m,shrink(ex,p,m,any(ord(c)>127 for c in p),al),flush=True)
