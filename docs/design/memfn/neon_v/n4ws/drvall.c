/* n4: find-all whole-search driver over a subject file (C6's regimes from cards.subject); ns/B, median of 7 x >= 30 ms */
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <stddef.h>
extern int rx_search(const unsigned char*,size_t,size_t,ptrdiff_t(*)[2]);
static double now(){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
static long all(const unsigned char*b,size_t n){ ptrdiff_t cs[1][2]; size_t pos=0; long m=0;
 while(pos<=n){ if(rx_search(b,n,pos,cs)<=0) break; m++; pos = cs[0][1]>cs[0][0] ? (size_t)cs[0][1] : (size_t)cs[0][0]+1; } return m; }
int main(int argc,char**argv){
 for(int a=1;a<argc;a++){ FILE*f=fopen(argv[a],"rb"); if(!f){perror(argv[a]);return 2;} unsigned char*b=malloc(1<<21); size_t n=fread(b,1,1<<21,f); fclose(f);
  double r[7]; long m=0; for(int q=0;q<7;q++){ double t0=now(); int it=0; do{ m=all(b,n); it++; }while(now()-t0<3e7); r[q]=(now()-t0)/it/n; }
  for(int i=0;i<7;i++)for(int j=i+1;j<7;j++)if(r[j]<r[i]){double x=r[i];r[i]=r[j];r[j]=x;}
  const char*s=argv[a]; for(const char*p=argv[a];*p;p++) if(*p=='/') s=p+1;
  printf("%-28s matches %7ld  %.4f ns/B (min %.4f max %.4f)\n",s,m,r[3],r[0],r[6]); free(b); }
 return 0; }
