"""cells.py: the timing cells of the design's verdict table, with each file's sha256, the byte shares that class the cell, and the ratio by counts (the prediction).
SPAN: tree N against S4. TABLE: tree N, no table against (a) and (b). `L` files: one search per line (fl.c)."""
import sys,hashlib,os,subprocess; X='/var/tmp/pcrec-pcrec/scratch/looklocdes2/'; sys.path.insert(0,X); sys.dont_write_bytecode=True
import tables as T, spanreg as G; from verdict2 import klass,verdict,searched; from corp import CFG
s=G.texts(); F={'english':s['english'],'csource':s['csource'],'apache':s['apache'],'synthlog':s['synthlog'],'keyvalue':s['keyvalue'],'random':s['random'],'randprint':s['randprint']}
for l in 'fr de pl ru he ar th ja ko'.split(): F['cv-'+l]=T.cvdraw(l)[0]
F['emoji']=T.emoji()[0]
u=lambda b:(b*(1<<20))[:(1<<20)//len(b)*len(b)]
F.update({'c-sentence':u(b'the cat sat on the mat and then she ate the bread with some tea later '),'c-q':u(b'q~'),'c-z':u(b'z~'),'c-e':u(b'e~'),'c-e-acute':u('é~'.encode()),'c-nearmiss':u(b'Content-Length: ~'),'c-status':u(b'status=~')})
KIND=lambda t:'random' if t[:4]=='rand' else 'crafted' if t[:2]=='c-' else 'real'
os.makedirs(X+'c',exist_ok=True); [open(X+'c/'+k,'wb').write(v) for k,v in F.items()]
from tabsum import gm
def pop_span(cfg):
    G2=(b'(?:(?<=xw)a|(?<=yw)b)cd',b'(?<=ab|xyz)c'); o=[]
    for l in open(X+'spanreg_%s.tsv'%cfg):
        f=l.rstrip('\n').split('\t')
        if f[2][:4]!='rand' and float(f[5])>.001 and f[1] not in [repr(q) for q in G2]+[q.decode() for q in G2]: o.append(('pop',1.,1.,True,float(f[6])/float(f[5]),1))
    return o
def pop_table(i):
    import glob; return [('pop',1.,1.,True,float(f[i])/float(f[6]),1) for g in glob.glob(X+'tab_cv_*.tsv') for l in open(g,encoding='utf8') for f in [l.rstrip('\n').split('\t')]]
def end(name,c,p):
    v=[x[4] for x in p]; w=gm(v); print('=> %s: population %d cells, geomean %.2f, loses %d; named cells and population: %s; answers equal %s'%(name,len(p),w,sum(x>1.05 for x in v),verdict('x',c+[('pop',1.,.5,False,w,1)]),all(x[5] for x in c)))
share=lambda m,b:100*sum(b.count(bytes([x])) for x in searched(m))/len(b)
def lines(e,f,n):
    d=X+'x/d_'+e.rsplit('/',1)[1]; o=e+'.L'
    if not os.path.exists(o): subprocess.run(['gcc','-O2','-w','-include',d+'/rx.c','-I'+d,'-o',o,X+'fl.c'],check=True)
    return T.cost(o,f,n)
SP=[('byte',r'(?<=status=)failed','english apache keyvalue keyvalue/L c-status'),('byte',r'(?<=user=)\w+','english keyvalue'),('byte','(?<=key=)[a-z]+','csource keyvalue'),('byte','(?<=item )done','english apache'),
 ('byte','(?<=ab)(?i:cdef)','english keyvalue c-sentence'),('byte','(?<=ab)c','english english/L randprint'),('byte',rb'(?<=\xc3\xa9a)bc','random'),('byte',r'(?<=abc)\d','english csource'),
 ('byte',r'((?<=qz)e)\1','english c-e c-q c-z'),('byte',r'(?<=Content-Length: )\d','csource c-nearmiss'),('uflat','(?<=status=)failed','keyvalue cv-de'),('uflat','(?<=é)e','cv-fr cv-ja c-e-acute'),('uflat','(?<=item )done','english apache'),('uflat',r'((?<=qz)e)\1','c-e c-z'),('uflat','(?<=ab)c','randprint')]
TB=[('(?<=é)e','cv-fr cv-de cv-ja c-e c-e-acute'),('café','cv-fr english'),('Straße','cv-de'),('porzuć','cv-pl'),('Москва','cv-ru'),('(?i)москва','cv-ru cv-ja'),('ילדים','cv-he'),('ตลาด','cv-th'),('日本語','cv-ja'),('テレビ','cv-ja'),('🎉','emoji'),('x86_64','english keyvalue'),('second','english'),('error','keyvalue randprint'),('foo[a-z]+bar','english english/L')]
def row(out,name,p,t,a,b):
    f=t.split('/')[0]; B=F[f]; fn=lines if t.endswith('/L') else T.cost; x,y=fn(a[0],X+'c/'+f,len(B)),fn(b[0],X+'c/'+f,len(B)); O,N=share(a[1],B),share(b[1],B); same=searched(a[1])==searched(b[1]); r=y[0]/x[0]
    out.append((KIND(f),O,N,same,r,x[1]==y[1])); print('| %s | `%s` | %s | %.2f | %.2f | %s | %.2f |'%(name,p if isinstance(p,str) else p.decode('latin1'),t,O,N,klass(O,N,same),r))
for cfg in('byte','uflat'):
    c=[]
    for g,p,ts in SP:
        if g==cfg:
            a,b=G.exe(X+'N/build/pcrec',p,cfg),G.exe(X+'S4/build/pcrec',p,cfg)
            for t in ts.split(): row(c,'SPAN '+cfg,p,t,a,b)
    end('SPAN '+cfg,c,pop_span(cfg))
T.P=X+'N/build/pcrec'
for arm in 'ab':
    c=[]
    for p,ts in TB:
        a,b=T.exe(p,'none'),T.exe(p,arm)
        for t in ts.split(): row(c,'TABLE (%s)'%arm,p,t,a,b)
    end('TABLE (%s)'%arm,c,pop_table(7 if arm=='a' else 8))
for k,v in F.items(): print('FILE',k,len(v),hashlib.sha256(v).hexdigest()[:16])
