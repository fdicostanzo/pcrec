"""caprepb: the answers of every pattern whose text repair 1 moves, against libpcre2 and against the base build.
answers.py BASE_DIR NEW_DIR SWEEP.pkl WORKDIR   (under scripts/boxlock; GENCFLAGS decides the level)
Asked through tests/captures/fixed_drv.c: search from every start (those inside a lookbehind's text too), match-here, find-all by one and by three."""
import collections,os,pickle,random,re,sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.realpath(__file__)))
import sweep as W
C,F=W.C,W.F
B,A,PKL,WORK=sys.argv[1:5]
os.makedirs(WORK,exist_ok=True)
X=[r for r in pickle.load(open(PKL,'rb')) if r['w'] in 'DL' and r['moved']]
t=C.T(W.R+'/build/pcrec',W.R+'/build/pcrec-harness',WORK,None)
subs={(o,p):s for o,p,s in F.corpus(t)}
def one(ir):
    i,r=ir;o,p=(r['k'][0] or '-'),r['k'][1];R=random.Random(i)
    if 'u' in o:
        try:ab=[c.encode() for c in p.decode('utf8') if c not in '()?<=!*:|[]{}\\+$^.&'] or [b'a']
        except UnicodeDecodeError:ab=[b'a']
    else:ab=[bytes([x]) for x in p if x not in b'()?<=!*:|[]{}\\+$^.&'] or [b'a']
    lits=re.findall(rb'[A-Za-z0-9= \x80-\xff]{2,}',p)
    ex=[b''.join(R.choice(lits+ab if lits else ab) for _ in range(R.randrange(1,9))) for _ in range(60)]
    s=[x for x in dict.fromkeys(F.near(subs.get((o,p),[]),o,p,100)+[e for e in ex if len(e)<=100 and F.valid(e,o)])]
    exe,x=('/pcrec-harness',[C.LEVER]) if r['w']=='L' else ('/pcrec',[])
    try:
        new,old=(t.drive('%s%d'%(n,i),t.art(d+exe,o,p,x),o,s) for n,d in (('n',A),('b',B)))
        v=F.compare(new if isinstance(new,str) else (new,False,None),F.libpcre2(t,o,p,s),s)
    except Exception as e:return r,False,'%s: %.200s'%(type(e).__name__,e),0,len(s)
    return r,new==old,v.why,v.matches,len(s)
with ThreadPoolExecutor(8) as P:V=list(P.map(one,enumerate(X)))
for w,e in (('D','dfa'),('D','vm'),('L','vm')):
    Y=[v for v in V if v[0]['w']==w and v[0]['eng']==e]
    print(w,e,'patterns',len(Y),'subjects',sum(v[4] for v in Y),'matches',sum(v[3] for v in Y),'patterns that matched',sum(v[3]>0 for v in Y),'differ from the base build',sum(not v[1] for v in Y),'differ from libpcre2',sum(bool(v[2]) for v in Y))
for v in V:
    if not v[1]:print('BASE',v[0]['w'],v[0]['k'],v[2])
for v in V:
    if v[1] and v[2]:print('PCRE2',v[0]['w'],v[0]['eng'],v[0]['k'],v[2][:300].replace('\n',' '))
