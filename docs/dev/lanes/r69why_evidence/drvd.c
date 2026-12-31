/* r69why drvd.c = the night run's driver (u2time_drv.c, lane/u2time-x86 6ca3c31b9) with ONE change: the program is LINKED in, not
   dlopen-ed, and rx_search is called DIRECTLY (no call through a pointer). Build: gcc -O2 -w drvd.c ARM.c -o drv (-DLM_PERF on Linux).
   Usage: drv REPS MIN_NS TEXT..   (the night driver's argv without its LIB). Output columns are the night driver's. */
/* u2time driver = lane/loopmend's docs/dev/lanes/loopmend_evidence/bundle/drv.c byte for byte, but ONE change: the capture
   array is c[4096][2], not c[64][2] (the corpus movers keep their groups; no pattern of the population has more than 4095).
   loopmend driver: one process, one program, many texts. A PASS finds every match in the text (from each match's end, or one on);
   for `short` and `cold` it is one call on each of 256 subjects of 8 to 40 bytes, `cold` throwing the row's table out of cache first.
   drv LIB REPS MIN_NS TEXT..  ->  text units matches hash repeats flags | per unit (byte, or call): cycles instructions taken-branches misses ns
   Counters only with -DLM_PERF on Linux; else 0. A `*.set` text is N, N stop bytes, the other bytes: 64 KB, each byte a stop with chance 1/2. */
#define _GNU_SOURCE
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#if defined(__x86_64__)
#include <emmintrin.h>
static void out(const unsigned char*p){for(uintptr_t a=(uintptr_t)p&~63ul;a<(uintptr_t)p+256;a+=64)_mm_clflush((void*)a);_mm_mfence();}
#elif defined(__aarch64__)
static void out(const unsigned char*p){for(uintptr_t a=(uintptr_t)p&~63ul;a<(uintptr_t)p+256;a+=64)__asm__ volatile("dc civac, %0"::"r"(a):"memory");__asm__ volatile("dsb ish\n\tisb":::"memory");}
#else
#error "x86-64 or arm64 only"
#endif
#if defined(__linux__)&&defined(LM_PERF)
#include <linux/perf_event.h>
#include <sys/ioctl.h>
#include <sys/syscall.h>
#include <unistd.h>
static int G=-1;
static int ev(uint32_t type,uint64_t cfg,int g){struct perf_event_attr a;memset(&a,0,sizeof a);a.size=sizeof a;a.type=type;a.config=cfg;a.exclude_kernel=1;a.exclude_hv=1;a.disabled=g<0;a.read_format=PERF_FORMAT_GROUP|PERF_FORMAT_TOTAL_TIME_ENABLED|PERF_FORMAT_TOTAL_TIME_RUNNING;int f=(int)syscall(SYS_perf_event_open,&a,0,-1,g,0);if(f<0){perror("perf");exit(3);}return f;}
static void pinit(void){G=ev(PERF_TYPE_HARDWARE,PERF_COUNT_HW_CPU_CYCLES,-1);ev(PERF_TYPE_HARDWARE,PERF_COUNT_HW_INSTRUCTIONS,G);ev(PERF_TYPE_RAW,0xc4,G);ev(PERF_TYPE_HARDWARE,PERF_COUNT_HW_BRANCH_MISSES,G);}
static void pon(void){ioctl(G,PERF_EVENT_IOC_RESET,PERF_IOC_FLAG_GROUP);ioctl(G,PERF_EVENT_IOC_ENABLE,PERF_IOC_FLAG_GROUP);}
static int poff(double*v){uint64_t b[7];ioctl(G,PERF_EVENT_IOC_DISABLE,PERF_IOC_FLAG_GROUP);if(read(G,b,sizeof b)!=(ssize_t)sizeof b)exit(4);for(int z=0;z<4;z++)v[z]=(double)b[3+z];return b[1]!=b[2];}
#else
static void pinit(void){}
static void pon(void){}
static int poff(double*v){v[0]=v[1]=v[2]=v[3]=0;return 0;}
#endif
int rx_search(const unsigned char*,size_t,size_t,ptrdiff_t(*)[2]);
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return (double)t.tv_sec*1e9+(double)t.tv_nsec;}
static uint64_t H;static long M;static ptrdiff_t c[4096][2];
#define FOLD(x) (H=(H^(uint64_t)(x))*1099511628211ull)
static void pass(const unsigned char*s,size_t n){size_t p=0;H=1469598103934665603ull;M=0;while(p<=n&&rx_search(s,n,p,c)==1){FOLD(c[0][0]);FOLD(c[0][1]);M++;p=c[0][1]>c[0][0]?(size_t)c[0][1]:(size_t)c[0][0]+1;}}
static void calls(const unsigned char*s,size_t n,const unsigned char*tab){(void)n;H=1469598103934665603ull;M=0;for(int i=0;i<256;i++){size_t l=8+(size_t)(i*37%33);if(tab)out(tab);int r=rx_search(s,l,0,c);FOLD(r);if(r==1){M++;FOLD(c[0][0]);FOLD(c[0][1]);}s+=l;}}
static int cmp(const void*a,const void*b){double x=*(const double*)a,y=*(const double*)b;return x<y?-1:x>y;}
static unsigned char dummy[256+64];
int main(int ac,char**av){if(ac<4)return 2;const unsigned char*tab=dummy;int R=atoi(av[1]);double mn=atof(av[2]);if(R<1||R>64)return 2;pinit();
for(int i=3;i<ac;i++){FILE*q=fopen(av[i],"rb");if(!q){perror(av[i]);return 2;}fseek(q,0,SEEK_END);size_t n=(size_t)ftell(q);rewind(q);unsigned char*s=malloc(n+1);if(fread(s,1,n,q)!=n)return 2;fclose(q);
 const char*bn=strrchr(av[i],'/');bn=bn?bn+1:av[i];int mode=!strcmp(bn,"short")?1:!strcmp(bn,"cold")?2:0;
 if(strstr(bn,".set")){size_t a=s[0],m=n-1-a;unsigned char*t=malloc(65536);uint64_t x=88172645463325252ull;for(size_t j=0;j<65536;j++){x^=x<<13;x^=x>>7;x^=x<<17;uint64_t u=x>>20;t[j]=u&1?s[1+(u>>1)%a]:s[1+a+(u>>1)%m];}free(s);s=t;n=65536;}
#define GO() (mode?calls(s,n,mode==2?tab:0):pass(s,n))
 GO();long m0=M;uint64_t h0=H;long k=1;for(;;){double t=now();for(long j=0;j<k;j++)GO();if(now()-t>=mn)break;k*=2;}
 double v[5][64],unit=mode?256:(double)n;int fl=0;for(int r=0;r<R;r++){double b[4];double t=now();pon();for(long j=0;j<k;j++)GO();fl|=poff(b);double e=now()-t;if(M!=m0||H!=h0)fl|=2;for(int z=0;z<4;z++)v[z][r]=b[z]/(double)k/unit;v[4][r]=e/(double)k/unit;}
 for(int z=0;z<5;z++)qsort(v[z],(size_t)R,sizeof(double),cmp);
 printf("%s\t%.0f\t%ld\t%016llx\t%ld\t%d\t%.4f\t%.4f\t%.4f\t%.5f\t%.4f\n",bn,unit,m0,(unsigned long long)h0,k,fl,v[0][R/2],v[1][R/2],v[2][R/2],v[3][R/2],v[4][R/2]);fflush(stdout);free(s);}
return 0;}
