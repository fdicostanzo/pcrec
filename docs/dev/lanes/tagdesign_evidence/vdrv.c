/* answers of the model's EMITTED finish against libpcre2. vdrv OPTS PATTERNFILE FILE..  FILE: subjects, each u32 length + bytes.
 * libpcre2 finds the match (find-all, every start; after an empty match its own retry); each arm gets its [S,E] and must write every group as libpcre2 does. */
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <stdint.h>
typedef void(*F)(const unsigned char*,size_t,size_t,size_t,ptrdiff_t(*)[2],int);
#ifdef HAVE_TABLE
void fin_table(const unsigned char*,size_t,size_t,size_t,ptrdiff_t(*)[2],int);
#endif
void fin_code(const unsigned char*,size_t,size_t,size_t,ptrdiff_t(*)[2],int);
static struct{const char*n;F f;}T[]={{"code",fin_code},
#ifdef HAVE_TABLE
{"table",fin_table},
#endif
};
#define NT (int)(sizeof T/sizeof*T)
static long bad[NT],set;
static void cmp(const unsigned char*b,size_t m,const PCRE2_SIZE*ov,int r,int ne){for(int j=0;j<NT;j++){ptrdiff_t o[NG][2];int w=0;for(int g=0;g<NG;g++)o[g][0]=o[g][1]=-7;T[j].f(b,m,ov[0],ov[1],o,ne);
  for(int g=0;g<NG;g++){int u=g>=r||ov[2*g]==PCRE2_UNSET;w|=o[g][0]!=(u?-1:(ptrdiff_t)ov[2*g])||o[g][1]!=(u?-1:(ptrdiff_t)ov[2*g+1]);set+=g&&!u;}
  if(w&&!bad[j]++){printf("BAD %s%s: ",T[j].n,ne?" retry":"");for(size_t z=0;z<m&&z<70;z++)printf(b[z]>32&&b[z]<127?"%c":"\\x%02x",b[z]);for(int g=0;g<NG;g++)printf(" %d(%td,%td)",g,o[g][0],o[g][1]);puts("");}}}
int main(int c,char**v){static char pat[1<<16];FILE*f=fopen(v[2],"rb");size_t pl=fread(pat,1,sizeof pat,f);fclose(f);int e;PCRE2_SIZE eo;
 pcre2_code*pc=pcre2_compile((PCRE2_SPTR)pat,pl,atoi(v[1]),&e,&eo,0);if(!pc){printf("refused %d\n",e);return 3;}
 pcre2_match_data*md=pcre2_match_data_create(NG+1,0);pcre2_match_context*mc=pcre2_match_context_create(0);pcre2_set_match_limit(mc,300000);PCRE2_SIZE*ov=pcre2_get_ovector_pointer(md);int utf=(atoi(v[1])&PCRE2_UTF)!=0;long hit=0,re=0,sub=0,err=0;
 for(int t=3;t<c;t++){f=fopen(v[t],"rb");uint32_t m;while(fread(&m,4,1,f)==1){unsigned char*b=malloc(m+1);if(fread(b,1,m,f)!=m)return 9;sub++;
  for(size_t p=0;p<=m;){int r=pcre2_match(pc,b,m,p,0,md,mc);if(r<-1){err++;break;}if(r<0)break;hit++;cmp(b,m,ov,r,0);p=ov[1];
   if(ov[0]==ov[1]){r=pcre2_match(pc,b,m,p,PCRE2_NOTEMPTY_ATSTART|PCRE2_ANCHORED,md,mc);if(r>0){re++;cmp(b,m,ov,r,1);p=ov[1];}else{p++;while(utf&&p<m&&(b[p]&0xc0)==0x80)p++;}}}
  free(b);}fclose(f);}
 printf("subjects %ld matches %ld retries %ld groups-set %ld pcre2-errors %ld",sub,hit,re,set/NT,err);for(int j=0;j<NT;j++)printf(" %s-bad %ld",T[j].n,bad[j]);puts("");return 0;}
