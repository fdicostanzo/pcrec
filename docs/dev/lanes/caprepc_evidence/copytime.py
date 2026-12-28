"""caprepc step 1: time the copying caller of r402 F2 and the plain caller, old against new span stores.
copytime.py build BASE_BUILD NEW_BUILD DIR      DIR/bin/<cell>_<arm>_<pad>, DIR/text/<i>, DIR/cells.tsv
copytime.py run DIR CPU ROUNDS                  interleaved runs, DIR/raw.tsv
copytime.py report DIR"""
import os,random,re,statistics,subprocess,sys
HERE=os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0,os.path.join(HERE,'..','caprepb_evidence'));sys.dont_write_bytecode=True
PADS=(0,16,32,48,64,80)
def words(r,lo,hi,a='abcdefghijklmnopqrstuvwxyz'):return ''.join(r.choice(a) for _ in range(r.randint(lo,hi)))
def toks(*t):return lambda r:r.choice(t)
line=lambda r:words(r,0,12)+'\n'
CELLS=[('L','(dog|cat|bird|fish)',toks('dog','cat','bird','fish',' ',' ','a ','and ','do','ca','xy')),
 ('L','([a-z]+)',lambda r:words(r,1,6)+r.choice((' ',' ',', ','1'))),
 ('L','(a(b(c)d)e)',toks('abcde','abcde','abcd','ab','a',' ','xx')),
 ('L','((?<=foo)bar)',toks('foobar','foobar','foo','bar',' ','x')),
 ('D','(?m)$',line),('D',r'\b',lambda r:words(r,1,6)+r.choice((' ',' ',', '))),('D','[a-z]+',lambda r:words(r,1,6)+r.choice((' ',' ',', ','1'))),
 ('D','(?m)^',line),('D','x*',toks('x','x','xx','a','b',' ')),('D','b|c',lambda r:words(r,1,4,'abcde ')),('D','^|$',None)]
CALL=r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#include <sys/syscall.h>
#include <linux/perf_event.h>
struct sp{ptrdiff_t s,e;};
static struct sp out[4096];
__attribute__((noinline)) size_t u_copy(const unsigned char*s,size_t n,struct sp*o){ptrdiff_t c[RX_NCAPS][2];size_t p=0,t=0;while(p<=n&&rx_search(s,n,p,c)==1){o[t&4095].s=c[0][0];o[t&4095].e=c[0][1];t++;p=c[0][1]>c[0][0]?(size_t)c[0][1]:(size_t)c[0][0]+1;}return t;}
__attribute__((noinline)) size_t u_plain(const unsigned char*s,size_t n){ptrdiff_t c[RX_NCAPS][2];size_t p=0,t=0,u=0;while(p<=n&&rx_search(s,n,p,c)==1){t++;u+=(size_t)(c[0][1]-c[0][0]);p=c[0][1]>c[0][0]?(size_t)c[0][1]:(size_t)c[0][0]+1;}return t+(u<<32);}
/* the copying loop with the two ends read one at a time: the one-thing check of the cause */
__attribute__((noinline)) size_t u_apart(const unsigned char*s,size_t n,struct sp*o){ptrdiff_t c[RX_NCAPS][2];size_t p=0,t=0;while(p<=n&&rx_search(s,n,p,c)==1){o[t&4095].s=c[0][0];__asm__ volatile("":::"memory");o[t&4095].e=c[0][1];t++;p=c[0][1]>c[0][0]?(size_t)c[0][1]:(size_t)c[0][0]+1;}return t;}
/* each line of the text as its own subject (^|$ matches at most twice in one) */
static size_t over_lines(int copy,const unsigned char*s,size_t n){size_t r=0,a=0;for(size_t i=0;i<n;i++)if(s[i]=='\n'){r+=copy==1?u_copy(s+a,i-a,out):copy==2?u_apart(s+a,i-a,out):u_plain(s+a,i-a)&0xffffffffu;a=i+1;}return r;}
static long long ns(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1000000000LL+t.tv_nsec;}
int main(int argc,char**argv){
 static unsigned char t[1<<23];FILE*f=fopen(argv[2],"rb");size_t n=fread(t,1,sizeof t,f);fclose(f);
 struct perf_event_attr a;memset(&a,0,sizeof a);a.size=sizeof a;a.type=PERF_TYPE_HARDWARE;a.config=PERF_COUNT_HW_CPU_CYCLES;a.exclude_kernel=1;a.exclude_hv=1;
 int fd=(int)syscall(SYS_perf_event_open,&a,0,-1,-1,0),copy=atoi(argv[1]),reps=atoi(argv[3]),lines=atoi(argv[4]);
 long long bn=1LL<<62,bc=1LL<<62;size_t res=0;
 for(int k=0;k<=reps;k++){long long c0=0,c1=0;if(fd>=0&&read(fd,&c0,8)!=8)c0=0;long long a0=ns();
  res=lines?over_lines(copy,t,n):copy==1?u_copy(t,n,out):copy==2?u_apart(t,n,out):u_plain(t,n);
  long long a1=ns();if(fd>=0&&read(fd,&c1,8)!=8)c1=0;
  if(k){if(a1-a0<bn)bn=a1-a0;if(c1-c0<bc)bc=c1-c0;}}
 printf("%lld %lld %zu %zu\n",bn,fd>=0?bc:0,res,copy&&!lines?(size_t)out[(res-1)&4095].e:0);return 0;}
