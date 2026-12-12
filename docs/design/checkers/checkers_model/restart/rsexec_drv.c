/* rsexec_drv.c -- the executed-C verdict's driver (restart_theory.md rev 2, r202 R-A; adopted unchanged in its body from
   r202 modes lens drv.c). Compiled with the emitted artifact via `gcc -include ARTIFACT.c` (prefix rx). Reads hex
   subjects; per subject prints every boundary start f's first match (rx_search), then the find-all list through the
   artifact's OWN rx_next loop. Build into scratch, never here. */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
static int hexv(int c){return c<='9'?c-'0':(c|32)-'a'+10;}
static int isb(const unsigned char*s,size_t n,size_t p){return p>=n||(s[p]&0xC0)!=0x80;}
int main(int argc,char**argv){
  int utf=argc>1&&argv[1][0]=='u';
  static char line[8192]; static unsigned char s[4096];
  while(fgets(line,sizeof line,stdin)){
    size_t L=strcspn(line,"\r\n"),n=L/2;
    for(size_t i=0;i<n;i++) s[i]=hexv(line[2*i])*16+hexv(line[2*i+1]);
    printf("%.*s U",(int)L,line);
    for(size_t f=0;f<=n;f++){
      if(utf&&!isb(s,n,f)){printf(" X");continue;}
      ptrdiff_t c[RX_NCAPS][2]; int r=rx_search(s,n,f,c);
      if(r==1)printf(" %td,%td",c[0][0],c[0][1]); else if(r==0)printf(" -"); else printf(" E%d",r);
    }
    printf(" FA");
    rx_iter it=rx_iter_init(s,n); ptrdiff_t c[RX_NCAPS][2]; int k=0;
    while(rx_next(&it,c)){ printf(" %td,%td",c[0][0],c[0][1]); if(++k>4*n+8){printf(" LOOP");break;} }
    if(it.rc) printf(" E%d",it.rc);
    putchar('\n');
  }
  return 0;
}
