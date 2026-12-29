#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include "base.h"
#include "walk.h"
static unsigned long long S=88172645463325252ULL;
static unsigned rnd(unsigned n){S^=S<<13;S^=S>>7;S^=S<<17;return (unsigned)(S%n);}
static char tok[512][80];static int tl[512],nt;
/* argv: patternfile tokfile utf icase nccaps count */
int main(int c,char**v){
 FILE*F=fopen(v[1],"rb");static unsigned char pat[1<<16];size_t pl=fread(pat,1,sizeof pat,F);fclose(F);
 F=fopen(v[2],"rb");for(;nt<512;){int L=fgetc(F);if(L<0)break;tl[nt]=L;if(fread(tok[nt],1,(size_t)L,F)!=(size_t)L)break;nt++;}fclose(F);
 int utf=atoi(v[3]),ic=atoi(v[4]),nc=atoi(v[5]),N=atoi(v[6]);
 int er;PCRE2_SIZE eo;pcre2_code*re=pcre2_compile(pat,pl,(utf?PCRE2_UTF:0)|(ic?PCRE2_CASELESS:0),&er,&eo,0);
 pcre2_match_data*md=0;uint32_t ng=0;pcre2_match_context*mc=pcre2_match_context_create(0);pcre2_set_match_limit(mc,2000000);
 if(re){md=pcre2_match_data_create_from_pattern(re,0);pcre2_pattern_info(re,PCRE2_INFO_CAPTURECOUNT,&ng);}
 long asks=0,hits=0,skip=0,subj=0;
 for(int i=0;i<N;i++){
  static unsigned char b[8192];size_t n=0;int k=(i%10==9)?30+rnd(90):rnd(14);
  for(int j=0;j<k;j++){int t=rnd(nt);if(n+tl[t]>sizeof b)break;memcpy(b+n,tok[t],tl[t]);n+=tl[t];}
  unsigned char*s=malloc(n?n:1);memcpy(s,b,n);subj++;
  for(size_t f=0;f<=n;f++){
   if(utf&&f<n&&(s[f]&0xC0)==0x80)continue;
   if(f>20&&f%7)continue;
   ptrdiff_t a[64][2],w[64][2];memset(a,0xee,sizeof a);memset(w,0xee,sizeof w);
   int x=base_search(s,n,f,a),y=walk_search(s,n,f,w);asks++;
   if(x<0||y<0){skip++;if(x!=y){printf("DIFF-giveup base=%d walk=%d f=%zu n=%zu\n",x,y,f,n);return 1;}continue;}
   int bad=x!=y;unsigned G=nc?0:ng; if(!re&&x>0){G=0;}
   if(!bad&&x>0)for(unsigned g=0;g<=G&&g<64;g++)if(a[g][0]!=w[g][0]||a[g][1]!=w[g][1])bad=1;
   if(re){int r=pcre2_match(re,s,n,f,0,md,mc);
    if(r<0&&r!=PCRE2_ERROR_NOMATCH){skip++;}
    else{int m=r>=0;if(m!=y)bad|=2;else if(m){PCRE2_SIZE*o=pcre2_get_ovector_pointer(md);for(unsigned g=0;g<=G&&g<64;g++)if((ptrdiff_t)o[2*g]!=w[g][0]||(ptrdiff_t)o[2*g+1]!=w[g][1])bad|=2;}}}
   if(bad){printf("DIFF kind=%d f=%zu base=%d[%td,%td] walk=%d[%td,%td] subj=",bad,f,x,a[0][0],a[0][1],y,w[0][0],w[0][1]);for(size_t q=0;q<n;q++)printf("%02x",s[q]);printf("\n");return 1;}
   if(x>0)hits++;
  }
  free(s);
 }
 printf("OK subjects=%ld asks=%ld matches=%ld skipped=%ld pcre2=%d\n",subj,asks,hits,skip,re!=0);return 0;}
