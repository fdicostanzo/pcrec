"""K290: every entry asked from beyond the end of an exact-size buffer.
usage: python3 -I k290_repro.py PCREC FRESH_DIR
Starts n+1..n+3, SIZE_MAX-1, SIZE_MAX; n = 0, 5, 6 (the 6 ends in a newline).
search, search_in, find-all (rx_iter_at) answer 0; match, match_caps and
their _in forms answer -1. At start n only the search is recorded, against
the oracle-free expectation that the build under test prints (compare two
builds' output)."""
import subprocess,sys,os
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
P,O=sys.argv[1:3]
pats=[r'\G',r'\Ga*',r'\Gb',r'\G$',r'\G\z',r'(?:\G|^)a*',r'a*','',r'$',r'\z',r'^',r'(?m)^',r'(?m)$',r'\b|a*',r'(a)*',r'\G(a)*',r'\Ga|^b*',r'(?<=a)',r'(?<!a)',r'\G(?!b)',r'\B',r'(a|b)*?',r'\G(a)*\1?',r'(?:a|b)*\G',r'(?<=b)\G',
      # end-pinned rows
      r'a$',r'(?m)a$',r'(a|ab)$',r'\Ga$',
      # tests/mixed's \G patterns, and A&B under \G
      r'\G(?:\d+&~13),?',r'\G\d+,?',r'\G(?:a*&(?:aa)*)',r'\G(?:[ab]*&~b)',r'\G(?:a+&aa)']
fl=[[],['--engine=vm'],['--engine=dfa'],['--no-captures'],['-e','utf8'],['--no-captures','-e','utf8']]
drv=r'''#include "x.c"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static void bad(const char *w,size_t n,size_t s,long r){printf("%s n%zu s%zu r%ld  ",w,n,s,r);}
int main(void){
 static const size_t ns[]={0,5,6};
 void *fr=malloc(4096*(RX_RESUME_FRAME_SIZE+1)),*tr=malloc(4096*(RX_TRAIL_FRAME_SIZE+1));
 rx_buffers bf={fr,4096,tr,4096};
 for(int i=0;i<3;i++){size_t n=ns[i];
  unsigned char*b=malloc(n?n:1);memcpy(b,"aabab\n",n);
  size_t ss[]={n+1,n+2,n+3,SIZE_MAX-1,SIZE_MAX};
  for(int k=0;k<5;k++){size_t s=ss[k];ptrdiff_t g[32][2];long r;
   r=rx_search(b,n,s,g);if(r)bad("search",n,s,r);
   r=rx_search_in(b,n,s,g,&bf);if(r)bad("search_in",n,s,r);
   rx_iter it=RX_ITER_INIT(b,n);rx_iter_at(&it,s);r=rx_next(&it,g);if(r)bad("next",n,s,r);
   rx_ctx c={.subject=b,.len=n,.pos=s};
   r=rx_match(&c);if(r!=-1)bad("match",n,s,r);
   r=rx_match_caps(&c,g);if(r!=-1)bad("match_caps",n,s,r);
   r=rx_match_in(&c,&bf);if(r!=-1)bad("match_in",n,s,r);
   r=rx_match_caps_in(&c,g,&bf);if(r!=-1)bad("match_caps_in",n,s,r);
  }
  free(b);}
 free(fr);free(tr);
 return 0;}
'''
def one(a):
    i,(p,f)=a; d=f'{O}/d{i}'; os.mkdir(d)
    r=subprocess.run([P,'--features','all,bool-ops','-p','rx',*f,'-o',d+'/x.c','--pattern',p],capture_output=True,text=True)
    if r.returncode: return (p,f,'refused','')
    attempt='const size_t start_max = search_from' in open(d+'/x.c').read()
    open(d+'/m.c','w').write(drv); r=subprocess.run(['gcc','-g','-O1','-w','-fsanitize=address','-o',d+'/m',d+'/m.c'],capture_output=True,text=True)
    if r.returncode: return (p,f,'CC '+r.stderr[:300],attempt)
    try: r=subprocess.run([d+'/m'],capture_output=True,text=True,timeout=20)
    except subprocess.TimeoutExpired: return (p,f,'TIMEOUT',attempt)
    return (p,f,(r.stdout+(' ASAN '+r.stderr.split('\n')[1][:110] if r.returncode else '')) or 'ok',attempt)
with ThreadPoolExecutor(6) as ex: R=list(ex.map(one,enumerate((p,f) for p in pats for f in fl)))
kind=lambda r:'ok' if r[2]=='ok' else 'refused' if r[2]=='refused' else 'BAD'
print(Counter(map(kind,R)))
print('start_max = search_from rows:',Counter(kind(r) for r in R if r[3]))
for r in R:
    if kind(r)=='BAD': print(repr(r[0]),r[1],r[2][:260])
