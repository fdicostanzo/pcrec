"""look_cost.py TREE: instructions and cycles a byte (perf stat, user) of find-all, the trial's look off against on, answers compared. One run each: cycles are hints."""
import subprocess,sys,os,re
T=sys.argv[1];S='/var/tmp/pcrec-pcrec/scratch/caretua4/lc';os.makedirs(S,exist_ok=True);hb=T+'/build/pcrec-harness'
D='''#include <stdio.h>
#include <stdlib.h>
#include "rx.h"
int main(int c,char**v){FILE*f=fopen(v[1],"rb");static unsigned char s[1<<22];size_t n=fread(s,1,sizeof s,f);long k=0,h=0;ptrdiff_t cap[RX_NCAPS][2];
for(int r=atoi(v[2]);r--;){rx_iter it=RX_ITER_INIT(s,n);while(rx_next(&it,cap)){k++;h=h*31+cap[0][0]*7+cap[0][1];}}printf("%ld %ld\\n",k,h);return 0;}'''
open(S+'/d.c','w').write(D)
n=65536;spec=open(T+'/docs/spec/tuning.md','rb').read()[:4*n];src=open(T+'/src/gen/emit_dfa.c','rb').read()[:4*n]
rep=lambda pre,u:(pre+u*n)[:n]
C=[('(?:^|x)q[^;]*;(?:$|\\s)','xqa; then q',rep(b'xqa;',b'q')),('(?:^|\\W).*=\\d(?:$|\\s)','=a=a..=7',rep(b'',b'=a')[:-2]+b'=7'),
('(?:^|x)q[^;]*;(?:$|\\s)','spec',spec),('(?:^|\\W).*=\\d(?:$|\\s)','source',src),
('q[^;]*;(?=;)','q repeated',rep(b'q;',b'q')),('.*=\\d(?:$|\\s)','=a=a..=7',rep(b'',b'=a')[:-2]+b'=7'),
('foo[a-z]*;','spec',spec),('e[a-z]*@[a-z@]*;','spec',spec),('(?:s|sn)printf\\(','source',src),('t[a-z]+\\d','spec',spec),('t[a-z]+\\d','source',src)]
def run(p,t,look):
    e=dict(os.environ);e.pop('LOOK',None)
    if look:e['LOOK']=look
    subprocess.run([hb,'-p','rx','--features','all','--harness=one-pass-caret','--no-captures','-o',S+'/rx.c','--pattern',p],check=True,env=e,capture_output=True)
    subprocess.run(['gcc','-O2','-w','-I'+S,S+'/d.c',S+'/rx.c','-o',S+'/x'],check=True)
    r=subprocess.run(['taskset','-c','6','perf','stat','-x,','-e','instructions:u,cycles:u',S+'/x',S+'/t','20'],capture_output=True,text=True)
    v=[int(l.split(',')[0]) for l in r.stderr.splitlines() if ':u' in l];return r.stdout,v[0]/20/len(t),v[1]/20/len(t),open(S+'/rx.c').read()
print('pattern\ttext\tmoves\tinstr/B off\ton\tratio\tcyc/B off\ton\tmatches')
for p,n_,t in C:
    open(S+'/t','wb').write(t);a=run(p,t,None);b=run(p,t,'pf');assert a[0]==b[0],p
    print(p,n_,'yes' if a[3]!=b[3] else 'no','%.2f'%a[1],'%.2f'%b[1],'%.2f'%(b[1]/a[1]),'%.2f'%a[2],'%.2f'%b[2],int(a[0].split()[0])//20,sep='\t')
