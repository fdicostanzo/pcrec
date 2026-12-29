"""the same check as lab.py on the EMITTED C (gcc -O1, the code form and the table form), a process a pattern.   verify.py POPULATION [SEED N]   env J, PLANT, OUT"""
import os,sys,struct,subprocess,hashlib
from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import tagmodel as M,gen,pops,lab
from gen import tdfa
S=os.environ.get('OUT','/var/tmp/pcrec-pcrec/scratch/tagdesign2')+'/v'
PRE='#include <stddef.h>\n#include <string.h>\n#define PCREC_UNSET ((ptrdiff_t)-1)\n'
def one(a):
    name,flags,pat,utf,subs=a;d='%s/%s'%(S,hashlib.sha256(repr((name,flags,pat,utf,M.PLANT)).encode()).hexdigest()[:12]);os.makedirs(d,exist_ok=True);ct=None
    try:
        m=M.Mach(pat,flags,utf);cc=gen.code(m)
        try:ct=gen.table(m)
        except M.No:pass
    except (M.No,tdfa.Unsupported,tdfa.TooBig,RecursionError) as e:return name,pat,'SKIP %s %s'%(type(e).__name__,e),None
    fs=[]
    for n,t in(('code',cc),('table',ct)):
        if t:open(f'{d}/{n}.c','w').write(PRE+t+f'void fin_{n}(const unsigned char*b,size_t n,size_t S,size_t E,ptrdiff_t(*c)[2],int ne){{tagged_finish(b,n,S,E,c,ne);}}\n');fs.append(f'{d}/{n}.c')
    z=subprocess.run(['gcc','-O1','-w',f'-DNG={m.nc+1}']+(['-DHAVE_TABLE'] if ct else [])+fs+[H+'/vdrv.c','-lpcre2-8','-o',d+'/v'],capture_output=True,text=True)
    if z.returncode:return name,pat,'GCC '+z.stderr[:300],m.facts()
    open(d+'/p','wb').write(pat);open(d+'/s','wb').write(b''.join(struct.pack('I',len(x))+x for x in subs))
    try:z=subprocess.run([d+'/v',str(lab.opts(flags,utf)),d+'/p',d+'/s'],capture_output=True,timeout=300)
    except subprocess.TimeoutExpired:return name,pat,'TIMEOUT',m.facts()
    return name,pat,z.stdout.decode('latin-1').strip() or 'rc %d'%z.returncode,m.facts()
if __name__=='__main__':
    k=sys.argv[1];sd,N=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else(1,1500);n=skip=ref=tab=0;bad=[];tot=[0]*4
    with Pool(int(os.environ.get('J','8'))) as P:
        for name,pat,res,fx in P.imap(one,pops.get(k,sd,N)):
            n+=1;l=res.splitlines()[-1];q=l.split()
            if fx is None:skip+=1
            elif l.startswith('refused'):ref+=1
            elif q[0]!='subjects' or any(int(q[i+1]) for i,x in enumerate(q) if x.endswith('-bad')):bad.append((name,pat.decode('utf8','replace'),res.replace('\n',' | ')[:300]))
            else:tab+='table-bad' in q;tot=[a+int(b) for a,b in zip(tot,q[1:8:2])]
    for b in bad[:6]:print('WRONG',*b,sep='\t')
    print('emitted C, %s%s: patterns %d (left out %d, refused by libpcre2 %d), with the table form too %d, with a wrong answer %d | clean ones: subjects %d matches %d retries %d groups set %d'%(k,'' if len(sys.argv)<4 else ' seed %d'%sd,n,skip,ref,tab,len(bad),*tot));sys.exit(bool(bad))
