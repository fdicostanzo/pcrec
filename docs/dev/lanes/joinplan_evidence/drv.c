/* joinplan: find-all over one text per -t file, user instructions counted; then answers over many short subjects, hashed.
   Built as: gcc -O2 -w -DART='"path.c"' drv.c. argv: UTF8 SHORTS TEXT.. */
#include ART
#include <linux/perf_event.h>
#include <sys/syscall.h>
#include <sys/ioctl.h>
#include <unistd.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static unsigned long long H;
static void h(long long v){H=(H^(unsigned long long)v)*1099511628211ULL;}
static long long all(const char*t,size_t n,int u8,int cap){
  static ptrdiff_t sp[2*RX_NCAPS+2];size_t p=0;long long m=0;
  while(p<=n){int r=(int)rx_search((const void*)t,n,p,(void*)sp);
    if(r==0){h(-1);break;} if(r<0){h(r);return -1000+r;}
    for(int i=0;i<2*RX_NCAPS;i++)h(sp[i]);
    m++; if(m>=cap)break;
    size_t e=(size_t)sp[1]; if(sp[1]<=sp[0]){e++; while(u8&&e<n&&((unsigned char)t[e]&0xc0)==0x80)e++;}
    if(e<=p&&sp[1]<=sp[0]){e=p+1;while(u8&&e<n&&((unsigned char)t[e]&0xc0)==0x80)e++;}
    p=e;}
  return m;}
static char*rd(const char*f,size_t*n){FILE*x=fopen(f,"rb");fseek(x,0,2);long k=ftell(x);rewind(x);char*b=malloc(k+64);*n=fread(b,1,k,x);fclose(x);return b;}
int main(int c,char**v){int u8=atoi(v[1]);size_t n;
  struct perf_event_attr a;memset(&a,0,sizeof a);a.size=sizeof a;a.type=PERF_TYPE_HARDWARE;a.config=PERF_COUNT_HW_INSTRUCTIONS;a.exclude_kernel=1;a.exclude_hv=1;a.disabled=1;
  int fd=(int)syscall(SYS_perf_event_open,&a,0,-1,-1,0);if(fd<0){perror("perf");return 3;}
  for(int i=3;i<c;i++){char*t=rd(v[i],&n);H=1469598103934665603ULL;ioctl(fd,PERF_EVENT_IOC_RESET,0);ioctl(fd,PERF_EVENT_IOC_ENABLE,0);
    long long m=all(t,n,u8,1<<30);ioctl(fd,PERF_EVENT_IOC_DISABLE,0);long long k=0;read(fd,&k,8);printf("T %lld %lld %llx\n",k,m,H);fflush(stdout);}
  char*s=rd(v[2],&n);H=1469598103934665603ULL;size_t b=0;long long m=0;
  for(size_t i=0;i<n;i++)if(s[i]==0){char*q=malloc(i-b+1);memcpy(q,s+b,i-b);long long r=all(q,i-b,u8,40);m+=r>0?r:0;h(r);free(q);b=i+1;}
  printf("S 0 %lld %llx\n",m,H);return 0;}
