#include "x.h"
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
int main(void){char s[2000]="axxfoo";int n;for(int i=0;i<9;i++)strcat(s,"ab");
 for(int o=0;o<3;o++){for(int k=0;k<60;k++)strcat(s,k&1?"bx":"bx");}
 n=strlen(s);
 rx_ctx c;memset(&c,0,sizeof c);c.subject=(const unsigned char*)s;c.len=n;c.pos=0;
 printf("match %td fr %lld tr %lld\n",rx_match(&c),(long long)rx_info.resume_frames,(long long)rx_info.trail_frames);
 rx_buffers b;memset(&b,0,sizeof b);
 b.frames=calloc(4000,rx_info.resume_frame_size);b.trail=calloc(4000,rx_info.trail_frame_size);
 int f;for(f=0;f<4000;f++){b.nframes=f;b.ntrail=4000;if(rx_match_in(&c,&b)>=0)break;}
 int t;for(t=0;t<4000;t++){b.nframes=4000;b.ntrail=t;if(rx_match_in(&c,&b)>=0)break;}
 printf("min frames %d min trail %d\n",f,t);
 for(long i=0;i<200000;i++)c.pos=0,rx_match(&c);}
