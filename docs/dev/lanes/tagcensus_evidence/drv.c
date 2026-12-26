/* tagcensus driver. arms: today again(= today, the null) today2(the same C, other name) stub table code; NG = groups with group 0
 *  drv answers OPTS PATTERN FILE..   every search of every subject of FILE, find-all, all groups, each arm against libpcre2 (stub: group 0 only)
 *  drv time ROUND REPS NS FILE..     per text, arm: medians of REPS samples (order moves), one untimed pass before each; cycles, instructions, branch misses, ns of ONE pass
 *  FILE: subjects, each u32 length + bytes. a pass = find-all over every subject (empty match: one byte on). ".record" in the name: one search a subject */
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
static struct{const char*n;F f;}T[]={
#define V(f) {#f,f##_search},
#include "list.h"
};
#define NT (int)(sizeof T/sizeof*T)
static unsigned char*B[200000];static size_t L[200000];static int NS_,ONE;static size_t BYTES;
static void rd(const char*p){FILE*f=fopen(p,"rb");if(!f)exit(8);uint32_t m;NS_=0;BYTES=0;ONE=strstr(p,".record")!=0;while(fread(&m,4,1,f)==1){unsigned char*b=malloc(m+1);if(fread(b,1,m,f)!=m)exit(9);B[NS_]=b;L[NS_++]=m;BYTES+=m;}fclose(f);}
static __attribute__((noinline)) long all(F f,unsigned long*H){long c=0;ptrdiff_t o[NG][2];unsigned long h=1;
 for(int i=0;i<NS_;i++){size_t p=0,n=L[i];while(p<=n){int r=f(B[i],n,p,o);if(r<=0){if(r<0)c=-1000000;break;}c++;h=(h*31+(unsigned long)o[0][0])*31+(unsigned long)o[0][1];if(ONE)break;p=(size_t)o[0][1]+(o[0][1]==o[0][0]);}}*H=h;return c;}
static int pe(uint64_t c,int g){struct perf_event_attr a={0};a.type=PERF_TYPE_HARDWARE;a.size=sizeof a;a.config=c;a.disabled=g<0;a.exclude_kernel=1;a.exclude_hv=1;a.read_format=PERF_FORMAT_TOTAL_TIME_ENABLED|PERF_FORMAT_TOTAL_TIME_RUNNING;return syscall(SYS_perf_event_open,&a,0,-1,g,0);}
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
static int cmp(const void*a,const void*b){double x=*(const double*)a,y=*(const double*)b;return (x>y)-(x<y);}
static double med(double*v,int n){qsort(v,n,sizeof*v,cmp);return n&1?v[n/2]:(v[n/2-1]+v[n/2])/2;}
static const char*base(const char*p){const char*q=strrchr(p,'/');return q?q+1:p;}
int main(int c,char**v){
 if(!strcmp(v[1],"time")){int fd[3],reps=atoi(v[3]);double ns=atof(v[4]);
  fd[0]=pe(PERF_COUNT_HW_CPU_CYCLES,-1);fd[1]=pe(PERF_COUNT_HW_INSTRUCTIONS,fd[0]);fd[2]=pe(PERF_COUNT_HW_BRANCH_MISSES,fd[0]);if(fd[0]<0||fd[1]<0||fd[2]<0)return 7;
  double*S=malloc(sizeof(double)*NT*4*reps);
  for(int t=5;t<c;t++){rd(v[t]);unsigned long h[NT];long m[NT],K[NT];int bad=0;
   for(int j=0;j<NT;j++){m[j]=all(T[j].f,&h[j]);double z=now();all(T[j].f,&h[j]);z=now()-z;K[j]=z>=ns?1:(long)(ns/z)+1;}
   for(int r=0;r<reps;r++)for(int q0=0;q0<NT;q0++){int j=((r&1?NT-1-q0:q0)+r/2)%NT;long k=K[j];unsigned long hh=0;all(T[j].f,&hh);uint64_t x[3][3];
     ioctl(fd[0],PERF_EVENT_IOC_RESET,PERF_IOC_FLAG_GROUP);double z=now();ioctl(fd[0],PERF_EVENT_IOC_ENABLE,PERF_IOC_FLAG_GROUP);
     for(long i=0;i<k;i++)all(T[j].f,&hh);
     ioctl(fd[0],PERF_EVENT_IOC_DISABLE,PERF_IOC_FLAG_GROUP);z=now()-z;if(hh!=h[j])bad=1;
     for(int q=0;q<3;q++){if(read(fd[q],x[q],24)!=24)return 6;if(x[q][1]!=x[q][2])bad|=2;S[(j*4+q)*reps+r]=(double)x[q][0]/k;}S[(j*4+3)*reps+r]=z/k;}
   for(int j=0;j<NT;j++){double y[4];for(int q=0;q<4;q++)y[q]=med(S+(j*4+q)*reps,reps);
    printf("%s\t%s\t%s\t%zu\t%ld\t%d\t%.1f\t%.1f\t%.2f\t%.1f\n",v[2],base(v[t]),T[j].n,BYTES,m[j],bad|(h[j]!=h[0]||m[j]!=m[0])<<2,y[0],y[1],y[2],y[3]);}
   for(int i=0;i<NS_;i++)free(B[i]);}
  return 0;}
 int e,op=atoi(v[2]);PCRE2_SIZE eo;pcre2_code*pc=pcre2_compile((PCRE2_SPTR)v[3],strlen(v[3]),op,&e,&eo,0);if(!pc){printf("refused %d\n",e);return 3;}pcre2_jit_compile(pc,PCRE2_JIT_COMPLETE);
 pcre2_match_data*md=pcre2_match_data_create(NG,0);PCRE2_SIZE*ov=pcre2_get_ovector_pointer(md);int utf=(op&PCRE2_UTF)!=0;
 for(int t=4;t<c;t++){rd(v[t]);long q=0,hit=0,d[NT];memset(d,0,sizeof d);
  for(int i=0;i<NS_;i++)for(size_t p=0;p<=L[i];){int r=pcre2_match(pc,B[i],L[i],p,0,md,0);if(r<-1){printf("pcre2 error %d\n",r);break;}q++;hit+=r>0;
   for(int j=0;j<NT;j++){ptrdiff_t o[NG][2];for(int g=0;g<NG;g++)o[g][0]=o[g][1]=-7;int k=T[j].f(B[i],L[i],p,o);int w=k!=(r>0);
    if(!w&&k)for(int g=0;g<(strcmp(T[j].n,"stub")?NG:1);g++){ptrdiff_t x=g<r?(ptrdiff_t)ov[2*g]:-1,y=g<r?(ptrdiff_t)ov[2*g+1]:-1;w|=o[g][0]!=x||o[g][1]!=y;}
    if(w&&!d[j]++){printf("BAD %s %s subject %d from %zu: ",T[j].n,base(v[t]),i,p);for(size_t z=0;z<L[i]&&z<60;z++)printf(B[i][z]>32&&B[i][z]<127?"%c":"\\x%02x",B[i][z]);puts("");}}
   if(r<=0||ONE)break;p=ov[1]+(ov[1]==ov[0]);while(utf&&p<L[i]&&(B[i][p]&0xc0)==0x80)p++;}
  printf("%s\t%ld\t%ld",base(v[t]),q,hit);for(int j=0;j<NT;j++)printf("\t%s=%ld",T[j].n,d[j]);puts("");for(int i=0;i<NS_;i++)free(B[i]);}
 return 0;}
