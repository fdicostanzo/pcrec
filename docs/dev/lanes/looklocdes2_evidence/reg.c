#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "rx.h"
static int hx(const char *h, char *o){int n=0;for(;h[0]&&h[1];h+=2){unsigned x;sscanf(h,"%2x",&x);o[n++]=(char)x;}return n;}
int main(int c,char**v){size_t n=(size_t)atol(v[1]);char u[512],t[512];int l=hx(v[2],u),m=hx(v[3],t),r=atoi(v[4]);long h=0;(void)c;
char*s=malloc(n+1);size_t w=(n-m)/l*l+m; for(size_t i=0;i<w-m;i++)s[i]=u[i%l];memcpy(s+w-m,t,m);s[w]=0;
for(int i=0;i<r;i++){ptrdiff_t o[RX_NCAPS][2];h+=rx_search(s,w,0,o)>0;}printf("%ld\n",h);}
