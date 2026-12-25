import json,sys,os,tempfile,collections,re
S='/var/tmp/pcrec-pcrec/scratch/ceiling/'; W='/home/pcrec/projects/pcrec/worktrees/ceiling/'
os.environ['CEIL_PAST']='25'
sys.argv=['x',S+'snap1/pcrec',W+'tests/vm/ceiling_driver.c']; sys.path.insert(0,W+'tests/vm')
import ceiling_check as c
from concurrent.futures import ThreadPoolExecutor
def alpha(p):
    q=re.sub(r'\\[a-zA-Z0-9]|\(\?[<P:=!>|&DR^imsxnJU0-9+-][^)a-z]*|\{[\d,]*\}','',p); o=[]
    for ch in q:
        if ch.isalnum() and ch not in o: o.append(ch)
    if '\\d' in p: o.append('1')
    if '\\s' in p: o.append(' ')
    return ''.join(o[:4]) or 'ab'
c.alphabet=alpha
b=json.load(open(S+'r_vm.json')); n={r[0]:r for r in json.load(open(S+'n_vm.json'))}
P=[r[0] for r in b if len(r)>4 and n[r[0]][3]<r[3] and len(r[0])<300 and r[2]!='cc']
def run(binary):
    c.BIN=binary; out={}
    items=list(enumerate((p,['--backtrack-frames=48']) for p in P))
    with tempfile.TemporaryDirectory(dir=S,prefix='mv') as top, ThreadPoolExecutor(3) as ex:
        for rows,txt in ex.map(c.batch,[(top,k,items[k*8:k*8+8]) for k in range(len(items)//8+1)]):
            for l in txt.split('\n'):
                f=l.split(' ')
                if f[0]=='U': rows[f[1]]+=[int(x) for x in f[2:]]
                elif f[0]=='FAILED': print(l[:300])
            for v in rows.values(): out[v[0]]=v[3:5] if len(v)==7 else [v[2],None]
    return out
o=run(S+'basetree/build/pcrec'); m=run(S+'snap1/pcrec')
t=collections.Counter(); ex=collections.defaultdict(list)
for p in P:
    a,d=o.get(p),m.get(p)
    if not a or not isinstance(a[0],int) or not isinstance(d[0],int): t['no figure']+=1; continue
    k='same at 48' if a[0]==d[0] else 'old wrong' if 0<=a[1]<=a[0] else 'old right, first give-up %s'%('none seen' if a[1]<0 else 'past it')
    t[k]+=1; ex[k].append((p[:90],'old',a[0],'new',d[0],'first',a[1]))
print(len(P),dict(t))
for k in ex:
    if 'right' in k: print(k); [print('  ',*e) for e in ex[k][:60]]
