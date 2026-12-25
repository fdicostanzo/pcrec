/* findwhy driver: one process, one arm (.so), many texts. A PASS finds every match in the text (from each match's end, or one on).
   drv ARM.so REPS MIN_NS TEXT..  -> text, bytes, matches, hash, inner repeats, median over REPS of cycles, instructions, taken branches, branch misses per BYTE, ns/byte */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <linux/perf_event.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/syscall.h>
#include <time.h>
#include <unistd.h>
typedef int (*sfn)(const unsigned char*,size_t,size_t,ptrdiff_t(*)[2]);
static int ev(uint32_t type,uint64_t cfg,int g){struct perf_event_attr a;memset(&a,0,sizeof a);a.size=sizeof a;a.type=type;a.config=cfg;a.exclude_kernel=1;a.exclude_hv=1;a.disabled=g<0;a.read_format=PERF_FORMAT_GROUP|PERF_FORMAT_TOTAL_TIME_ENABLED|PERF_FORMAT_TOTAL_TIME_RUNNING;int f=syscall(SYS_perf_event_open,&a,0,-1,g,0);if(f<0){perror("perf");exit(3);}return f;}
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
static uint64_t H;static long M;
static void pass(sfn f,const unsigned char*s,size_t n){ptrdiff_t c[64][2];size_t p=0;H=1469598103934665603ull;M=0;while(p<=n&&f(s,n,p,c)==1){H=(H^(uint64_t)c[0][0])*1099511628211ull;H=(H^(uint64_t)c[0][1])*1099511628211ull;M++;p=c[0][1]>c[0][0]?(size_t)c[0][1]:(size_t)c[0][0]+1;}}
static int cmp(const void*a,const void*b){double x=*(double*)a,y=*(double*)b;return x<y?-1:x>y;}
int main(int ac,char**av){void*h=dlopen(av[1],RTLD_NOW);if(!h){fprintf(stderr,"%s\n",dlerror());return 2;}sfn f=(sfn)dlsym(h,"rx_search");int R=atoi(av[2]);double mn=atof(av[3]);
int g=ev(PERF_TYPE_HARDWARE,PERF_COUNT_HW_CPU_CYCLES,-1);ev(PERF_TYPE_HARDWARE,PERF_COUNT_HW_INSTRUCTIONS,g);ev(PERF_TYPE_RAW,0xc4,g);ev(PERF_TYPE_HARDWARE,PERF_COUNT_HW_BRANCH_MISSES,g);
for(int i=4;i<ac;i++){FILE*q=fopen(av[i],"rb");if(!q){perror(av[i]);return 2;}fseek(q,0,SEEK_END);size_t n=ftell(q);rewind(q);unsigned char*s=malloc(n?n:1);if(fread(s,1,n,q)!=n)return 2;fclose(q);
 pass(f,s,n);long m0=M;uint64_t h0=H;long k=1;for(;;){double t=now();for(long j=0;j<k;j++)pass(f,s,n);if(now()-t>=mn)break;k*=2;}
 double v[5][64];int shared=0,moved=0;if(R>64)R=64;for(int r=0;r<R;r++){uint64_t b[3+4];ioctl(g,PERF_EVENT_IOC_RESET,PERF_IOC_FLAG_GROUP);double t=now();ioctl(g,PERF_EVENT_IOC_ENABLE,PERF_IOC_FLAG_GROUP);for(long j=0;j<k;j++)pass(f,s,n);ioctl(g,PERF_EVENT_IOC_DISABLE,PERF_IOC_FLAG_GROUP);double e=now()-t;if(read(g,b,sizeof b)!=sizeof b)return 4;if(b[1]!=b[2])shared=1;if(M!=m0||H!=h0)moved=1;for(int z=0;z<4;z++)v[z][r]=(double)b[3+z]/k/(n?n:1);v[4][r]=e/k/(n?n:1);}
 for(int z=0;z<5;z++)qsort(v[z],R,sizeof(double),cmp);
 const char*bn=strrchr(av[i],'/');printf("%s\t%zu\t%ld\t%016lx\t%ld\t%d\t%.4f\t%.4f\t%.4f\t%.5f\t%.4f\n",bn?bn+1:av[i],n,m0,h0,k,shared|moved<<1,v[0][R/2],v[1][R/2],v[2][R/2],v[3][R/2],v[4][R/2]);fflush(stdout);free(s);}
return 0;}
