#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "rx.h"
int main(int c,char**v){(void)c;FILE*f=fopen(v[1],"rb");fseek(f,0,2);size_t n=(size_t)ftell(f);rewind(f);char*s=malloc(n+1);if(fread(s,1,n,f)!=n)return 2;s[n]=0;
int R=atoi(v[2]);long cnt=0,h=0;for(int r=0;r<R;r++){size_t at=0;cnt=0;h=0;while(at<=n){ptrdiff_t o[RX_NCAPS][2];int rc=rx_search(s,n,at,o);if(rc<0){printf("rc%d\n",rc);return 3;}if(!rc)break;cnt++;h=h*31+o[0][0]*7+o[0][1];
at=(size_t)o[0][1];if(o[0][1]==o[0][0]){at++;while(at<n&&((unsigned char)s[at]&0xc0)==0x80)at++;}}}
printf("%ld %ld\n",cnt,h);return 0;}
