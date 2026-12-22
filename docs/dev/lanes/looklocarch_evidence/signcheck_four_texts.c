/* (?<=é)x, 1 MiB x 200 searches: kind 0 half x no é; 1 half é no x; 2 é and x, never adjacent; 3 many é, rare x. From review r268 RULING-7; run by signcheck.sh. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "m.h"
int main(int c,char**v){size_t n=1<<20;unsigned char*s=malloc(n+4);int k=atoi(v[1]);srand(7);
for(size_t i=0;i<n;i++)s[i]='b';
if(k==0)for(size_t i=0;i<n;i++)s[i]=rand()&1?'x':'b';
if(k==1)for(size_t i=0;i+1<n;i+=2)if(rand()&1){s[i]=0xc3;s[i+1]=0xa9;}
if(k==2)for(size_t i=0;i+3<n;i+=4){if(rand()&1){s[i]=0xc3;s[i+1]=0xa9;} else s[i+1]='x';}
if(k==3)for(size_t i=0;i+3<n;i+=4){if(rand()&1){s[i]=0xc3;s[i+1]=0xa9;} else if(rand()%500==0)s[i+1]='x';}
if(k==4){for(size_t i=0;i<n;i++)s[i]=rand()&1?'x':'b'; for(size_t i=0;i+3<n;i+=4096){s[i]=0xc3;s[i+1]=0xa9;s[i+2]='b';}}
size_t r=0;for(int i=0;i<200;i++){ptrdiff_t o[2]={0};r+=(size_t)rx_search((const char*)s,n,0,(void*)o);}printf("%zu\n",r);}
