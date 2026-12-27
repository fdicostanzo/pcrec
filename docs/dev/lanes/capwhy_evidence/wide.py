"""capwhy: every splitting byte pattern of the corpus, on / off / off2 (null) / son, over 8 layouts.   wide.py build | run | read
Texts: F = the first subject of the corpus block that matches, repeated with a space to 4 KB, every match; N = 4,000 bytes of prose, where the pattern has no match in it."""
import collections,hashlib,os,random,re,statistics as st,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode=True;H=os.path.dirname(os.path.abspath(__file__));R=H.split('/docs/')[0];sys.path.insert(0,R+'/tests/captures')
O='/var/tmp/pcrec-pcrec/scratch/capwhy/wide';N='/var/tmp/pcrec-pcrec/scratch/capwhy/lay/29/N.txt';X=R+'/build/pcrec-harness';L=8;AR=('off','off2','on','son')
DRV=r'''#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>
typedef ptrdiff_t sp[2];typedef int(*fn)(const unsigned char*,size_t,size_t,sp*);
int off_search(const unsigned char*,size_t,size_t,sp*);int off2_search(const unsigned char*,size_t,size_t,sp*);int on_search(const unsigned char*,size_t,size_t,sp*);int son_search(const unsigned char*,size_t,size_t,sp*);
static const fn F[4]={off_search,off2_search,on_search,son_search};static const char*M[4]={"off","off2","on","son"};
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
static volatile long sink;
static __attribute__((noinline,aligned(64))) long unit(fn f,const unsigned char*s,size_t n,long reps){long h=0;sp o[128];for(long k=0;k<reps;k++){size_t p=0;for(;;){int r=f(s,n,p,o);if(r<=0){h+=r;break;}h+=o[0][1]+1;p=(size_t)o[0][1]+(o[0][1]==o[0][0]);if(p>n)break;}}return h;}
static int cnt(const unsigned char*s,size_t n){size_t p=0;int m=0;sp o[128];while(p<=n&&off_search(s,n,p,o)>0){m++;p=(size_t)o[0][1]+(o[0][1]==o[0][0]);}return m;}
static void go(char t,const unsigned char*s0,size_t n,int seed){unsigned char*s=malloc(n+1);memcpy(s,s0,n);int m=cnt(s,n);long h=unit(F[0],s,n,1);for(int a=1;a<4;a++)if(unit(F[a],s,n,1)!=h){printf("BAD\n");exit(3);}
 long rp[4];for(int r=0;r<3;r++)for(int k=0;k<4;k++){int a=(k*(seed&1?3:1)+seed/2)%4;if(!r)for(rp[a]=1;;){double x=now();sink+=unit(F[a],s,n,rp[a]);x=now()-x;if(x>60e3)break;rp[a]=x<6e3?rp[a]*8:(long)(rp[a]*90e3/x)+1;}
  double x=now();sink+=unit(F[a],s,n,rp[a]);x=now()-x;printf("%c\t%d\t%s\t%.3f\n",t,m,M[a],x/rp[a]);}free(s);}
int main(int c,char**v){int seed=atoi(v[1]);static unsigned char b[8192];FILE*f=fopen(v[2],"rb");size_t n=fread(b,1,4096,f);fclose(f);if(!cnt(b,n))go('N',b,n,seed);
 for(int i=3;i<c;i++){unsigned char u[256];size_t k=strlen(v[i])/2;for(size_t j=0;j<k;j++)sscanf(v[i]+2*j,"%2hhx",u+j);u[k]=' ';for(n=0;n+k+1<=4096;n+=k+1)memcpy(b+n,u,k+1);if(cnt(b,n)>1){go('F',b,n,seed);break;}}return 0;}'''
