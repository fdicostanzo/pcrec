from v import *
import random
DRV2=r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "rx.c"
int main(int c,char**v){(void)c;const unsigned char*s=(const unsigned char*)v[1];size_t n=strlen(v[1]);ptrdiff_t o[RX_NCAPS][2]={{-9,-9}};int r=rx_search(s,n,(size_t)atoi(v[2]),o);printf("rc=%d (%d,%d)\n",r,(int)o[0][0],(int)o[0][1]);return 0;}'''
def ask(pc,p,t,at,ex,env=None):
    s,e=compile_c(pc,p,ex,env); d=build(s,DRV2); return st(s,"DFA_SCAN")+" "+subprocess.run([d+"/x",t,str(at)],capture_output=True,text=True).stdout.strip()
print("== SOUND-2")
g=["-fno-startpos-guard"]
print("today ",ask(TODAY,r'\p{L}?Ж',"éЖ",1,g)); print("step  ",ask(PROTO,r'\p{L}?Ж',"éЖ",1,g,ONE)); print("today forced \\b\\w*\\b ucp",ask(TODAY,r'\b\w*\b',"éa",1,g+["--ucp"])); print("today guard on, step",ask(PROTO,r'\p{L}?Ж',"éЖ",1,[],ONE))
T=S+"/t/"
def ftxt(n,b): open(T+n,"wb").write(b); return T+n
def m(p,f,ex=(),env=None,pc=PROTO,mode=("m",)):
    s,e=compile_c(pc,p,list(ex),env); return st(s,"DFA_SCAN"),round(percall(build(s),f,3,"instructions:u",*mode)[0])
print("== SIM-3 rx_match at 0, instructions")
for ch in ("a","漢"):
    for k in (128,256,512):
        f=ftxt("v_%d_%d"%(len(ch.encode()),k),(ch.encode()*(k*1024))[:k*1024]); 
        if ch!="a": f=ftxt("v_h_%d"%k,ch.encode()*(k*1024//3))
        print(ch,k,"KiB today",m(r'\p{L}+ing',f,(),None,TODAY),"step",m(r'\p{L}+ing',f,(),D))
print("== PREM-2 per byte, no match, Russian lower case")
b=open(CV+"ru__sentence-collector.txt","rb").read().decode().lower(); b=re.sub(r"[^а-я \n]","",b).encode()[:1<<18].decode("utf8","ignore").encode(); f=ftxt("v_ru",b)
for p in (r'\p{Ll}[#%]',r'\p{Ll}{2}[;:]',r'\p{L}\d',r'\p{Lu}+'):
    x=m(p,f,(),None,TODAY,()); y=m(p,f,(),D,PROTO,()); z=m(p,f,(),{**D,"WC_LMALL":"1"},PROTO,()); print(p,"today %s %.1f step %s %.1f lmall %s %.1f matches %s"%(x[0],x[1]/len(b),y[0],y[1]/len(b),z[0],z[1]/len(b),P2(p).findall(b)))
