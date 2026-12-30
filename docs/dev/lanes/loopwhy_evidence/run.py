"""python3 run.py ROWS.tsv(id\targs\tpattern_esc) SRCDIR TEXTS.tsv BUNDLE OUT ARMS CC [rounds]: builds each arm, counts it (drv: cycles ins taken miss)."""
import sys,os,subprocess,collections
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import arms
rows,src,texts,B,out,A,cc=sys.argv[1:8];K=int(sys.argv[8]) if len(sys.argv)>8 else 4
D=os.path.dirname(os.path.abspath(__file__));A=A.split(',');LAY=[int(x) for x in os.environ.get('LAY','0,16,32,48').split(',')];FL=os.environ.get('FLAGS','-O2').split()
os.makedirs(out+'.so',exist_ok=True)
drv=D+'/drv';
if not os.path.exists(drv):subprocess.run(['gcc','-O2','-w','-DLM_PERF','-o',drv,D+'/tm/u2time_drv.c','-ldl'],check=True)
T=dict(l.rstrip('\n').split('\t') for l in open(texts))
def one(i):
    s=open(f'{src}/{i}.c',encoding='latin-1').read();r=[];code={}
    for a in A:
        t,n=arms.make(s,a)
        if not n:return [f'{i}\t-\tNOSITE']
        p=f'{out}.so/{i}.{a}';code[a]=[]
        for z in LAY:                                   # code layouts: the text starts z bytes later (functions sit on 16-byte lines)
            open(p+'.c','w',encoding='latin-1').write('__asm__(".text\\n.p2align 6\\n.skip %d,0x90\\n");\n'%z+t)
            subprocess.run([cc,*FL,'-w','-shared','-fPIC','-I',src,'-o',f'{p}.{z}.so',p+'.c'],check=True,timeout=300)
            code[a].append(f'{p}.{z}.so')
    f=[f'{B}/{x}' if x.startswith('t/') else f'{B}/b/{i}/{x}' for x in T[i].split() if 'short' not in x or 1]
    for k in range(K):
        for a in A[k%len(A):]+A[:k%len(A)]:
            q=subprocess.run(['nice',drv,code[a][k%len(LAY)],'3','200000',*f],capture_output=True,text=True)
            if q.returncode:r.append(f'{i}\t{a}\tBAD {q.returncode} {q.stderr[:80]}');continue
            r+= [f'{i}\t{a}\t{k}\t{l}' for l in q.stdout.splitlines()]
    return r
if __name__=='__main__':
    I=[l.rstrip('\n').split('\t')[0] for l in open(rows,encoding='latin-1') if l.strip()]
    I=[i for i in I if i in T]
    with Pool(3) as p, open(out,'w') as o:
        for r in p.imap_unordered(one,I):o.write('\n'.join(r)+'\n');o.flush()
    print('COMPLETE',len(I))
