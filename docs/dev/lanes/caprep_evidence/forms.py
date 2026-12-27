"""caprep R1: which C text of a success site keeps gcc from joining a span's start and end. forms.py"""
import re,subprocess,sys,os
W='/home/pcrec/projects/pcrec/worktrees/caprep';S='/var/tmp/pcrec-pcrec/scratch/caprep'
P=['(dog|cat|bird|fish)','(a(b(c)d)e)','(ab|cd)(ef|gh)',r'(\bfoo\b)','([^a-z ])','((?<=foo)bar)','(a)(b)(c)(d)']
G=re.compile(r'capture_spans\[(\d+)\]\[([01])\] = ([^;]*);')
def alltypes(w,only0):
    def f(m):
        k,j,v=m[1],m[2],m[3]
        if j!=w or (only0 and k!='0'):return m[0]
        return '*(size_t *)&capture_spans[%s][%s] = (size_t)(%s);'%(k,j,v)
    return lambda t:G.sub(f,t)
def order(t):   # every start, then every end
    def f(m):
        L=G.findall(m[0]);return 'if (capture_spans) { '+' '.join('capture_spans[%s][%s] = %s;'%x for x in sorted(L,key=lambda x:(x[1],int(x[0]))))+' }'
    return SITE.sub(f,t)
SITE=re.compile(r'if \(capture_spans\) \{ capture_spans\[0\]\[0\][^\n]*\}\n\s*if \(capture_spans\) \{\n(?:\s*capture_spans[^\n]*\n)+\s*\}')
def last(t):    # groups first, group 0 last
    def f(m):
        L=G.findall(m[0]);return 'if (capture_spans) { '+' '.join('capture_spans[%s][%s] = %s;'%x for x in sorted(L,key=lambda x:(x[0]=='0',int(x[0]))))+' }'
    return SITE.sub(f,t)
def copy(t):    # a group that equals the match is copied from group 0's memory
    def f(m):
        L=dict(((a,b),v) for a,b,v in G.findall(m[0]));return 'if (capture_spans) { '+' '.join('capture_spans[%s][%s] = %s;'%(a,b,'capture_spans[0][%s]'%b if a!='0' and v==L['0',b] else v) for (a,b),v in L.items())+' }'
    return SITE.sub(f,t)
def blocks(t):  # starts and ends in two ifs
    def f(m):
        L=G.findall(m[0]);g=lambda j:'if (capture_spans) { '+' '.join('capture_spans[%s][%s] = %s;'%x for x in L if x[1]==j)+' }\n'
        return g('0')+g('1')
    return SITE.sub(f,t)
def ptr(t):     # the ends through a second pointer
    def f(m):
        L=G.findall(m[0]);return 'if (capture_spans) { ptrdiff_t *ends = &capture_spans[0][1]; '+' '.join('capture_spans[%s][0] = %s;'%(a,v) for a,b,v in L if b=='0')+' '.join('ends[%d] = %s;'%(2*int(a),v) for a,b,v in L if b=='1')+' }'
    return SITE.sub(f,t)
FORMS={'today':lambda t:t,'order':order,'last':last,'copy':copy,'blocks':blocks,'ptr':ptr,'utype-end-g0':alltypes('1',1),'utype-end-all':alltypes('1',0),'utype-start-all':alltypes('0',0)}
def fn(s,name='rx_prefilter'):
    m=re.search(r'\n%s:\n(.*?)\n\t\.size'%name,s,re.S);return m[1] if m else ''
J=re.compile(r'\t(?:v?punpcklqdq|v?movhps|v?pinsrq|v?unpcklpd|v?movlhps|v?movhpd)\t')
if __name__=='__main__':
    os.makedirs(S+'/f',exist_ok=True)
    for i,p in enumerate(P):
        o=f'{S}/f/{i}.c';subprocess.run([W+'/build/pcrec-harness','--harness=vm-free-search','-p','rx','--features','all','-o',o,'--pattern',p],check=True)
    for cc in (['gcc','-O2'],['gcc','-O3'],['gcc','-O2','-march=x86-64-v3'],['gcc','-O3','-march=native'],['gcc','-O1'],['gcc','-Os'],['clang','-O2'],['clang','-O3']):
        print(' '.join(cc))
        for n,f in FORMS.items():
            r=[]
            for i,p in enumerate(P):
                t=open(f'{S}/f/{i}.c').read();x=f(t);assert n=='today' or x!=t,(n,p)
                q=subprocess.run([*cc,'-w','-S','-o','-','-x','c','-I',S+'/f','-'],input=x,capture_output=True,text=True);assert not q.returncode,(n,p,q.stderr[:500])
                r.append('%d/%d'%(len(J.findall(fn(q.stdout))),len(J.findall(q.stdout))))
            print('  %-16s'%n,' '.join(r))
