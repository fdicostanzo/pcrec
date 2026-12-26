"""loopmend: how many of the byte loops one artifact holds.  PCREC=.. TESTS=.. python3 -B sites.py   (default build and --no-captures; -o - , nothing kept)"""
import os,subprocess,sys,collections
from multiprocessing import Pool
E=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[E,E+'/../capdesign_evidence'];os.environ.setdefault('BASE',os.environ['PCREC']);os.environ.setdefault('TRIAL',os.environ['PCREC'])
import arms,re,recount as RC
from pop0 import args
def one(k):
    out=[]
    for nc in(1,0):
        a=[x for x in args(k[1]) if nc or x!='--no-captures']
        try:r=subprocess.run([os.environ['PCREC'],*a,'-o','-','--pattern',k[2]],capture_output=True,timeout=60)
        except subprocess.TimeoutExpired:out.append((0,0,0));continue
        t=r.stdout.decode('latin-1');m=list(arms.W.finditer(t));S=[arms.IDX.sub('x',x[4]) for x in m];w=[s for s in S if len(re.findall('<=|>=|==',s))>3]
        out.append((len(m),len(w),len(w)-len(set(w))))
    return out,k
if __name__=='__main__':
    K=set()
    for l in open(E+'/cand.txt'):
        if l[0]!='#':f,p=l.rstrip('\n').split('\t',1);K.add(('h',f,p.encode()))
    for root,ds,fs in os.walk(os.environ['TESTS']):
        for fn in sorted(fs):
            if fn.endswith('.rxt'):
                for k,_ in RC.rows(os.path.join(root,fn)):
                    if not k[3]:K.add(('c',''.join(c for c in 'iu' if c in k[1])+('8' if k[2].startswith('utf') else ''),k[0]))
    C=[collections.Counter(),collections.Counter()]
    with Pool(4) as p:
        for o,k in p.imap_unordered(one,sorted(K),chunksize=16):
            for j in(0,1):C[j][o[j]]+=1
            if max(o[0][1],o[1][1])>1:print('two long loops',o,k)
    print('patterns',len(K));print('(byte loops, of 4 or more compares, of those repeating a set): --no-captures',dict(C[0]),'default',dict(C[1]))
