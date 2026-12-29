/* capwhy: times every arm of one pattern through ONE loop and one call site; arms.h (generated) lists the arms.
   prog PATTERN ROUNDS ORDER_SEED textname file ...   ROUNDS 0: only check every arm's answers against PCRE2 */
#define _GNU_SOURCE
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>
typedef ptrdiff_t sp[2];
typedef int(*fn)(const unsigned char*,size_t,size_t,sp*);
#include "off.h"       /* rx_iter */
#include "arms.h"      /* X(name, has_groups) ... NA */
#define X(a,g) int a##_search(const unsigned char*,size_t,size_t,sp*); size_t a##_next_n(rx_iter*,sp*,size_t);
ARMS
#undef X
#define X(a,g) {#a,a##_search,g,a##_next_n},
static const struct{const char*n;fn f;int g;rx_nextnfn it;}A[]={ARMS};
#define NA ((int)(sizeof A/sizeof*A))
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
static volatile long sink;
static __attribute__((noinline,aligned(64))) long unit(fn f,const unsigned char*s,size_t n,int all,long reps){long h=0;sp o[64];for(long k=0;k<reps;k++){size_t p=0;for(;;){int r=f(s,n,p,o);if(r<=0)break;h+=o[0][1]+1;if(!all)break;p=(size_t)o[0][1]+(o[0][1]==o[0][0]);if(p>n)break;}}return h;}
/* text I: every match through the artifact's own iterator, 64 at a time; the sum of the ends is checked */
static __attribute__((noinline,aligned(64))) long iter(rx_nextnfn f,int nc,const unsigned char*s,size_t n,long reps){long h=0;static sp o[1024];for(long k=0;k<reps;k++){rx_iter it=RX_ITER_INIT(s,n);size_t q;while((q=f(&it,o,64)))for(size_t i=0;i<q;i++)h+=o[i*nc][0]+o[i*nc][1]+1;}return h;}
#define RUN(a,k) (v[i][0]=='I'?iter(A[a].it,A[a].g==1?(int)ng+1:1,s,n,k):unit(A[a].f,s,n,all,k))
int main(int c,char**v){int er;PCRE2_SIZE eo;uint32_t ng;pcre2_code*re=pcre2_compile((PCRE2_SPTR)v[1],PCRE2_ZERO_TERMINATED,0,&er,&eo,0);if(!re)return 4;
 pcre2_match_data*md=pcre2_match_data_create_from_pattern(re,0);pcre2_pattern_info(re,PCRE2_INFO_CAPTURECOUNT,&ng);
 int R=atoi(v[2]);srand(atoi(v[3]));int ord[32];for(int i=0;i<NA;i++)ord[i]=i;for(int i=NA-1;i>0;i--){int j=rand()%(i+1),t=ord[i];ord[i]=ord[j];ord[j]=t;}
 for(int i=4;i+1<c;i+=2){static unsigned char buf[9000];FILE*F=fopen(v[i+1],"rb");size_t n=fread(buf,1,8999,F);fclose(F);unsigned char*s=malloc(n+1);memcpy(s,buf,n);int all=v[i][0]=='F'||v[i][0]=='I',m=0;
  for(size_t f=0;;){int r=pcre2_match(re,s,n,f,0,md,0);PCRE2_SIZE*w=pcre2_get_ovector_pointer(md);
   for(int a=0;a<NA;a++){sp o[64];int q=A[a].f(s,n,f,o);if((q>0)!=(r>0)){printf("BAD %s %s rc\n",A[a].n,v[i]);return 3;}
    if(r>0)for(uint32_t g=0;g<=(A[a].g?ng:0);g++)if(o[g][0]!=(ptrdiff_t)w[2*g]||o[g][1]!=(ptrdiff_t)w[2*g+1]){printf("BAD %s %s group %u\n",A[a].n,v[i],g);return 3;}}
   if(r<=0)break;m++;if(!all)break;f=w[1]+(w[1]==w[0]);if(f>n)break;}
  if(v[i][0]=='I')for(int a=1;a<NA;a++)if(RUN(a,1)!=RUN(0,1)){printf("BAD %s iterator\n",A[a].n);return 3;}
  if(!R){printf("%s\t%d\n",v[i],m);continue;}
  for(int r=0;r<R;r++)for(int k=0;k<NA;k++){int a=ord[k];static long rp[32];if(!r){rp[a]=1;for(;;){double t=now();sink+=RUN(a,rp[a]);t=now()-t;if(t>100e3)break;rp[a]=t<10e3?rp[a]*8:(long)(rp[a]*150e3/t)+1;}}
   double t=now();sink+=RUN(a,rp[a]);t=now()-t;printf("%s\t%s\t%.3f\n",v[i],A[a].n,t/rp[a]);}
  free(s);}
 return 0;}
