/* the model's machine interpreted, against libpcre2: every match of find-all, and after an empty one PCRE2's own retry (NOTEMPTY_ATSTART|ANCHORED).
 * Each match runs twice: every step writes (j = 0), and a loop's shared list once at its exit (j = 1). lab.py builds the arrays. */
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <string.h>
#include <stdlib.h>
#include <stdint.h>
typedef struct{int d,k,s;long v;}Op;                       /* k: 0 register, 1 constant, 2 position, 3 start */
typedef struct{int n,K,nreg,ng;const unsigned char*cls;const int*tr,*trop;/*[n*K]*/const int*nlt,*nlop;/*[n]: -2 none, -1 dead*/const int*ooff;const Op*ops;const unsigned char*shift,*copy;/*by list*/
 const int*lc,*lop;/*loop classes, its list or -1*/const int*fin;/*[n*(K+2)]: classes, end, last newline*/const unsigned char*view;const long*vec;const int*inst,*inop;/*2*257, 256: S = 0*/int before,loopend;}M;
enum{R_MATCH,R_BAD,R_BADLOOP,R_ERR,R_SET,R_RETRY,R_BADRETRY,R_LOOP,R_SHIFT,R_COPY,R_VIEW,R_NL,R_N};
#define NR 600
static void app(const M*m,int o,long*r,size_t p,size_t S){for(int i=m->ooff[o];i<m->ooff[o+1];i++){const Op*q=m->ops+i;r[q->d]=q->k==0?r[q->s]+q->v:q->k==1?q->v:(long)(q->k==2?p:S)+q->v;}}
static int run(const M*m,int ne,const unsigned char*b,size_t n,size_t S,size_t E,long*o,int coll,long*res){
 long r[NR]={0},old[NR];int c0=(S?b[S-1]:256)+257*ne,s=m->inst[c0];if(s<0)return 1;memcpy(old,r,sizeof r);app(m,m->inop[c0],r,S,S);size_t p=S;
 for(;;){int L;
  if(coll&&(L=m->lop[s])>=0){size_t q=p;while(p<E&&m->lc[s*m->K+m->cls[b[p]]])p++;if(p>q){memcpy(old,r,sizeof r);if(!(m->loopend&&p==E))app(m,L,r,p,S);if(m->ooff[L+1]>m->ooff[L])res[R_LOOP]++;}}
  if(p==E)break;int t,w;
  if(m->nlt[s]!=-2&&p+1==n&&b[p]==10)t=m->nlt[s],w=m->nlop[s],res[R_NL]++;else t=m->tr[s*m->K+m->cls[b[p]]],w=m->trop[s*m->K+m->cls[b[p]]];
  if(t<0)return 2;p++;memcpy(old,r,sizeof r);app(m,w,r,p,S);if(coll){res[R_SHIFT]+=t==s&&m->shift[w];res[R_COPY]+=m->copy[w];}s=t;}
 const int*F=m->fin+s*(m->K+2);int f=E==n?F[m->K]:E+1==n&&b[E]==10&&F[m->K+1]>=0?F[m->K+1]:F[m->cls[b[E]]];if(f<0)return 3;res[R_VIEW]+=coll&&m->view[s];const long*q=m->before?old:r;
 for(int g=0;g<2*m->ng;g++){const long*v=m->vec+((long)f*2*m->ng+g)*3;o[g]=v[0]==0?-1:v[0]==1?(long)E-v[1]:v[0]==2?(long)S+v[1]:q[v[1]]+v[2];}
 o[0]=(long)S;o[1]=(long)E;return 0;}
static void want(const PCRE2_SIZE*ov,int r,int ng,long*t){for(int g=0;g<ng;g++){int u=g>=r||ov[2*g]==PCRE2_UNSET;t[2*g]=u?-1:(long)ov[2*g];t[2*g+1]=u?-1:(long)ov[2*g+1];}}
/* w: the first wrong match: subject, S, E, 0 plain 1 loop 2 retry, rc; wg: libpcre2's groups, then at 200 the model's */
int check(const char*pat,size_t pl,unsigned opt,const M*m,const unsigned char*buf,const uint32_t*len,int ns,long*res,long*w,long*wg){
 int e;PCRE2_SIZE eo;pcre2_code*pc=pcre2_compile((PCRE2_SPTR)pat,pl,opt,&e,&eo,0);if(!pc)return e;pcre2_jit_compile(pc,PCRE2_JIT_COMPLETE);uint32_t cc;pcre2_pattern_info(pc,PCRE2_INFO_CAPTURECOUNT,&cc);
 if((int)cc+1!=m->ng||m->ng>90||m->nreg>=NR){pcre2_code_free(pc);return -999;}
 pcre2_match_context*mc=pcre2_match_context_create(0);pcre2_set_match_limit(mc,getenv("LIMIT")?(uint32_t)atol(getenv("LIMIT")):300000);pcre2_match_data*md=pcre2_match_data_create((uint32_t)m->ng+1,0);PCRE2_SIZE*ov=pcre2_get_ovector_pointer(md);
 int utf=!!(opt&PCRE2_UTF);w[0]=-1;const size_t G=sizeof(long)*2*(size_t)m->ng;long t[200],o[200],none[R_N];
 for(int i=0;i<ns;i++){size_t n=len[i];unsigned char*b=malloc(n+1);memcpy(b,buf,n);buf+=n;
  for(size_t p=0;p<=n;){int r=pcre2_match(pc,b,n,p,0,md,mc);if(r<-1){res[R_ERR]++;break;}if(r<0)break;
   for(int k=0;k<3;k++){                                       /* the match both ways, then the retry */
    if(k==2){if(ov[0]!=ov[1])break;size_t at=ov[1];r=pcre2_match(pc,b,n,at,PCRE2_NOTEMPTY_ATSTART|PCRE2_ANCHORED,md,mc);if(r<1){ov[0]=ov[1]=at;break;}res[R_RETRY]++;}
    if(k!=1)want(ov,r,m->ng,t);if(k==0){res[R_MATCH]++;for(int g=1;g<m->ng;g++)res[R_SET]+=t[2*g]>=0;}
    memset(o,-7,sizeof o);int rc=run(m,k==2,b,n,ov[0],ov[1],o,k>0,k?res:none);
    if(rc||memcmp(o,t,G)){res[k==0?R_BAD:k==1?R_BADLOOP:R_BADRETRY]++;if(w[0]<0){w[0]=i;w[1]=(long)ov[0];w[2]=(long)ov[1];w[3]=k;w[4]=rc;memcpy(wg,t,G);memcpy(wg+200,o,G);}}}
   p=ov[1]+(ov[1]==ov[0]);while(utf&&p<n&&(b[p]&0xc0)==0x80)p++;}
  free(b);}
 pcre2_match_data_free(md);pcre2_match_context_free(mc);pcre2_code_free(pc);return 0;}
