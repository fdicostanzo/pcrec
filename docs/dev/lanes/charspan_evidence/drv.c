/* charspan driver. list.h: V(function) per form; the first is today's compiler.
 *   drv count TEXT..      find-all per form and text: matches, hash, instructions, branch misses, L1 data misses per KB (user, this process)
 *   drv time TEXT..       the same, best of 9 in cycles a byte (only on an idle, pinned box)
 *   drv answers FILE PATTERN OPTS   every start of every small text: libpcre2 10.46, and form 0, against every form */
#define _GNU_SOURCE
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <stdint.h>
#include <unistd.h>
#include <sys/syscall.h>
#include <sys/ioctl.h>
#include <linux/perf_event.h>
#include <x86intrin.h>
#define V(f) int f(const unsigned char*,size_t,size_t,ptrdiff_t(*)[2]);
#include "list.h"
typedef int(*F)(const unsigned char*,size_t,size_t,ptrdiff_t(*)[2]);
static struct{const char*n;F f;}T[]={
#undef V
#define V(f) {#f,f},
#include "list.h"
};
#define NT (int)(sizeof T/sizeof*T)
static unsigned char*rd(const char*p,size_t*n){FILE*f=fopen(p,"rb");if(!f)exit(8);fseek(f,0,2);*n=ftell(f);rewind(f);unsigned char*b=malloc(*n+1);if(fread(b,1,*n,f)!=*n)exit(9);fclose(f);return b;}
static long all(F f,const unsigned char*s,size_t n,unsigned long*h){size_t p=0;long c=0;ptrdiff_t o[8][2];*h=1;
 while(p<=n){int r=f(s,n,p,o);if(r<0){*h=0;return r;}if(!r)break;c++;*h=*h*1000003u+(unsigned long)o[0][0];*h=*h*1000003u+(unsigned long)o[0][1];
  if(o[0][1]==o[0][0]){p=(size_t)o[0][1]+1;while(p<n&&(s[p]&0xC0)==0x80)p++;}else p=(size_t)o[0][1];}return c;}
static int pe(int t,uint64_t c,int g){struct perf_event_attr a={0};a.type=t;a.size=sizeof a;a.config=c;a.disabled=g<0;a.exclude_kernel=1;a.exclude_hv=1;return syscall(SYS_perf_event_open,&a,0,-1,g,0);}
int main(int c,char**v){
 if(!strcmp(v[1],"count")){int fd[3];fd[0]=pe(PERF_TYPE_HARDWARE,PERF_COUNT_HW_INSTRUCTIONS,-1);fd[1]=pe(PERF_TYPE_HARDWARE,PERF_COUNT_HW_BRANCH_MISSES,fd[0]);
  fd[2]=pe(PERF_TYPE_HW_CACHE,PERF_COUNT_HW_CACHE_L1D|PERF_COUNT_HW_CACHE_OP_READ<<8|PERF_COUNT_HW_CACHE_RESULT_MISS<<16,fd[0]);if(fd[0]<0)return 7;
  for(int t=2;t<c;t++){size_t n;unsigned char*b=rd(v[t],&n);const char*nm=strrchr(v[t],'/')+1;
   for(int k=0;k<NT;k++){unsigned long h;long m=0;uint64_t x[3]={0};all(T[k].f,b,n>20000?20000:n,&h);
    ioctl(fd[0],PERF_EVENT_IOC_RESET,PERF_IOC_FLAG_GROUP);ioctl(fd[0],PERF_EVENT_IOC_ENABLE,PERF_IOC_FLAG_GROUP);m=all(T[k].f,b,n,&h);ioctl(fd[0],PERF_EVENT_IOC_DISABLE,PERF_IOC_FLAG_GROUP);
    for(int j=0;j<3;j++)if(fd[j]<0||read(fd[j],&x[j],8)!=8)x[j]=0;
    printf("%s\t%s\t%ld\t%016lx\t%.3f\t%.3f\t%.3f\n",nm,T[k].n,m,h,(double)x[0]/n,1024.0*x[1]/n,1024.0*x[2]/n);}
   free(b);}
  return 0;}
 if(!strcmp(v[1],"time")){for(int t=2;t<c;t++){size_t n;unsigned char*b=rd(v[t],&n);
   for(int k=0;k<NT;k++){unsigned long h;unsigned long long best=~0ull;long m=0;for(int r=0;r<9;r++){unsigned a;unsigned long long z=__rdtscp(&a);m=all(T[k].f,b,n,&h);z=__rdtscp(&a)-z;if(z<best)best=z;}printf("%s\t%s\t%ld\t%016lx\t%.3f\n",strrchr(v[t],'/')+1,T[k].n,m,h,(double)best/n);}free(b);}return 0;}
 size_t n;unsigned char*b=rd(v[2],&n);int e;PCRE2_SIZE eo;uint32_t op=PCRE2_UTF|PCRE2_MATCH_INVALID_UTF|(strchr(v[4],'u')?PCRE2_UCP:0)|(strchr(v[4],'d')?PCRE2_NO_DOTSTAR_ANCHOR:0);
 pcre2_code*pc=pcre2_compile((PCRE2_SPTR)v[3],strlen(v[3]),op,&e,&eo,0);if(!pc){printf("libpcre2 refuses %d at %zu\n",e,eo);return 3;}
 pcre2_jit_compile(pc,PCRE2_JIT_COMPLETE);pcre2_match_data*md=pcre2_match_data_create(16,0);
 long q=0,g=0,hit=0;long*d=calloc(NT,sizeof*d),*d0=calloc(NT,sizeof*d);int*sh=calloc(NT,sizeof*sh);
 for(size_t i=0;i<n;){unsigned m;memcpy(&m,b+i,4);i+=4;unsigned char*s=malloc(m+1);memcpy(s,b+i,m);s[m]=0xEE;i+=m;
  for(size_t p=0;p<=m;p++){if(p&&p<m&&(s[p]&0xC0)==0x80)continue;q++;
   int r=pcre2_match(pc,s,m,p,0,md,0);PCRE2_SIZE*ov=pcre2_get_ovector_pointer(md);int R=r>0;ptrdiff_t A=R?(ptrdiff_t)ov[0]:0,B=R?(ptrdiff_t)ov[1]:0;if(r<-1){g++;continue;}hit+=R;
   ptrdiff_t y0[8][2]={{0}};int t0=0;
   for(int k=0;k<NT;k++){ptrdiff_t y[8][2]={{0}};int t=T[k].f(s,m,p,y);if(!k){t0=t;memcpy(y0,y,sizeof y);}
    if(t!=t0||(t==1&&(y[0][0]!=y0[0][0]||y[0][1]!=y0[0][1])))d0[k]++;
    if(t!=R||(R&&(y[0][0]!=A||y[0][1]!=B))){d[k]++;if(sh[k]++<2){printf("   %s from %zu: libpcre2 %d [%td,%td], %d [%td,%td] on ",T[k].n,p,R,A,B,t,y[0][0],y[0][1]);for(unsigned j=0;j<m;j++)printf("%02x",s[j]);puts("");}}}}
  free(s);}
 for(int k=0;k<NT;k++)printf("%s\t%ld calls, %ld matched, %ld given up\tdiffer from libpcre2 %ld\tfrom today %ld\n",T[k].n,q,hit,g,d[k],d0[k]);
 return 0;}
