"""loopmend: the population. Compiles candidates (cand.txt, the .rxt corpus, the OWASP list) to today's --no-captures C and keeps
those whose window search finds its stop by a byte loop, one per distinct search TEXT, and none whose text is one of findwhy's.
 PCREC=.. TESTS=.. python3 -B pop.py OUT > pop_all.tsv     id src flags cmps width-offset stopset pattern(escaped)"""
import hashlib,os,re,subprocess,sys
from multiprocessing import Pool
E=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.abspath(E+'/../../../..');sys.path[:0]=[E,E+'/../capdesign_evidence']
import arms
OUT=sys.argv[1];P=os.environ['PCREC']
def esc(b):return b.decode('latin-1').encode('unicode_escape').decode()
def args(fl):return ['--features','all','--no-captures','-p','rx']+(['-i'] if 'i' in fl else [])+(['--ucp'] if 'u' in fl else [])+(['-e','utf8'] if '8' in fl else [])
def comp(it):
    i,(src,fl,pat)=it;f=f'{OUT}/{i}.c'
    try:r=subprocess.run([P,*args(fl),'-o',f,'--pattern',pat],capture_output=True,timeout=60)
    except subprocess.TimeoutExpired:return None
    if r.returncode:return None
    t=open(f).read();os.unlink(f)
    if '#define RX_DFA_SCAN "cover"' not in t:return None
    m=arms.find(t)
    if not m or m['h'] is None:return None
    b=re.sub(r'/\*.*?\*/','',t[t.index('#include <string.h>'):t.index('int rx_search(')],flags=re.S);b=re.sub(r'#define RX_\S+ .*','',b)
    return src,fl,pat,m['n'],m['off'],sum(m['truth']),hashlib.sha1(b.encode()).hexdigest()[:12]
def old():
    for l in open(E+'/../findwhy_evidence/man.tsv'):
        f=l.rstrip('\n').split('\t')
        if f[1]=='walk':yield f[0]
if __name__=='__main__':
    ids=set(old());C=[]
    for l in open(E+'/../findwhy_evidence/pop.tsv'):
        f=l.rstrip('\n').split('\t')
        if f[0] in ids:C.append(('old',f[3]+('8' if f[4].startswith('utf') else ''),f[13].encode().decode('unicode_escape').encode('latin-1')))
    n=len(C)
    for l in open(E+'/cand.txt'):
        if l[0]!='#':fl,p=l.rstrip('\n').split('\t',1);C.append(('hand',fl,p.encode()))
    for l in open(ROOT+'/third_party/owasp-crs-v4.30.0/patterns.tsv').readlines()[1:]:
        f=l.rstrip('\n').split('\t');C.append(('crs','-',f[11].encode()))
    if os.environ.get('TESTS'):
        os.environ.setdefault('BASE',P);os.environ.setdefault('TRIAL',P);os.environ.setdefault('BENCH','/nonexistent')
        import recount as RC
        for root,ds,fs in os.walk(os.environ['TESTS']):
            for fn in sorted(fs):
                if fn.endswith('.rxt'):
                    for k,_ in RC.rows(os.path.join(root,fn)):
                        if not k[3]:C.append(('corpus',''.join(c for c in 'iu' if c in k[1])+('8' if k[2].startswith('utf') else ''),k[0]))
    seen=set();u=[]
    for c in C:
        if (c[1],c[2]) not in seen:seen.add((c[1],c[2]));u.append(c)
    H={};k=0
    print('id src flags cmps off setsize text pattern'.replace(' ','\t'))
    with Pool(int(os.environ.get('J','4'))) as p:
        for r in p.imap(comp,list(enumerate(u)),chunksize=16):
            if not r or r[6] in H:continue
            H[r[6]]=1
            if r[0]=='old':continue
            k+=1;print('\t'.join(map(str,('n%03d'%k,r[0],r[1] or '-',r[3],r[4],r[5],r[6],esc(r[2])))))
    print('candidates',len(u),'old',n,'kept',k,file=sys.stderr)
