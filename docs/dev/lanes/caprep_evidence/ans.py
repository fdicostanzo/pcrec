"""answers of the R2 prototype on every pattern whose text it moves, against libpcre2, every start; the subjects are the corpus's plus random ones over the pattern's own bytes"""
import pickle,random,sys,os
sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/caprep');import sweep as W
from concurrent.futures import ThreadPoolExecutor
C=W.C;F=W.F
A=[r for r in pickle.load(open(W.S+'/o/full.pkl','rb')) if r['r2'] and r['w']in'DL']
t=C.T(W.B2+'/build/pcrec',W.B2+'/build/pcrec-harness',W.S+'/ans') if 0 else None
t=C.T(W.B2+'/build/pcrec',W.B2+'/build/pcrec-harness',W.S+'/ans',None)
subs={(o,p):s for o,p,s in F.corpus(t)}
def one(ir):
    i,r=ir;o,p=(r['k'][0] or '-'),r['k'][1]
    R=random.Random(i);ab=[x for x in p if x not in b'()?<=!*:|[]{}\\+$^.&'] or [97]
    ch=p.decode('utf8','replace') if 'u' in o else None
    if ch:ab=[c.encode() for c in ch if c not in '()?<=!*:|[]{}\\+$^.&']
    else:ab=[bytes([x]) for x in ab]
    lits=[x for x in __import__('re').findall(rb'[A-Za-z0-9= \x80-\xff]{2,}',p)]
    ex=[b''.join(R.choice(lits+ab*1 if R.random()<.6 and lits else ab) for _ in range(R.randrange(1,12))) for _ in range(120)]
    s=F.near(subs.get((o,p),[]),o,p)+[e for e in ex if F.valid(e,o)]
    art=t.art(t.harness if r['w']=='L' else t.pcrec,o,p,[C.LEVER] if r['w']=='L' else [])
    got=t.drive('q%d'%i,art,o,s)
    return r['k'],r['w'],F.compare(got if isinstance(got,str) else (got,False,None),F.libpcre2(t,o,p,s),s)
with ThreadPoolExecutor(6) as P:R=list(P.map(one,enumerate(A)))
bad=[x for x in R if isinstance(x[2],str) or getattr(x[2],'why',None)]
print('patterns',len(R),'wrong',len(bad),bad[:4]);print(R[0][2]);print('matches',sum(x[2].matches for x in R),'subjects',sum(x[2].nsub for x in R),'patterns matched',sum(x[2].matches>0 for x in R))
