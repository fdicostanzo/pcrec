#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "g.c"
int main(int c,char**v){FILE*f=fopen(v[1],"rb");static char b[1<<20];size_t n=fread(b,1,sizeof b,f);long R=atol(v[2]);ptrdiff_t cap[RX_NCAPS][2];long m=0;int last=0;
double best=1e99;for(int k=0;k<7;k++){struct timespec a,z;clock_gettime(CLOCK_MONOTONIC,&a);m=0;for(long r=0;r<R;r++){size_t p=0;while(p<=n){last=rx_search((unsigned char*)b,n,p,cap);if(last<1)break;m++;p=cap[0][1]>(ptrdiff_t)p?cap[0][1]:p+1;}}clock_gettime(CLOCK_MONOTONIC,&z);double t=(z.tv_sec-a.tv_sec)*1e9+(z.tv_nsec-a.tv_nsec);if(t<best)best=t;}
printf("%9.0f ns/match  matches %ld  last rc %d\n",best/(m?m:R),m/R,last);}
