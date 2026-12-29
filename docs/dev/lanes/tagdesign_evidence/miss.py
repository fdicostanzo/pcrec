"""r412 F8: a call that asks "does it match HERE" and misses, by length of the text; and which form of match-here pcrec's DFA emits for the 28.
miss.py: instructions a call (1,000 calls minus none) of rx_match at 0 on `w..w` lines whose first match is the last line; today's artifact and the --no-captures one."""
import os,sys,subprocess,re,collections
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import big
W=os.path.abspath(H+'/../../../..');S=os.environ.get('OUT','/var/tmp/pcrec-pcrec/scratch/tagdesign2')+'/miss';os.makedirs(S,exist_ok=True)
R=lambda a:subprocess.run(a,capture_output=True,text=True)
def emit(n,p,x):
    q=R([W+'/build/pcrec','--features','all','-p','rx','-o',f'{S}/{n}.c']+x+['--pattern',p]);assert not q.returncode,q.stderr;return open(f'{S}/{n}.c').read()
D='''#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "%s.c"
int main(int c,char**v){size_t n=atoi(v[1]);long k=atol(v[2]),r=0;unsigned char*s=malloc(n+1);for(size_t i=0;i<n;i++)s[i]=i%%40==39?'\\n':'w';memcpy(s+n-4,"\\na,b",4);
rx_ctx x;memset(&x,0,sizeof x);x.subject=s;x.len=n;for(long i=0;i<k;i++)r+=rx_match(&x);printf("%%ld\\n",r);}
'''
def ins(n,z,k):
    q=R(['perf','stat','-x,','-e','instructions:u',f'{S}/{n}x',str(z),str(k)]);return int(re.search(r'(\d+),,instructions',q.stderr)[1])
p='(?m)^(.*),(.*)$';print(p,'match-here at 0, a miss',sep='\t');print('text bytes','today','no captures',sep='\t')
for n,x in(('today',[]),('plain',['--no-captures'])):emit(n,p,x);open(f'{S}/{n}m.c','w').write(D%n);q=R(['gcc','-O2','-w','-o',f'{S}/{n}x',f'{S}/{n}m.c']);assert not q.returncode,q.stderr
for z in(400,4000,40000):print(z,*(round((ins(n,z,1000)-ins(n,z,0))/1000) for n in('today','plain')),sep='\t')
c=collections.defaultdict(list)
for n,f,p,o,t in big.rows():
    s=emit('m',('(?m)' if 'm' in f else '')+(p if isinstance(p,str) else p.decode()),['--no-captures']);c[re.search(r'RX_DFA_MATCH +"?([\w-]+)',s)[1]].append(n)
for k,v in c.items():print('match-here of the --no-captures DFA:',k,len(v),' '.join(v))
