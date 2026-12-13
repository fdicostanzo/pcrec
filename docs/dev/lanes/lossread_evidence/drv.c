/* lossread find-all driver: the bench's find-all advance rule (timed.c), one pass */
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
#include "art.h"
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); fseek(f,0,SEEK_END); long n=ftell(f); rewind(f);
  unsigned char*b=malloc(n+64); if(fread(b,1,n,f)!=(size_t)n) return 2; fclose(f);
  static ptrdiff_t caps[4096][2]; size_t pos=0; long cnt=0;
  for(;;){ int r=rx_search(b,n,pos,caps); if(r==0)break; if(r<0){printf("giveup %d\n",r);break;}
    cnt++; size_t s=caps[0][0],e=caps[0][1]; pos=e>s?e:s+1; if(pos>(size_t)n)break;}
  printf("matches %ld\n",cnt); return 0;}
