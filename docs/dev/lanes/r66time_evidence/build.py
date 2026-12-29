"""builds, checks and COUNTS (no timing).   build.py [KEY..]     OUT (default scratch/r66time/b)
arms, one compiler, gcc -O2: `ta` before (--memfn=no-pf-own-byte), `tb` the same under another name (the null arm), `zw` after (default),
`e` = after with the look marked unlikely (__builtin_expect .. 0): the follow-up's one change. Links per caretwhy_evidence/null2.py: the same objects L times, a pad before each arm,
the driver's and the linker's order of the arms turning through their six orders.
OUT/cells.tsv: key grp enc text bytes call matches tests true ins_before ins_after state pattern      state: ok | long | gave up | WRONG
tests, true: how often the changed line runs in one pass, and how often its look finds the byte (a counting copy of `after`)."""
import os,random,re,subprocess,sys
sys.dont_write_bytecode=True;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import pop
S='/var/tmp/pcrec-pcrec/scratch/r66time';OUT=os.environ.get('OUT',S+'/b');W=pop.W;L=48;LE=24;CAP=100_000_000;NEED=12;OFTEN=1000
PERM=((0,1,2),(1,2,0),(2,0,1),(1,0,2),(0,2,1),(2,1,0));T=('ta','tb','zw')
LINE=re.compile(r'^(\s*const void \*q = )((?:start < subject_length && )?subject\[\w+\] == \d+)( \? subject \+ \w+ : )(memchr\(.*\);)$')
def sh(*a,**k):
    z=subprocess.run(a,capture_output=True,text=True,**k)
    if z.returncode:raise SystemExit('FAILED %s\n%s'%(' '.join(a)[:300],z.stderr[:600]))
    return z.stdout
def emit(r,pre,deny,d):
    c=[W+'/build/'+('pcrec-harness' if r['harness'] else 'pcrec')]+['--harness=one-pass-caret']*r['harness']+['--memfn=no-pf-own-byte']*deny
    z=subprocess.run(c+['-p',pre,'--features','all','-fno-comments','-e',r['enc'],'-o',f'{d}/{pre}.c','--pattern',r['pat'].encode('latin1')],capture_output=True)
    return None if z.returncode else open(f'{d}/{pre}.c',encoding='latin1').read()
norm=lambda c,x:re.sub(r'\b%s(?=_|\b)'%x,'rx',c).replace(x.upper()+'_','RX_').replace(x+'.h','rx.h')
def premise(a,z):
    """before and after differ in the own-byte look only; the number of changed lines, or None"""
    a,z=a.split('\n'),z.split('\n');k=0
    if len(a)!=len(z):return None
    for x,y in zip(a,z):
        if x==y:continue
        m=LINE.match(y)
        if not m or m[1]+m[4]!=x:return None
        k+=1
    return k or None
