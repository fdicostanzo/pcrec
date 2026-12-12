#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <stdint.h>
#include <stddef.h>
extern int rx_search(const unsigned char*,size_t,size_t,ptrdiff_t(*)[2]);
static double now(){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
int main(int argc,char**argv){
 const char*mode=argv[1]; size_t n=1<<20; unsigned char*b=malloc(n); const char*H="0123456789abcdef"; srand(7);
 const char*e="the quick brown fox jumps over a lazy dog and feeds cats on a beach, decade bad cafe 12 3 45 ";
 size_t i=0;
 if(!strcmp(mode,"nmi")){ while(i<n){int g=16+rand()%15; for(int j=0;j<g&&i<n;j++)b[i++]=H[rand()%16]; if(i<n)b[i++]='z';} }
 else if(!strcmp(mode,"nmi_short")){ while(i<n){int g=1+rand()%8; for(int j=0;j<g&&i<n;j++)b[i++]=H[rand()%16]; if(i<n)b[i++]='z';} }
 else if(!strcmp(mode,"dlog")){ while(i<n){ int g=1+rand()%4; for(int j=0;j<g&&i<n;j++)b[i++]='0'+rand()%10; int w=1+rand()%5; for(int j=0;j<w&&i<n;j++)b[i++]='a'+rand()%26; if(i<n)b[i++]=' '; } }
 else if(!strcmp(mode,"dlog2")){ while(i<n){ int g=1+rand()%2; for(int j=0;j<g&&i<n;j++)b[i++]='0'+rand()%10; if(i<n)b[i++]=':'; } }
 else for(;i<n;i++){ if(!strcmp(mode,"eng")) b[i]=e[rand()%strlen(e)]; else if(!strcmp(mode,"rand")) {b[i]=rand()&255;} else b[i]=H[rand()%16]; }
 if(!strcmp(mode,"hexonly")) for(i=31;i<n;i+=32) b[i]='z';
 ptrdiff_t cs[1][2]; double r[7];
 for(int q=0;q<7;q++){ double t0=now(); int it=0,rc=0; do{ rc+=rx_search(b,n,0,cs); it++; }while(now()-t0<3e7); r[q]=(now()-t0)/it/n; if(rc) {printf("MATCH?\n");} }
 for(int a=0;a<7;a++)for(int c=a+1;c<7;c++)if(r[c]<r[a]){double x=r[a];r[a]=r[c];r[c]=x;}
 printf("%-10s %.4f ns/B  (min %.4f max %.4f)\n",mode,r[3],r[0],r[6]);
}
