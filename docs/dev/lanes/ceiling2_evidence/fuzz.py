import random,re,subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
BIN,D,N,SEED=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
CF=os.environ.get('P2C','').split(); LB=os.environ.get('P2L','-lpcre2-8').split()
U8=os.environ.get('U8')
R=random.Random(SEED); os.makedirs(D,exist_ok=True)
def rep(r):
    m=r.choice([0,0,1,2,3,4,8,9]); 
    q=r.choice(['*','*','+','?','{%d,}'%m,'{%d}'%max(m,2),'{%d,%d}'%(m,m+r.choice([1,2,3,8,17]))])
    return q+r.choice(['?','?','?','','+'] if os.environ.get('LAZY') else ['','','','?','+'])
def gen(r,d,st):
    k=r.random()
    if d<=0 or k<.2:
        L=['a','b','ab','[ab]','c','abc','\\b','\\B','.','[^a]','$','^','\\K','aaaa','cc','(?i:A)','\\G','(?i:ab)','\\w','\\w+','a*','a+?','b?']
        if U8: L+=['\u00e9','[a\u00e9]','\u20ac','\\X','\\p{L}','(?i:\u00e9)','\\R']
        return r.choice(L)
    if k<.30: return gen(r,d-1,st)+gen(r,d-1,st)
    if k<.38: return gen(r,d-1,st)+r.choice(['aa','bbbb','c','ab','cccccc','a','(a)','(?:b|c)','bcb'])
    if k<.50:
        st[0]+=1; n=st[0]; st[1].append(n); return '('+gen(r,d-1,st)+')'
    if k<.56: return '(?:'+gen(r,d-1,st)+'|'+gen(r,d-1,st)+')'
    if k<.60: return '(?:'+'|'.join(gen(r,d-2,st) if r.random()<.6 else r.choice(['a','ab','ba','bb','','c','ca']) for _ in range(r.choice([3,4,6,9])))+')'
    if k<.80: return '(?:'+gen(r,d-1,st)+')'+rep(r)
    if k<.84: return '(?>'+gen(r,d-1,st)+')'
    if k<.90: return r.choice(['(?=','(?=','(?!','(*napla:','(?<=a|','(?<!b|','(*naplb:a|'][:4 if r.random()<.8 else 7])+(gen(r,d-1,st))+')'
    if k<.915: return r.choice(['(?<=a)','(?<=a|bb)','(?<=a{1,3})','(?<!ab)','(?<=(a|bb))'])
    if k<.95: return r.choice(['(?R)','CALL','CALL','CALL'])+r.choice(['','','?','*','{2}'])
    if k<.97: return 'REF'+r.choice(['','*','{0,3}'])
    if k<.99: return '(?(COND)'+gen(r,d-1,st)+'|'+gen(r,d-1,st)+')'
    return '(?|(a)|(b)'+gen(r,0,st)+')'
