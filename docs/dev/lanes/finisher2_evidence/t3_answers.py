"""T3's row alone on the trial (t3row.diff): each pattern by default with the row, against the trial's --engine=vm: search from
every start and match-here with groups, every group.  t3_answers.py T3BIN TRIALBIN SCRATCHDIR"""
import subprocess, sys, tempfile
new, old, scratch = sys.argv[1:4]
P = [('(a+)b(c+)d', 'abcd'), (r'(\w+)=(\w+);', 'ab=;'), (r'(\d+)-(\d+)', '12-a'), ('(a|ab)(c|bcd)(d*)', 'abcd'), ('(a)|b', 'ab'),
     ('(a?)(b+)', 'abc'), ('((a)|(b))+c', 'abc'), ('(a*)(a|b)c', 'abc'), ('(?:(a)|b)*c', 'abc'), ('([ab]+?)(b*)c', 'abc'),
     (r'(\w+)=((?:ab?|c+d){2,60});', 'abcd=;'), ('(a+)b(c+)(?=de)', 'abcde'), (r'\G(a+)b(c+)', 'abc'), ('((a)|ab){0,2047}c', 'abc')]
MAIN = r'''
#include <stdio.h>
#include <string.h>
#include "a.h"
#include "b.h"
int main(void){ static const char al[]=%s; unsigned s=7; long n=0,hit=0,bad=0;
 for(int t=0;t<4000;t++){ unsigned char x[24]; s=s*1103515245u+12345u; int L=(s>>16)%%20;
  for(int i=0;i<L;i++){s=s*1103515245u+12345u; x[i]=al[(s>>16)%%(sizeof al-1)];}
  for(int at=0;at<=L;at++) for(int k=0;k<2;k++){ ptrdiff_t p[A_NCAPS][2],q[A_NCAPS][2]; memset(p,-1,sizeof p); memset(q,-1,sizeof q); long r1,r2;
   if(k){ rx_ctx c={0}; c.subject=x; c.len=L; c.pos=at; r1=a_match_caps(&c,p); r2=b_match_caps(&c,q);} else { r1=a_search(x,L,at,p); r2=b_search(x,L,at,q);}
   n++; hit+=r1>0; if(r1!=r2||(r1>0&&memcmp(p,q,sizeof p))) bad++; } }
 printf("%%ld calls, %%ld matches, %%ld differ\n",n,hit,bad); return bad!=0; }
'''
tot = 0
for pat, al in P:
    d = tempfile.mkdtemp(dir=scratch)
    for b, pre, x in ((new, 'a', []), (old, 'b', ['--engine=vm'])):
        subprocess.run([b, '-p', pre, '--features', 'all', *x, '-o', f'{d}/{pre}.c', '--pattern', pat], check=True, stderr=subprocess.DEVNULL)
    open(d + '/m.c', 'w').write(MAIN % ('"' + al + '"'))
    subprocess.run(['gcc', '-O1', '-w', '-o', d + '/m', d + '/m.c', d + '/a.c', d + '/b.c'], check=True)
    r = subprocess.run([d + '/m'], capture_output=True, text=True, timeout=120)
    who = [l.split('"')[1] for l in open(d + '/a.c') if l.startswith('#define A_VM_SEARCH ')]
    print(f'{pat:32} search by {who[0] if who else "dfa artifact"}: {r.stdout.strip()} rc {r.returncode}'); tot |= r.returncode
print('ALL AGREE' if not tot else 'DIFFER')
