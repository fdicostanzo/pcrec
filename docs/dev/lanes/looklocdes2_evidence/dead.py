"""dead.py: generated patterns, many of which can match nothing (assertions that contradict each other), seed 275: N against S4 with and without its switch,
C and verdict. The corpus holds almost none, so RM's guard met its first one in run_dfa_stamps.sh."""
import sys,os,random,itertools; sys.dont_write_bytecode=True; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes2/')
from corp import *; from concurrent.futures import ThreadPoolExecutor
Z=['^','$',r'\b',r'\B',r'\A',r'\z',r'\Z','(?!)','(?=a)','(?<=a)','(?<!a)','(?<=ab)','(?=b)','(?!b)']; T=['','x','ab','a+','[ab]',r'\d',r'(\w)\1']
P=[a+b+t for a in Z for b in Z for t in T]; R=random.Random(275)
P+=[''.join(R.choice(Z+T[1:]) for _ in range(R.randint(3,6))) for _ in range(1500)]; P=sorted(set(P)); E=dict(os.environ,PROTO_DENY='1'); B=S+'S4/build/pcrec'
for c in('byte','utf8'):
    for eng in([],['--engine=vm'],['-fno-req-handoff']):
        def one(p):
            n=comp(S+'N/build/pcrec',CFG[c]+eng,p,['-o','-']); d=comp(B,CFG[c]+eng,p,['-o','-'],E); s=comp(B,CFG[c]+eng,p,['-o','-'])
            return p,n[0]==0,n[0]!=d[0] or (n[0]==0 and n[1]!=d[1]),n[0]!=s[0],n[0]==0==s[0] and n[1]!=s[1]
        with ThreadPoolExecutor(6) as ex: r=list(ex.map(one,P))
        print(c,eng,'patterns',len(r),'compile',sum(x[1] for x in r),'| switch: differ',sum(x[2] for x in r),'| default: verdict moves',sum(x[3] for x in r),'C moves',sum(x[4] for x in r),[x[0] for x in r if x[3]][:5],flush=True)
