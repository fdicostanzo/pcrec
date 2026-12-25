/* jumptab driver. list.h: V(name) per form, today first.
 *   drv answers FILE PATTERN     FILE: length-prefixed small subjects; every start of each, every form against libpcre2 (byte mode) and today
 *   drv all PATTERN TEXT..       find-all on whole texts, every form against libpcre2; and the counting form's steps and state changes
 *   drv time ROUND REPS NS TEXT..   groups on one core: for every text, REPS times, every form in turn (first form and stride move, NT is a power of two), one untimed pass first; a sample is
 *                                find-all repeated until about NS ns. cycles, instructions, branch misses: user mode, this process.
 *                                a form whose one pass takes over 40 ms is run ONCE a round (column 5 = samples)
 *   drv here ...                 the same for the match-here entry, a list of places in each text; numbers are per CALL
 * the match-here answers of `answers` are the last column: against libpcre2 with PCRE2_ANCHORED */
#define _GNU_SOURCE
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <stdint.h>
#include <unistd.h>
#include <time.h>
#include <sys/syscall.h>
#include <sys/ioctl.h>
#include <linux/perf_event.h>
typedef struct{const unsigned char*subject;size_t len,pos,ncap;const ptrdiff_t(*caps)[2];void*user;const void*vars;size_t nvars;}C;   /* rx_ctx */
typedef int(*F)(const unsigned char*,size_t,size_t,ptrdiff_t(*)[2]);typedef ptrdiff_t(*G)(const C*);
#define V(f) int f##_search(const unsigned char*,size_t,size_t,ptrdiff_t(*)[2]);ptrdiff_t f##_match(const C*);
#include "list.h"
#undef V
#ifdef COUNT
extern unsigned long count_steps,count_changes;
#endif
static struct{const char*n;F f;G g;}T[]={
#define V(f) {#f,f##_search,f##_match},
#include "list.h"
};
#define NT (int)(sizeof T/sizeof*T)
static unsigned char*rd(const char*p,size_t*n){FILE*f=fopen(p,"rb");if(!f)exit(8);fseek(f,0,2);*n=ftell(f);rewind(f);unsigned char*b=malloc(*n+1);if(fread(b,1,*n,f)!=*n)exit(9);fclose(f);return b;}
#define FOLD(a,b) (h=(h*1000003u+(unsigned long)(a))*1000003u+(unsigned long)(b))
static __attribute__((noinline)) long all(F f,const unsigned char*s,size_t n,unsigned long*H){size_t p=0;long c=0;ptrdiff_t o[8][2];unsigned long h=1;
 while(p<=n){int r=f(s,n,p,o);if(r<=0){if(r<0)c=-1000;break;}c++;FOLD(o[0][0],o[0][1]);p=(size_t)o[0][1]+(o[0][1]==o[0][0]);}*H=h;return c;}
/* match-here: one call at every position of the list. bytes = 1 + bytes matched, the unit a cell is given in is a CALL */
static size_t PO[4096];static int NP;
static __attribute__((noinline)) long here(G g,const unsigned char*s,size_t n,unsigned long*H){long c=0;unsigned long h=1;C x={0};x.subject=s;x.len=n;
 for(int i=0;i<NP;i++){x.pos=PO[i];ptrdiff_t r=g(&x);if(r<-1){c=-1000000;break;}c+=r>=0;FOLD(r,i);}*H=h;return c;}
/* every match start today finds (at most 1000, at most 512 KB matched), and as many places 97 bytes apart */
static void places(const unsigned char*s,size_t n){size_t p=0,b=0;ptrdiff_t o[8][2];NP=0;
 while(p<=n&&NP<1000&&b<(1u<<19)&&T[0].f(s,n,p,o)>0){PO[NP++]=o[0][0];b+=o[0][1]-o[0][0];p=(size_t)o[0][1]+(o[0][1]==o[0][0]);}
 int m=NP<8?8:NP;b=0;for(int i=0;i<m&&b<(1u<<19);i++){C x={0};x.subject=s;x.len=n;x.pos=PO[NP++]=(size_t)(i+1)*97%n;ptrdiff_t r=T[0].g(&x);b+=r>0?r:0;}}
