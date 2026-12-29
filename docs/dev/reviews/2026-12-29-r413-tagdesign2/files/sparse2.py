"""one match in 4 KB of prose, the patterns of the 28 with four or more moving groups: instr.py's own arms and driver. needs R/tree"""
import os,sys,re,statistics as st
R='/var/tmp/pcrec-pcrec/scratch/crit-tagdesign2';T=R+'/tree';E=T+'/docs/dev/lanes/tagdesign_evidence'
os.environ['OUT']=R+'/verify/out';os.environ['MODE']='findall';sys.path.insert(0,E)
import instr,big
from multiprocessing import Pool
FEW={'kv','comma-2','nested-ab','kv-loop','loops-3','py-trace','userpass'}
P=bytes(x for x in open(T+'/docs/testing.md','rb').read() if x<128)
def row(x):
    n,f,p,o,t=x;c=re.compile(p,re.M if 'm' in f else 0);a=[];z=0
    for l in P.split(b'\n'):
        if z>=4000:break
        l=l[:300]
        if c.search(l):continue
        a.append(l);z+=len(l)+1
    first=next(l for l in t.split(b'\n') if l and c.search(l))
    if n=='kv-quoted':first=c.search(first)[0]
    if n=='email-loops':first=c.search(first)[0]
    return n,f,p,o,b'\n'.join(a+[first])+b'\n'
if __name__=='__main__':
    X=[row(x) for x in big.rows() if x[0] not in FEW|{'uri-rfc3986'}]
    if sys.argv[1:]:X=[x for x in X if x[0] in sys.argv[1:]]
    r=[]
    with Pool(2) as Q:
        for l in Q.imap(instr.one,X):
            print(l,flush=True);c=l.split('\t')
            if len(c)>5 and c[1]=='1' and 'gives up' not in l:r.append(float(c[5]) if 0 else float(c[4])/float(c[2]))
    print('one match in 4 KB:',len(r),'patterns, middle %.3f'%st.median(r),sorted(round(x,2) for x in r))
