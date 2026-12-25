"""roll.py OUT.. : the peak snapshot of a massif file, rolled up by call chain below the pipeline driver."""
import re,sys,collections
STOP={'compile_driver','compile_fitted','pcrec_compile','cli_dispatch','main','compile_whole'}
HELP={'node','pcrec_ast_node'}
def peak(fn):
    snaps=open(fn).read().split('#-----------\nsnapshot=')
    for s in snaps:
        if 'heap_tree=peak' in s: return s
def tree(s):
    lines=s[s.index('heap_tree=peak')+15:].split('\n')
    pos=0
    def rd():
        nonlocal pos
        m=re.match(r'\s*n(\d+): (\d+) (.*)',lines[pos]); pos+=1
        k=[rd() for _ in range(int(m[1]))]
        return int(m[2]),m[3],k
    return rd()
def walk(t,chain,out):
    b,name,k=t
    m=re.match(r'0x\w+: (\w+) \((\S+)\)',name)
    c=chain+[(m[1],m[2]) if m else (name[:45],'')]
    if not k: out.append((b,c)); return
    rest=b
    for x in k: walk(x,c,out); rest-=x[0]
    if rest: out.append((rest,c+[('..','')]))
if __name__=='__main__':
    top=int(sys.argv[2]) if len(sys.argv)>2 else 25
    s=peak(sys.argv[1]); t=tree(s); out=[]; walk(t,[],out)
    print('peak heap %.1f MB, extra %s'%(t[0]/1e6,re.search(r'mem_heap_extra_B=(\d+)',s)[1]))
    r=collections.Counter()
    for b,c in out:
        names=[x for x in c[1:] if x[0] not in HELP]
        # innermost site and the pass: last frame before the driver
        inner=names[0] if names else c[0]
        p=None
        for i,x in enumerate(names):
            if x[0]=='compile_driver': p=names[i-1] if i else x; drv=x[1]; break
        else: p=names[-1] if names else c[0]; drv='?'
        r[(p[0],drv,inner[0],inner[1])]+=b
    for k,b in r.most_common(top): print('%7.1f MB %5.1f%%  %s @%s  <- %s %s'%(b/1e6,100*b/t[0],k[0],k[1],k[2],k[3]))
