/* what the header leaves open: each case in its own process */
#include <setjmp.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "gen/state_code.h"
#include "opt/mark_regs.h"
static int K; static const uint8_t (*cls)[32];
static void all(uint8_t*s){memset(s,255,32);}
static void fill(const void*w,int s,CodeState*o){(void)w;
 CodeGo D={CODE_DONE,0};
 if(K==1||K==7){ /* '\n' stays, or has no way, and last_nl is asked */
  memset(o->stay,255,32); o->stay[','>>3]&=~(1<<(','&7)); if(K==7) o->stay['\n'>>3]&=~(1<<('\n'&7));
  o->has_last_nl=true;o->last_nl=(CodeGo){CODE_DONE,1};o->end=(CodeGo){CODE_DONE,2};
  o->nway=1;o->way[0].in[','>>3]=1<<(','&7);o->way[0].go=D;return;}
 if(K==5){ /* an end that goes to a state, from a line */
  if(s<2){o->end=(CodeGo){3,0};o->nway=1;all(o->way[0].in);o->way[0].go=(CodeGo){s+1,0};return;}
  o->end=D; if(s==3){o->writes=1;o->end.writes=1;} o->nway=1;all(o->way[0].in);o->way[0].go=D;return;}
 if(K==6){ /* a byte left out, in a walker */
  o->end=D;o->nway=1;o->way[0].in['a'>>3]=1<<('a'&7);o->way[0].go=(CodeGo){1-s,1};return;}
 if(K==8){o->end=D;o->has_end_nl=true;o->end_nl=(CodeGo){CODE_DONE,1};o->nway=1;all(o->way[0].in);o->way[0].go=D;return;}
 o->end=D;o->nway=1;all(o->way[0].in);o->way[0].go=D;}
int main(int c,char**v){(void)c;K=atoi(v[1]);
 static const int op[]={0,PCREC_MO_POS,0,-1,0,PCREC_MO_POS,0,0},off[]={0,0,4,8};static const char*const reg[]={"last"};
 Ctx*cx=calloc(1,sizeof*cx);pcrec_options opt;pcrec_error err={0};const PcrecHarnessOptions hz={.state_records=1};PcrecEmitIn in={.harness=&hz};
 cx->job=calloc(1,sizeof(Job));pcrec_default_options(&opt);cx->opt=&opt;cx->err=&err;cx->arena.cx=cx;cx->user_prefix="t";cx->emit_in=&in;
 if(setjmp(cx->jb)){printf("REFUSED %s\n",err.msg);return 0;}
 uint8_t map[256]={0};map['\n']=1;map[',']=2;cls=pcrec_code_classes(&cx->arena,map,3);
 StrBuf d=pcrec_sb_scratch(&cx->arena),b=pcrec_sb_scratch(&cx->arena);
 CodeMachine m={.cx=cx,.nstate=4,.ncls=3,.cls=cls,.op=op,.opoff=off,.nlist=3,.reg=reg,.end="end",.text_end="end",.start="start",.done="done",.stem="t",.state=fill};
 CodeOut o={.defs=&d,.b=&b};CodeWriter*w=pcrec_code_open(&m,&o);
 CodeWay x[3]={{.go={0,0}},{.go={1,0}},{.go={2,0}}};CodeStart s[3]={{CODE_AT_ZERO,1,&x[0]},{CODE_AT_FROM,1,&x[1]},{CODE_AT_OTHER,1,&x[2]}};
 int n=1;if(K==2)n=0;if(K==3)n=3;if(K==4)x[0].go.to=100000;if(K==9)x[0].go.writes=77;
 if(K==10){n=1;s[0].where=CODE_AT_OTHER;s[0].nway=2;all(x[0].in);all(x[1].in);}
 pcrec_code_start(w,s,n,"    ");while(pcrec_code_next(w));printf("%s\n",b.p);return 0;}