static long run(int hr,int j,const unsigned char*s,size_t n,unsigned long*H){return hr?here(T[j].g,s,n,H):all(T[j].f,s,n,H);}
static int pe(uint64_t c,int g){struct perf_event_attr a={0};a.type=PERF_TYPE_HARDWARE;a.size=sizeof a;a.config=c;a.disabled=g<0;a.exclude_kernel=1;a.exclude_hv=1;a.read_format=PERF_FORMAT_TOTAL_TIME_ENABLED|PERF_FORMAT_TOTAL_TIME_RUNNING;return syscall(SYS_perf_event_open,&a,0,-1,g,0);}
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
static int cmp(const void*a,const void*b){double x=*(const double*)a,y=*(const double*)b;return (x>y)-(x<y);}
static double med(double*v,int n){qsort(v,n,sizeof*v,cmp);return n&1?v[n/2]:(v[n/2-1]+v[n/2])/2;}
static const char*base(const char*p){const char*q=strrchr(p,'/');return q?q+1:p;}
int main(int c,char**v){
 int hr=!strcmp(v[1],"here");if(hr||!strcmp(v[1],"time")){int fd[3],reps=atoi(v[3]);double ns=atof(v[4]);
  fd[0]=pe(PERF_COUNT_HW_CPU_CYCLES,-1);fd[1]=pe(PERF_COUNT_HW_INSTRUCTIONS,fd[0]);fd[2]=pe(PERF_COUNT_HW_BRANCH_MISSES,fd[0]);if(fd[0]<0||fd[1]<0||fd[2]<0)return 7;
  double*S=malloc(sizeof(double)*NT*4*reps);
  for(int t=5;t<c;t++){size_t n;unsigned char*b=rd(v[t],&n);unsigned long h[64];long m[64],K[64];int rs[64];if(hr)places(b,n);double un=hr?NP:n;
   for(int j=0;j<NT;j++){double z=now();m[j]=run(hr,j,b,n,&h[j]);z=now()-z;long k=1;rs[j]=reps;
    if(z>4e7)rs[j]=1;else for(;;){z=now();for(long i=0;i<k;i++)run(hr,j,b,n,&h[j]);z=now()-z;if(z>=ns*0.7||z>ns*0.4&&k==1)break;k=z<ns/20?k*10:(long)(k*ns/z)+1;}
    K[j]=k;}
   int bad=0;
   for(int r=0;r<reps;r++)for(int j0=0;j0<NT;j0++){int j=(j0*(2*(r%(NT/2))+1)+r)%NT;if(r>=rs[j])continue;long k=K[j];unsigned long hh=0;if(rs[j]>1)run(hr,j,b,n,&hh);uint64_t x[3][3];
     ioctl(fd[0],PERF_EVENT_IOC_RESET,PERF_IOC_FLAG_GROUP);double z=now();ioctl(fd[0],PERF_EVENT_IOC_ENABLE,PERF_IOC_FLAG_GROUP);
     for(long i=0;i<k;i++)run(hr,j,b,n,&hh);
     ioctl(fd[0],PERF_EVENT_IOC_DISABLE,PERF_IOC_FLAG_GROUP);z=now()-z;if(hh!=h[j])bad=1;
     for(int q=0;q<3;q++){if(read(fd[q],x[q],24)!=24)return 6;if(x[q][1]!=x[q][2])bad|=2;S[(j*4+q)*reps+r]=(double)x[q][0]/k/un;}S[(j*4+3)*reps+r]=z/k/un;}
   for(int j=0;j<NT;j++){double y[4];for(int q=0;q<4;q++)y[q]=med(S+(j*4+q)*reps,rs[j]);
    printf("%s\t%s\t%s\t%s\t%d\t%ld\t%ld\t%016lx\t%d\t%.5f\t%.5f\t%.5f\t%.5f\n",v[1],v[2],base(v[t]),T[j].n,rs[j],K[j],m[j],h[j],bad|(h[j]!=h[0])<<2,y[0],y[1],(hr?1:1024)*y[2],y[3]);}
   free(b);}
  return 0;}
 int e,an=!strcmp(v[1],"answers");PCRE2_SIZE eo;const char*ps=v[an?3:2];
 pcre2_code*pc=pcre2_compile((PCRE2_SPTR)ps,strlen(ps),0,&e,&eo,0);if(!pc){printf("libpcre2 refuses %d at %zu\n",e,eo);return 3;}
 pcre2_jit_compile(pc,PCRE2_JIT_COMPLETE);pcre2_match_data*md=pcre2_match_data_create(16,0);PCRE2_SIZE*ov=pcre2_get_ovector_pointer(md);
 if(!an){for(int t=3;t<c;t++){size_t n;unsigned char*b=rd(v[t],&n);size_t p=0;long m=0;unsigned long h=1;
   while(p<=n){int r=pcre2_match(pc,b,n,p,0,md,0);if(r<=0){if(r<-1)m=-9999;break;}m++;FOLD(ov[0],ov[1]);p=ov[1]+(ov[1]==ov[0]);}
   for(int k=0;k<NT;k++){unsigned long g;
#ifdef COUNT
    count_steps=count_changes=0;
#endif
    long q=all(T[k].f,b,n,&g);printf("%s\t%s\t%ld\t%s",base(v[t]),T[k].n,q,q<0?"GAVE-UP":q==m&&g==h?"ok":"DIFFERS");
#ifdef COUNT
    if(!strcmp(T[k].n,"count"))printf("\t%.4f\t%.4f",(double)count_steps/n,(double)count_changes/n);
#endif
    puts("");}free(b);}return 0;}
 size_t n;unsigned char*b=rd(v[2],&n);long q=0,hit=0,d[64]={0},d0[64]={0},da[64]={0};
 for(size_t i=0;i<n;){unsigned m;memcpy(&m,b+i,4);i+=4;unsigned char*s=malloc(m+1);memcpy(s,b+i,m);i+=m;
  for(size_t p=0;p<=m;p++){int r=pcre2_match(pc,s,m,p,0,md,0);if(r<-1)return 4;int R=r>0;q++;hit+=R;ptrdiff_t A=R?(ptrdiff_t)ov[0]:0,B=R?(ptrdiff_t)ov[1]:0,y0[2]={0};int t0=0;r=pcre2_match(pc,s,m,p,PCRE2_ANCHORED,md,0);if(r<-1)return 5;ptrdiff_t W=r>0?(ptrdiff_t)(ov[1]-p):-1;C x={0};x.subject=s;x.len=m;x.pos=p;
   for(int k=0;k<NT;k++){ptrdiff_t y[8][2]={{0}};int t=T[k].f(s,m,p,y);if(!k){t0=t;y0[0]=y[0][0];y0[1]=y[0][1];}
    da[k]+=T[k].g(&x)!=W;d0[k]+=t!=t0||(t==1&&(y[0][0]!=y0[0]||y[0][1]!=y0[1]));d[k]+=t!=R||(R&&(y[0][0]!=A||y[0][1]!=B));}}
  free(s);}
 for(int k=0;k<NT;k++)printf("%s\t%ld\t%ld\t%ld\t%ld\t%ld\n",T[k].n,q,hit,d[k],d0[k],da[k]);
 return 0;}
