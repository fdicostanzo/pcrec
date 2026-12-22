import sys,random,subprocess,os,hashlib,re
from concurrent.futures import ThreadPoolExecutor
S=sys.argv[1]; new=sys.argv[2]; sys.path.insert(0,S); from pats import P
base=S+'/base/pcrec'; r=random.Random(4821); pats=[]
atoms=['a','b','[ab]','[a-z]','[0-9]','.','x','[^"]','\\"',' ','é','\\w','(?:ab|c)','\\b','(?=a)','$','^','(?<=a)','\\z','(?:)']
q=['','','*','+','?','{2,5}','*?','{0,30}','{3}']
def rnd(d):
    s=''
    for _ in range(r.randint(1,4)):
        if d and r.random()<.45: a='(?:'+'|'.join(rnd(d-1) for _ in range(r.randint(1,3)))+')'
        else: a=r.choice(atoms)
        k=r.choice(q)
        s+=a+(k if a not in('^','$') else '')
    return s
for _ in range(1500): pats.append(rnd(2))
for _ in range(250):   # loops at the head, long chains, equal sets, periods
    u=r.choice(['.*a','a*b','[0-9]*[a-z]','(?:[a-z]{2})*[a-z]','(?:[a-z][0-9])*[a-z]','.*[ab]$','a*b\\n?','(?:..)*a','.+a','(?s:.*)a','[a-z]*?q','(?:.*a|b)'])
    pats.append(r.choice(['','x','[xy]','^','x?','(?:x|yz)'])+u*r.choice([1,2,3,17,40,160,400])+r.choice(['','$','\\b','z','(?:b|cc)','\\n']))
W_=['get','post','put','delete','patch','a','xy','é','[a-z]','[^"]','\\\\"','\\w+','q?']
for _ in range(250):
    pats.append(r.choice(['','x','.*'])+'(?:'+'|'.join(r.sample(W_,r.randint(1,5)))+')'+'{%d,%s}'%(r.randint(0,3),r.choice(['','5','40','300','900']))+r.choice(['','c','$','\\b']))
for k in P:
    for n in ((300,512,700) if k!='words' else (150,300,480)): pats.append(P[k](n))
modes={'default':[],'vm':['--engine=vm'],'utf8':['-e','utf8'],'dfa':['--engine=dfa'],'facts':['--features','all','--emit-facts'],'facts8':['--features','all','--emit-facts','-e','utf8']}
def run(b,m,p):
    a=[b]+([] if 'facts' in m else ['-p','rx','--features','all','-o','-'])+modes[m]+['--pattern',p]
    try: x=subprocess.run(a,capture_output=True,timeout=60)
    except subprocess.TimeoutExpired: return ('TO',)
    return x.returncode,x.stdout,x.stderr
def one(t):
    m,p=t; a=run(base,m,p); b=run(new,m,p); return m,p,a,b
st={}; bad=0
with ThreadPoolExecutor(3) as ex:
    for m,p,a,b in ex.map(one,[(m,p) for p in pats for m in modes]):
        s=st.setdefault(m,[0,0,0,0,0]); s[0]+=1
        if a==('TO',) or b==('TO',): s[3]+=1
        elif a[0]==0: s[1]+=1; s[4]+=len(a[1])>0
        else: s[2]+=1
        if a!=b: bad+=1; print('MOVER',m,p[:80],a[0],b[0] if b else '')
print('patterns',len(pats),'distinct',len(set(pats)),'movers',bad)
for m,s in st.items(): print(m,'pairs %d compiled %d refused %d timeout %d nonempty %d'%tuple(s))
