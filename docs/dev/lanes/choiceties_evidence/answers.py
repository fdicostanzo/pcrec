#!/usr/bin/env python3
"""choiceties: for every pattern whose code one lift moves (census.py's output), the lifted and the unlifted artifact are compiled
and asked the same questions: every search_from of N texts made from the pattern's own characters, all group spans printed.
  BASE=lift compiler; python3 answers.py LIFT.jsonl ARM MAXPATTERNS WORKDIR
Equal answers say the lift is harmless on these texts; they are not a proof."""
import json,os,random,re,subprocess,sys
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
J,ARM,MAX,W=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4]
B=os.environ['BASE']
DRV=r'''
#include "%s"
#include <stdio.h>
#include <stdlib.h>
int main(int c,char**v){(void)c;FILE*f=fopen(v[1],"rb");unsigned n;
while(fread(&n,4,1,f)==1){unsigned char*s=malloc(n+1);if(n&&fread(s,1,n,f)!=n)return 9;
for(unsigned k=0;k<=n;k++){ptrdiff_t g[RX_NCAPS][2];for(int i=0;i<RX_NCAPS;i++)g[i][0]=g[i][1]=-7;
int r=rx_search(s,n,k,g);printf("%%d",r);if(r==1)for(int i=0;i<RX_NCAPS;i++)printf(" %%td,%%td",g[i][0],g[i][1]);putchar(10);}free(s);}return 0;}
'''
def comp(r,arm,out):
    a=[B,'--features','all','-p','rx']
    if 'i' in r['fl']:a.append('-i')
    if 'u' in r['fl']:a.append('--ucp')
    if r['enc'].startswith('utf'):a+=['-e','utf8']
    e=dict(os.environ)
    if arm:e['PCREC_LIFT']=arm
    return subprocess.run(a+['-o',out,'--pattern',r['p'].encode('latin-1')],env=e,capture_output=True).returncode
def subj(r):
    rnd=random.Random(r['i']);p=re.sub(r'\\[pP]\{[^}]*\}|\(\?[a-zA-Z*]+\)|\(\*\w+\)','',r['p'])
    al=sorted({c for c in p if ord(c)<128 and (c.isalnum() or c in ' ;:-_/@="')} or {'a','b'})[:9]+['z','\n',' ','1']
    fr=[x for x in re.findall(r'[A-Za-z0-9_]{2,}',p)][:8] or ['ab']
    out=['']
    for _ in range(60):out.append(''.join(rnd.choice(al) for _ in range(rnd.randint(1,24))))
    for _ in range(60):out.append(''.join(rnd.choice(al) if rnd.random()<.6 else rnd.choice(fr) for _ in range(rnd.randint(1,14))))
    return [x.encode() for x in out]
def one(r):
    d='%s/%s_%d'%(W,ARM,r['i']);os.makedirs(d,exist_ok=True)
    ss=subj(r);open(d+'/s','wb').write(b''.join(len(x).to_bytes(4,'little')+x for x in ss))
    o=[]
    for n,arm in(('a',''),('b',ARM)):
        if comp(r,arm,d+'/%s.c'%n):return r,'norun'
        open(d+'/%s_d.c'%n,'w').write(DRV%(n+'.c'))
        if subprocess.run(['gcc','-O1','-w','-o',d+'/'+n,d+'/%s_d.c'%n],capture_output=True).returncode:return r,'nogcc'
        try:o.append(subprocess.run([d+'/'+n,d+'/s'],capture_output=True,timeout=30).stdout)
        except subprocess.TimeoutExpired:return r,'slow'
    if o[0]!=o[1]:return r,'DIFFER'
    return r,'same' if b'1 ' in o[0] else 'same-nomatch'
if __name__=='__main__':
    R=[]
    for l in open(J):
        try:r=json.loads(l)
        except ValueError:continue
        x,y=r['a']['x'],r['a'][ARM]
        if x['rc']==0==y['rc'] and x['h']!=y['h']:R.append(r)
    n=len(R)
    if n>MAX:R=random.Random(1).sample(R,MAX)
    c={}
    with Pool(int(os.environ.get('J','2'))) as p:
        for r,v in p.imap(one,R):
            c[v]=c.get(v,0)+1
            if v in('DIFFER','nogcc','slow'):print(ARM,v,r['src'],r['name'],repr(r['p'][:120]))
    print(ARM,'moved',n,'asked',len(R),c)
