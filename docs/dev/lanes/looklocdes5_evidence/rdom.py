"""the trace build's rdom and rlead records with a lone test counted as `P2 would have dropped it`: disagreements over the corpus, KEEP on, PAIR and SPAN off"""
import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes5'); sys.dont_write_bytecode=True
from lab5 import *
def one(p,c,x=()):
    r=subprocess.run(['nice',D+'tr/pcrec','--features','all','-p','rx']+CFG[c]+list(x)+['-o','-','--pattern',b(p)],capture_output=True,timeout=60,env=dict(os.environ,PROTO_DENY='1')); return [l for l in r.stderr.decode('latin1').split('\n') if l.startswith('MFPICK')]
print(one('foo\\d*,','byte'))
for c in('byte','utf8'):
    with ThreadPool(4) as t: Q=t.map(lambda p:(p,one(p,c)),C[::2],8)
    n=collections.Counter(); bad=[]
    for p,L in Q:
        for l in L:
            w=l.split('\t')
            if w[0]!='MFPICK': continue
            n[w[1],'agree' if w[2]=='1' else 'DISAGREE']+=1
            if w[2]!='1': bad.append((p,l))
    print(c,dict(n),len(bad),bad[:4])
