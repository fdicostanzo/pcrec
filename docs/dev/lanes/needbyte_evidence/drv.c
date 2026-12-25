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
 int q=atoi(av[1]);unsigned char run[256];int rl=0;for(char*p=av[2];*p&&*p!='-';p+=2){unsigned x;sscanf(p,"%2x",&x);run[rl++]=x;}
 unsigned char al[256];int na=0;for(char*p=av[3];*p;p+=2){unsigned x;sscanf(p,"%2x",&x);al[na++]=x;}
 enum{N=4096};static unsigned char t[N+8];long long best=0;char bd[200]="";int brc=0;
 for(int pre=-1;pre<na;pre++)for(int i=0;i<na;i++)for(int j=i;j<na;j++)for(int f=0;f<2;f++){
  for(int k=0;k<N;k++)t[k]=k&1?al[j]:al[i];
  if(pre>=0)t[0]=al[pre];
  if(q>=0&&memchr(t,q,N))continue; 
  if(q<0&&(!rl||memmem(t,N,run,rl)))continue;
  if(f&&pre<0)continue;
  int rc;cnt(t,N,f,&rc);long long v=cnt(t,N,f,&rc);if(rc==1)continue;
  if(v>best){best=v;brc=rc;snprintf(bd,sizeof bd,"pre=%02x fill=%02x%02x from=%d",pre<0?0:al[pre],al[i],al[j],f);}
 }
 printf("%.2f\t%lld\t%d\t%s\n",best/(double)N,best,brc,bd);return 0;}
