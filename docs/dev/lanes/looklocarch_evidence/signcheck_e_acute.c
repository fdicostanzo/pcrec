#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "m.h"
int main(int c,char**v){size_t n=1<<20;unsigned char*s=malloc(n+4);int k=atoi(v[1]);srand(7);
for(size_t i=0;i<n;i++)s[i]=k==0?(rand()&1?'x':'b'):(rand()%2?'b':'o');
if(k==1)for(size_t i=0;i+1<n;i+=2){if(rand()&1){s[i]=0xc3;s[i+1]=0xa9;}}
size_t r=0;for(int i=0;i<200;i++){ptrdiff_t o[2]={0};r+=(size_t)rx_search((const char*)s,n,0,(void*)o);}printf("%zu\n",r);}
