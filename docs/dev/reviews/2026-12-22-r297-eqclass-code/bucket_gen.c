#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
static void put(unsigned c){ if(c<0x800){putchar(0xc0|c>>6);putchar(0x80|(c&63));}else{putchar(0xe0|c>>12);putchar(0x80|(c>>6&63));putchar(0x80|(c&63));}}
int main(int c,char**v){int N=atoi(v[1]),bad=atoi(v[2]);unsigned mask=8191,k=0;uint64_t A=0xcbf29ce484222325u;A=(A^97)*0x100000001b3u;A=(A^97)*0x100000001b3u;A^=1;unsigned T=(unsigned)((A^(A>>32))*0x9e3779b97f4a7c15u>>32)&mask;printf("pattern ");
 for(unsigned lo=0x800;lo<0xd7f0;lo++)for(unsigned hi=lo+2;hi<0xd7f0;hi++){
  uint64_t h=0xcbf29ce484222325u;h=(h^lo)*0x100000001b3u;h=(h^hi)*0x100000001b3u;h^=1;
  unsigned s=(unsigned)((h^(h>>32))*0x9e3779b97f4a7c15u>>32)&mask;
  if(bad?s!=T:(hi-lo)%977!=3)continue;
  if(k)putchar(124);if(k==4095)printf("a|");putchar('[');put(lo);putchar('-');put(hi);putchar(']');
  if(++k==(unsigned)N){for(int i=atoi(v[3]);i>0;i--)printf("|a");putchar(10);return 0;}}
 return 1;}
