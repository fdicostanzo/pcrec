"""kcount.py TREE: K199's and K238's texts, instructions a call (perf stat, user) at growing lengths, by default and under -fno-one-pass-caret."""
import subprocess,sys
T=sys.argv[1];S='/var/tmp/pcrec-pcrec/scratch/caretua4/k'
D='''#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "rx.h"
int main(int c,char**v){FILE*f=fopen(v[1],"rb");static unsigned char s[1<<22];size_t n=fread(s,1,sizeof s,f);long k=0;int R=atoi(v[2]);
for(int r=R;r--;){if(v[3][0]=='m'){rx_ctx x;memset(&x,0,sizeof x);x.subject=s;x.len=n;x.pos=1;k+=rx_match(&x);}else{ptrdiff_t cap[RX_NCAPS][2];k+=rx_search(s,n,0,cap);}}printf("%ld",k);return 0;}'''
open(S+'/d.c','w').write(D)
C=[('K199 repro','s',r'(?<=key=)[a-z]+[^#]*d(?:$|^)',b'key=ab ',b''),('K199, one d at the end','s',r'(?<=key=)[a-z]+[^#]*d(?:$|^)',b'key=ab ',b'd#'),
('K199, second byte missing','s',r'(?<=key=)[a-z]+[^#]*d[^#]*;(?:$|^)',b'key=ab ;',b''),('K199, \\G beside ^','s',r'(?:^|\Gz|(?<=y))[a-z]+[^#]*\d',b'ay',b'#1'),
('K199, (?m)^ (K202)','s',r'(?m)^a[^q]*q$',b'ab\n',b'q#'),
('K238 repro, match-here at 1','m',r'(?:^|b)[a-c]+\d',b'x',b''),('K238, match-here at 1, (?m)^','m',r'(?m)^abc',b'x',b''),('K238, needed byte missing','m',r'(?:^|x)[a-z]*;',b'x',b'')]
def ins(x,r,m):
    q=subprocess.run(['perf','stat','-x,','-e','instructions:u',S+'/x',S+'/t',str(r),m],capture_output=True,text=True);return int(q.stderr.split(',')[0]),q.stdout
print('case','arm',*('%dK'%k for k in(4,8,16,32)),sep='\t')
for n,m,p,u,e in C:
    for arm,fl in(('default',[]),('off',['-fno-one-pass-caret'])):
        subprocess.run([T+'/build/pcrec','-p','rx','--features','all',*fl,'-o',S+'/rx.c','--pattern',p],check=True,capture_output=True)
        subprocess.run(['gcc','-O2','-w','-I'+S,S+'/d.c',S+'/rx.c','-o',S+'/x'],check=True);o=[]
        for k in(4,8,16,32):
            t=u*(k*1024//len(u))+e;open(S+'/t','wb').write(t);a,b=ins(0,1,m)[0],ins(0,3,m)[0];o.append((b-a)//2)
        print(n,arm,*o,sep='\t')
