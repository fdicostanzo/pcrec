#include <stdio.h>
#include <string.h>
#include "rx.h"
int main(int c,char**v){ unsigned char s[4096]; size_t n=strlen(v[1])/2; for(size_t i=0;i<n;i++){unsigned x; sscanf(v[1]+2*i,"%2x",&x); s[i]=x;}
 printf("match:"); for(size_t p=0;p<=n;p++){ rx_ctx k={.subject=s,.len=n,.pos=p}; printf(" %ld",(long)rx_match(&k)); }
 printf("\nsearch:"); for(size_t p=0;p<=n;p++){ ptrdiff_t c2[64][2]; int g=rx_search(s,n,p,c2); if(g>0) printf(" %ld-%ld",(long)c2[0][0],(long)c2[0][1]); else printf(" %d",g);} puts(""); }
