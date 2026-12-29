"""user instructions a match (find-all over the pattern's text), gcc -O2, and compiled size.   instr.py [name ..]
MODE=record: every line its own subject, one search each: instructions a line. MODE=here: as record, but `does it match at the line's start`
(today: _match_caps; tagged: plain's _match, then the finish). MODE=long: matches of 4 and 64 KB, prose and dense separators (LONG below), instructions a byte.
MODE=none: 64 KB of prose (this project's journal, ASCII, `=,/@"` taken
out so that nothing matches): instructions a KB. The answers of every group are compared in every mode."""
import os,sys,subprocess
from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__));W=os.path.abspath(H+'/../../../..');sys.path.insert(0,H)
import tagmodel as M,gen,big
MODE=os.environ.get('MODE','findall');S=os.environ.get('OUT','/var/tmp/pcrec-pcrec/scratch/tagdesign2')+'/i'+MODE
PROSE=bytes(x for x in open(W+'/docs/dev/dev_journal.md','rb').read() if x<128 and x not in b'=,/@"')[:65536]
WORDS=lambda n:b' '.join(bytes(x for x in open(W+'/docs/dev/dev_journal.md','rb').read(400000) if x<128).split())[:n]
def long_rows():
    B={n:(f,p,t) for n,f,p,o,t in big.rows()};C=lambda k:big.COMMA(k).encode();P=lambda k,x,y:(x+y.join(['(.+)']*k)+'$').encode();o=[]
    for z,n in(('4K',4000),('64K',64000)):
        t=WORDS(n);u=t.replace(b'"',b'').replace(b'/',b' ');c=t.replace(b',',b' ')
        L=[('words \\W 4','',P(4,'^',r'\W'),t),('words \\W 12','',P(12,'^',r'\W'),t),('words \\s+ 3','',P(3,'^',r'\s+'),t),('letters 8','',('(.*)'+'[a-z](.*)'*7).encode(),t),
        ('comma-12, only commas','m',C(12),b','*n),('comma-12, prose','m',C(12),c[:n-300]+b','.join([b'x y']*12)),('comma-2, prose','m',C(2),c[:n//2]+b','+c[n//2:]),('comma-8-class, long fields','m',B['comma-8-class'][1],b','.join([c[:n//8]]*8)),
        ('log-dots, long agent','m',B['log-dots'][1],B['log-dots'][2].split(b'"Mozilla')[0]+b'"'+u+b'"'),('nginx-error, long text','m',B['nginx-error'][1],B['nginx-error'][2].split(b'open()')[0]+u+b', client: 10.0.1.2, server: a.example.com'),
        ('kv-loop, long line','m',B['kv-loop'][1],b';'.join([b'stone=river']*(n//12))),('loops-3, long line','m',B['loops-3'][1],b';'.join([b'stone,river,a']*(n//14))),('path-ext, deep','m',B['path-ext'][1],b'/'.join([b'maple']*(n//6))+b'.tar.gz'),
        ('email-loops, long','',B['email-loops'][1],b'.'.join([b'maple']*(n//6))+b'@a.b.com'),('syslog, long text','m',B['syslog'][1],b'Dec  3 11:02:07 host1 river[12]: '+t),('py-trace, long name','',B['py-trace'][1],b'File "'+u+b'", line 12, in f')]
        o+=[(a+' '+z,f,p,'long',x+b'\n') for a,f,p,x in L]
    return o
def run(a,**k):return subprocess.run(a,capture_output=True,**k)
def main():
    print('pattern','matches','today','no-captures','code','table','code/today','code/plain','table/today','bytes a match','size today','size plain','size code','size table','note',sep='\t')
    R=[x for x in(long_rows() if MODE=='long' else big.rows()) if not sys.argv[1:] or x[0] in sys.argv[1:]]
    with Pool(int(os.environ.get('J','8'))) as P:
        for l in P.imap(one,R):print(l);sys.stdout.flush()
def one(x):
    n,f,p,o,t=x;out=[]
    def print(*a,sep=' '):out.append(sep.join(map(str,a)))
    for _ in[0]:
        d=S+'/'+n.replace(' ','_').replace('\\','').replace(',','');os.makedirs(d,exist_ok=True);pp=(b'(?m)' if 'm' in f else b'')+p;m=M.Mach(p,f);obj=[];sz=[]
        for a in('today','plain','code','table'):
            q=run([W+'/build/pcrec','--features','all','-p',a+'_r','-o',f'{d}/{a}_a.c']+([] if a=='today' else ['--no-captures'])+['--pattern',pp])
            if q.returncode:print(n,'emit',q.stderr[:200]);break
            c=f'#include "{a}_a.c"\n'
            if a in('code','table'):c+='#undef PCREC_UNSET\n#define PCREC_UNSET ((ptrdiff_t)-1)\n'+getattr(gen,a)(m)
            c+='extern int NE;\n';c+=f'int {a}_go(const unsigned char*b,size_t n,size_t p,ptrdiff_t(*c)[2]){{int r={a}_r_search(b,n,p,c);'+('if(r==1)tagged_finish(b,n,(size_t)c[0][0],(size_t)c[0][1],c,%s);'%('NE' if m.init2 else '0') if a in('code','table') else '')+'return r;}\n'
            if MODE=='here':
                c=c[:c.index(f'int {a}_go(')]+f'int {a}_go(const unsigned char*b,size_t n,size_t p,ptrdiff_t(*c)[2]){{rx_ctx x={{0}};x.subject=b;x.len=n;x.pos=p;'
                if a=='today':c+=f'ptrdiff_t r={a}_r_match_caps(&x,c);return r<-1?(int)r:r>=0;}}\n'
                else:c+=f'ptrdiff_t r={a}_r_match(&x);if(r<0)return r<-1?(int)r:0;c[0][0]=(ptrdiff_t)p;c[0][1]=(ptrdiff_t)p+r;'+('tagged_finish(b,n,p,p+(size_t)r,c,0);' if a!='plain' else '')+'return 1;}\n'
            open(f'{d}/{a}.c','w').write(c);z=run(['gcc','-O2','-w','-c',f'{d}/{a}.c','-o',f'{d}/{a}.o'])
            if z.returncode:print(n,a,z.stderr.decode()[:400]);break
            obj.append(f'{d}/{a}.o');sz.append(sum(map(int,run(['size',f'{d}/{a}.o']).stdout.split()[6:8])))
        else:
            t=PROSE if MODE=='none' else t;open(d+'/t','wb').write(t);z=run(['gcc','-O2','-w',f'-DNG={m.nc+1}',H+'/idrv.c']+obj+['-o',d+'/x'])
            if z.returncode:print(n,z.stderr.decode()[:300]);continue
            r=run(['timeout','100',d+'/x',d+'/t']+(['r'] if MODE in('record','here') else []),text=True).stdout.split('\n');r=[l.split('\t') for l in r if l]
            u=len([1 for l in t.split(b'\n') if l]) if MODE in('record','here') else 64 if MODE=='none' and r[0][1]=='0' else len(t) if MODE=='long' else 1;v={x[0]:float(x[4])/u for x in r};k=int(r[2][1]);note=' '.join(f'{x[0]}:{x[3]}' for x in r if x[3]!='ok')+(' today gives up rc %s after %s'%(r[0][2],r[0][1]) if int(r[0][2])<0 else '')
            print(n,k,*(('%.1f' if MODE=='long' else '%.0f')%v[a] for a in('today','plain','code','table')),'%.3f'%(v['code']/v['today']),'%.2f'%(v['code']/v['plain']),'%.3f'%(v['table']/v['today']),len(t)//max(k,1),*sz,note,sep='\t')
    return '\n'.join(out)
if __name__=='__main__':main()
