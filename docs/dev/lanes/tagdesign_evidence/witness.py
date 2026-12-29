"""the patterns that caught a planted mistake, with the subject that did: libpcre2's groups, and today's pcrec (default artifact) beside them.
For the test suite; also re-checks that today's answers are right."""
import os,sys,subprocess
H=os.path.dirname(os.path.abspath(__file__));W=os.path.abspath(H+'/../../../..');sys.path[:0]=[H];import tagmodel,oracle
from gen import tdfa
L=[(r'((?:(a)(a)(?:b)+.|(?:(?:(?:b|.)|.)){1,3}).a)','aabbba'),(r'((((b)(?:.)+?))(?:(?:b|a.)|.bb.)a(?:b){1,3}(a))','ccbbaaaaaabaa'),(r'((((?:.){1,3})))((?:(?:a)*|.)(?:ba|a))(?:(?:b|b)|a)ab','aaaaaaaaaabcb'),
(r'(?:(?:b|(?:(?:a)*?|b))aa.|.)(?:a|((.))(?:(?:a)??)??(b)b)','ababbabac'),(r'(?:((?:.|b))(?:b)+(?:(b))*?)*(?:a){1,3}','ababaaaccaa'),(r'(?:b((a))(?:(?:a)?.(.)){1,3})*','babcaabacbbac'),
(r'((?:(?:.)??|(.)))(?:(?:(a)){2}a.(?:b)+((.a)))*','aaaabaacbab'),(r'.(?:(?:(?:a|(.))){1,3})??((?:(?:b.|aa))+)','bcbbabbaa'),(r'(?:((?:(b)|(a)))(?:a|((?:b){1,3}))){2}(a(.)).','abbaaaa'),
(r'(ba(b)).(?:((?:.)+?a.))+?(((b)))','abbabcbbaacba'),(r'(?:a(?:.(a)|((?:(b))*))){1,3}','bbaacbaacaaca')]
S='/var/tmp/pcrec-pcrec/scratch/tagdesign2/w';os.makedirs(S,exist_ok=True)
for i,(p,s) in enumerate(L):
    n=tdfa.parse(p.encode())[1];w=oracle.Pcre2(p.encode(),'',False,n).search(s.encode())
    subprocess.run([W+'/build/pcrec','--features','all','-p','rx','-o',f'{S}/{i}.c','--pattern',p],check=True)
    open(f'{S}/m{i}.c','w').write(f'#include "{i}.c"\n#include <stdio.h>\nint main(int c,char**v){{ptrdiff_t o[{n+1}][2];int r=rx_search((unsigned char*)v[1],strlen(v[1]),0,o);if(r<1){{printf("rc %d",r);return 0;}}for(int g=0;g<{n+1};g++)printf("%td,%td ",o[g][0],o[g][1]);}}\n')
    subprocess.run(['gcc','-O1','-w','-include','string.h',f'{S}/m{i}.c','-o',f'{S}/{i}'],check=True)
    t=subprocess.run([f'{S}/{i}',s],capture_output=True,text=True).stdout.strip();x=' '.join('-1,-1' if g is None else '%d,%d'%tuple(g) for g in w)
    print('ok ' if t==x else 'DIFFERS',p,s,x,'' if t==x else 'today '+t,sep='\t')
