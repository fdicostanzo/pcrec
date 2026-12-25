/* usage: d TEXT..  : find-all in an exactly sized buffer, then find-all over every prefix of length 0..600 and every suffix start of the last 600 bytes */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#define V(f) int f(const unsigned char*,size_t,size_t,ptrdiff_t(*)[2]);
V(today_search) V(vm_search) V(trial_search)
typedef int(*F)(const unsigned char*,size_t,size_t,ptrdiff_t(*)[2]);
static F T[3]={today_search,vm_search,trial_search};
static long all(F f,const unsigned char*s,size_t n){size_t p=0;long c=0;ptrdiff_t o[8][2];
 while(p<=n){int r=f(s,n,p,o);if(r<0)return r;if(!r)break;if(o[0][1]<o[0][0]||(size_t)o[0][1]>n)abort();c++;
  if(o[0][1]==o[0][0]){p=(size_t)o[0][1]+1;while(p<n&&(s[p]&0xC0)==0x80)p++;}else p=(size_t)o[0][1];}return c;}
static void run(const unsigned char*b,size_t n,long*c){unsigned char*x=malloc(n?n:1);memcpy(x,b,n);for(int k=0;k<3;k++)c[k]=all(T[k],x,n);free(x);}
int main(int ac,char**av){long calls=0;for(int t=1;t<ac;t++){FILE*f=fopen(av[t],"rb");if(!f)return 8;fseek(f,0,2);size_t n=ftell(f);rewind(f);unsigned char*b=malloc(n);if(fread(b,1,n,f)!=n)return 9;fclose(f);
 long c[3];run(b,n,c);calls++;if(c[0]!=c[2]||(c[1]>=0&&c[1]!=c[0]))printf("count differs %s today %ld vm %ld trial %ld\n",av[t],c[0],c[1],c[2]);
 for(size_t m=0;m<=600&&m<=n;m++){run(b,m,c);run(b+n-m,m,c);calls+=2;}free(b);}
 printf("OK files %d buffers %ld\n",ac-1,calls);return 0;}
