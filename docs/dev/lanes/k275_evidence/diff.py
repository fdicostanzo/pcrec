import sys,random,subprocess,os,ctypes as C
sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/k275')
from co import L,V
L.pcre2_set_match_limit_8.argtypes=[V,C.c_uint32]
W='/home/pcrec/projects/pcrec/worktrees/k275'; S='/var/tmp/pcrec-pcrec/scratch/k275'
UTF=0x00080000
def lib(p,subs,utf):
    e=C.c_int();o=C.c_size_t();pb=p.encode()
    re=L.pcre2_compile_8(pb,len(pb),UTF if utf else 0,C.byref(e),C.byref(o),None)
    if not re: return None
    md=L.pcre2_match_data_create_from_pattern_8(re,None)
    mc=L.pcre2_match_context_create_8(None); L.pcre2_set_match_limit_8(mc,200000)
    cc=C.c_uint32(); L.pcre2_pattern_info_8(re,4,C.byref(cc)); out=[]
    for s in subs:
        sb=s.encode(); rc=L.pcre2_match_8(re,sb,len(sb),0,0,md,mc)
        if rc==-1: out.append('nomatch'); continue
        if rc<0: out.append('skip'); continue
        ov=L.pcre2_get_ovector_pointer_8(md)
        out.append(' '.join('%d,%d'%(ov[2*g],ov[2*g+1]) if g<rc and ov[2*g]<10**9 else '-1,-1' for g in range(cc.value+1)))
    return out
MAIN='''
#include <stdio.h>
#include <string.h>
int main(int c,char**v){for(int a=1;a<c;a++){ptrdiff_t s[RX_NCAPS][2];memset(s,0xff,sizeof s);
int rc=rx_search((const unsigned char*)v[a],strlen(v[a]),0,s);if(rc==0){puts("nomatch");continue;}if(rc<0){puts("skip");continue;}
for(int g=0;g<RX_NCAPS;g++)printf("%s%td,%td",g?" ":"",s[g][0],s[g][1]);puts("");}return 0;}
'''
def pc(p,subs,utf,tag):
    f=S+'/d_%s'%tag
    r=subprocess.run(['timeout','60',W+'/build/pcrec','-p','rx','--features','all','-o',f+'.c']+(['-e','utf8'] if utf else [])+['--pattern',p],capture_output=True,text=True)
    if r.returncode: return ('refuse',r.stderr.strip())
    open(f+'_m.c','w').write('#include "d_%s.c"\n'%tag+MAIN)
    r=subprocess.run(['timeout','120','gcc','-O0','-w','-o',f,f+'_m.c'],capture_output=True,text=True)
    if r.returncode: return ('gcc',r.stderr[:500])
    r=subprocess.run(['timeout','20',f]+subs,capture_output=True,text=True)
    if r.returncode: return ('run',str(r.returncode))
    return ('ok',r.stdout.split('\n')[:len(subs)])
def gen(R,utf):
    ch=['a','b','é' if utf else 'c']
    ng=[0]
    def q():
        lazy=R.choice(['','','?','+'])
        return R.choice(['+','*','{1,}','{2,}','{3,}','{0,}','+','{2}','{1,3}','?','{0,2}'])+lazy
    def atom(d,inlb):
        x=R.random()
        if x<0.30: return R.choice(ch)
        if x<0.36: return '.'
        if x<0.50 and ng[0]: return '\\%d'%R.randint(1,ng[0])
        if x<0.62 and d<2:
            ng[0]+=1; return '('+seq(d+1,inlb)+')'
        if x<0.67 and d<2: return '(?:'+seq(d+1,inlb)+')'
        return R.choice(ch)
    def seq(d,inlb):
        out=''
        for _ in range(R.randint(1,3)):
            a=atom(d,inlb)
            if R.random()<0.3: a+=R.choice(['*','+','?','{1,2}','*?'])
            out+=a
        return out
    def look():
        o=R.choice(['(?=','(?=','(?=','(?!','(?<=','(?<!','(*pla:','(?*','(?<*','(*nlb:','(*plb:'])
        if '<' in o or 'lb:' in o:
            r=R.random()
            if r<0.6:
                ng[0]+=1; g=ng[0]
                body='(?=('+R.choice(ch)+'\\%d*))'%g
            elif r<0.8: body=R.choice(ch)
            else:
                ng[0]+=1; body='('+R.choice(ch)+R.choice(['','?','{1,2}'])+')'
        else:
            x=R.random()
            if x<0.4:
                ng[0]+=1; g=ng[0]; body='('+R.choice(ch)+'\\%d'%g+R.choice(['*','?'])+')'
            elif x<0.55:
                ng[0]+=1; g=ng[0]; body='('+R.choice(ch)+'*?\\%d*'%g+R.choice(ch)+'?)'
            else: body=seq(0,False)
        s=o+body+')'
        w=R.random()
        if w<0.06: s='(?:'+s+')'
        elif w<0.12:
            ng[0]+=1; s='('+s+')'
        return s+q()
    p=R.choice(['^','^',''])
    p+=look()
    if R.random()<0.3: p+=seq(0,False)+look()
    if R.random()<0.8:
        p+= '\\%d'%R.randint(1,ng[0]) if ng[0] and R.random()<0.7 else seq(0,False)
    if R.random()<0.5: p+='$'
    subs=[''.join(R.choice(ch[:3] if R.random()<0.3 else ch[:2]) for _ in range(R.randint(0,7))) for _ in range(6)]+['aaaa','bbbb']
    return p,subs
def one(i):
    R=random.Random(7000+i); utf=i%4==3
    while True:
        p,subs=gen(R,utf)
        want=lib(p,subs,utf)
        if want is None: continue
        got=pc(p,subs,utf,i%64 if False else '%d'%(i%2))
        return (i,p,utf,subs,want,got)
if __name__=='__main__':
    lo,hi=int(sys.argv[1]),int(sys.argv[2]); n=bad=ref=sk=moved=0; refs={}
    for i in range(lo,hi,2):
        i_,p,utf,subs,want,got=one(i)
        n+=1
        if got[0]=='refuse':
            ref+=1; refs.setdefault(got[1][:90],p); continue
        if got[0]!='ok': bad+=1; print('BAD',i,p,utf,got); continue
        for s,w,g in zip(subs,want,got[1]):
            if 'skip' in (w,g): sk+=1; continue
            if w!=g: bad+=1; print('BAD',i,repr(p),'utf' if utf else '',repr(s),'want',w,'got',g,flush=True); break
    print('done n=%d refused=%d skipcells=%d bad=%d'%(n,ref,sk,bad))
    for k,v in refs.items(): print('refusal',k,'|',v)
