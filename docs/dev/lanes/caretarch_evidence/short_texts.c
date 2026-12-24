#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "rx.h"
extern int o_rx_search(const unsigned char*,size_t,size_t,ptrdiff_t(*)[2]);
extern ptrdiff_t o_rx_match(const rx_ctx*);
static int valid(const unsigned char*s,size_t n){size_t i=0;while(i<n){int l=s[i]<0x80?1:s[i]>=0xc2&&s[i]<0xe0?2:s[i]>=0xe1&&s[i]<0xed?3:0;if(!l||i+l>n)return 0;for(int k=1;k<l;k++)if((s[i+k]&0xc0)!=0x80)return 0;i+=l;}return 1;}
int main(int ac,char**v){static ptrdiff_t a[64][2],b[64][2];const char*al=v[1];int na=strlen(al)/2;unsigned char A[64];for(int i=0;i<na;i++){unsigned x;sscanf(al+2*i,"%2x",&x);A[i]=x;}
long c[2][2][2]={0};int shown[2][2][2]={0};
int max=atoi(v[2]);
for(int n=0;n<=max;n++){long tot=1;for(int i=0;i<n;i++)tot*=na;for(long t=0;t<tot;t++){unsigned char*s=malloc(n+1);long q=t;for(int i=0;i<n;i++){s[i]=A[q%na];q/=na;}int ok=valid(s,n);
for(int at=0;at<=n;at++){int bd=at==n||(s[at]&0xc0)!=0x80;
 for(int m=0;m<2;m++){long g,h;if(m){rx_ctx x={.subject=s,.len=n,.pos=at};g=o_rx_match(&x);h=rx_match(&x);}else{g=o_rx_search(s,n,at,a);h=rx_search(s,n,at,b);}
 int d=g!=h||(!m&&g>0&&memcmp(a[0],b[0],sizeof a[0]));if(d){c[m][ok][bd]++;if(shown[m][ok][bd]++<2){printf("%s valid=%d boundary=%d at=%d text=",m?"match":"search",ok,bd,at);for(int i=0;i<n;i++)printf("%02x",s[i]);if(m)printf(" old %ld new %ld\n",g,h);else printf(" old %ld [%td,%td] new %ld [%td,%td]\n",g,a[0][0],a[0][1],h,b[0][0],b[0][1]);}}}}free(s);}}
for(int m=0;m<2;m++)printf("%s: valid+boundary %ld, valid+midchar %ld, invalid+boundary %ld, invalid+midchar %ld\n",m?"match":"search",c[m][1][1],c[m][1][0],c[m][0][1],c[m][0][0]);}
