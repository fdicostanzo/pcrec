import sys,re,subprocess,random
sys.argv=[sys.argv[0]]+sys.argv[1:]
src=open(sys.argv[3]).read().split("print('## threshold')")
exec(src[0]); exec(src[1][src[1].index('def sub('):src[1].index("print('## cures')")])
V={k:V[k] for k in ('as it is','asm on start position','last as pointer','address table')}
V['none = subject_length + 1']=lambda t:sub(sub(t,I,'size_t at = start, last = subject_length + 1;'),Q,'last <= subject_length')
U='ошибка|сбой|отказ|паника|тревога|запрет|авария|предел'.split('|')
main='''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(void){ static char b[1<<16]; while(fgets(b,sizeof b,stdin)){ size_t n=strlen(b); if(n&&b[n-1]=='\\n')n--; for(size_t i=0;i<n;i++) if(b[i]=='~')b[i]='\\n'; ptrdiff_t c[1][2]={{-9,-9}}; int r=rx__find((const unsigned char*)b,n,0,c); printf("%d %td %td\\n",r,c[0][0],c[0][1]); } return 0; }
'''
rnd=random.Random(5); L=[]
for i in range(20000):
    s=''.join(rnd.choice(U+['failed','ok',' ','~','x','é','5','о','сб','отк']) for _ in range(rnd.randint(0,5))); L.append(s)
inp='\n'.join(L).encode()+b'\n'
def run(u,opt):
    open(T+'/r.c','w').write(u+main); r=subprocess.run(['gcc','-w','-std=gnu11',opt,'-o',T+'/r',T+'/r.c'],timeout=60,capture_output=True,text=True)
    if r.returncode: return r.stderr[:300]
    return subprocess.run([T+'/r'],input=inp,capture_output=True,timeout=20).stdout
for sh,n in (('^.*?(?:%s)\\z|^(?:failed)',6),('^.*?(?:%s)\\z|^(?:failed)',8),('^.*(?:%s)\\Z|^ok',6),('^.*(?:%s)\\Z|^ok',4)):
    t=emit(sh%'|'.join(U[:n])); print('--',sh,n,'switches',t.count('switch (')); ref=run(t,'-O1')
    if isinstance(ref,str): print(ref)
    for v,f in V.items():
        try:u=f(t)
        except (AssertionError,ValueError) as e: print('  ',v,'n/a');continue
        open(T+'/v.c','w').write(u); g=gcc(T+'/v.c'); print('  ',v,*g, 'answers', '-' if g[0][0]=='>' else ('same, %d matches'%sum(not l.startswith(b'0') for l in ref.split(b'\n') if l) if run(u,'-O2')==ref else 'DIFFERENT'))
