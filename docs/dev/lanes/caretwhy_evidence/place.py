"""Noise: does today's code have several speeds?   place.py aslr KEY CALL TEXT [N]  |  place.py pad KEY CALL TEXT [FLAGS]
aslr: the SAME program, N processes with address randomisation and N without; cycles a byte of each arm, sorted
pad : today's C as the twin arm behind P bytes of nops (P = 0,16,..,112), no randomisation; FLAGS go to gcc for the twin"""
import os,subprocess,sys,tempfile,re
B='/var/tmp/pcrec-pcrec/scratch/carettime/b';S='/var/tmp/pcrec-pcrec/scratch/caretwhy';H=os.path.dirname(os.path.abspath(__file__))
def run(x,key,call,text,fixed,q=0):
    n=os.path.getsize(f'{B}/{key}/t/{text}')
    z=subprocess.run((['setarch','-R'] if fixed else [])+['taskset','-c','6',x,'time',str(q),'5','100000'],input=f'{call} {B}/{key}/t/{text}\n',capture_output=True,text=True)
    return {l.split('\t')[3]:float(l.split('\t')[5])/n for l in z.stdout.splitlines()}
mode,key,call,text=sys.argv[1:5];ex=sys.argv[5:]
if mode=='aslr':
    for fixed in(0,1):
        R=[run(f'{B}/{key}/x',key,call,text,fixed) for _ in range(int(ex[0]) if ex else 16)]
        for a in('today','twin','new'):print(key,'fixed ' if fixed else 'random',a.ljust(5),' '.join('%.2f'%v for v in sorted(r[a] for r in R)))
else:
    d=tempfile.mkdtemp(prefix=key+'.pad.',dir=S);s=f'{B}/{key}';o=[]
    subprocess.run(['gcc','-O2','-w','-I',s,'-c',H+'/../carettime_evidence/drv.c','-o',d+'/drv.o'],check=True)
    for p in range(0,128,16):
        c=open(s+'/tb.c',encoding='latin1').read()
        if p:c=c.replace('#include "tb.h"\n','#include "tb.h"\n__asm__(".text\\n.skip %d, 0x90\\n");\n'%p,1)
        open(f'{d}/tb{p}.c','w',encoding='latin1').write(c)
        subprocess.run(['gcc','-O2','-w','-fno-toplevel-reorder',*ex,'-I',s,'-c',f'{d}/tb{p}.c','-o',f'{d}/tb{p}.o'],check=True)
        subprocess.run(['gcc',d+'/drv.o',s+'/ta.o',f'{d}/tb{p}.o',s+'/zw.o','-o',f'{d}/x{p}'],check=True)
        r=[run(f'{d}/x{p}',key,call,text,1,q) for q in range(3)];o.append('%d:'%p+'/'.join('%.2f'%x['twin'] for x in r))
    print(key,'pad',' '.join(ex),' '.join(o))
