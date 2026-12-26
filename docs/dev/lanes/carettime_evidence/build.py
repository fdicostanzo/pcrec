"""builds and COUNTS the timed population (no timing).   build.py [WORD]      env J (processes, default 4), OUT (default scratch/carettime/b)
A row = one pattern in one encoding (pop.py). Three artifacts, gcc -O2: `ta` today (build/pcrec), `tb` the same under another name, `nw` (build/pcrec-harness --harness=one-pass-caret).
OUT/KEY/{x,t/*}; OUT.rows.tsv one line a row; OUT.cells.tsv one line a cell: key grp enc text bytes call kind named matches rc_today rc_new ins_today ins_new state pattern
state: ok | long (a pass over CAP instructions: counted, not timed) | WRONG (the answers differ, or only the new search gives up) | lost (no count in 20 s) | still-moved (a `still` pattern that moved)
A `listed` or `later` pattern gets three more texts, picked by counts at 4 KiB from the words of its own machine (reread_evidence/census.py): `worst` (the page's, as recorded),
`dense` (the most matches a byte), `none` (no match, the largest new over today)."""
import os,sys,random,re,subprocess,hashlib,collections
from multiprocessing import Pool
sys.dont_write_bytecode=True;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../reread_evidence']
import pop,census
S='/var/tmp/pcrec-pcrec/scratch/carettime';OUT=os.environ.get('OUT',S+'/b');W=os.path.abspath(pop.W);CAP=200_000_000
def pc(tool,extra,enc,pat,pre,o):return subprocess.run([W+'/build/'+tool,*extra,'-p',pre,'--features','all','-fno-comments','-e',enc,'-o',o,'--pattern',pat.encode('latin1')],capture_output=True,timeout=100)
def kind(grp,text,call,n,m,end):
    if call=='M':return 'exactly here'
    if grp in('listed','later','still') and text.startswith('ord-'):return 'ordinary'
    if grp=='listed':return 'listed worst'
    if not m:return 'no match'
    z=n if call=='A' else end                                    # one search: the text it had to cover
    return 'one match' if z>200*m else 'long matches' if z>=40*m else 'short matches'
