/* answers of the model's finish against libpcre2. vdrv OPTS PATTERNFILE FILE..  FILE: subjects, each u32 length + bytes.
 * libpcre2 finds the match (find-all, every start); each arm gets its [S,E] and must write every group as libpcre2 does. */
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <stdint.h>
typedef void(*F)(const unsigned char*,size_t,size_t,size_t,ptrdiff_t(*)[2]);
#ifdef HAVE_TABLE
void fin_table(const unsigned char*,size_t,size_t,size_t,ptrdiff_t(*)[2]);
#endif
void fin_code(const unsigned char*,size_t,size_t,size_t,ptrdiff_t(*)[2]);
static struct{const char*n;F f;}T[]={{"code",fin_code},
#ifdef HAVE_TABLE
{"table",fin_table},
#endif
};
#define NT (int)(sizeof T/sizeof*T)
int main(int c,char**v){static char pat[1<<16];FILE*f=fopen(v[2],"rb");size_t pl=fread(pat,1,sizeof pat,f);fclose(f);int e;PCRE2_SIZE eo;
 pcre2_code*pc=pcre2_compile((PCRE2_SPTR)pat,pl,atoi(v[1]),&e,&eo,0);if(!pc){printf("refused %d\n",e);return 3;}pcre2_jit_compile(pc,PCRE2_JIT_COMPLETE);
 pcre2_match_data*md=pcre2_match_data_create(NG+1,0);PCRE2_SIZE*ov=pcre2_get_ovector_pointer(md);int utf=(atoi(v[1])&PCRE2_UTF)!=0;long hit=0,bad[NT],set=0,sub=0,err=0;memset(bad,0,sizeof bad);
 for(int t=3;t<c;t++){f=fopen(v[t],"rb");uint32_t m;while(fread(&m,4,1,f)==1){unsigned char*b=malloc(m+1);if(fread(b,1,m,f)!=m)return 9;sub++;
  for(size_t p=0;p<=m;){int r=pcre2_match(pc,b,m,p,0,md,0);if(r<-1){err++;break;}if(r<0)break;hit++;
   if(ov[0]<=ov[1])for(int j=0;j<NT;j++){ptrdiff_t o[NG][2];int w=0;for(int g=0;g<NG;g++)o[g][0]=o[g][1]=-7;T[j].f(b,m,ov[0],ov[1],o);
    for(int g=0;g<NG;g++){ptrdiff_t x=g<r&&ov[2*g]!=PCRE2_UNSET?(ptrdiff_t)ov[2*g]:-1,y=g<r&&ov[2*g+1]!=PCRE2_UNSET?(ptrdiff_t)ov[2*g+1]:-1;w|=o[g][0]!=x||o[g][1]!=y;set+=g&&x>=0;}
    if(w&&!bad[j]++){printf("BAD %s from %zu: ",T[j].n,p);for(size_t z=0;z<m&&z<70;z++)printf(b[z]>32&&b[z]<127?"%c":"\\x%02x",b[z]);for(int g=0;g<NG;g++)printf(" %d(%td,%td)",g,o[g][0],o[g][1]);puts("");}}
   p=ov[1]+(ov[1]==ov[0]);while(utf&&p<m&&(b[p]&0xc0)==0x80)p++;}
  free(b);}fclose(f);}
 printf("subjects %ld matches %ld groups-set %ld pcre2-errors %ld",sub,hit,set/NT,err);for(int j=0;j<NT;j++)printf(" %s-bad %ld",T[j].n,bad[j]);puts("");return 0;}