DRV=open(H+'/../carettime_evidence/drv.c').read()
def patch(s,a,b):assert s.count(a)==1,(s.count(a),a);return s.replace(a,b)
DRV=patch(DRV,"    if (call == 'M') {","    if (call == 'P') { for (size_t o = 0; o + 48 <= n; o += 48) { int g = T[j].f(s + o, 48, 0, c); if (g < 0) { r.rc = g; break; } r.m += g > 0; for (int k = 0; g > 0 && k < 2; k++) r.h = (r.h ^ (unsigned long)c[0][k]) * 1099511628211ul; r.h = (r.h ^ (unsigned long)g) * 1099511628211ul; } return r; }\n    if (call == 'M') {")
CNT=patch(DRV,'static unsigned char *s; static size_t n;','static unsigned char *s; static size_t n; long r66_n, r66_t;')
CNT=patch(CNT,'R r[3]; double o[4]; for','R r[3]; double o[4]; r66_n = r66_t = 0; for');CNT=patch(CNT,'%.0f\\t%.0f\\n", call','%.0f\\t%.0f\\t%ld\\t%ld\\n", call');CNT=patch(CNT,'i[0], i[2]);','i[0], i[2], r66_n, r66_t);')
ARMS=['{ "today", ta_search, ta_match }','{ "twin", tb_search, tb_match }','{ "new", zw_search, zw_match }']
def one(r):
    k=r['key'];d=f'{OUT}/{k}';os.makedirs(d+'/t',exist_ok=True);src={}
    for pre,deny in(('ta',1),('tb',1),('zw',0)):
        src[pre]=emit(r,pre,deny,d)
        if src[pre] is None:return 'refused',[]
    n=premise(norm(src['ta'],'ta'),norm(src['zw'],'zw'))
    if n is None or norm(src['ta'],'ta')!=norm(src['tb'],'tb'):return 'PREMISE',[]
    Z=src['zw'].split('\n');e='\n'.join(LINE.sub(r'\1__builtin_expect(\2, 0)\3\4',l) for l in Z);inc='#include "zw.h"\n';assert inc in src['zw']
    c='\n'.join(LINE.sub(r'\1(r66_n++, r66_t += (\2), \2\3\4',l) if LINE.match(l) else l for l in Z);c=re.sub(r'(r66_n\+\+.*)\);$',r'\1));',c,flags=re.M).replace(inc,inc+'extern long r66_n, r66_t;\n',1)
    c=re.sub(r'\bzw(?=_|\b)','tb',c).replace('ZW_','TB_');open(d+'/cnt.c','w',encoding='latin1').write(c);open(d+'/e.c','w',encoding='latin1').write(e)
    for x in('ta','tb','zw','cnt','e'):sh('gcc','-O2','-w','-c',f'{d}/{x}.c','-o',f'{d}/{x}.o')
    open(d+'/cntdrv.c','w').write(CNT);sh('gcc','-O2','-w','-I',d,d+'/cntdrv.c',d+'/ta.o',d+'/cnt.o',d+'/zw.o','-o',d+'/x0');out=[];q=''
    for nm,b in r['texts']:
        open(f'{d}/t/{nm}','wb').write(b);q+=''.join(f'{c} {d}/t/{nm}\n' for c in'AP')
    try:z=subprocess.run([d+'/x0','count'],input=q,capture_output=True,text=True,timeout=60)
    except subprocess.TimeoutExpired:return 'over 60 s',[]
    for l in z.stdout.splitlines():
        c,p,n_,m,_,ra,rn,same,ia,ib,t,tr=l.split('\t');st='ok' if same=='1' and ra==rn=='0' else 'gave up' if same=='1' and ra==rn else 'WRONG'
        out.append([k,r['grp'],r['enc'],os.path.basename(p),n_,c,m,t,tr,ia,ib,'long' if st=='ok' and max(float(ia),float(ib))>CAP else st,r['pat'].encode('unicode_escape').decode()])
    return ('ok' if len(out)==2*len(r['texts']) else 'COUNT rc %d'%z.returncode),out
def link(k):
    d=f'{OUT}/{k}'
    for g,p in enumerate(PERM):
        t=', '.join(ARMS);open(f'{d}/drv.c','w').write(patch(DRV,t,', '.join(ARMS[x] for x in p)));sh('gcc','-O2','-w','-I',d,'-c',d+'/drv.c','-o',f'{d}/drv{g}.o')
    for w,last,N in(('x','zw',L),('e','e',LE)):
        for j in range(N):
            for x in T:open(f'{d}/p{x}.s','w').write('.text\n.p2align 6\n.skip %d, 0x90\n'%(16*((j+j//12)%4)+64*random.Random(f'{k}{j}{x}').randrange(256)))
            sh('gcc',f'{d}/drv{j%6}.o',*[y for q in PERM[(j//2)%6] for y in(f'{d}/p{T[q]}.s',f'{d}/{last if q==2 else T[q]}.o')],'-o',f'{d}/{w}{j+1}')
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);got=0;red=0;cells=[];keys=[]
    for r in pop.rows():
        if sys.argv[1:] and r['key'] not in sys.argv[1:]:continue
        if r['grp']=='ordinary' and got==NEED:break
        why,c=one(r)
        if r['grp']=='ordinary':
            often=any(x[5]=='A' and int(x[7])>=OFTEN for x in c)
            if why in('refused','over 60 s') or why=='ok' and not(often and all(x[11]=='ok' for x in c)):print('passed over',r['key'],why,[x[7] for x in c if x[5]=='A'],[x[11] for x in c],ascii(r['pat'])[:80],flush=True);continue
            got+=1
        bad=why!='ok' or any(x[11]!='ok' for x in c) or any(x[5]=='A' and int(x[7])*200<int(x[4]) for x in c if r['grp']!='ordinary');red+=bad;print('row',r['key'],r['grp'],why,'cells',len(c),ascii(r['pat'])[:80],flush=True)
        if why=='ok':cells+=c;keys.append(r['key']);'NOLINK' in os.environ or link(r['key'])
    open(OUT+'/cells.tsv','w',encoding='latin1').write(''.join('\t'.join(x)+'\n' for x in cells))
    print('BUILD COMPLETE programs %d cells %d red %d'%(len(keys),len(cells),red));sys.exit(bool(red))
