"""texts, programs, facts, answers. one process at a time. usage: build.py [texts] [prog] [answers] [plant]    (all in scratch/jumptab/)
prog: b/KEY/x is timed (today, again = the same function, today2 = the same C under another name, code, codenj = code without jump tables,
rows, flat, vm = --engine=vm, which also takes the DFA filter away); b/KEY/y also counts steps. facts.tsv: what is known when the pattern is compiled; size.tsv: gcc seconds and bytes a form"""
import sys,os,re,random,struct,subprocess,time,math,resource
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import jt,pats
S='/var/tmp/pcrec-pcrec/scratch/jumptab';W=jt.W;N=131072;T=S+'/t';BASE='f5b49e53c'
KIND=['prose','log','csrc'];OWN=['pred','scram','rare']
def rates():
    r=[0]*256
    for l in subprocess.run([W+'/build/pcrec','--list-analysis','default','--view=decoded'],capture_output=True,text=True).stdout.splitlines():
        f=l.split('\t')
        if f[:2]==['freq','row']:a,b=f[2].split();r[int(a,16)]=int(b)
    assert abs(sum(r)-10**6)<100,sum(r);return [x/sum(r) for x in r]
def git(f):return subprocess.run(['git','-C',W,'show',BASE+':'+f],capture_output=True,check=True).stdout
class Walk:
    """random subjects made from the forward machine itself"""
    def __init__(w,F,rng):
        w.F=F;w.r=rng;w.by=[[b for b in range(256) if F.cl[b]==a] for a in range(F.K)]
        w.by=[[b for b in v if 32<=b<127] or v for v in w.by];d=[0 if x else 99 for x in F.acc]
        for _ in range(F.n):d=[min([d[i]]+[1+d[x] for x in F.nx[i] if x>=0]) for i in range(F.n)]
        w.d=d
    def b(w,a):return w.r.choice(w.by[a])
    def match(w,wander=.35,mx=60):
        F=w.F;s=F.start;o=bytearray()
        while 1:
            c=[a for a in range(F.K) if F.nx[s][a]>=0 and(w.d[F.nx[s][a]]<w.d[s] or(len(o)<mx and w.r.random()<wander and w.d[F.nx[s][a]]<99))]
            if not c:
                if F.acc[s]:return bytes(o)
                continue
            a=w.r.choice(c);o.append(w.b(a));s=F.nx[s][a]
            if F.acc[s] and(len(o)>=mx or w.r.random()<.5):return bytes(o)
    def noise(w,k):return bytes(w.b(w.r.randrange(w.F.K)) for _ in range(k))
    def rare(w,n):
        """every byte class at random, but never into an accept, and back to the start only when nothing else is left"""
        F=w.F;s=F.start;o=bytearray()
        while len(o)<n:
            c=[a for a in range(F.K) if F.nx[s][a]>=0 and not F.acc[F.nx[s][a]]]
            z=[a for a in c if F.nx[s][a]!=F.start]
            if z and w.r.random()<.95:c=z
            if not c:o.append(w.b(w.r.randrange(F.K)));s=F.start;continue
            a=w.r.choice(c);o.append(w.b(a));s=F.nx[s][a]
        return bytes(o)
