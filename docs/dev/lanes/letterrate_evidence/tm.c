#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>
#include "base.h"
#include "base2.h"
#include "walk.h"
typedef ptrdiff_t sp[2];
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
static volatile long sink;
#define UNIT(N) static long u_##N(const unsigned char*s,size_t n,long reps){long h=0;sp o[64];for(long k=0;k<reps;k++){size_t f=0;for(;;){if(N##_search(s,n,f,o)<=0)break;h++;f=(size_t)o[0][1]+(o[0][1]==o[0][0]);if(f>n)break;}}return h;}
UNIT(base) UNIT(base2) UNIT(walk)
static long(*const U[3])(const unsigned char*,size_t,long)={u_base,u_base2,u_walk};
static int cmp(const void*a,const void*b){double x=*(double*)a,y=*(double*)b;return x<y?-1:x>y;}
int main(int c,char**v){unsigned seed=(unsigned)atoi(v[1]);
 for(int i=2;i<c;i++){FILE*F=fopen(v[i],"rb");static unsigned char b[8192];size_t n=fread(b,1,4000,F);fclose(F);unsigned char*s=malloc(n);memcpy(s,b,n);
  long m0=u_base(s,n,1),m1=u_walk(s,n,1);if(m0!=m1){printf("BAD\n");return 1;}
  long rp=1;for(;;){double t=now();sink+=u_base(s,n,rp);t=now()-t;if(t>150e3)break;rp=t<20e3?rp*8:(long)(rp*200e3/t)+1;}
  double v_[3][15];for(int r=0;r<15;r++){int o[3]={0,1,2};for(int k=2;k>0;k--){seed=seed*1103515245+12345;int j=(seed>>16)%(k+1);int q=o[k];o[k]=o[j];o[j]=q;}
   for(int k=0;k<3;k++){int a=o[k];double t=now();sink+=U[a](s,n,rp);t=now()-t;v_[a][r]=t/rp;}}
  printf("%d\t%ld",i-2,m0);for(int a=0;a<3;a++){qsort(v_[a],15,sizeof(double),cmp);printf("\t%.2f",v_[a][7]);}printf("\n");free(s);}
 return 0;}
