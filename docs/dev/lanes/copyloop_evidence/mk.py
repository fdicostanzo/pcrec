import re,subprocess,random,sys
D='/var/tmp/pcrec-pcrec/scratch/mgr/regs/'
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
typedef struct{ptrdiff_t s,e;}rv_t;
#define NEXT(s_,e_) ((e_)>(s_)?(size_t)(e_):(size_t)(s_)+1)
__attribute__((noinline)) size_t u_copy(const unsigned char*s,size_t n,struct sp*o){ptrdiff_t c[RX_NCAPS][2];size_t p=0,t=0;while(p<=n&&rx_search(s,n,p,c)==1){o[t&4095].s=c[0][0];o[t&4095].e=c[0][1];t++;p=NEXT(c[0][0],c[0][1]);}return t;}
__attribute__((noinline)) size_t u_plain(const unsigned char*s,size_t n){ptrdiff_t c[RX_NCAPS][2];size_t p=0,t=0,u=0;while(p<=n&&rx_search(s,n,p,c)==1){t++;u+=(size_t)(c[0][1]-c[0][0]);p=NEXT(c[0][0],c[0][1]);}return t+((u&0)<<32);}
__attribute__((noinline)) size_t u_nn(const unsigned char*s,size_t n,struct sp*o){rx_iter it=rx_iter_init(s,n);ptrdiff_t c[16][RX_NCAPS][2];size_t t=0,g;while((g=rx_next_n(&it,&c[0][0],16)))for(size_t i=0;i<g;i++,t++){o[t&4095].s=c[i][0][0];o[t&4095].e=c[i][0][1];}return t;}
#ifdef BYV
__attribute__((noinline,noclone)) rx_rv rx_search_v(const unsigned char*s,size_t n,size_t p){return p>n?(rx_rv){-1,-1}:rx_prefilter(s,n,p,NULL);}
__attribute__((noinline)) size_t u_vcopy(const unsigned char*s,size_t n,struct sp*o){size_t p=0,t=0;rx_rv m;while(p<=n&&(m=rx_search_v(s,n,p)).s>=0){o[t&4095].s=m.s;o[t&4095].e=m.e;t++;p=NEXT(m.s,m.e);}return t;}
__attribute__((noinline)) size_t u_vplain(const unsigned char*s,size_t n){size_t p=0,t=0,u=0;rx_rv m;while(p<=n&&(m=rx_search_v(s,n,p)).s>=0){t++;u+=(size_t)(m.e-m.s);p=NEXT(m.s,m.e);}return t+((u&0)<<32);}
#endif
int main(int argc,char**argv){static unsigned char t[1<<23];FILE*f=fopen(argv[1],"rb");size_t n=fread(t,1,sizeof t,f);fclose(f);int w=atoi(argv[2]);
 struct perf_event_attr a;memset(&a,0,sizeof a);a.size=sizeof a;a.type=PERF_TYPE_HARDWARE;a.config=PERF_COUNT_HW_CPU_CYCLES;a.exclude_kernel=1;a.exclude_hv=1;int fd=(int)syscall(SYS_perf_event_open,&a,0,-1,-1,0);
 long long b=1LL<<62;size_t r=0;for(int k=0;k<9;k++){long long c0=0,c1=0;if(read(fd,&c0,8)!=8)return 9;
 switch(w){case 0:r=u_plain(t,n);break;case 1:r=u_copy(t,n,out);break;case 2:r=u_nn(t,n,out);break;
#ifdef BYV
 case 3:r=u_vplain(t,n);break;case 4:r=u_vcopy(t,n,out);break;
#endif
 }if(read(fd,&c1,8)!=8)return 9;if(k&&c1-c0<b)b=c1-c0;}
 printf("%.2f %zu %td\n",(double)b/(double)r,r,w==1||w==2||w==4?out[(r-1)&4095].e:0);return 0;}
'''
def reg(t):
    i=t.index('static int rx_prefilter('); j=t.index('\n}\n',i); f=t[i:j]
    f=f.replace('static int rx_prefilter','static rx_rv rx_prefilter').replace('return 0;','return (rx_rv){-1,-1};').replace('return 1;','return (rx_rv){(ptrdiff_t)landing_position,(ptrdiff_t)last_accept_position};')
    t=t[:i]+'typedef struct{ptrdiff_t s,e;}rx_rv;\n'+f+t[j:]
    t=t.replace('ptrdiff_t (*capture_spans)[2], rx_run_state *run)\n{\n    if (search_from > subject_length) return 0;\n    (void)run;\n    return rx_prefilter(subject, subject_length, search_from, capture_spans);','ptrdiff_t (*capture_spans)[2], rx_run_state *run)\n{\n    if (search_from > subject_length) return 0;\n    (void)run;\n    return rx_prefilter(subject, subject_length, search_from, capture_spans).s>=0;')
    a=t.index('    r = rx_search_run(s, n, lo, c, run);'); b=t.index('    return 1;',a)
    return t[:a]+'    (void)run; { rx_rv m = rx_prefilter(s, n, lo, c); r = m.s >= 0; if (r != 1) return r;\n *lop = m.e > m.s ? (size_t)m.e : (size_t)m.s + 1; }\n'+t[b:]
o=open(D+'old.c').read(); w=open(D+'new.c').read()
for n,t,x in (('old',o,[]),('new',w,[]),('reg',reg(o),['-DBYV']),('regnew',reg(w),['-DBYV'])):
    open(D+'t_%s.c'%n,'w').write(t+CALL); subprocess.run(['gcc','-O2','-w','-I',D,*x,'-o',D+'t_'+n,D+'t_%s.c'%n],check=True)
r=random.Random(7); s=''
while len(s)<1<<20: s+=''.join(r.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(r.randint(1,9)))+r.choice((' ',' ',', ','1'))
open(D+'text','w').write(s)