def one(r):
    while 1:
        st=[0,[]]; p=gen(r,r.choice([3,4,5]),st)
        if os.environ.get('DIR'):
            B=['a|bc','ab|c','(a)|b','(?>a|b)','(?>ab)','a\\Kb|c','(?:a|b)c|ab','(?1)a|b','a(?=b|c)|b','[ab]c?|bb','(?<=a|bb)b|a','aa?b|c']
            Q=['*?','*?','+?','{0,3}?','{2,}?','??','*','+','*+','{0,5}']
            def loop(): return '(?:'+r.choice(B)+')'+r.choice(Q)
            def unit(): return ''.join(r.choice([loop(),loop(),r.choice(['','a?','\\b','(b)?','(?=a|b)','c']),gen(r,1,st)]) for _ in range(r.choice([1,1,2,3])))
            k=r.randint(4,40); p='(?:'+unit()+')'+r.choice(['{%d}'%k,'{%d,%d}'%(k,k+r.randint(1,20)),'{%d,}'%(k//2),'{0,%d}'%k])+r.choice(['','','?','+'])
            p=r.choice([p,p+'x',p+'c','(?:'+p+')*',p+unit(),'(?>'+p+')ab','(?='+p+')a','('+p+'b)+'])
        elif r.random()<.45: 
            w=r.choice(['(?:%s)*','(%s)+','(?:%s|c)*','(?:%s)*bbb','(?:%s){3,}ab','a(?:%s|b)+c','((?:%s)*)cc'])
            if w.count('(%s')and w[1]!='?': pass
            p=w%p
        n=len(re.findall(r'\((?!\?|\*)',p))
        f=lambda s:(lambda m:s%r.randint(1,n)) if n else (lambda m:'a')
        p=re.sub('CALL',f('(?%d)'),p); p=re.sub('REF',f('\\%d'),p)
        p=re.sub('COND',f('%d') if n else (lambda m:'R'),p)
        p=re.sub(r'(\\[bBKG]|[$^])(?=[*+?{])',r'(?:\1)',p)
        if len(p)<130 and re.search(r'[*+{(]',p): return p
OPTS=[[],[],[],['--unroll=1'],['--unroll=2'],['--unroll=3'],['--unroll=16'],['-fno-req-byte'],['--ucp'],['-i'],['--no-captures'],['--tune=-2'],['--tune=2']]
def batch(b):
    no,ps=b; d='%s/b%d'%(D,no); os.makedirs(d,exist_ok=True); U=[];S=[];msg=[]
    for i,(p,o) in ps:
        nm='c%d'%i; src=d+'/'+nm+'.c'
        q=subprocess.run(['timeout','20',BIN,'-p',nm,'--features','all','--step-budget=100000',*o,*(['-e','utf8'] if U8 else []),'-o',src,'--pattern',p],capture_output=True,text=True)
        if q.returncode:
            if q.returncode in(124,137) or q.returncode<0 or 'internal' in q.stderr: msg.append('CRASH %s %s rc%d %s'%(p,o,q.returncode,q.stderr[-150:]))
            continue
        t=open(src).read(); c=int(re.search(r'\.subject_ceiling = (-?\d+)',t)[1])
        if c==0: msg.append('Z');continue
        if c==1: msg.append('ONE %s %s'%(p,' '.join(o)));continue
        if c>140: msg.append('BIG %d %s %s'%(c,p,' '.join(o)));continue
        n=int(re.search(r'_NCAPS (\d+)',open(src[:-1]+'h').read())[1])
        U.append((nm,p,n,o));S.append(src)
    if not U: return msg
    esc=lambda s:'"'+''.join('\\%03o'%c for c in s.encode())+'"'
    with open(d+'/units_h.h','w') as f:
        for u in U: f.write('#include "%s.h"\n'%u[0])
    with open(d+'/units.h','w') as f:
        f.write('static const Unit units[]={\n')
        for nm,p,n,o in U:
            fl='PCRE2_UTF' if U8 else '0'
            if '--ucp' in o: fl+='|PCRE2_UCP'
            if '-i' in o: fl+='|PCRE2_CASELESS'
            f.write('{"%s",%s,&%s_info,%s_search,%s_match,%s_match_caps,%d,%s},\n'%(nm,esc(p),nm,nm,nm,nm,n,fl))
        f.write('};\n')
    x=subprocess.run(['gcc','-O1','-w','-I',d,'-o',d+'/t',os.path.dirname(os.path.abspath(__file__))+'/drv.c',*S,*CF,*LB]+(['-DU8'] if U8 else []),capture_output=True,text=True)
    if x.returncode: return msg+['NOBUILD '+d+x.stderr[:300]]
    x=subprocess.run(['timeout','600',d+'/t'],capture_output=True,text=True,errors='replace')
    if x.returncode: msg.append('RUNRC %d %s'%(x.returncode,d))
    nm={u[0]:u for u in U}
    for l in x.stdout.splitlines():
        f=l.split(' ')
        if f[1] in nm: l+='   ## %s %s'%(nm[f[1]][1],' '.join(nm[f[1]][3]))
        msg.append(l)
    for s in S:
        os.unlink(s); os.unlink(s[:-1]+'h')
    os.unlink(d+'/t')
    return msg
ps=[]; seen=set()
while len(ps)<N:
    p=one(R)
    if p in seen: continue
    seen.add(p); eng=['--engine=vm'] if R.random()<.8 else []
    ps.append((p,['--backtrack-frames=%d'%R.choice([16,24,32,48,64,100])]+eng+R.choice(OPTS)))
it=list(enumerate(ps)); jobs=[(k,it[k*20:k*20+20]) for k in range((N+19)//20)]
from collections import Counter
C=Counter()
with ThreadPoolExecutor(2) as ex, open(D+'/log','w') as lg:
    for m in ex.map(batch,jobs):
        for l in m:
            C[l.split(' ')[0]]+=1; lg.write(l+'\n')
            if l.split(' ')[0] in('CRASH','BAD','DIFF','NOBUILD','RUNRC'): print(l[:400],flush=True)
print(C)
