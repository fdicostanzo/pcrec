#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>
#include "units_h.h"
typedef struct{const char*name,*pat;const struct rx_info*info;int(*search)(const unsigned char*,size_t,size_t,ptrdiff_t(*)[2]);ptrdiff_t(*m)(const rx_ctx*);ptrdiff_t(*mc)(const rx_ctx*,ptrdiff_t(*)[2]);int nc;unsigned fl;}Unit;
#include "units.h"
static int F(long r){return r==PCREC_ERR_FRAMES;}
int main(void){
 for(size_t i=0;i<sizeof units/sizeof*units;i++){ const Unit*u=&units[i]; long st=u->info->subject_ceiling; int en;PCRE2_SIZE eo;
  pcre2_code*re=pcre2_compile((PCRE2_SPTR)u->pat,strlen(u->pat),u->fl,&en,&eo,0);
  pcre2_match_data*md=re?pcre2_match_data_create_from_pattern(re,0):0; 
  long bad=0,dif=0,first=-1,cmp=0,ran=0; unsigned sd=99+i; clock_t T0=clock();
#ifdef U8
  static const char*al[]={"a","b","c","\xc3\xa9","\xe2\x82\xac"};int na=5;
#else
  static const char*al[]={"a","b","c","A"};int na=3;
#endif
  unsigned char*s=malloc(st*4+300);
  for(long n=0;n<=st+40&&(n<=st||first<0);n++){
   int step= (n>40&&n<st-3&&n<=st)?7:1; if(step>1&&n%7)continue; if(clock()-T0>3*CLOCKS_PER_SEC){if(n<st&&n<st-2&&step>0){n=st-2;T0=clock();}else if(n>st)break;}
   for(int w=1,W=na;w<=4;w++,W*=na)for(int k=0;k<W+(w==4?25:0);k++)for(int e=-1;e<3;e++){
     if(n==0&&(w>1||k||e>=0))continue;
     long L=0; for(long j=0;;j++){int d=k; if(k>=W){sd=sd*1103515245u+12345;d=sd>>16;}else for(long q=j%w;q;q--)d/=na; const char*c=al[d%na];long l=strlen(c); if(L+l>n)break; memcpy(s+L,c,l);L+=l;}
     while(L<n)s[L++]='a';
     if(e==0)s[n-1]='c'; if(e==1&&n>3)memcpy(s+n-4,"bbbb",4); if(e==2&&n>1)memcpy(s+n-2,"ab",2);
#ifdef U8
     /* repair a cut character */
     for(long j=n-1;j>=0&&j>n-9;j--){ long l=s[j]>=0xe0?3:s[j]>=0xc0?2:1; if(l>1){int ok=j+l<=n;for(long q=1;q<l&&ok;q++)ok=(s[j+q]&0xc0)==0x80; if(!ok)s[j]='a';} else if((s[j]&0xc0)==0x80){long b=j;while(b>0&&(s[b]&0xc0)==0x80)b--; long l2=s[b]>=0xe0?3:s[b]>=0xc0?2:1; if(j>=b+l2)s[j]='a';}}
#endif
     ptrdiff_t c[64][2]; int up=0; long from=0; const char*wh="";
     for(int t=0;t<3;t++){ from= t==0?0:t==1?n/2:(n?n-1:0); 
#ifdef U8
      while(from>0&&(s[from]&0xc0)==0x80)from--;
#endif
      int r=u->search(s,n,from,c); ran++; if(F(r)){up=1;wh="search";break;}
      if(n<=st&&re&&r>=0){int o=pcre2_match(re,s,n,from,0,md,0); if(o>0||o==-1){cmp++;const PCRE2_SIZE*ov=pcre2_get_ovector_pointer(md);int same=(o>0)==(r>0); if(same&&r>0)for(int g=0;g<u->nc;g++){long a=g<o&&ov[2*g]!=PCRE2_UNSET?(long)ov[2*g]:-1,b=g<o&&ov[2*g]!=PCRE2_UNSET?(long)ov[2*g+1]:-1;if(c[g][0]!=a||c[g][1]!=b)same=0;} if(!same&&!dif++)printf("DIFF %s n=%ld from=%ld rc=%d o=%d %.*s\n",u->name,n,from,r,o,(int)n,s);}}
      rx_ctx x;memset(&x,0,sizeof x);x.subject=s;x.len=n;x.pos=from; if(F(u->mc(&x,c))){up=1;wh="match_caps";break;} if(F(u->m(&x))){up=1;wh="match";break;}
     }
     if(!up&&u->info->next){rx_iter it=rx_iter_init(s,n);int g=0;while(u->info->next(&it,c)>0&&g++<400);if(F(it.rc)){up=1;wh="next";}}
     if(up&&first<0)first=n;
     if(up&&n<=st&&!bad++)printf("BAD %s stamp=%ld n=%ld from=%ld %s %.*s\n",u->name,st,n,from,wh,(int)n,s);
   }}
  printf("U %s %ld %ld %ld %ld\n",u->name,st,first,ran,cmp);fflush(stdout);free(s);
 }}
