/* copy of boracle.c + argv[2] option letters: A = PCRE2_ANCHORED, N = PCRE2_NOTEMPTY_ATSTART
   (r133 SEEDS critic's; adopted by lane graphdesign4, which added E = PCRE2_ENDANCHORED for r134 M3's WHOLE site).
   Build into your scratch dir, never here: gcc -O1 -o $PCREC_TMPDIR/scratch/<lane>/boracle2 boracle2.c -lpcre2-8 */
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
int main(int argc,char**argv){int en;PCRE2_SIZE eo; uint32_t mo=0;
 if(argc>2){ if(strchr(argv[2],'A')) mo|=PCRE2_ANCHORED; if(strchr(argv[2],'N')) mo|=PCRE2_NOTEMPTY_ATSTART; if(strchr(argv[2],'E')) mo|=PCRE2_ENDANCHORED; }
 pcre2_code*re=pcre2_compile((PCRE2_SPTR)argv[1],PCRE2_ZERO_TERMINATED,0,&en,&eo,NULL);
 if(!re){printf("COMPILEERR %d\n",en);return 1;}
 pcre2_match_data*md=pcre2_match_data_create_from_pattern(re,NULL);
 static char line[1<<16];
 while(fgets(line,sizeof line,stdin)){size_t L=strlen(line); if(L&&line[L-1]=='\n')line[--L]=0;
  char*t=strchr(line,'\t'); size_t sp=strtoul(line,NULL,10); char*sub=t+1;
  int rc=pcre2_match(re,(PCRE2_SPTR)sub,strlen(sub),sp,mo,md,NULL);
  if(rc<0)printf("nomatch\n"); else {PCRE2_SIZE*ov=pcre2_get_ovector_pointer(md);printf("%zu %zu\n",ov[0],ov[1]);}}
 return 0;}
