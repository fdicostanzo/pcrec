#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
#include "m.h"
int main(int c,char**v){size_t n=1<<20;char*s=malloc(n+4);int k=atoi(v[1]);srand(7);const char*L="etaoin shrdlucmfwyp";
for(size_t i=0;i<n;i++)s[i]=k==0?L[rand()%19]:k==1?(rand()%2?'q':'e'):(rand()%2?'z':'e');
size_t r=0;for(int i=0;i<200;i++){ptrdiff_t o[2]={0};r+=(size_t)rx_search(s,n,0,(void*)o);}printf("%zu\n",r);}
