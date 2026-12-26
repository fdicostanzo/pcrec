"""texts, programs, answers of the timed population: captures-only, a group at no fixed place, the DFA in front.   build.py [KEY-PREFIX | PATTERN ..]
key = first 10 hex of a sha256 over encoding, flags, pattern. OUT/KEY/{x,t/*}; OUT.build.tsv one line a pattern; OUT.answers.txt.  env: J processes, OUT, PLANT (gen.py)"""
import os,sys,csv,re,random,struct,subprocess,hashlib
from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import gen
W=gen.W;S='/var/tmp/pcrec-pcrec/scratch/tagcensus';OUT=os.environ.get('OUT',S+'/b')
import fixcap_fact as F,oracle
csv.field_size_limit(1<<24);BASE='5d6a32dc9';BENCH='/home/pcrec/projects/pcrec-bench/bench'
git=lambda f:subprocess.run(['git','-C',W,'show',BASE+':'+f],capture_output=True,check=True).stdout
def csvtext(n):
    r=random.Random('tagcensus csv');o=b'id,date,name,email,amount,ip,status,note\n';w='alpha beta gamma delta order paid late north south river stone maple'.split()
    while len(o)<n:
        a,b=r.choice(w),r.choice(w);o+=('%d,20%02d-%02d-%02d,"%s, %s",%s.%s@%s.com,%d.%02d,10.%d.%d.%d,%s,%s\n'%(r.randrange(10**6),r.randrange(10,27),r.randrange(1,13),r.randrange(1,29),a.title(),b.title(),a,b,r.choice(w),
           r.randrange(5000),r.randrange(100),r.randrange(256),r.randrange(256),r.randrange(256),r.choice(['ok','failed','open']),' '.join(r.choice(w) for _ in range(r.randrange(6))))).encode()
    return o[:n]
def natural():
    asc=lambda t:bytes(x for x in t if x<128);n=32768
    return dict(prose=asc(git('docs/dev/dev_journal.md'))[:n],log=asc(open(BENCH+'/loglines/throughput/t-256k-hit.bin','rb').read())[:n],csv=csvtext(n),csrc=asc(git('src/ir/nfa.c'))[:n])
