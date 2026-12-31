/* reads machines in numbers, writes C. Atoms a b , \n x(rest) as bits 0..4 */
#include <setjmp.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "gen/state_code.h"
#include "opt/mark_regs.h"
static int I(void){int v; if(scanf("%d",&v)!=1) exit(4); return v;}
typedef struct{int set,to,w;}W;
typedef struct{int stay,sw,eto,ew,hen,ento,enw,ne;W e[8];int hln,lto,lw,wr,n;W x[8];}St;
static St st[64]; static int cmap[5];
static uint8_t atom[5][32];
static void so(uint8_t*s,int m){for(int i=0;i<5;i++)if(m>>i&1)pcrec_code_join(s,atom[i]);}
static void fill(const void*who,int s,CodeState*o){(void)who;const St*h=&st[s];
 so(o->stay,h->stay);o->stay_writes=h->sw;o->end=(CodeGo){h->eto,h->ew};
 o->has_end_nl=h->hen;o->end_nl=(CodeGo){h->ento,h->enw};
 for(int i=0;i<h->ne;i++){o->end_way[i].go=(CodeGo){h->e[i].to,h->e[i].w};so(o->end_way[i].in,h->e[i].set);}o->nend_way=h->ne;
 o->has_last_nl=h->hln;o->last_nl=(CodeGo){h->lto,h->lw};o->writes=h->wr;
 for(int i=0;i<h->n;i++){o->way[i].go=(CodeGo){h->x[i].to,h->x[i].w};so(o->way[i].in,h->x[i].set);}o->nway=h->n;}
static void rw(W*x,int n){for(int i=0;i<n;i++){x[i].set=I();x[i].to=I();x[i].w=I();}}
static const char*const regs[]={"r0","r1","last"};
int main(int argc,char**argv){(void)argc;const char*ty=argv[1];int checked=atoi(argv[2]);
 printf("typedef __PTRDIFF_TYPE__ ptrdiff_t;typedef %s POS;\n",ty);
 int N=I();for(int k=0;k<N;k++){
  for(int i=0;i<5;i++)cmap[i]=I();
  int nread=I(),nl=I();static int op[4096],off[256];int n=0;off[0]=0;
  for(int l=0;l<nl;l++){int c=I();for(int i=0;i<c*4;i++)op[n++]=I();off[l+1]=n;}
  int ns=I();for(int s=0;s<ns;s++){St*h=&st[s];h->stay=I();h->sw=I();h->eto=I();h->ew=I();h->hen=I();h->ento=I();h->enw=I();h->ne=I();rw(h->e,h->ne);h->hln=I();h->lto=I();h->lw=I();h->wr=I();h->n=I();rw(h->x,h->n);}
  int nc=I();static CodeWay sw[3][8];CodeStart c[3];memset(sw,0,sizeof sw);
  uint8_t amap[256];memset(amap,4,256);amap['a']=0;amap['b']=1;amap[',']=2;amap['\n']=3;
  memset(atom,0,sizeof atom);for(int b=0;b<256;b++)atom[amap[b]][b>>3]|=1u<<(b&7);
  for(int i=0;i<nc;i++){c[i].where=I();c[i].nway=I();c[i].way=sw[i];for(int j=0;j<c[i].nway;j++){int m=I();so(sw[i][j].in,m);sw[i][j].go.to=I();sw[i][j].go.writes=I();}}
  Ctx*cx=calloc(1,sizeof*cx);pcrec_options opt;pcrec_error err={0};
  const PcrecHarnessOptions hz={.state_records=1};PcrecEmitIn in={.harness=&hz};
  cx->job=calloc(1,sizeof(Job));pcrec_default_options(&opt);cx->opt=&opt;cx->err=&err;cx->arena.cx=cx;cx->user_prefix="t";if(checked)cx->emit_in=&in;
  if(setjmp(cx->jb)){printf("/* REFUSED %d %s */\n",k,err.msg);fprintf(stderr,"REFUSED %d %s\n",k,err.msg);continue;}
  int ncls=0;uint8_t map[256];for(int b=0;b<256;b++){map[b]=cmap[amap[b]];if(map[b]>=ncls)ncls=map[b]+1;}
  StrBuf defs=pcrec_sb_scratch(&cx->arena),b=pcrec_sb_scratch(&cx->arena);
  const CodeMachine cm={.cx=cx,.nstate=ns,.nreading=nread,.ncls=ncls,.cls=pcrec_code_classes(&cx->arena,map,ncls),.op=op,.opoff=off,.nlist=nl,.reg=regs,
   .end="end",.text_end="tend",.start="start",.from="from",.fail="none",.done="done",.stem=pcrec_sb_fragf(&cx->arena,"m%d",k),.state=fill};
  CodeOut out={.defs=&defs,.b=&b};CodeWriter*w=pcrec_code_open(&cm,&out);
  pcrec_code_start(w,c,nc,"    ");while(pcrec_code_next(w));
  StrBuf t=pcrec_sb_scratch(&cx->arena);pcrec_tbl_emit(cx,&t);
  printf("%s%sint f%d(const unsigned char*subject,POS end,POS tend,POS start,POS from,POS*o){\n    POS at=start,r0=(POS)-7,r1=(POS)-7,last=(POS)-1;int rc;(void)from;(void)at;(void)r0;(void)r1;(void)subject;(void)end;(void)tend;\n%s",t.len?t.p:"",defs.len?defs.p:"",k,b.p);
  if(out.failed)printf("none: rc=0;goto fin;\n");
  if(out.done)printf("done: rc=1;goto fin;\n");
  for(int i=0;i<out.nreading;i++)printf("end%d: rc=%d;goto fin;\n",out.reading[i],100+out.reading[i]);
  printf("fin: o[0]=r0;o[1]=r1;o[2]=last;return rc;}\n");
 }
 return 0;}