def one(r):
    enc,p=r['enc'],r['pat'];key=hashlib.sha256((r['grp']+'|'+enc+'|').encode()+p.encode('latin1')).hexdigest()[:10];d=OUT+'/'+key;os.makedirs(d+'/t',exist_ok=True);show=p.encode('latin1').decode('latin1').encode('unicode_escape').decode()
    row=dict(key=key,grp=r['grp'],enc=enc,moved='',scan='',size='',why='',pat=show)
    try:
        for pre,tool,ex in(('ta','pcrec',()),('tb','pcrec',()),('nw','pcrec-harness',('--harness=one-pass-caret',))):
            q=pc(tool,ex,enc,p,pre,f'{d}/{pre}.c')
            if q.returncode:row['why']='refused '+pre+' '+q.stderr.decode('latin1')[:100].replace('\n',' ');return row,[]
            z=subprocess.run(['gcc','-O2','-w','-c',f'{d}/{pre}.c','-o',f'{d}/{pre}.o'],capture_output=True,text=True,timeout=300)
            if z.returncode:row['why']='gcc '+z.stderr[:100].replace('\n',' ');return row,[]
        a,b=(open(f'{d}/{x}.c',encoding='latin1').read() for x in('ta','nw'));norm=lambda c,x:re.sub(r'\b%s(?=_|\b)'%x,'rx',c).replace(x.upper()+'_','RX_').replace(x+'.h','rx.h')
        row['moved']=str(int(norm(a,'ta')!=norm(b,'nw')));st=lambda c,x:(re.search(r'#define %s_DFA_SCAN "([^"]*)"'%x,c) or [0,'-'])[1];row['scan']=st(a,'TA')+'>'+st(b,'NW')
        row['size']=' '.join(str(sum(map(int,subprocess.run(['size',f'{d}/{x}.o'],capture_output=True,text=True).stdout.splitlines()[1].split()[:2]))) for x in('ta','nw'))
        z=subprocess.run(['gcc','-O2','-w','-I',d,H+'/drv.c',d+'/ta.o',d+'/tb.o',d+'/nw.o','-o',d+'/x'],capture_output=True,text=True)
        if z.returncode:row['why']='link '+z.stderr[:200].replace('\n',' ');return row,[]
        texts=list(r['texts']);valid=lambda b:enc!='utf8' or not _bad(b)
        def ask(jobs,t):
            q=subprocess.Popen([d+'/x','count'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
            try:o,_=q.communicate(''.join(f'{c} {f}\n' for c,f in jobs),timeout=t)
            except subprocess.TimeoutExpired:q.kill();o,_=q.communicate()
            return [l.split('\t') for l in o.splitlines()]
        if r['probe']:
            cs=[]
            for x in('ta','nw'):cs.append(norm(open(f'{d}/{x}.c',encoding='latin1').read(),x))
            ts={t[1:] for c in cs for t in census.texts(p,c,random.Random(p))[0]};ts|={(u,b'') for u,s in ts}|{(u[:2]+b' ',s) for u,s in ts};ts=sorted(t for t in ts if t[0]);jobs=[];by={}
            for i,(u,s) in enumerate(ts):
                b=pop.rep(b'',u,s,4096)
                if valid(b):f=f'{d}/t/probe';by[f'{f}{i}']=(u,s);open(f'{f}{i}','wb').write(b);jobs.append(('A',f'{f}{i}'))
            C=[(by[l[1]],int(l[3]),int(l[5]),int(l[8]),int(l[9])) for l in ask(jobs,60) if len(l)==10 and l[7]=='1'];pick=[]
            if r['worst'] and r['worst'][0]:pick.append(('worst',tuple((r['worst']+[b''])[:2])))
            de=[c for c in C if c[1]>1 and c[2]==0];no=[c for c in C if c[1]==0 and c[2]==0 and c[3]<CAP]
            if de:pick.append(('dense',max(de,key=lambda c:(c[1],c[0]))[0]))
            if no:pick.append(('none',max(no,key=lambda c:(round(c[4]/max(1,c[3]),2),c[0]))[0]))
            for f in by:os.unlink(f)
            for nm,(u,s) in pick:texts+=[(nm,n,pop.rep(b'',u,s,n),'AS' if nm=='dense' or r['grp']!='listed' else 'ASM','') for n in pop.K]
        out=[]
        for nm,n,b,calls,named in texts:
            f=f'{d}/t/{nm}.{n}';open(f,'wb').write(b)
            for c in calls:
                if c=='S' and out and out[-1][5]=='A' and out[-1][3]==f'{nm}.{n}' and out[-1][8]==0:continue    # no match: the first search IS the find-all
                l=ask([(c,f)],20)
                if not l or len(l[0])<10:out.append((key,r['grp'],enc,f'{nm}.{n}',len(b),c,'-',named,'','','','','','lost',show));continue
                l=l[0];m,end,ra,rn,same,ia,ib=(int(float(v)) for v in l[3:10]);state='WRONG' if not same and ra==rn or rn<0<=ra else 'long' if max(ia,ib)>CAP and r['grp']!='page' else 'ok'
                out.append((key,r['grp'],enc,f'{nm}.{n}',len(b),c,'gave up' if ra or rn else kind(r['grp'],nm,c,len(b),m,end),named,m,ra,rn,ia,ib,'still-moved' if r['grp']=='still' and row['moved']=='1' else state,show))
        return row,out
    except Exception as e:row['why']=type(e).__name__+' '+str(e)[:150].replace('\n',' ');return row,[]
def _bad(b):
    try:b.decode('utf8');return False
    except UnicodeDecodeError:return True
if __name__=='__main__':
    if '--dry' in sys.argv:print(len(list(pop.rows())),'rows');sys.exit(0)
    R=[r for r in pop.rows() if len(sys.argv)<2 or sys.argv[1] in r['grp']+' '+r['enc']+' '+r['pat']];os.makedirs(OUT,exist_ok=True);n=k=0;st=collections.Counter()
    with open(OUT+'.rows.tsv','w') as f,open(OUT+'.cells.tsv','w') as g,Pool(int(os.environ.get('J','4'))) as pool:
        for row,cells in pool.imap(one,R):
            if not n:f.write('\t'.join(row)+'\n')
            n+=1;f.write('\t'.join(row.values())+'\n');f.flush();g.write(''.join('\t'.join(map(str,c))+'\n' for c in cells));g.flush();k+=len(cells);st.update(c[13] for c in cells);st['no build']+=bool(row['why'])
            print('row',n,row['grp'],row['enc'],'cells',len(cells),row['why'],row['pat'][:60],flush=True)
    print('BUILD COMPLETE rows %d of %d cells %d %s'%(n,len(R),k,dict(st)))
