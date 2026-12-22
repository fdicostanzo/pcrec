"""spanreg.py ENC-CFG: SPAN's cost by regime, find-all instructions, today N against prototype S3, over REAL named files and generated ones.
Patterns: every mover of cen_S3_<cfg>.tsv, and 15 everyday lookbehinds fixed before the run (r275's PERF 9 and verifier 6)."""
import sys,ast,random,statistics as st; X='/var/tmp/pcrec-pcrec/scratch/looklocdes2/'; sys.path.insert(0,X); sys.dont_write_bytecode=True
import tables as T; from corp import comp,CFG
EV=[r'(?<=user=)\w+','(?<=status=)failed','(?<=item )done',r'(?<=id=)\d+','(?<=ab)c','(?<=ab)(?i:cdef)','(?<=nop)st','(?<=key=)[a-z]+',r'(?<=Content-Length: )\d','(?<=level=)error',r'(?<=host=)\w+',r'(?<=price: )\d+',r'(?<=Mr\. )[A-Z]\w+','(?<=Content-Type: )text',r'(?<=\$)\d+']
def texts():
    r=lambda *g:b'\n'.join(open(f,'rb').read() for q in g for f in sorted(T.glob.glob(X+'N/'+q)))[:1<<20]
    q=random.Random(1221); n='alice bob carol dave erin frank grace heidi'.split(); s='ok done failed pending error queued'.split(); h='web1 web2 db1 cache1'.split(); l='info warn error debug'.split()
    kv=''.join('ts=%d level=%s host=%s user=%s id=%d status=%s size=%d\n'%(1700000000+7*i,q.choice(l),q.choice(h),q.choice(n),q.randrange(10**6),q.choice(s),q.randrange(10**5)) for i in range(14000)).encode()[:1<<20]
    return {'english':r('README.md','CONTRIBUTING.md','docs/guide/*.md'),'csource':r('src/gen/emit_dfa.c'),'apache':r('third_party/elastic*/apache_logs.txt'),'synthlog':r('third_party/synth*/synthetic_log_lines.txt'),'keyvalue':kv,'random':q.randbytes(1<<18),'randprint':bytes(q.randrange(32,127) for _ in range(1<<18))}
def exe(pc,p,cfg):
    T.P=pc; T.ARMS['x']=CFG[cfg]; return T.exe(p,'x')
if __name__=='__main__':
    cfg=sys.argv[1]; ts=texts()
    if cfg!='byte':
        for k in('random','randprint'): ts.pop(k)
        ts['russian']=T.draw('ru')[0]; ts['japanese']=T.draw('ja')[0]; EV+=['(?<=é)e','(?<=é)x','(?<=日)本','(?<=в )папке','(?<=в )файле']
    F={}
    for t,b in ts.items(): F[t]=X+'t/s_%s_%s'%(cfg,t); open(F[t],'wb').write(b)
    mv=[]
    for l in open(X+'cen_S3_%s.tsv'%cfg):
        a=l.split('\t')[0]; mv.append(ast.literal_eval(a) if a[:2] in("b'",'b"') else a)
    out=open(X+'spanreg_%s.tsv'%cfg,'w'); bad=0; rows=[]
    for kind,ps in (('mover',mv),('everyday',EV)):
        for p in ps:
            try: a=exe(X+'N/build/pcrec',p,cfg); b=exe(X+'S3/build/pcrec',p,cfg)
            except RuntimeError as e: print('skip',p,e); continue
            if a[2]==b[2] and kind=='everyday': print('everyday, unmoved:',p); continue
            for t,s in ts.items():
                try: x,y=T.cost(a[0],F[t],len(s)),T.cost(b[0],F[t],len(s))
                except RuntimeError as e: print('run',p,t,e); continue
                bad+=x[1]!=y[1]; sh=lambda m:100*s.count(bytes([int(m[0])]))/len(s) if m else -1
                rows.append((kind,p,t,sh(a[1]),sh(b[1]),x[0],y[0],a[1][:1]!=b[1][:1])); print(kind,p,t,'%.3f'%sh(a[1]),'%.3f'%sh(b[1]),'%.4f'%x[0],'%.4f'%y[0],x[1].split()[0],sep='\t',file=out)
    print(cfg,'answers differ',bad)
    for kind in('mover','everyday'):
        for mvd in (True,False):
            for t in ts:
                q=[(y/x,p,o,n,y-x) for k,p,tt,o,n,x,y,m in rows if k==kind and tt==t and m==mvd and x>.001]
                if q: v=[z[0] for z in q]; w=max(q,key=lambda z:z[0]); print('%-8s %-10s %-9s n %2d  gains %2d even %2d loses %2d (of them small %d)  median %.2f  geomean %.2f  worst x%.2f %s (old byte %.2f%%, new %.2f%%)'%(kind,'byte moves' if mvd else 'same byte',t,len(q),sum(z<.95 for z in v),sum(.95<=z<=1.05 for z in v),sum(z>1.05 for z in v),sum(z[0]>1.05 and z[4]<.1 for z in q),st.median(v),st.geometric_mean(v),w[0],w[1],w[2],w[3]))
