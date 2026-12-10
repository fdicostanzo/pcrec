/* rsexec_oracle.c -- libpcre2 10.46 side of the executed-C verdict (restart_theory.md rev 2, r202 R-A; adopted
   unchanged in its body from r202 modes lens orc.c). Usage: rsexec_oracle PATTERN b|u < hex subjects; output lines
   match rsexec_drv.c's: first match per start f, then PCRE2 global iteration (the NOTEMPTY_ATSTART|ANCHORED retry
   after an empty match). Build into scratch: gcc -O1 -o $PCREC_TMPDIR/scratch/<lane>/rsexec_oracle rsexec_oracle.c -lpcre2-8 */
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <string.h>
static int hexv(int c){return c<='9'?c-'0':(c|32)-'a'+10;}
static int isb(const unsigned char*s,size_t n,size_t p){return p>=n||(s[p]&0xC0)!=0x80;}
static size_t nextpos(const unsigned char*s,size_t n,size_t p,int utf){p++; if(utf) while(p<n&&!isb(s,n,p))p++; return p;}
int main(int argc,char**argv){
  int utf=argv[2][0]=='u'; int en; PCRE2_SIZE eo;
  pcre2_code*re=pcre2_compile((PCRE2_SPTR)argv[1],PCRE2_ZERO_TERMINATED,utf?PCRE2_UTF:0,&en,&eo,NULL);
  if(!re){printf("COMPILEERR %d\n",en);return 1;}
  pcre2_match_data*md=pcre2_match_data_create_from_pattern(re,NULL);
  static char line[8192]; static unsigned char s[4096];
  while(fgets(line,sizeof line,stdin)){
    size_t L=strcspn(line,"\r\n"),n=L/2;
    for(size_t i=0;i<n;i++) s[i]=hexv(line[2*i])*16+hexv(line[2*i+1]);
    printf("%.*s U",(int)L,line);
    for(size_t f=0;f<=n;f++){
      if(utf&&!isb(s,n,f)){printf(" X");continue;}
      int r=pcre2_match(re,s,n,f,0,md,NULL);
      if(r>=0){PCRE2_SIZE*o=pcre2_get_ovector_pointer(md);printf(" %zu,%zu",o[0],o[1]);} else if(r==PCRE2_ERROR_NOMATCH)printf(" -"); else printf(" E%d",r);
    }
    printf(" FA");
    size_t lo=0;
    while(lo<=n){
      int r=pcre2_match(re,s,n,lo,0,md,NULL); if(r<0)break;
      PCRE2_SIZE*o=pcre2_get_ovector_pointer(md); printf(" %zu,%zu",o[0],o[1]);
      if(o[1]>o[0]){ lo=nextpos(s,n,o[1]-1,utf); continue; }
      size_t q=o[0]; if(q>=n) break;
      for(;;){
        int r2=pcre2_match(re,s,n,q,PCRE2_NOTEMPTY_ATSTART|PCRE2_ANCHORED,md,NULL);
        if(r2<0){ lo=nextpos(s,n,q,utf); break; }
        o=pcre2_get_ovector_pointer(md); printf(" %zu,%zu",o[0],o[1]);
        lo=nextpos(s,n,o[1]-1,utf); break;
      }
    }
    putchar('\n');
  }
  return 0;
}