NAT=natural()
BRIEF=dict(src='brief',name='kv',enc='',flags='',ncaps='3',prefilter='hybrid',tracked='1',cls='ops',cyc='0',pattern_esc='(\\\\w+)=(\\\\d+)')   # named by the brief, in no .rxt file: printed, no vote
def rows():
    o=[]
    for r in [BRIEF]+list(csv.DictReader(open(S+'/count.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE)):
        if r['tracked']!='1' or r['prefilter']!='hybrid':continue
        r['pat']=r['pattern_esc'].encode('latin-1').decode('unicode_escape').encode('latin-1')
        r['sha']=hashlib.sha256(r['pat']).hexdigest();r['key']=hashlib.sha256((r['enc']+'|'+r['flags']+'|').encode()+r['pat']).hexdigest()[:10]
        r['klass']='A0' if r['cls'] in('allfixed','zeroreg') else('B' if int(r['cyc'])>0 else 'A1') if r['cls']=='ops' else r['cls'];o.append(r)
    return o
def wr(f,subs):
    with open(f,'wb') as o:o.write(b''.join(struct.pack('I',len(x))+x for x in subs))
def texts(r,d,NAT):
    utf=r['enc']=='utf8';nc=int(r['ncaps'])-1;P=oracle.Pcre2(r['pat'],r['flags'].replace('u',''),utf,nc);rnd=random.Random(5);seen={};subs=F.subjects(r['pat'],r['flags'],utf,rnd)
    for s in subs:
        m=F.pmatch(P,s,0,0)
        if m and m[0][1]>m[0][0]:seen.setdefault(s[m[0][0]:m[0][1]],s)
    wr(d+'/small.all',subs)
    alone=sorted((w for w in seen if(lambda m:m and m[0]==(0,len(w)))(F.pmatch(P,w,0,0))),key=lambda w:(len(w),w));N=16384;out=[]
    if not alone:return out
    ws=[alone[i*(len(alone)-1)//7] for i in range(8)] if len(alone)>=8 else alone;ws=list(dict.fromkeys(ws))
    fill=next((bytes([c]) for c in b'\n ~;Q7,x' if F.pmatch(P,bytes([c])*64,0,0) is None),None)
    def put(k,s):wr(f'{d}/{k}',s);out.append(k)
    def cutu(t):
        while utf and t and not F._valid(t):t=t[:-1]
        return t
    put('t.record',(ws*(N//sum(map(len,ws))+1))[:4000])
    if fill:
        u=b''.join(w+fill for w in ws);put('dense',[cutu((u*(N//len(u)+1))[:N])])
        long=None
        for w in alone[-40:]:
            for i in range(len(w)):
                for j in range(i+1,min(len(w),i+6)+1):
                    t=w[:i]+w[i:j]*(300//(j-i))+w[j:];m=F.pmatch(P,t,0,0)
                    if m and m[0]==(0,len(t)) and len(t)>=200 and(long is None or len(t)<len(long)):long=t
                if long:break
            if long:break
        if long:u=long+fill;put('long',[cutu((u*(N//len(u)+1))[:N])])
    p=NAT['prose'][:N];f=fill or b'\n';put('sparse',[b''.join(p[i:i+1024]+f+ws[(i>>10)%len(ws)]+f for i in range(0,N,1024))])
    for t in(NAT['prose'][:N],NAT['log'][:N],NAT['csv'][:N],NAT['csrc'][:N],(fill or b'')*N):
        if t and F.pmatch(P,t,0,0) is None:put('none',[t]);break
    for k in('prose','log','csv'):put(k,[NAT[k]])
    return out
STUB='    if (capture_spans) { capture_spans[0][0] = (ptrdiff_t)attempt_position; capture_spans[0][1] = (ptrdiff_t)window_end; }\n    return 1;\n'
PF=lambda d,n:n+'_prefilter' in subprocess.run(['nm',f'{d}/{n}.o'],capture_output=True,text=True).stdout
def one(r):
    d=f"{OUT}/{r['key']}";os.makedirs(d+'/t',exist_ok=True);utf=r['enc']=='utf8'
    res=dict(key=r['key'],klass=r['klass'],src=r['src'],name=r['name'],enc=r['enc'],flags=r['flags'],ncaps=r['ncaps'],states='',regs='',ops='',arms='',texts='',size='',pf='',why='',pat=r['pattern_esc'],sha=r['sha']);ans=[]
    def ret(w=''):res['why']=w or res['why'];return res,ans
    try:
        a=[W+'/build/pcrec','--features','all','-p','rx','-o','-']+(['-i'] if 'i' in r['flags'] else [])+(['--ucp'] if 'u' in r['flags'] else [])+(['-e','utf8'] if utf else [])
        q=subprocess.run(a+['--pattern',r['pat']],capture_output=True,timeout=100);c=q.stdout.decode('latin-1')
        if q.returncode:return ret('emit '+q.stderr.decode('latin-1')[:80])
        c=c[c.index('#define '):]              # the text above quotes the pattern
        try:A=gen.arms(r['pat'],r['flags'],utf,c) if r['klass'] in('A0','A1','B') else {'stub':gen.cut(c,'',STUB)}
        except gen.No as e:return ret(str(e))
        m=A.pop('m',None);res['why']=A.pop('why','')
        if m:res.update(states=m.n,regs=m.nregs,ops=sum(1 for x in m.tr for t in x if t and t[1]))
        hd=subprocess.run([W+'/build/pcrec',*a[1:4],'rx','-o',d+'/rx.c',*a[7:],'--pattern',r['pat']],capture_output=True)
        if hd.returncode:return ret('emit header')
        h=open(d+'/rx.h',encoding='latin-1').read();src={'today':c,'today2':c,**A};arms=[]
        for n,t in src.items():
            ren=lambda t:re.sub(r'\brx_',n+'_',t).replace('RX_',n.upper()+'_')
            t=re.sub(r'#include "[^"]*"\n',lambda _:ren(h[h.index('#'):]),t,count=1)
            if n not in('today','today2'):      # the DFA search stays a function of its own, or stays folded in, as gcc chose for today
                t,k=re.subn(r'^static (int rx_prefilter\(const[^;{]*\)\n\{)',lambda x:'static '+('__attribute__((noinline)) ' if own else 'inline __attribute__((always_inline)) ')+x[1],t,flags=re.M)
                if k!=1:return ret('no search to hold')
            with open(f'{d}/{n}.c','w',encoding='latin-1') as o:o.write(ren(t))
            z=subprocess.run(['gcc','-O2','-w','-c',f'{d}/{n}.c','-o',f'{d}/{n}.o'],capture_output=True,timeout=300)
            if z.returncode:return ret(f'gcc {n} '+z.stderr.decode('latin-1')[:300].replace('\n',' '))
            arms.append(n)
            if n=='today':own=PF(d,n)
        res['size']=' '.join(str(sum(map(int,subprocess.run(['size',f'{d}/{n}.o'],capture_output=True,text=True).stdout.splitlines()[1].split()[:2]))) for n in arms)
        res['pf']=''.join(str(int(PF(d,n))) for n in arms)   # is the DFA search a function of its own in every arm alike?
        with open(d+'/list.h','w') as o:o.write('V(today)\nV(again)\n'+''.join(f'V({n})\n' for n in arms[1:]))
        z=subprocess.run(['gcc','-O2','-w',f'-DNG={r["ncaps"]}','-Dagain_search=today_search','-I',d,H+'/drv.c',*[f'{d}/{n}.o' for n in arms],'-lpcre2-8','-o',d+'/x'],capture_output=True)
        if z.returncode:return ret('link '+z.stderr.decode()[:300].replace('\n',' '))
        res['arms']=' '.join(arms);ks=texts(r,d+'/t',NAT);res['texts']=' '.join(ks)
        op=(8 if 'i' in r['flags'] else 0)|(0x20 if 's' in r['flags'] else 0)|(0x80 if 'x' in r['flags'] else 0)|(0x80000 if utf else 0)|(0x20000 if 'u' in r['flags'] else 0)
        z=subprocess.run(['timeout','60',d+'/x','answers',str(op),r['pat'],d+'/t/small.all',*[f'{d}/t/{k}' for k in ks]],capture_output=True)
        ans=[f"{r['key']}\t{l}" for l in z.stdout.decode('latin-1').splitlines()]
        if z.returncode:return ret('answers rc %d'%z.returncode)
    except Exception as e:return ret(type(e).__name__+' '+str(e)[:200].replace('\n',' '))
    return ret()
if __name__=='__main__':
    ARGS=sys.argv[1:];R=[r for r in rows() if not ARGS or any(r['key'].startswith(a) or a==r['pattern_esc'] for a in ARGS)];os.makedirs(OUT,exist_ok=True);n=bad=0
    with open(OUT+'.build.tsv','w') as o,open(OUT+'.answers.txt','w') as q,Pool(int(os.environ.get('J','3'))) as p:
        for x,ans in p.imap(one,R):
            if not n:o.write('\t'.join(x)+'\n')
            n+=1;o.write('\t'.join(str(v) for v in x.values())+'\n');o.flush();q.write(''.join(l+'\n' for l in ans));q.flush();bad+=any('BAD' in l for l in ans)
    print('patterns',n,'with a wrong answer',bad)