def texts():
    os.makedirs(T,exist_ok=True)
    open(T+'/prose','wb').write(git('docs/dev/dev_journal.md')[:N])
    open(T+'/csrc','wb').write((git('src/ir/dfa.c')+git('src/ir/nfa.c'))[:N])
    open(T+'/log','wb').write(open('/home/pcrec/projects/pcrec-bench/bench/loglines/throughput/t-256k-hit.bin','rb').read()[:N])
    for k in KIND:assert os.path.getsize(T+'/'+k)==N,k
    for k,p in pats.PATS:
        F=jt.form(p,'code','code')[1];w=Walk(F,random.Random('jumptab '+k));m=w.match()
        for _ in range(50):
            if len(m)>=12:break
            z=w.match();m=z if len(z)>len(m) else m
        u=m+b'\n';open(f'{T}/{k}.pred','wb').write((u*(N//len(u)+1))[:N])
        o=bytearray()
        while len(o)<N:o+=w.match()+w.noise(w.r.randrange(1,12))
        open(f'{T}/{k}.scram','wb').write(bytes(o[:N]))
        z=w.match();open(f'{T}/{k}.rare','wb').write(w.rare(N-len(z))+z)
        growth(k,p,F)
        s=[]
        for i in range(400):
            a=[lambda:w.noise(w.r.randrange(0,40)),lambda:w.match()+w.noise(3),lambda:w.noise(5)+w.match()+w.noise(4)+w.match(),lambda:w.rare(30)+w.match(),
               lambda:bytes(w.r.randrange(256) for _ in range(20))][i%5]()
            if i%7==0 and a:j=w.r.randrange(len(a));a=a[:j]+w.noise(1)+a[j+1:]
            s.append(a[:90])
        open(f'{T}/{k}.small','wb').write(b''.join(struct.pack('I',len(x))+x for x in s))
def growth(k,p,F):
    """R-2: a unit u the pattern can start in and never finish, after the bytes it requires: KEY.g1 g2 g4 = 8, 16, 32 KB; none where every start matches soon.
    chosen by simulation over 160 bytes (320 for the winner's check): no accept from any start, the most steps the match-here machine stays alive summed over all starts"""
    c=jt.pcrec(p,'rx',jt.NOEDGE);A=jt.M(c,'rx','anchored');rep=[min(v,key=lambda b:(not 97<=b<123,not 48<=b<58,not 32<=b<127,b)) for a in range(A.K) for v in [[b for b in range(256) if A.cl[b]==a]]]
    st=lambda x:re.search(r'#define RX_%s "(.*?)"\n'%x,c)[1]
    need=b'' if st('REQ_BYTE')=='none' else bytes(int(x) for x in re.findall(r'\d+',st('REQ_BYTE')))
    need+=bytes(int(z.strip('[')[:2],16) for z in re.findall(r'\[[^\]]*\]|[0-9a-f]{2}',st('REQ_RUN').split('@')[0])) if st('REQ_RUN')!='none' else b''
    word={A.start:b''};q=[A.start]
    for s in q:
        for a in range(A.K):
            x=A.nx[s][a]
            if x>=0 and x not in word and not A.acc[x]:word[x]=word[s]+bytes([rep[a]]);q.append(x)
    units={bytes([b]) for b in rep}|{w for w in word.values() if w}|{w+bytes([b]) for w in word.values() for b in rep}
    def lives(u,pre,z=160):
        t=(pre+u*z)[:z];tot=0
        for i in range(len(t)):
            s=A.start
            if A.acc[s]:return -1
            for b in t[i:]:
                s=A.nx[s][A.cl[b]]
                if s<0:break
                if A.acc[s]:return -1
                tot+=1
        return tot
    pres=[need+x for x in(b'',b'\n',b' ')]+[need[::-1]+b'\n'];z=[(lives(u,b''),-len(u),u) for u in sorted(units,key=lambda u:(len(u),u))[:1500]];z.sort(reverse=True)
    for v,_,u in z[:40]:
        if v<0:break
        for pre in pres:
            if lives(u,pre,320)>=0:
                for i in(1,2,4):open(f'{T}/{k}.g{i}','wb').write((pre+u*(8192*i))[:8192*i])
                print('growth',k,'need',need,'pre',pre,'unit',u,'alive steps in 160 bytes',v,flush=True);return
    print('growth',k,'NONE: every start matches or no text keeps clear of a match',flush=True)
def files(k):return [f'{T}/{x}' for x in KIND]+[f'{T}/{k}.{x}' for x in OWN]+[f for i in(1,2,4) for f in [f'{T}/{k}.g{i}'] if os.path.exists(f)]
def facts(F,R,block,rate):
    """what is known at compile time. chain: the forward machine fed with bytes drawn by the kit's default rates; behind a first search the start is only left"""
    q=[0]*F.K
    for b in range(256):q[F.cl[b]]+=rate[b]
    ms=[F]+([R] if R else [])
    live=[(i,x) for m in ms for i,r in enumerate(m.nx) for x in r if x>=0]
    stay=sum(i==x for i,x in live)/max(1,len(live))
    dist=sum(len(set(x for x in r if x>=0)) for m in ms for r in m.nx)/sum(m.n for m in ms)
    pi=[0]*F.n;pi[F.start]=1;P=[]
    for i in range(F.n):
        row={}
        for a in range(F.K):
            x=F.nx[i][a]
            if i==F.start and block and x==i:continue
            x=F.start if x<0 else x;row[x]=row.get(x,0)+q[a]
        z=sum(row.values());P.append({x:v/z for x,v in row.items()} if z else {F.start:1.})
    for _ in range(4000):
        n=[0]*F.n
        for i,r in enumerate(P):
            for x,v in r.items():n[x]+=pi[i]*v
        pi=[(a+b)/2 for a,b in zip(pi,n)]
    chg=sum(pi[i]*(1-P[i].get(i,0)) for i in range(F.n));ent=sum(pi[i]*-sum(v*math.log2(v) for v in P[i].values() if v>0) for i in range(F.n))
    return dict(states=sum(m.n for m in ms),fwd=F.n,classes=F.K,stay=stay,distinct=dist,changes=chg,surprise=ent)
CC=['nice','-n','19','gcc','-O2','-w']
def cc(d,nm,src,out=None,*x):
    out=out or nm;b=None
    for _ in range(3 if out!='count' else 1):
        a=resource.getrusage(resource.RUSAGE_CHILDREN);subprocess.run([*CC,*x,'-c',f'{d}/{src}.c','-o',f'{d}/{out}.o'],check=True);z=resource.getrusage(resource.RUSAGE_CHILDREN)
        u=z.ru_utime+z.ru_stime-a.ru_utime-a.ru_stime;b=u if b is None else min(b,u)
    t,da,bs=map(int,subprocess.run(['size',f'{d}/{out}.o'],capture_output=True,text=True).stdout.splitlines()[1].split()[:3])
    ij=len(re.findall(r'\bjmp\s+\*',subprocess.run(['objdump','-d','--no-show-raw-insn',f'{d}/{out}.o'],capture_output=True,text=True).stdout))
    return b,t+da+bs,ij
FORMS=['today','today2','code','codenj','rows','flat','vm']
def prog(plant=None):
    rate=rates();ff=open(S+'/facts.tsv','w') if not plant else None;sf=open(S+'/size.tsv','w') if not plant else None;vf=open(S+'/vm.tsv','w') if not plant else None
    for n,(k,p) in enumerate(pats.PATS):
        d=f'{S}/{"p_"+plant if plant else "b"}/{k}';os.makedirs(d,exist_ok=True);use=[]
        for f in FORMS+['count']:
            if plant and f in('today2','codenj','vm','count'):continue
            if f in('today','today2'):c=jt.pcrec(p,f)
            elif f=='vm':
                c=jt.pcrec(p,f,'--engine=vm');q=lambda x:re.search(r'#define VM_%s "?([^"\n]*)'%x,c)[1]
                vf.write('\t'.join([k,q('VM_FRAMELESS'),q('VM_PREFILTER'),str(len(re.findall(r'VM_PUSH\(',c))-1),str(len(re.findall(r'goto \*',c)))])+'\n')
            else:
                try:c,F,R,bl=jt.form(p,f,'code' if f=='codenj' else f,plant)
                except jt.No as e:
                    if plant and str(e)=='no reverse':use=None;break
                    raise
            open(f'{d}/{f}.c','w').write(c.replace(f'#include "{f}.h"',''));r=cc(d,f,f,None,*(['-fno-jump-tables'] if f=='codenj' else []))
            if f!='count':use.append(f)
            if sf and f!='count':sf.write(f'{k}\t{f}\t{r[0]:.3f}\t{r[1]}\t{r[2]}\n')
        if use is None:continue
        obs=[f'{d}/{f}.o' for f in use]
        def link(x,names,o,*fl):
            os.makedirs(f'{d}/{x}_i',exist_ok=True);open(f'{d}/{x}_i/list.h','w').write(''.join(f'V({f})\n' for f in names))
            subprocess.run([*CC,*fl,f'-I{d}/{x}_i',H+'/drv.c',*o,'-lpcre2-8','-o',f'{d}/{x}'],check=True)
        if plant:link('y',use,obs)
        else:
            open(f'{d}/again.c','w').write('');nm=['today','again','today2','code','codenj','rows','flat','vm']
            link('x',nm,obs,'-Dagain_search=today_search','-Dagain_match=today_match');link('y',use+['count'],obs+[f'{d}/count.o'],'-DCOUNT')
            fa=facts(F,R,bl,rate)
            if n==0:ff.write('key\t'+'\t'.join(fa)+'\tpattern\n')
            ff.write(k+'\t'+'\t'.join(f'{x:.4g}' for x in fa.values())+'\t'+p+'\n')
        print(k,'built',flush=True)
def answers(root='b',out='answers.tsv'):
    o=open(S+'/'+out,'w');bad=tot=give=0
    for k,p in pats.PATS:
        x=f'{S}/{root}/{k}/y'
        if not os.path.exists(x):continue
        r=subprocess.run([x,'answers',f'{T}/{k}.small',p],capture_output=True,text=True)
        if r.returncode:print(k,'rc',r.returncode,r.stdout);bad+=1
        for l in r.stdout.splitlines():
            f=l.split('\t');o.write(f'{k}\tsmall\t{l}\n');tot+=int(f[1]);w=sum(map(int,f[3:]));bad+=w>0
            if w and root=='b':print('RED',k,l)
        r=subprocess.run([x,'all',p,*files(k)],capture_output=True,text=True)
        for l in r.stdout.splitlines():
            o.write(f'{k}\ttext\t{l}\n')
            if 'GAVE-UP' in l and l.split('\t')[1]=='vm':give+=1
            elif 'DIFFERS' in l or 'GAVE-UP' in l:
                bad+=1
                if root=='b':print('RED',k,l)
    print(out,'calls on small subjects',tot,'red lines',bad,'texts where the vm gives up at its own work limit',give)
if __name__=='__main__':
    for a in sys.argv[1:]:
        if a=='texts':texts()
        if a=='prog':prog()
        if a=='answers':answers()
        if a=='plant':
            for w in('fwd','rev','anc'):prog(w);answers('p_'+w,f'plant_{w}.tsv')
