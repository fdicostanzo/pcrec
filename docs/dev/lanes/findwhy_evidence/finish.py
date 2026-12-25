"""findwhy, question 4 / R-1: is `cover`'s first condition (the finisher is the DFA) needed for right answers?
Every search of pop.tsv whose DEFAULT artifact (groups on) is a VM hybrid: its rx_prefilter call replaced by the window search of the
--no-captures build (prefix kk), nothing else; every span of every match compared with the untouched artifact on every text.
 python3 finish.py POP CENDIR OUT        env PCREC, J; PLANT=1 starts the search one byte late: must differ"""
import ctypes,os,re,subprocess,sys
from multiprocessing import Pool
POP,CEN,OUT=sys.argv[1:4];P=os.environ['PCREC']
def spans(so,s):
    f=ctypes.CDLL(so).rx_search;f.argtypes=[ctypes.c_char_p,ctypes.c_size_t,ctypes.c_size_t,ctypes.c_void_p];o=[];p=0
    c=(ctypes.c_ssize_t*128)()
    while p<=len(s):
        for j in range(128):c[j]=-7
        r=f(s,len(s),p,c)
        if r!=1:o.append(r);break
        o.append(tuple(c));p=c[1] if c[1]>c[0] else c[0]+1
    return o
def one(r):
    i=r[0];d=f'{OUT}/b/{i}';pat=r[13].encode().decode('unicode_escape').encode('latin-1')
    a=[P,'-p','kk','--features','all,bool-ops','--no-captures','-o',d+'/kk.c']
    if 'i' in r[3]:a.append('-i')
    if 'u' in r[3]:a.append('--ucp')
    if r[4].startswith('utf'):a+=['-e','utf8']
    if subprocess.run(a+[b'--pattern',pat],capture_output=True).returncode:return i,'REFUSED',0,0
    c=open(f'{CEN}/{i}.c.c').read();c=c.replace(f'#include "{i}.c.h"',f'#include "{CEN}/{i}.c.h"')
    x=re.sub(r'rx_prefilter\((subject, subject_length, )([a-z_]+)(, window)\)',r'kk_search(\1\2'+('+1' if os.environ.get('PLANT') else '')+r'\3)',c);n=len(re.findall(r'kk_search\(',x))
    if not n:return i,'NOCALL',0,0
    x=x.replace('#include <string.h>\n','#include <string.h>\nint kk_search(const unsigned char*,size_t,size_t,ptrdiff_t(*)[2]);\n',1)
    open(d+'/f0.c','w').write(c);open(d+'/f1.c','w').write(x)
    for z,fs in(('f0',['f0.c']),('f1',['f1.c','kk.c'])):subprocess.run(['gcc','-O2','-w','-shared','-fPIC','-o',f'{d}/{z}.so']+[f'{d}/{q}' for q in fs],check=True)
    m=bad=0
    T=[open(f'{d}/{t}','rb').read() for t in('none','late','dense','near') if os.path.exists(f'{d}/{t}')]+[open(f'{OUT}/t/{t}','rb').read()[:32768] for t in('prose','log','csrc','csv')]
    for t in T:
        u,v=spans(d+'/f0.so',t),spans(d+'/f1.so',t);m+=len(u)-1;bad+=u!=v
    return i,'ok' if not bad else 'DIFFERS',m,len(T)
if __name__=='__main__':
    L=[l.rstrip('\n').split('\t') for l in open(POP)][1:];L=[r for r in L if r[5]=='vm' and r[7]=='hybrid']
    with Pool(int(os.environ.get('J','3'))) as p:R=p.map(one,L)
    k={}
    for i,s,m,t in R:k[s]=k.get(s,0)+1
    print('searches',len(L),k,'matches compared',sum(r[2] for r in R),'texts',sum(r[3] for r in R));print([r for r in R if r[1]!='ok'][:10])
