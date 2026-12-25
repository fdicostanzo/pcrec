#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "h.h"
#define NT (int)(sizeof T/sizeof*T)
static long all(F f,const unsigned char*s,size_t n,unsigned long*h){size_t p=0;long c=0;ptrdiff_t o[8][2];*h=1;
 while(p<=n){int r=f(s,n,p,o);if(r<0)return r;if(!r)break;if(o[0][1]<o[0][0]||(size_t)o[0][1]>n)abort();c++;*h=(*h*1000003u+(unsigned long)o[0][0])*1000003u+(unsigned long)o[0][1];
  if(o[0][1]==o[0][0]){p=(size_t)o[0][1]+1;while(p<n&&(s[p]&0xC0)==0x80)p++;}else p=(size_t)o[0][1];}return c;}
static long differ,bufs;
static void run(const unsigned char*b,size_t n,const char*nm){unsigned char*x=malloc(n?n:1);memcpy(x,b,n);unsigned long h0=0;long c0=0;bufs++;
 for(int k=0;k<NT;k++){unsigned long h;long c=all(T[k],x,n,&h);if(!k){c0=c;h0=h;}else if(c0>=0&&(c!=c0||h!=h0)){if(differ++<5)printf("differs %s %s len %zu\n",N[k],nm,n);}}free(x);}
int main(int ac,char**av){for(int t=1;t<ac;t++){FILE*f=fopen(av[t],"rb");if(!f)return 8;fseek(f,0,2);size_t n=ftell(f);rewind(f);unsigned char*b=malloc(n);if(fread(b,1,n,f)!=n)return 9;fclose(f);
 run(b,n,av[t]);for(size_t m=0;m<=600&&m<=n;m++){run(b,m,av[t]);run(b+n-m,m,av[t]);}free(b);}
 printf("OK files %d buffers %ld forms %d differ %ld\n",ac-1,bufs,NT,differ);return differ!=0;}
