"""SPAN's named cells and population through verdict3.py's table, on S; the crafted-text table (reg texts); PAIR's the same"""
import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes5'); sys.dont_write_bytecode=True
from lab5 import *
LD='/home/pcrec/projects/pcrec/worktrees/looklocdes5/docs/dev/lanes/'
exec(open(LD+'looklocdes3_evidence/verdict3.py').read().split("if __name__")[0]); src=open(D+'q5.py').read(); g_={'re':re}; s3=open(LD+'looklocdes3_evidence/pair.py').read(); exec(s3[s3.index('def scanset'):s3.index('def exe')],g_); scanset=g_['scanset']
def share(f,s): d=open(f,'rb').read(); return 100*sum(d.count(bytes([x])) for x in s)/len(d) if s else 100.
F={'english':'a_english','csource':'a_csource','weblog':'a_apache','synthlog':'d_synthlog','json':'json','keyvalue':'s_byte_keyvalue','randprint':'s_byte_randprint'}
def craft(u): f=K+'tmp/cr_'+hashlib.sha256(u).hexdigest()[:12]; open(f,'wb').write(u*(1048576//len(u))); return f
N=[('byte','(?<=status=)failed',['english','weblog','keyvalue','keyvalue/L',b'status=~']),('byte','(?<=key=)[a-z]+',['csource','keyvalue']),('byte','(?<=item )done',['english','weblog']),('byte','(?<=ab)c',['english','english/L','randprint']),('byte','(?<=abc)\\d',['english','csource']),('fpf','(?<=abc)\\d',['english','csource']),
('byte','((?<=qz)e)\\1',['english',b'e~',b'z~']),('byte','(?<=Content-Length: )\\d',['csource',b'Content-Length: ~']),('byte','(?<="kind": ")compile',['json']),('byte','(?<="engine": ")vm',['json']),('byte','(?<=: )true',['json','weblog']),('byte','(?<=key=)on[a-z ]*,',['english','keyvalue',b'key=on ']),('byte','(?<=foo)(?i)bar',['english']),('byte','(?<=(?i:ab))done',['weblog','randprint']),
('byte','(?<=key=)[;#]up',['english','csource','weblog','keyvalue']),('ub','(?<=status=)failed',['keyvalue']),('ub','(?<=item )done',['english','weblog']),('ub','(?<=é)e',['é~'.encode()])]
def cell(kind,c,p,f,drv='fa.c'):
    x,y=cost('PK',c,p,f,drv),cost('SK',c,p,f,drv); a,z=scanset(comp('PK',c,p)[1]),scanset(comp('SK',c,p)[1]); r=rat(y[0],x[0]); return (kind,share(f,a),share(f,z),min(len(a) or 256,3),min(len(z) or 256,3),a==z,r,r,x[1]==y[1])
cells={'byte':[],'ub':[]}
for c,p,L in N:
    for l in L:
        f=craft(l) if isinstance(l,bytes) else T+F[l.split('/')[0]]; q=cell('crafted' if isinstance(l,bytes) else 'random' if l=='randprint' else 'real',c,p,f,'fl.c' if str(l).endswith('/L') else 'fa.c'); cells['ub' if c=='ub' else 'byte'].append(q); print(c,p,l,'%.2f to %.2f'%q[1:3],klass(*q[1:6]),'x%.3f'%q[6],'answers equal',q[8])
M=pickle.load(open(D+'mv.pkl','rb')); s=open(D+'span5cost.py').read(); i=s.index('EV=['); exec(s[i:s.index("M=pickle")])
for c in('byte','ub'):
    with ThreadPool(4) as t: pop=t.map(lambda x:cell('pop',c,*x),[(p,T+f) for p in M[c,'PK','SK']+EV if comp('PK',c,p)[1]!=comp('SK',c,p)[1] for f in F.values()],2)
    if c=='ub': cells['ub']+=[q for q in cells['byte'] if q[0]=='random' or q[0]=='real' and q[1]>=5]
    r=[q[6] for q in pop]; print(c,'population',len(pop),'faster',sum(x<.95 for x in r),'slower',sum(x>1.05 for x in r),'mean x%.3f'%gm(r),'VERDICT',verdict(cells[c]+pop),[ (klass(*q[1:6]),round(q[6],3)) for q in pop if q[6]>1.05 and klass(*q[1:6]) in('rarer','old-dense','same')])
