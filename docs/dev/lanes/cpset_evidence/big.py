import subprocess,random,sys
from concurrent.futures import ThreadPoolExecutor
B,S,T=sys.argv[1:4]; random.seed(3)
def cps(n): return [chr(0x10000+2*i) for i in range(n)]
def sh(l): l=l[:]; random.shuffle(l); return l
C={}
for n in (4000,8000,16000,32000):
    C[f'big-shuf-{n}']='['+''.join(sh(cps(n)))+']'; C[f'big-rev-{n}']='['+''.join(cps(n)[::-1])+']'; C[f'big-ord-{n}']='['+''.join(cps(n))+']'
for n in (500,1000,2000,4000):
    l=[chr(0x4e00+2*i) for i in range(n)]
    C[f'ci-alt-{n}']='(?i:'+'|'.join(l)+')'; C[f'ci-cls-{n}']='(?i)['+''.join(l)+']'
    C[f'neg-cls-{n}']='[^'+''.join(l)+']'
for n in (1000,2000,4000): C[f'alt-ord-{n}']='(?:'+'|'.join(chr(0x4e00+2*i) for i in range(n))+')'
def run(k):
    pf=f'{S}/{T}.{k}'; open(pf+'.rx','w').write(C[k])
    r=subprocess.run(['perf','stat','-x,','-e','instructions:u','-o',pf+'.st','/usr/bin/time','-f','RSS %M KB %U s','nice','/usr/bin/gnutimeout','120',B,'--features','all','-e','utf8','-p','rx','--max-emit-bytes=100000000','-o',pf+'.c','--pattern',C[k]],capture_output=True,text=True,errors='replace')
    i=[l for l in open(pf+'.st') if 'instructions' in l]
    return f"{k:15} {int(i[0].split(',')[0])/1e6:10.1f}M rc={r.returncode} {r.stderr.strip()[-70:]!r}"
with ThreadPoolExecutor(4) as ex:
    for l in ex.map(run,C): print(l,flush=True)
