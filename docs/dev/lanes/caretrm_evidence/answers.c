#include <stdio.h>
#include <string.h>
#include "a.h"
#include "b.h"
int main(void){ static const char al[]="abx\n"; char s[8]; long n=0,bad=0,hit=0;
 for(int len=0;len<=5;len++){ long N=1; for(int i=0;i<len;i++)N*=4;
  for(long v=0;v<N;v++){ long t=v; for(int i=0;i<len;i++){s[i]=al[t%4];t/=4;}
   for(int f=0;f<=len;f++){ ptrdiff_t c[8][2],d[8][2]; memset(c,0,sizeof c);memset(d,0,sizeof d);
    int r=a_search((const unsigned char*)s,len,f,c),q=b_search((const unsigned char*)s,len,f,d); n++; hit+=r==1;
    if(r!=q||(r==1&&(c[0][0]!=d[0][0]||c[0][1]!=d[0][1])))bad++; }}}
 printf("%ld searches, %ld matches, %ld differ\n",n,hit,bad); return bad!=0; }
