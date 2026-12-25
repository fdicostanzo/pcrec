/* drv WORDHEX... : the shortest text (over word^inf, and word^inf + 'x'/first word's tail) that gives up FRAMES */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "gen.h"
static unsigned char *b; static size_t cap;
static const unsigned char *W[256]; static size_t WL[256]; static int nw;
static int run(int w,int tail,size_t n){
  for(size_t i=0;i<n;i++) b[i]=W[w][i%WL[w]];
  if(tail>=0&&n) b[n-1]=(unsigned char)tail;
  ptrdiff_t c[RX_NCAPS][2];
  rx_ctx x; memset(&x,0,sizeof x); x.subject=b; x.len=n; x.pos=0;
  if(rx_match_caps(&x,c)==PCREC_ERR_FRAMES) return 1;
  if(rx_search(b,n,0,c)==PCREC_ERR_FRAMES) return 2;
  return 0; }
#include <time.h>
int main(int argc,char**v){
  long ceil=(long)rx_info.subject_ceiling; size_t hi=ceil+40; if(argc>1&&atol(v[1])>0)hi=atol(v[1]);
  if(hi>13000)hi=13000; cap=hi+8; b=malloc(cap);
  int tails[8],nt=0; tails[nt++]=-1; for(const char*p=v[2];*p&&nt<8;p++) tails[nt++]=(unsigned char)*p;
  for(int i=3;i<argc&&nw<256;i++){W[nw]=(unsigned char*)v[i];WL[nw]=strlen(v[i]);if(WL[nw])nw++;}
  size_t best=(size_t)-1; int bw=-1,bt=-1;
  for(int w=0;w<nw;w++)for(int t=0;t<nt;t++){ if(clock()>8*(long)CLOCKS_PER_SEC) break;
    size_t prev=0; for(size_t n=0;n<=hi&&n<best;){
      if(run(w,tails[t],n)){ size_t lo=prev; for(size_t m=lo+(lo?1:0);m<=n;m++) if(run(w,tails[t],m)){best=m;bw=w;bt=tails[t];break;} break;}
      prev=n; size_t nn= n<40?n+1:n+n/16; if(ceil>1&&n<(size_t)ceil&&nn>(size_t)ceil) nn=ceil; n=nn; } }
  printf("%ld %ld %s %d\n",ceil,best==(size_t)-1?-1L:(long)best,bw<0?"-":(char*)W[bw],bt); return 0; }
