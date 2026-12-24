/* argv: needbyte(-1 none) runhex alphabet-hex ; prints worst instr/byte for a call on a text lacking the needed byte/run */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <linux/perf_event.h>
#include <sys/syscall.h>
#include <sys/ioctl.h>
#include ART
static int fd;
static long long cnt(const unsigned char*s,size_t n,size_t from,int*rc){ptrdiff_t c[RX_NCAPS+1][2];long long v;
 ioctl(fd,PERF_EVENT_IOC_RESET,0);ioctl(fd,PERF_EVENT_IOC_ENABLE,0);*rc=(int)rx_search(s,n,from,c);ioctl(fd,PERF_EVENT_IOC_DISABLE,0);
 if(read(fd,&v,8)!=8)exit(9);return v;}
int main(int ac,char**av){struct perf_event_attr a;memset(&a,0,sizeof a);a.type=PERF_TYPE_HARDWARE;a.size=sizeof a;a.config=PERF_COUNT_HW_INSTRUCTIONS;a.disabled=1;a.exclude_kernel=1;a.exclude_hv=1;
 fd=syscall(SYS_perf_event_open,&a,0,-1,-1,0);if(fd<0){perror("perf");return 9;}
 /* file from : instr of one search */
 static unsigned char b[1<<22];FILE*f=fopen(av[1],"rb");size_t n=fread(b,1,sizeof b,f),from=atol(av[2]);int rc;int all=ac>3;long long v;
 if(!all){cnt(b,n,from,&rc);v=cnt(b,n,from,&rc);printf("%lld rc=%d\n",v,rc);return 0;}
 long k=0;for(int pass=0;pass<2;pass++){ioctl(fd,PERF_EVENT_IOC_RESET,0);ioctl(fd,PERF_EVENT_IOC_ENABLE,0);size_t at=from;k=0;ptrdiff_t c[RX_NCAPS+1][2];while(at<=n&&rx_search(b,n,at,c)==1){k++;at=c[0][1]>c[0][0]?c[0][1]:c[0][1]+1;while(at<n&&RX_U8&&(b[at]&0xC0)==0x80)at++;}ioctl(fd,PERF_EVENT_IOC_DISABLE,0);if(read(fd,&v,8)!=8)return 9;}
 printf("%lld %ld\n",v,k);return 0;}
