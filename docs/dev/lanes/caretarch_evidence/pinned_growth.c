#include <linux/perf_event.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/syscall.h>
#include <unistd.h>
#include "rx.h"
extern int o_rx_search(const unsigned char*,size_t,size_t,ptrdiff_t(*)[2]);
int main(void){struct perf_event_attr a;memset(&a,0,sizeof a);a.type=PERF_TYPE_HARDWARE;a.size=sizeof a;a.config=PERF_COUNT_HW_INSTRUCTIONS;a.exclude_kernel=1;int fd=syscall(SYS_perf_event_open,&a,0,-1,-1,0);static unsigned char s[65536];memset(s,'a',sizeof s);ptrdiff_t c[8][2];
for(size_t n=1024;n<=65536;n*=8){long long i,j,k;rx_ctx x={.subject=s,.len=n,.pos=0};o_rx_search(s,n,0,c);rx_match(&x);read(fd,&i,8);int g=o_rx_search(s,n,0,c);read(fd,&j,8);long m=rx_match(&x);read(fd,&k,8);printf(" n%zu today %lld match-here %lld (%d %ld)",n,j-i,k-j,g,m);}puts("");}
