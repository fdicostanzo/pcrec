/* user instructions of one find-all pass over FILE, per arm; answers of every group compared with the first arm that does not give up.
 * arms: today = default artifact; plain = --no-captures (group 0 only); code, table = plain's search + the model's finish */
#define _GNU_SOURCE
#include <stdio.h>
static int REC;
int NE;                 /* the retry's start: kept, never taken here */
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <stdint.h>
#include <unistd.h>
#include <sys/syscall.h>
#include <sys/ioctl.h>
#include <linux/perf_event.h>
#define A(n) int n##_go(const unsigned char*,size_t,size_t,ptrdiff_t(*)[2]);
A(today)A(plain)A(code)A(table)
static struct{const char*n;int(*f)(const unsigned char*,size_t,size_t,ptrdiff_t(*)[2]);}T[]={{"today",today_go},{"plain",plain_go},{"code",code_go},{"table",table_go}};
static __attribute__((noinline)) long pass(int j,const unsigned char*b,size_t n,ptrdiff_t(*o)[2],unsigned long*h,int*rc){long m=0;size_t p=0;*rc=0;*h=1;
 while(p<=n){int r=T[j].f(b,n,p,o);if(r<=0){*rc=r;break;}m++;if(h[1])for(int g=0;g<(int)h[1];g++)*h=(*h*1000003+(unsigned long)o[g][0])*1000003+(unsigned long)o[g][1];p=(size_t)o[0][1]+(o[0][1]==o[0][0]);}return m;}
static __attribute__((noinline)) long recs(int j,const unsigned char*b,size_t n,ptrdiff_t(*o)[2],unsigned long*h,int*rc){long m=0;*rc=0;*h=1;
 for(size_t p=0;p<n;){const unsigned char*q=memchr(b+p,10,n-p);size_t e=q?(size_t)(q-b):n;int r=T[j].f(b+p,e-p,0,o);if(r<0)*rc=r;if(r>0){m++;if(h[1])for(int g=0;g<(int)h[1];g++)*h=(*h*1000003+(unsigned long)o[g][0])*1000003+(unsigned long)o[g][1];}p=e+1;}return m;}
#define pass(...) (REC?recs(__VA_ARGS__):pass(__VA_ARGS__))
int main(int c,char**v){REC=c>2;FILE*f=fopen(v[1],"rb");static unsigned char b[1<<21];size_t n=fread(b,1,sizeof b,f);struct perf_event_attr a={0};a.type=PERF_TYPE_HARDWARE;a.size=sizeof a;a.config=PERF_COUNT_HW_INSTRUCTIONS;a.disabled=1;a.exclude_kernel=1;a.exclude_hv=1;
 int fd=syscall(SYS_perf_event_open,&a,0,-1,-1,0);if(fd<0)return 7;static ptrdiff_t o[NG][2];unsigned long h0=0,h[2];long m0=-1;
 for(int j=0;j<4;j++){int rc;h[1]=j==1?1:NG;long m=pass(j,b,n,o,h,&rc);unsigned long hh=h[0];h[1]=0;ioctl(fd,PERF_EVENT_IOC_RESET,0);ioctl(fd,PERF_EVENT_IOC_ENABLE,0);pass(j,b,n,o,h,&rc);ioctl(fd,PERF_EVENT_IOC_DISABLE,0);uint64_t x;if(read(fd,&x,8)!=8)return 6;
  int ok=1;if(j!=1&&rc>=0){if(m0<0){m0=m;h0=hh;}ok=m==m0&&hh==h0;}if(j==1&&m0>=0)ok=m==m0;printf("%s\t%ld\t%d\t%s\t%.0f\n",T[j].n,m,rc,ok?"ok":"DIFFERS",(double)x/(REC||!m?1:m));}
 return 0;}
