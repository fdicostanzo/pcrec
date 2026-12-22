import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
S='/var/tmp/pcrec-pcrec/scratch/cpset'; L=lambda n:[chr(0x10000+2*i) for i in range(n)]
C={f'head-{n}':'xa|(?:'+'|'.join(c+chr(0x4e00+2*i)+chr(98+i%2) for i,c in enumerate(L(n)))+')|xb' for n in (500,1000,2000)}
def run(a):
    b,k=a; st=f'{S}/k160.{b}.{k}.st'
    subprocess.run(['perf','stat','-x,','-e','instructions:u','-o',st,'nice','/usr/bin/gnutimeout','200',f'{S}/bin/pcrec-{b}','--features','all','-e','utf8','--engine=vm','-p','rx','--max-emit-bytes=100000000','-o',f'{S}/k160.{b}.{k}.c','--pattern',C[k]],capture_output=True)
    return b,k,int([l for l in open(st) if 'instr' in l][0].split(',')[0])/1e6
r={}
with ThreadPoolExecutor(4) as ex:
    for b,k,v in ex.map(run,[(b,k) for k in C for b in ('main','new')]): r[b,k]=v
for k in C: print(f"{k:12} {r['main',k]:10.0f}M -> {r['new',k]:8.0f}M")
