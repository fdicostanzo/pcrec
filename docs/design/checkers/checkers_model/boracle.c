/* batch libpcre2 oracle: argv[1]=pattern; stdin lines "startpos<TAB>subject"; prints "s e" or "nomatch" */
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
int main(int argc,char**argv){int en;PCRE2_SIZE eo;
 pcre2_code*re=pcre2_compile((PCRE2_SPTR)argv[1],PCRE2_ZERO_TERMINATED,0,&en,&eo,NULL);
 if(!re){printf("COMPILEERR %d\n",en);return 1;}
 pcre2_match_data*md=pcre2_match_data_create_from_pattern(re,NULL);
 char line[4096];
 while(fgets(line,sizeof line,stdin)){size_t L=strlen(line); if(L&&line[L-1]=='\n')line[--L]=0;
  char*t=strchr(line,'\t'); size_t sp=strtoul(line,NULL,10); char*sub=t+1;
  int rc=pcre2_match(re,(PCRE2_SPTR)sub,strlen(sub),sp,0,md,NULL);
  if(rc<0)printf("nomatch\n"); else {PCRE2_SIZE*ov=pcre2_get_ovector_pointer(md);printf("%zu %zu\n",ov[0],ov[1]);}}
 return 0;}
