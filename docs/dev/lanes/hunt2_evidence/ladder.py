#!/usr/bin/env python3
"""ladder.py : bodies so large that pcrec lowers its own unroll width or refuses: the stamps, and agreement with libpcre2 through ask.py.
Every branch ends in `e`, so no engine explodes; some end in an optional group or a count."""
import subprocess, random, re, os
H=os.path.dirname(os.path.abspath(__file__)); W=os.path.abspath(H+'/../../../..'); random.seed(5)
def body(n): return sorted({''.join(random.choice('abc') for _ in range(random.randint(3,6)))+random.choice(['e','e','e(g)?','e{2}','(f)?e']) for _ in range(n)})
for n,q,s in ((12,'{40}',''),(12,'{9,40}?',''),(30,'{40}',''),(60,'{9,40}',''),(60,'{9,40}?',r'\1'),(120,'{17}+',''),(200,'{30,}',''),(200,'{9,12}',r'\1'),(300,'{8,20}',r'\1')):
    b=body(n); p='(?:(x)|%s)%s%sd'%('|'.join(b),q,s); m=[int(x) for x in re.findall(r'\d+',q)]; t=[]
    for k in sorted({m[0]-1,m[0],m[0]+1,m[-1],m[-1]+1}): t.append('x'+''.join(re.sub(r'\((.)\)\?',lambda z:random.choice(['',z[1]]),random.choice(b)).replace('e{2}','ee') for _ in range(k-1))+('x' if s else '')+'d')
    r=subprocess.run([W+'/build/pcrec-harness','--features','all','-o','-','--pattern',p],capture_output=True); c=r.stdout.decode()
    st=' '.join(' '.join(x) for x in re.findall(r'#define RX_(ENGINE|UNROLL\w*) +(\S+)',c))
    try: o=subprocess.run(['timeout','60','python3',H+'/ask.py',p,*t],capture_output=True,text=True).stdout.splitlines()
    except Exception as e: o=[]
    print(f'{n} branches {q}{s}: {len(c)} bytes of C, {st} {r.stderr.decode()[:90] if r.returncode else ""} | matched {sum("pcre2 [" in l for l in o)} of {len(t)} | {o[-1][:52] if o else "no answer"}', *[l[:160] for l in o if 'error' in l or 'DIFFERS' in l][:3], sep='\n    ')
