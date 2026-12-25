#include <linux/perf_event.h>
#include <sys/syscall.h>
#include <sys/ioctl.h>
#include <unistd.h>
#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include <stdlib.h>
#include HDR
static int fd; static ptrdiff_t c[64][2];
static uint64_t rd(void){uint64_t v; if(read(fd,&v,8)!=8) return 0; return v;}
static int kind; static const unsigned char*S; static size_t N,POS; static long R0;
static __attribute__((noinline)) void run(void){
 if(kind==0){ R0=rx_search(S,N,POS,c);} else if(kind==1){ rx_ctx x; memset(&x,0,sizeof x); x.subject=S;x.len=N;x.pos=POS; R0=rx_match_caps(&x,c);} 
 else { rx_iter it=rx_iter_init(S,N); long k=0; while(rx_next(&it,c)>0) k++; R0=k; } }
static __attribute__((noinline)) void nul(void){ __asm__ volatile(""); }
int main(int ac,char**av){ struct perf_event_attr a; memset(&a,0,sizeof a); a.type=PERF_TYPE_HARDWARE;a.size=sizeof a;a.config=PERF_COUNT_HW_INSTRUCTIONS;a.exclude_kernel=1;a.exclude_hv=1; fd=syscall(SYS_perf_event_open,&a,0,-1,-1,0);
 if(fd<0){perror("perf");return 2;}
 static unsigned char buf[1<<17]; char line[1<<17];
 while(fgets(line,sizeof line,stdin)){ /* kind pos hex */ size_t p; char*h=strchr(line,' '); kind=atoi(line)  ; p=strtoul(h+1,&h,10); h++; size_t n=0; while(h[0]>32&&h[1]>32){ unsigned v; sscanf(h,"%2x",&v); buf[n++]=v; h+=2;} S=buf;N=n;POS=p;
  int it=2000; for(int k=0;k<50;k++) run(); uint64_t t0=rd(); for(int k=0;k<it;k++) run(); uint64_t t1=rd(); for(int k=0;k<it;k++) nul(); uint64_t t2=rd();
  printf("%d %ld %.1f %td %td\n",kind,R0,(double)((t1-t0)-(t2-t1))/it, R0>=0?c[1][0]:-9, R0>=0?c[1][1]:-9);} }
