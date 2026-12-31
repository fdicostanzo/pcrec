#!/usr/bin/env python3
"""small.py COMPILER N SEED : the sweep alone, small. N patterns of ways.py's population that hold a counted repeat; default against three
other forms; the limit put 400 bytes above the smallest; still refused -> a line, with what the compiler's own ask-again says (way-left)."""
import sys,os,re,random,time,collections as C
E='/var/tmp/pcrec-pcrec/scratch/crit-waysback/tree/docs/dev/lanes/tieback_evidence'
sys.path.insert(0,E);sys.path.insert(0,os.path.join(E,'../capdesign_evidence'))
os.environ['LOW']=sys.argv[1]
import ways as Y, recount as RC, subprocess
n=0
def run(k,o,**kw):
    global n;n+=1;return Y.run(k,o,**kw)
def left(k,i,L):
    pat,fl,enc,bo=k
    a=[sys.argv[1],'--features','all,bool-ops' if bo else 'all','-p','rx','--max-emit-bytes='+(str(L) if i==0 else Y.BIG),'--max-emit-code-bytes='+(str(L) if i else Y.BIG)]
    if 'i' in fl:a.append('-i')
    if 'u' in fl:a.append('--ucp')
    if enc in('utf8','utf-8'):a+=['-e','utf8']
    e=subprocess.run(a+['-o','-','--pattern',pat],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE).stderr.decode('latin-1')
    return ','.join(sorted(set(re.findall(r'CANDTRACE\tway-left\t[^\t]*\t(\S+)',e)))) or '-'
P=[(k,t) for k,t in RC.population().items() if (re.search(rb'\{\d',k[0]) or len(sys.argv)>4) and len(k[0])<2000]
print('pool',len(P));random.Random(int(sys.argv[3])).shuffle(P);P=P[:int(sys.argv[2])];t0=time.time();c=C.Counter()
for k,tag in P:
    d,e=run(k,())
    if d in(None,'timeout'):c['nodefault']+=1;print('NODEFAULT',k[0][:60],e[-110:]);continue
    T=[(o,run(k,o)[0]) for o in(('-fno-prefilter',),('--engine=vm',),('--unroll=1',))];T=[x for x in T if x[1] and x[1]!='timeout']
    for i in(0,1):
        b=min(T,key=lambda x:x[1][i],default=None)
        if not b:continue
        L=max(b[1][i]+400,1000)
        if L>=d[i]:continue
        c['tight']+=1;r,m=run(k,(),**({'total':L} if i==0 else {'code':L}))
        if r is None:n+=1;w=left(k,i,L);c['HOLE '+m.split('\t')[0]+' left='+w]+=1;print('HOLE',i,k[0][:60],k[2],b[0][0],b[1][i],d[i],m.split('\t')[0],'left='+w)
print(n,'compiles',round(time.time()-t0,1),'s');[print(v,x) for x,v in c.most_common()]