def one(q):
    o,p,s=q;import split_check as C;k=hashlib.sha256(p).hexdigest()[:12];d=f'{O}/{k}'
    e=lambda x,a:subprocess.run([X,*a,'-p',x,'--features','all','-o','-','--pattern',p],capture_output=True)
    r=e('on',[C.LEVER])
    if r.returncode or b'#define ON_VM_SEARCH "dfa"' not in r.stdout:return None
    os.makedirs(d,exist_ok=True)
    for a,t in(('on',r.stdout),('son',e('son',[C.LEVER]).stdout),('off',e('off',[]).stdout),('off2',e('off2',[]).stdout)):
        subprocess.run(['gcc','-O2','-w',*(['-fno-tree-slp-vectorize'] if a=='son' else []),'-c','-x','c','-','-o',f'{d}/{a}.o'],input=t,check=True)
    for j in range(L):
        G=random.Random(f'{k}{j}');z=list(AR);G.shuffle(z);fs=[]
        for a in z:open(f'{d}/{a}.s','w').write('.text\n.p2align 6\n.skip %d, 0x90\n'%(16*((j+AR.index(a)*(j//4))%4)+64*G.randrange(1,256)));fs+=[f'{d}/{a}.s',f'{d}/{a}.o']
        subprocess.run(['gcc',O+'/drv.o',*fs,'-o',f'{d}/x{j}','-z','noexecstack'],check=True)
    su=[x.hex() for x in C.F.near(s,o,p) if x][:150];open(d+'/a','w').write('\n'.join([p.decode('latin-1').encode('unicode_escape').decode(),re.search(rb'ON_DFA_SCAN "(.*?)"',r.stdout)[1].decode()]+su));return k
def build():
    import split_check as C
    class Q:pcrec=R+'/build/pcrec';t_cc=60
    os.makedirs(O,exist_ok=True);subprocess.run(['gcc','-O2','-w','-c','-x','c','-','-o',O+'/drv.o'],input=DRV,text=True,check=True)
    with ThreadPoolExecutor(10) as P:K=[k for k in P.map(one,[q for q in C.F.corpus(Q()) if q[0]=='-']) if k]
    open(O+'/keys','w').write('\n'.join(K));print('built',len(K))
def run():
    bad=0
    with open(O+'/time.tsv','w') as w:
        for j in range(L):
            for k in open(O+'/keys').read().split():
                p,_,*s=open(f'{O}/{k}/a').read().split('\n');r=subprocess.run(['timeout','20','setarch','-R','taskset','-c','6',f'{O}/{k}/x{j}',str(j),N,*s],capture_output=True,text=True)
                bad+=r.returncode!=0;w.write(''.join(f'{k}\t{j}\t{l}\n' for l in r.stdout.splitlines()))
    print('runs that failed',bad)
def read():
    D=collections.defaultdict(lambda:collections.defaultdict(lambda:collections.defaultdict(list)))
    for l in open(O+'/time.tsv'):k,j,t,m,a,ns=l.split('\t');D[k,t,int(m)][a][j].append(float(ns))
    name={k:open(f'{O}/{k}/a').read().split('\n')[:2] for k in {x[0] for x in D}}
    for t in 'NF':
        R=[]
        for (k,u,m),d in D.items():
            if u==t:
                f={a:st.mean(min(x) for x in d[a].values()) for a in AR};R.append((f['on']/f['off'],f['son']/f['off'],f['off2']/f['off'],m,f,k))
        q=sorted(abs(r[2]-1) for r in R);print(f"{t}: {len(R)} patterns; median on/off {st.median(r[0] for r in R):.2f}; null 95th {100*q[int(.95*len(q))]:.1f} %, largest {100*q[-1]:.1f} %; on slower than today by over 5 %: {sum(r[0]>1.05 for r in R)}, 10 %: {sum(r[0]>1.1 for r in R)}, 20 %: {sum(r[0]>1.2 for r in R)}; with single stores: {sum(r[1]>1.05 for r in R)}, {sum(r[1]>1.1 for r in R)}, {sum(r[1]>1.2 for r in R)}")
        for r in sorted(R,reverse=True):
            if r[0]>1.05:print('   %.2f, single stores %.2f, null %.2f | matches %d, ns %.0f / %.0f | %s | %s'%(*r[:4],r[4]['on'],r[4]['off'],name[r[5]][1],name[r[5]][0][:80]))
if __name__=='__main__':{'build':build,'run':run,'read':read}[sys.argv[1]]()
