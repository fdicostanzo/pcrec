"""r412 F13, F18, F19: the text of large finishes and what gcc -O2 pays for them (user instructions), beside today's artifact and the one without groups.   cost.py"""
import os,sys,subprocess,re
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);sys.setrecursionlimit(20000);import tagmodel as M,gen,grow_pat as G
W=os.path.abspath(H+'/../../../..');S=os.environ.get('OUT','/var/tmp/pcrec-pcrec/scratch/tagdesign2')+'/cost';os.makedirs(S,exist_ok=True)
def gcc(f):
    q=subprocess.run(['perf','stat','-x,','-e','instructions:u','gcc','-O2','-w','-c',f,'-o',f[:-2]+'.o'],capture_output=True,text=True);m=re.search(r'(\d+),,instructions',q.stderr);z=subprocess.run(['size',f[:-2]+'.o'],capture_output=True,text=True).stdout.split();return '%.1f G'%(int(m[1])/1e9)if m else '?',sum(map(int,z[6:8])) if len(z)>7 else '?'
def art(n,p,x):
    f=f'{S}/{n}.c';q=subprocess.run([W+'/build/pcrec','--features','all','-p','rx','-o',f]+x+['--pattern',p],capture_output=True,text=True)
    return 'refused: '+q.stderr.strip().splitlines()[0][-110:] if q.returncode else '%d bytes of C, gcc %s, %d bytes compiled'%((os.path.getsize(f),)+gcc(f))
A=lambda k:'(.*)'+''.join('%c(.*)'%(97+i%26) for i in range(k-1))
for i,(n,p) in enumerate([('nginx, %d optional parts'%k,G.NG(k)) for k in(0,2,4,5,6)]+[('(?:(\\w+)[,;]?){1,34}',r'^(?:(\w+)[,;]?){1,34}$'),('(.*)a(.*)b.. 24 groups',A(24))]):
    ml=['m'] if n[0]=='n' else [];pp='(?m)'+p if ml else p
    m=M.Mach(p.encode(),''.join(ml),False);f=m.facts();c=gen.code(m);g=f'{S}/f{i}.c';open(g,'w').write('#include <stddef.h>\n#define PCREC_UNSET ((ptrdiff_t)-1)\n'+c+'\nvoid out(const unsigned char*b,size_t n,size_t S,size_t E,ptrdiff_t(*c)[2],int ne){tagged_finish(b,n,S,E,c,ne);}\n');x=gcc(g)
    print(n,'finish: %s states, %s registers, %d bytes of C, gcc %s, %s bytes compiled'%(f['states'],f['regs'],len(c),*x),'today: '+art('t%d'%i,pp,[]),'no captures: '+art('n%d'%i,pp,['--no-captures']),'no captures, --engine=dfa: '+art('d%d'%i,pp,['--no-captures','--engine=dfa']),sep='\t');sys.stdout.flush()
