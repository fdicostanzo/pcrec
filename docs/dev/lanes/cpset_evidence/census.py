import subprocess,random,sys,os
from concurrent.futures import ThreadPoolExecutor
B=sys.argv[1]; S=sys.argv[2]; only=sys.argv[3:] 
random.seed(7)
def cjk(n,step=2,base=0x4e00): return [chr(base+i*step) for i in range(n)]
def alt(l): return '(?:'+'|'.join(l)+')'
def sh(l): l=l[:]; random.shuffle(l); return l
def words(n):
    return [''.join(chr(0x4e00+random.randrange(8000)) for _ in range(random.choice([1,1,2,3]))) for _ in range(n)]
C={}
for n in (500,1000,2000,4000):
    C[f'alt-ord-{n}']=alt(cjk(n)); C[f'alt-rev-{n}']=alt(cjk(n)[::-1]); C[f'alt-shuf-{n}']=alt(sh(cjk(n)))
    C[f'alt-adj-{n}']=alt(cjk(n,1))
    C[f'cls-ord-{n}']='['+''.join(cjk(n))+']'; C[f'cls-rev-{n}']='['+''.join(cjk(n)[::-1])+']'; C[f'cls-shuf-{n}']='['+''.join(sh(cjk(n)))+']'
    C[f'rng-ord-{n}']='['+''.join(chr(0x4e00+4*i)+'-'+chr(0x4e01+4*i) for i in range(n))+']'
    C[f'words-{n}']=alt(words(n))
for n in (2,4,8): C[f'pL-{n}']=r'\p{L}{%d}'%n
C['pL-1']=r'\p{L}'; C['npL23']=r'[^\p{L}]{2,3}'
for p in ('Lu','Alphabetic','Nd','Greek'): C[f'npX23-{p}']=r'[^\p{%s}]{2,3}'%p; C[f'cap-{p}']=r'(\p{%s}+)y'%p
def run(k):
    pf=f'{S}/p.{k}.{os.path.basename(os.path.dirname(os.path.dirname(B)))}'
    open(pf,'w').write(C[k])
    c=['perf','stat','-x,','-e','instructions:u','-o',pf+'.st','nice','/usr/bin/gnutimeout','120',B,'--features','all','-e','utf8','-p','rx','--max-emit-bytes=100000000','-o',pf+'.c','--pattern',C[k]]
    r=subprocess.run(c,capture_output=True,text=True)
    ins=[l for l in open(pf+'.st') if 'instructions' in l]
    return k,int(ins[0].split(',')[0])/1e6 if ins else -1,r.returncode,r.stderr.strip()[:90]
ks=[k for k in C if not only or any(k.startswith(o) for o in only)]
with ThreadPoolExecutor(4) as ex:
    for k,i,rc,e in ex.map(run,ks): print(f'{k:18} {i:10.1f}M rc={rc} {e}',flush=True)
