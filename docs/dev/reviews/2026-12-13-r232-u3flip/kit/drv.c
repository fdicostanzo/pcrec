/* crit-u3flip kit driver: reads hex-encoded subjects, one per line, on stdin.
 * For each subject prints: "S <start> <answer>" for every start 0..n, then
 * "F <s> <e>" for each find-all hit, then "E". answer: "s e" | nomatch | err<rc>. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "rx.h"
static int hx(int c){return c<='9'?c-'0':(c|32)-'a'+10;}
int main(void){
  static char line[1<<16]; static unsigned char s[1<<15];
  ptrdiff_t caps[RX_NCAPS][2];
  while(fgets(line,sizeof line,stdin)){
    size_t L=strcspn(line,"\r\n"), n=L/2;
    for(size_t i=0;i<n;i++) s[i]=(unsigned char)(hx(line[2*i])*16+hx(line[2*i+1]));
    for(size_t st=0;st<=n;st++){
      int rc=rx_search(s,n,st,caps);
      if(rc==1) printf("S %zu %td %td\n",st,caps[0][0],caps[0][1]);
      else if(rc==0) printf("S %zu nomatch\n",st);
      else printf("S %zu err%d\n",st,rc);
    }
    rx_iter it=rx_iter_init(s,n); int k=0;
    for(;;){int rc=rx_next(&it,caps); if(rc==1){printf("F %td %td\n",caps[0][0],caps[0][1]); if(++k>10000)break;} else {if(rc!=0)printf("F err%d\n",rc); break;}}
    printf("E\n");
  }
  return 0;
}
