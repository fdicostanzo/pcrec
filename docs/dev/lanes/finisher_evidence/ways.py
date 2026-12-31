import subprocess,sys,collections
W,T,C=sys.argv[1:4]
src=open(C).read().split("def one(t)")[0]; sv=sys.argv; sys.argv=['x',W,T,'']; ns={}; exec(src,ns); sys.argv=sv
from concurrent.futures import ThreadPoolExecutor
def one(t):
    p,arm=t
    r=subprocess.run([T.encode(),b'-p',b'rx',b'--features',b'all,bool-ops',b'-o',b'/dev/null']+arm+[b'--pattern',p],capture_output=True)
    st={}; out=[]
    for l in r.stderr.split(b'\n'):
        f=l.decode('latin-1').split('\t')
        if f[:2]==['CANDTRACE','finisher']:
            if f[2]=='match': st={'match':f[3]}
            elif f[2]=='built': st={'match':f[3],'search':f[3]}
            else: st['search']=f[3]
        elif f[:2]==['CANDTRACE','fallback'] and st: out.append((st.get('match'),st.get('search'),f[3].split()[0]))
    return out
for arm in ([],[b'--engine=dfa'],[b'--engine=vm']):
    c=collections.Counter()
    with ThreadPoolExecutor(14) as ex:
        for x in ex.map(one,[(p,arm) for p in sorted(ns['pats'])]):
            for k in set(x): c[k]+=1
    print(arm); 
    for k,v in sorted(c.items(),key=str): print('  ',v,k)
