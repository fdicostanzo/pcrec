import subprocess,os,re,sys
S='/var/tmp/pcrec-pcrec/scratch/crit-u4d';P=S+'/trial/build/pcrec'
L=r'''(\w+)@	bob@
(\d+)%	45%
#([0-9a-f]{6})\b	#a1b2c3
\b(\d{4})\b	2024
(\w)$	a
([A-Z])\w+	Hello
\$(\d+)	$45
([aeiou])\b	he
<(\w+)>	<div>
"([^"]*)"	"hi you"
\[([^\]]*)\]	[abc]
([^,]*),	abc,
(\s+)$	  
^\s*(#.*)$	 # hi
(?m)^(\w+):	key:
(?i)error: (.*)	Error: bad thing
\((\d{3})\)	(415)
(\d)(\d)(\d)	123
(\d{2}):(\d{2})	12:34
([a-z])\1?x	ax
(?:^|\s)(\d)(?=\s)	 4 
\b([a-z])(?=\d)	a1
(?<!\w)(\w)(?!\w)	a
(?<=\s)(\w{3})(?=\s)	 abc 
([^\s])\s	a 
(\S)\.	d.
([.!?])\s	. 
(.)$	x
(\w{3,})ing\b	running
([a-z]+)\d	abc1
(\W)\b	 a
\B(x)\B	axb
(0x[0-9a-f]+)	0xff
([a-z]{2})[0-9]	ab1
([a-z][a-z])\s([0-9])	ab 1
(.)\n	a|
(\t)	~
(?s)/\*(.*?)\*/	/* hi */
([+-])\d	+1
\.(jpg)$	.jpg
([a-m][n-z])[a-m][n-z]\b	anan
\b(\w\w)\b	ab
([[:upper:]]{2})\b	AB
([^a-z ])	Q
(a|b)c	bc
(z)	z
(?:a|b|c)(d)	bd
([a-c]d|[x-z]d)e	xde'''
rows=[l.split('\t') for l in L.split('\n')]
prose=("the quick brown fox jumps over lazy dogs and then it was gone into the wild ")*60
def filler(k): return prose[:4000]
M=r'''#include "x.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int c,char**v){FILE*f=fopen(v[1],"rb");static unsigned char b[100000];size_t n=fread(b,1,sizeof b,f);long N=atol(v[2]);int m=atoi(v[3]);ptrdiff_t s[8][2];volatile int r=0;long k=0;
for(long i=0;i<N;i++){if(m==0){r=rx_search(b,n,0,s);k+=r;}else{rx_iter it=rx_iter_init(b,n);while(rx_next(&it,s)==1)k++;}}
printf("%d %ld\n",r,k);return 0;}'''
open(S+'/cost/m.c','w').write(M)
def build(p,split,d):
    os.makedirs(d,exist_ok=True); e=dict(os.environ)
    if split: e.update(CAPMODE='splitb',TIE='inline')
    q=subprocess.run([P,'-p','rx','--features','all','-o',d+'/x.c','--pattern',p],env=e,capture_output=True,text=True)
    if q.returncode: return False
    s='return rx_prefilter(subject, subject_length, search_from, capture_spans);' in open(d+'/x.c').read()
    subprocess.run(['gcc','-O2','-w','-I'+d,'-o',d+'/m',S+'/cost/m.c',d+'/x.c'],check=True); return s or not split
def ins(d,t,N,m):
    open(S+'/cost/t','wb').write(t)
    g=lambda n:int(re.search(r'(\d+),,instructions',subprocess.run(['perf','stat','-x,','-e','instructions:u',d+'/m',S+'/cost/t',str(n),str(m)],capture_output=True,text=True).stderr)[1])
    return (g(N)-g(N//2))/(N-N//2)
for p,t in rows:
    t=t.replace('|','\n').replace('~','\t').encode()
    a,b=S+'/cost/a',S+'/cost/b'
    if not build(p,False,a) or not build(p,True,b): print('nosplit',p,flush=True); continue
    pr=prose[:4000].encode(); num=re.sub(rb'[aeiou]',b'7',pr); 
    R=[('short',t,4000,0),('prose',pr,100,0),('digits',num,100,0),('late',b'-'*4000+t,100,0),('FAprose',pr,100,1),('FAdense',(t+b' ')*400,40,1)]
    o=[]
    for nm,x,N,m in R:
        u,v=ins(a,x,N,m),ins(b,x,N,m); o.append('%s %.2f(%d)'%(nm,v/u if u else 0,u))
    print(p,' '.join(o),flush=True)
