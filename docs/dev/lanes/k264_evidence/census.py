# k264: how the --warn-emit-bytes figure moves with SIMD on, over the corpus. Usage: census.py PCREC [extra pcrec option]; run in the box lock.
import sys,os,re,subprocess,collections,concurrent.futures as cf,tempfile,json
W=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../..'))
sys.path.insert(0,W+'/scripts')
import emit_sweep as es
P=sys.argv[1]; EXTRA=sys.argv[2:]
FIG=re.compile(r'(\d+) bytes of emitted C source \((\d+) of code\)')
T=['x86-64','x86-64-v3','armv8-a']
root=tempfile.mkdtemp(prefix='census.',dir=os.environ.get('TMPDIR'))
def emit(p,x,f,d):
    os.makedirs(d,exist_ok=True)
    r=subprocess.run([P,'-p','rx','--features','all','--warn-emit-bytes=1',f]+x+['-o',d+'/a.c']+es._pattern_argv(P,p),capture_output=True,timeout=120)
    if r.returncode: return None,r.stderr.decode(errors='replace')
    m=FIG.findall(r.stderr.decode(errors='replace'))
    return (tuple(map(int,m[-1]))+(m[:-1],) if m else 'nofig'),open(d+'/a.c',encoding='utf-8',errors='surrogateescape').read()
ST=lambda t,n:[len(v) for v in re.findall(r'^#define \w+_%s "([^"]*)"$'%n,t,re.M)]
def one(j):
    i,p,x=j; out=[]
    d='%s/%d'%(root,i)
    a,ta=emit(p,x,'-fno-memfn-simd',d)
    for t in T:
        b,tb=emit(p,x,'-fmemfn-simd='+t,d)
        if a is None or b is None:
            out.append((t,p,x,'refuse' if (a is None)!=(b is None) or ta!=tb else 'same-refusal',0,0,0,0)); continue
        if a=='nofig' or b=='nofig': out.append((t,p,x,'nofig',0,0,0,0)); continue
        dl=b[0]-a[0]; dc=b[1]-a[1]; parts=[(int(y[0])-int(z[0])) for y,z in zip(b[2],a[2])]
        k=sum(ST(tb,'TARGETS'))-sum(ST(ta,'TARGETS'))
        k2=sum(ST(tb,'MEMFN_FORMS'))-sum(ST(ta,'MEMFN_FORMS'))
        la=collections.Counter(ta.split('\n')); lb=collections.Counter(tb.split('\n'))
        gone=[l for l in (la-lb).elements() if not re.match(r'#define \w+_(TARGETS|MEMFN_FORMS|SIMD_GUARDED)',l)]
        calls=[l for l in gone if re.match(r'    return \w+__body\(',l)]
        rest=[l for l in gone if l not in calls]
        c=-sum(len(l)+1 for l in calls)
        out.append((t,p,x,'fig',dl,dc,dl-k-k2-c,[k,k2,c,rest,calls,parts]))
    return out
rows=es.enumerate_corpus(P,W,30)
pats=sorted({p for _,_,p in rows})
jobs=[(p,x+EXTRA) for p in pats for x in ([],['--engine=vm'])]
C=collections.Counter(); res=[]
with cf.ThreadPoolExecutor(12) as ex:
    for r in ex.map(one,[(i,p,x) for i,(p,x) in enumerate(jobs)]):
        for q in r:
            C[(q[0],q[3],'moved' if q[4] or q[5] else 'equal')]+=1
            if q[3]=='fig': C[(q[0],'partfig moved')]+=any(q[7][5]); C[(q[0],'residue0' if q[6]==0 else 'residue',q[4]!=q[5])]+=1
            if q[3]!='same-refusal' and (q[4] or q[5] or q[6] or q[3]!='fig'): res.append(q)
print(len(pats)); 
for k,v in sorted(C.items(),key=str): print(k,v)
D=collections.Counter((q[0],q[4],q[5],q[6]) for q in res)
for k,v in D.most_common(40): print(v,k)
json.dump(res,open(root+'/res.json','w'),default=lambda b:b.decode('latin1')); print(root)
