#define _GNU_SOURCE
#include <dlfcn.h>
#include <linux/perf_event.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/syscall.h>
#include <unistd.h>
typedef ptrdiff_t sp[2]; typedef int S(const unsigned char *, size_t, size_t, sp *);
static int cmp(const void*a,const void*b){long long x=*(long long*)a,y=*(long long*)b;return (x>y)-(x<y);}
int main(int n,char**v){ S*f=(S*)dlsym(dlopen(v[1],RTLD_NOW),"rx_search"); static sp o[1000]; static unsigned char b[1<<20]; FILE*q=fopen(v[2],"rb"); size_t z=fread(b,1,sizeof b,q);
 struct perf_event_attr a={0}; a.size=sizeof a;a.type=PERF_TYPE_HARDWARE;a.config=PERF_COUNT_HW_CPU_CYCLES;a.exclude_kernel=a.exclude_hv=1;int g=syscall(SYS_perf_event_open,&a,0,-1,-1,0); static long long t[401],x,y;
 for(int k=0;k<401;k++){read(g,&x,8);for(size_t p=0;p<=z&&f(b,z,p,o)>0;)p=o[0][1]>o[0][0]?o[0][1]:o[0][0]+1;read(g,&y,8);t[k]=y-x;} qsort(t,401,8,cmp); printf("%.2f cycles a byte\n",(double)t[200]/z);}
