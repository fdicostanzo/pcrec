/* jumptab driver. list.h: V(name) per form, today first.
 *   drv answers FILE PATTERN     FILE: length-prefixed small subjects; every start of each, every form against libpcre2 (byte mode) and today
 *   drv all PATTERN TEXT..       find-all on whole texts, every form against libpcre2; and the counting form's steps and state changes
 *   drv time ROUND REPS NS TEXT..   groups on one core: for every text, REPS times, every form in turn (the first form rotates); a sample is
 *                                find-all repeated until about NS ns. cycles, instructions, branch misses: user mode, this process */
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
typedef int(*F)(const unsigned char*,size_t,size_t,ptrdiff_t(*)[2]);
#define V(f) int f##_search(const unsigned char*,size_t,size_t,ptrdiff_t(*)[2]);
#include "list.h"
#undef V
#ifdef COUNT
extern unsigned long count_steps,count_changes;
#endif
static struct{const char*n;F f;}T[]={
#define V(f) {#f,f##_search},
#include "list.h"
};
#define NT (int)(sizeof T/sizeof*T)
static unsigned char*rd(const char*p,size_t*n){FILE*f=fopen(p,"rb");if(!f)exit(8);fseek(f,0,2);*n=ftell(f);rewind(f);unsigned char*b=malloc(*n+1);if(fread(b,1,*n,f)!=*n)exit(9);fclose(f);return b;}
#define FOLD(a,b) (h=(h*1000003u+(unsigned long)(a))*1000003u+(unsigned long)(b))
static __attribute__((noinline)) long all(F f,const unsigned char*s,size_t n,unsigned long*H){size_t p=0;long c=0;ptrdiff_t o[8][2];unsigned long h=1;
 while(p<=n){int r=f(s,n,p,o);if(r<=0){if(r<0)c=-1000;break;}c++;FOLD(o[0][0],o[0][1]);p=(size_t)o[0][1]+(o[0][1]==o[0][0]);}*H=h;return c;}
static int pe(uint64_t c,int g){struct perf_event_attr a={0};a.type=PERF_TYPE_HARDWARE;a.size=sizeof a;a.config=c;a.disabled=g<0;a.exclude_kernel=1;a.exclude_hv=1;a.read_format=PERF_FORMAT_TOTAL_TIME_ENABLED|PERF_FORMAT_TOTAL_TIME_RUNNING;return syscall(SYS_perf_event_open,&a,0,-1,g,0);}
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
static int cmp(const void*a,const void*b){double x=*(const double*)a,y=*(const double*)b;return (x>y)-(x<y);}
static double med(double*v,int n){qsort(v,n,sizeof*v,cmp);return n&1?v[n/2]:(v[n/2-1]+v[n/2])/2;}
static const char*base(const char*p){const char*q=strrchr(p,'/');return q?q+1:p;}
int main(int c,char**v){
 if(!strcmp(v[1],"time")){int fd[3],reps=atoi(v[3]);double ns=atof(v[4]);
  fd[0]=pe(PERF_COUNT_HW_CPU_CYCLES,-1);fd[1]=pe(PERF_COUNT_HW_INSTRUCTIONS,fd[0]);fd[2]=pe(PERF_COUNT_HW_BRANCH_MISSES,fd[0]);if(fd[0]<0||fd[1]<0||fd[2]<0)return 7;
  double*S=malloc(sizeof(double)*NT*4*reps);
  for(int t=5;t<c;t++){size_t n;unsigned char*b=rd(v[t],&n);unsigned long h[64];long m[64];long k=1;
   for(int j=0;j<NT;j++)for(int w=0;w<2;w++)m[j]=all(T[j].f,b,n,&h[j]);
   for(;;){double z=now();for(long i=0;i<k;i++)all(T[0].f,b,n,&h[0]);z=now()-z;if(z>=ns*0.7)break;k=z<ns/20?k*10:(long)(k*ns/z)+1;}
   int bad=0;
   for(int r=0;r<reps;r++)for(int j0=0;j0<NT;j0++){int j=(j0+r)%NT;unsigned long hh=0;uint64_t x[3][3];
     ioctl(fd[0],PERF_EVENT_IOC_RESET,PERF_IOC_FLAG_GROUP);double z=now();ioctl(fd[0],PERF_EVENT_IOC_ENABLE,PERF_IOC_FLAG_GROUP);
     for(long i=0;i<k;i++)all(T[j].f,b,n,&hh);
     ioctl(fd[0],PERF_EVENT_IOC_DISABLE,PERF_IOC_FLAG_GROUP);z=now()-z;if(hh!=h[j])bad=1;
     for(int q=0;q<3;q++){if(read(fd[q],x[q],24)!=24)return 6;if(x[q][1]!=x[q][2])bad|=2;S[(j*4+q)*reps+r]=(double)x[q][0]/k/n;}S[(j*4+3)*reps+r]=z/k/n;}
   for(int j=0;j<NT;j++){double y[4];for(int q=0;q<4;q++)y[q]=med(S+(j*4+q)*reps,reps);
    printf("%s\t%s\t%s\t%ld\t%ld\t%016lx\t%d\t%.5f\t%.5f\t%.5f\t%.5f\n",v[2],base(v[t]),T[j].n,k,m[j],h[j],bad|(h[j]!=h[0])<<2,y[0],y[1],1024*y[2],y[3]);}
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
    long q=all(T[k].f,b,n,&g);printf("%s\t%s\t%ld\t%s",base(v[t]),T[k].n,q,q==m&&g==h?"ok":"DIFFERS");
#ifdef COUNT
    if(!strcmp(T[k].n,"count"))printf("\t%.4f\t%.4f",(double)count_steps/n,(double)count_changes/n);
#endif
    puts("");}free(b);}return 0;}
 size_t n;unsigned char*b=rd(v[2],&n);long q=0,hit=0,d[64]={0},d0[64]={0};
 for(size_t i=0;i<n;){unsigned m;memcpy(&m,b+i,4);i+=4;unsigned char*s=malloc(m+1);memcpy(s,b+i,m);i+=m;
  for(size_t p=0;p<=m;p++){int r=pcre2_match(pc,s,m,p,0,md,0);if(r<-1)return 4;int R=r>0;q++;hit+=R;ptrdiff_t A=R?(ptrdiff_t)ov[0]:0,B=R?(ptrdiff_t)ov[1]:0,y0[2]={0};int t0=0;
   for(int k=0;k<NT;k++){ptrdiff_t y[8][2]={{0}};int t=T[k].f(s,m,p,y);if(!k){t0=t;y0[0]=y[0][0];y0[1]=y[0][1];}
    d0[k]+=t!=t0||(t==1&&(y[0][0]!=y0[0]||y[0][1]!=y0[1]));d[k]+=t!=R||(R&&(y[0][0]!=A||y[0][1]!=B));}}
  free(s);}
 for(int k=0;k<NT;k++)printf("%s\t%ld\t%ld\t%ld\t%ld\n",T[k].n,q,hit,d[k],d0[k]);
 return 0;}
