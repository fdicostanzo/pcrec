#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
int rx_search(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
int main(int c,char**v){ size_t n=atoi(v[1]); int R=atoi(v[2]); unsigned char*s=malloc(n); unsigned x=atoi(v[3]); for(size_t i=0;i<n;i++){x=x*1103515245u+12345u; s[i]=(x>>16)&1?'a':'b';}
 unsigned long h=0,m=0; for(int r=0;r<R;r++) for(size_t a=0;a+n/8<n;a+=n/8+1){ ptrdiff_t g[8][2]={{0}}; if(rx_search(s,n,a,g)>0){m++; h=h*31+g[0][0]*7+g[0][1]*3+g[1][0]*5+g[1][1];}} printf("%lu %lx\n",m,h); }