'''
def build(B,A,D):
    import sweep as W
    for d in ('bin','text','src'):os.makedirs(D+'/'+d,exist_ok=True)
    forms={w:(args,exe) for w,args,exe in W.FORMS};rows=[]
    for pad in PADS:
        subprocess.run(['gcc','-c','-x','assembler','-','-o',f'{D}/src/pad{pad}.o'],input=f'.text\n.p2align 6\n.skip {pad},0x90\n.section .note.GNU-stack,"",@progbits\n',text=True,check=True)
    for i,(w,p,gen) in enumerate(CELLS):
        r=random.Random(1000+i);gen=gen or line;parts=[];n=0
        while n<1<<20:x=gen(r);parts.append(x);n+=len(x)
        open(f'{D}/text/{i}','w').write(''.join(parts))
        args,exe=forms[w];k=('',p.encode());txt={'base':W.run(B+'/'+exe,k,args),'new':W.run(A+'/'+exe,k,args)}
        joined={}
        for arm,t in txt.items():
            src=f'{D}/src/c{i}_{arm}.c';open(src,'w',encoding='latin-1').write(t+CALL)
            s=W.cc(t+CALL,'-O2');f=W.funcs(s)
            joined[arm]=(sum(W.joins(s).values()),sum(bool(re.search(r'\tv?movdq[au]\t[^,(]*\([^)]*\), %xmm',f.get(x,''))) for x in ('u_copy',)))
            subprocess.run(['gcc','-O2','-w','-c',src,'-o',src[:-1]+'o'],check=True)
            for pad in PADS:subprocess.run(['gcc',f'{D}/src/pad{pad}.o',src[:-1]+'o','-o',f'{D}/bin/c{i}_{arm}_{pad}'],check=True)
        row=[i,w,p,int(txt['base']!=txt['new']),int(W.undo(txt['new'])==txt['base']),W.st(txt['new'],'ENGINE'),*joined['base'],*joined['new']]
        rows.append(row);print(*row,sep='\t',flush=True)
    open(D+'/cells.tsv','w').write(''.join('\t'.join(map(str,r))+'\n' for r in rows))
ARMS=('base','new','aa')
def run(D,cpu,rounds):
    os.sched_setaffinity(0,{cpu});rng=random.Random(7);out=open(D+'/raw.tsv','w')
    for rd in range(rounds):
        for i in range(len(CELLS)):
            for copy in (1,0,2):
                for pad in PADS:
                    arms=list(ARMS);rng.shuffle(arms)
                    for arm in arms:
                        x=subprocess.run([f'{D}/bin/c{i}_{"base" if arm=="aa" else arm}_{pad}',str(copy),f'{D}/text/{i}','3',str(int(CELLS[i][1]=='^|$'))],capture_output=True,text=True,timeout=60,check=True).stdout.split()
                        print(rd,i,copy,pad,arm,*x,sep='\t',file=out)
        out.flush();print('round',rd,flush=True)
def report(D):
    V={};res={}
    for l in open(D+'/raw.tsv'):
        rd,i,copy,pad,arm,ns,cy,m,last=l.split('\t');i,copy,pad=int(i),int(copy),int(pad)
        V.setdefault((i,copy,arm),[]).append((int(ns),int(cy),pad));res.setdefault((i,copy),set()).add((m,last.strip()))
    assert all(len(v)==1 for v in res.values()),'answers differ'
    spread={0:[],1:[]}
    print('pattern\tform\tcaller\tmatches\tcyc/match base\tnew/base cyc min\tmed\tnew/base ns min\tmed\taa cyc min\tmed\tper-placement new/base cyc min')
    for i,(w,p,_) in enumerate(CELLS):
        for copy in (1,0,2):
            b,n,a=(V[i,copy,x] for x in ARMS);m=int(next(iter(res[i,copy]))[0])&0xffffffff
            q=lambda x,j,f:f([v[j] for v in x])
            r=lambda x,j,f:q(x,j,f)/q(b,j,f)
            pp=[min(v[1] for v in n if v[2]==d)/min(v[1] for v in b if v[2]==d) for d in PADS]
            spread[0]+=[r(a,1,min),r(a,1,statistics.median)];spread[1]+=[r(a,0,min),r(a,0,statistics.median)]
            print(p,w,('plain','copy','apart')[copy],m,'%.1f'%(q(b,1,min)/m),*('%.3f'%r(x,j,f) for x,j in ((n,1),(n,0),(a,1)) for f in (min,statistics.median)),' '.join('%.2f'%v for v in pp),sep='\t')
    for j,nm in ((0,'cycles'),(1,'ns')):print('control base/base',nm,'range %.3f .. %.3f'%(min(spread[j]),max(spread[j])))
if __name__=='__main__':
    c=sys.argv[1]
    if c=='build':build(*sys.argv[2:5])
    elif c=='run':run(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]))
    else:report(sys.argv[2])
