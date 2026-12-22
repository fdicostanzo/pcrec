import sys,re,pickle,collections; Z='/var/tmp/pcrec-pcrec/scratch/looklocdes3/'; sys.path.insert(0,Z); import keep
C=pickle.load(open('/var/tmp/pcrec-pcrec/scratch/looklocdes2/corpus.pkl','rb')); import pair,subprocess,os
st=lambda c:dict(re.findall(rb'(?m)^#define RX_(\w+) +(.*)$',c)); mc=lambda c:re.findall(rb'memchr\([^;]*?, *(\d+),',c)
N=collections.Counter(); K={'b':collections.Counter(),'b+price':collections.Counter()}
for p in C:
    q=p if isinstance(p,bytes) else p.encode('utf8','surrogateescape')
    if b'\0' in q: continue
    o={}
    for k,a,e in(('none',['-e','utf8'],'0'),('b',['-e','utf8']+pair.T,'0'),('b+price',['-e','utf8']+pair.T,'2')):
        try: r=subprocess.run([pair.P,'--features','all','-p','rx']+a+['-o','-','--pattern',q],capture_output=True,timeout=60,env=dict(os.environ,PROTO_PAIR=e,PROTO_DENY='1'))
        except subprocess.TimeoutExpired: break
        if r.returncode: break
        o[k]=r.stdout
    if len(o)<3: N['refused']+=1; continue
    N['compiled']+=1
    for k in K:
        if pair.strip(o[k])!=pair.strip(o['none']):
            K[k]['C']+=1; a,b=st(o['none']),st(o[k])
            if mc(o['none'])!=mc(o[k]): K[k]['memchr byte']+=1
            for x in set(a)|set(b):
                if a.get(x)!=b.get(x): K[k][x.decode()]+=1
print(dict(N))
for k in K: print(k,[x for x in K[k].most_common(24)])
