#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include "tab.h"
/* P: {id,pat,utf,ncaps,search,mcaps,next,init alpha list} */
static long texts,matches,bad,cells;
static int curbad;
static pcre2_match_data *md;
static void rep(int i,const char*what,const unsigned char*s,size_t n,size_t pos,int rc,ptrdiff_t(*c)[2],int prc,PCRE2_SIZE*ov){
  bad++; if(curbad++>=2) return;
  printf("BAD\t%d\t%s\t%s\tpos=%zu\ttext=",i,P[i].pat,what,pos);
  for(size_t k=0;k<n;k++) if(s[k]>32&&s[k]<127) putchar(s[k]); else printf("\\x%02x",s[k]);
  printf("\trc=%d/%d\t",rc,prc);
  for(int g=0;g<P[i].nc;g++){ if(rc>0)printf("[%td,%td]",c[g][0],c[g][1]); else printf("[-]"); if(prc>0) printf("/[%td,%td] ", g<prc?(ptrdiff_t)ov[2*g]:-1, g<prc?(ptrdiff_t)ov[2*g+1]:-1);}
  puts("");
}
static int same(int i,int rc,ptrdiff_t(*c)[2],int prc,PCRE2_SIZE*ov){
  if((rc>0)!=(prc>0)) return 0; if(prc<=0) return rc==0||rc==-1? 1: 0;
  for(int g=0;g<P[i].nc;g++){ptrdiff_t a=g<prc?(ptrdiff_t)ov[2*g]:-1,b=g<prc?(ptrdiff_t)ov[2*g+1]:-1; if(c[g][0]!=a||c[g][1]!=b) return 0;}
  return 1;
}
static void one(int i,pcre2_code*re,const unsigned char*s,size_t n){
  static ptrdiff_t c[64][2]; PCRE2_SIZE*ov=pcre2_get_ovector_pointer(md); texts++;
  for(size_t p=0;p<=n;p++){
    if(P[i].utf&&p<n&&(s[p]&0xC0)==0x80) continue;
    int prc=pcre2_match(re,s,n,p,PCRE2_NO_UTF_CHECK,md,0); if(prc<-1){ printf("PERR %d %d\n",i,prc); return; }
    memset(c,0x55,sizeof c); int rc=P[i].search(s,n,p,c); cells++; matches+=prc>0;
    if(!same(i,rc,c,prc,ov)) rep(i,"search",s,n,p,rc,c,prc,ov);
    prc=pcre2_match(re,s,n,p,PCRE2_NO_UTF_CHECK|PCRE2_ANCHORED,md,0);
    memset(c,0x55,sizeof c); rx_ctx x; memset(&x,0,sizeof x); x.subject=s;x.len=n;x.pos=p;
    ptrdiff_t l=P[i].mcaps(&x,c); cells++; matches+=prc>0;
    if(prc>0 && l!=(ptrdiff_t)(ov[1]-ov[0])) rep(i,"mlen",s,n,p,(int)l,c,prc,ov);
    else if(!same(i,l>=0?1:(int)l,c,prc,ov)) rep(i,"mcaps",s,n,p,l>=0?1:0,c,prc,ov);
  }
  if(P[i].next){ rx_iter it=rx_iter_init(s,n); size_t off=0; int opt=0;
    for(int k=0;k<200;k++){ int prc;
      for(;;){ prc=off>n?-1:pcre2_match(re,s,n,off,PCRE2_NO_UTF_CHECK|opt,md,0);
        if(prc<=0&&opt){ opt=0; off++; if(P[i].utf) while(off<n&&(s[off]&0xC0)==0x80) off++; if(off<=n) continue; prc=-1;} break; }
      memset(c,0x55,sizeof c); int rc=P[i].next(&it,c); cells++; matches+=prc>0;
      if(!same(i,rc,c,prc,ov)){ rep(i,"next",s,n,off,rc,c,prc,ov); break; }
      if(prc<=0) break; off=ov[1]; opt=ov[0]==ov[1]?PCRE2_NOTEMPTY_ATSTART|PCRE2_ANCHORED:0; } }
}
int main(int ac,char**av){ int depth=atoi(av[1]); srand(atoi(av[2])); md=pcre2_match_data_create(64,0);
 for(int i=0;i<NP;i++){ int e; PCRE2_SIZE eo; curbad=0;
  pcre2_code*re=pcre2_compile((PCRE2_SPTR)P[i].pat,PCRE2_ZERO_TERMINATED,P[i].utf?PCRE2_UTF:0,&e,&eo,0);
  if(!re){ printf("NOCOMP\t%s\t%d\n",P[i].pat,e); continue;}
  pcre2_jit_compile(re,PCRE2_JIT_COMPLETE); long m0=matches;
  const char**A=P[i].al; int na=0; while(A[na]) na++;
  unsigned char b[128];
  for(int L=0;L<=depth;L++){ long tot=1; for(int k=0;k<L;k++) tot*=na;
    for(long t=0;t<tot;t++){ size_t n=0; long v=t; for(int k=0;k<L;k++){ const char*u=A[v%na]; v/=na; size_t z=strlen(u); memcpy(b+n,u,z); n+=z;} one(i,re,b,n);} }
  for(int t=0;t<300;t++){ size_t n=0; int L=depth+1+rand()%10; for(int k=0;k<L;k++){const char*u=A[rand()%na]; size_t z=strlen(u); memcpy(b+n,u,z); n+=z;} one(i,re,b,n);}
  if(matches==m0) printf("NOMATCH\t%s\n",P[i].pat);
  if(curbad) printf("PBAD\t%d\t%s\t%s\n",curbad,P[i].opt,P[i].pat);
  pcre2_code_free(re);} printf("SUM\t%d\t%ld\t%ld\t%ld\t%ld\n",NP,texts,cells,matches,bad); }
