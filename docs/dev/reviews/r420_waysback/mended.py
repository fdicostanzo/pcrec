"""mended.py COMPILER PATTERN.. | COMPILER -s N SEED : the comparison with a refused default asked too. No table."""
import sys,os,re,random,time,collections as C
E='/var/tmp/pcrec-pcrec/scratch/crit-waysback/tree/docs/dev/lanes/tieback_evidence'
sys.path.insert(0,E);sys.path.insert(0,E+'/../capdesign_evidence');os.environ['LOW']=sys.argv[1]
import ways as Y, recount as RC
ALT=[('-fno-prefilter',),('--engine=vm',),('--unroll=1',)];n=0
def one(k):
    global n
    d,e=Y.run(k,());n+=1;T=[(o,Y.run(k,o)[0]) for o in ALT];n+=3;T=[x for x in T if x[1] and x[1]!='timeout'];out=[]
    if d in(None,'timeout'):
        if d is None and T and re.search('too large|limit|exceed',e):b=min(T,key=lambda x:x[1][0]);out.append(('HOLE-refused-default',b[0][0],b[1][0],e.split('\t')[0],e[-90:]))
        return out or ['refused, no other form' if not T else 'refused, other: '+e[-60:]]
    for i in(0,1):
        b=min(T,key=lambda x:x[1][i],default=None)
        if not b:continue
        L=max(b[1][i]+400,1000)
        if L>=d[i]:continue
        r,m=Y.run(k,(),**({'total':L} if i==0 else {'code':L}));n+=1
        out.append(('HOLE' if r is None else 'fits','source code'.split()[i],b[0][0],b[1][i],d[i],m.split('\t')[0]))
    return out
if sys.argv[2]=='-s':
    P=[k for k in RC.population() if re.search(rb'\{\d',k[0]) and len(k[0])<2000];random.Random(int(sys.argv[4])).shuffle(P);t=time.time();c=C.Counter()
    for k in P[:int(sys.argv[3])]:
        for r in one(k):
            g=(r[0],r[1] if 'refused' in r[0] else r[2]) if isinstance(r,tuple) else r[:30];c[g]+=1
            if isinstance(r,tuple) and 'HOLE' in r[0]:print(k[0][:70],k[2],r)
    print(n,'compiles',round(time.time()-t,1),'s',dict(c))
else:
    for p in sys.argv[2:]:
        enc='utf8' if '\\p' in p else None
        print(p[:46],one((p.encode(),'',enc,False)))
