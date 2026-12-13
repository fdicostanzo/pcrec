import sys,re,subprocess,codecs,resource,collections
from concurrent.futures import ThreadPoolExecutor
BIN='/var/tmp/pcrec-pcrec/scratch/u3flip/bin/pcrec.4a'
D='/home/pcrec/projects/pcrec/worktrees/u3cmp/docs/dev/lanes/u3s0a_inputs/'
OUT='/var/tmp/pcrec-pcrec/scratch/u3cmp/'
def dec(s): return codecs.escape_decode(s.encode('latin1'))[0]
def lim(): resource.setrlimit(resource.RLIMIT_AS,(2<<30,2<<30))
def comp(pat,fl,enc,axis):
    a=[BIN,'--features','all','-p','rx']
    if 'i' in fl: a.append('-i')
    if enc in('utf8','utf-8') or 'u' in fl: a+=['-e','utf8']
    if axis: a.append(axis)
    a+=['-o','-','--pattern']
    try: p=subprocess.run(a+[pat],capture_output=True,timeout=60,preexec_fn=lim)
    except subprocess.TimeoutExpired: return 'timeout','',''
    if p.returncode: return 'refused','',p.stderr.decode('latin1').replace('\n',' | ').strip()[:300]
    t=p.stdout.decode('latin1')
    e=re.search(r'#define RX_ENGINE "([^"]*)"',t)
    s=re.search(r'#define RX_ENGINE_SEL "([^"]*)"',t)
    return (e.group(1) if e else '?'),(s.group(1) if s else ''),''
def rows(f):
    L=[l.rstrip('\n').split('\t') for l in open(D+f,encoding='latin1')]
    return L[0],L[1:]
# witnesses
h,R=rows('witnesses.tsv')
def w(r): return comp(dec(r[5]),r[6],r[7],'')
with ThreadPoolExecutor(8) as ex, open(OUT+'wit_obs.tsv','w',encoding='latin1') as f:
    for r,o in zip(R,ex.map(w,R)): f.write('\t'.join(r[:5]+[r[9]]+list(o))+'\n')
# axes
h,R=rows('axes.tsv')
def a(r): return comp(dec(r[3]),r[4],r[5],r[7])
with ThreadPoolExecutor(8) as ex, open(OUT+'axes_obs.tsv','w',encoding='latin1') as f:
    for r,o in zip(R,ex.map(a,R)): f.write('\t'.join(r[:3]+[r[7],r[10],r[11][:200]]+list(o))+'\n')
open(OUT+'wit.done','w').write('x')
