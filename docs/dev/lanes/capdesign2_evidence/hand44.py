"""r354 critic's own patterns, texts and driver (crit-capdesign-design/loss.py, pdrv.c), run on three artifacts of the
trial compiler: today, move (all on the DFA), split. One line per pattern and cell: instructions.
  TRIAL= SCR= python3 hand44.py [compiler flags] > out.tsv; python3 hand44.py --sum out.tsv"""
import subprocess,sys,os,math,collections
HERE=os.path.dirname(os.path.abspath(__file__)); T=os.environ.get("TRIAL"); R=os.environ.get("SCR")
pr=('The quick brown fox, said she, jumps over 12 lazy dogs at 10:45 near the old mill. ' 'Nobody (not even 3 clerks) had seen "the ledger" in <days>; prices rose from 1999 to 2024. ')*24
PATS=[ # pattern, exact match text, long match text or None, dense text or None
('foo(bar)','foobar',None,'foobar '*500),('(\\d+)','12345','1'*300,'12 345 6 '*400),('^(\\d+)$','12345','1'*300,None),('^(\\w+)$','hello','a'*300,None),
('"([^"]*)"','"abc"','"'+'a'*300+'"','"ab" "c" '*400),('\\[(\\w+)\\]','[abc]','['+'a'*300+']','[ab] [c] '*400),('^([a-z]+):','key: v','k'*300+': v',None),
('(\\d{4})','2024',None,'2024 1999 '*400),('^(.*)$','hello world','a b'*100,None),('^(.+)$','hello world','a b'*100,None),('#(\\w+)','#tag','#'+'a'*300,'#ab #cd '*400),
('(a+)$','aaa','a'*300,None),('([A-Z]\\w+)','Hello','H'+'a'*300,'Hello World '*300),('^\\s*(\\w+)','  hello',None,None),('(\\w+)=','key=v','k'*300+'=v','a=b c=d '*400),
('\\((\\d+)\\)','(42)','('+'4'*300+')','(1) (22) '*400),('^([0-9a-f]{32})$','0123456789abcdef'*2,None,None),('^([A-Za-z0-9_-]{22})$','abcdefghijklmnopqrstuv',None,None),
('(?i)^(content-length):','Content-Length: 5',None,None),('^(\\S+)\\s','GET /x','G'*300+' ',None),('(a)','a',None,'a'*3000),('(.)','a',None,'abc '*800),('(b|c)','b',None,'bc'*1500),
('(\\s+)$','   ',' '*300,None),('^(\\s+)','   ',' '*300,None),('(\\d\\d):(\\d\\d)','10:45',None,'10:45 11:30 '*300),('(\\d{3})-(\\d{4})','555-1234',None,'555-1234 '*400),
('^(\\d{4})-(\\d\\d)-(\\d\\d)$','2024-12-24',None,None),('\\b(\\w{3})\\b','cat',None,'cat dog a '*400),('([^\\n]*)\\n','abc\n','a'*300+'\n','ab\ncd\n\n'*500),
('^(GET|PUT) ','GET /',None,None),('([a-z])([0-9])','a1',None,'a1b2'*800),('^(a)','a',None,None),('^(a)$','a',None,None),('(a)b','ab',None,'ab'*1500),('(\\w)\\b','a',None,'a b '*800),
('(?i)(error)','ERROR',None,'error ok '*400),('([aeiou])[bcdfg][hjklm][aeiou]','abha',None,'abha '*500),('(?:(\\d+))px','12px','1'*300+'px','12px 3px '*400),('^([^,]*),','abc,d','a'*300+',',None),
('^(0x[0-9a-fA-F]+)$','0x1fA','0x'+'a'*300,None),('([a-z]+)@','joe@x','j'*300+'@','joe@x '*500),('<([a-z]+)>','<div>','<'+'d'*300+'>','<b><i> '*400),('(\\.[a-z]+)$','.txt','.'+'t'*300,None),
('^(?:[a-z]+/)+([a-z]*)$','a/b/c','a/'*150+'c',None),('((?:ab)+)','abab','ab'*150,'abab ab '*400),('(\\w+)\\s*$','hello  ','a'*300,None)]
filler='zz-;%'
def rows(p,ex,lo,de):
    o=[('here_match',1,0,ex),('here_miss0',1,0,'\x01'+ex),('here_misslast',1,0,ex[:-1]+'\x01'),('search_exact',0,0,ex),('iter_exact',2,0,ex)]
    if lo: o+=[('here_long',1,0,lo),('search_long',0,0,lo),('here_longmiss',1,0,lo[:-1]+'\x01')]
    o+=[('search_4k_none',0,0,(';%~'*1400)),('search_prose',0,0,pr[:4096]),('iter_prose',2,0,pr[:4096])]
    if de: o+=[('iter_dense',2,0,de)]
    if not p.startswith('^'): o+=[('search_16_1',0,0,(';%~'*6)[:16]+ex),('search_4k_1',0,0,(';%~'*1366)[:4090]+ex)]
    return o
def build(mode,p,extra,tag):
    d=f'{R}/{tag}'; env=dict(os.environ,CAPMODE=mode)
    r=subprocess.run([T,'-p','rx','--features','all','-o',d+'.c','--pattern',p]+extra,capture_output=True,text=True,env=env)
    if r.returncode: return None
    e=open(d+'.c').read()
    subprocess.run(['gcc','-O2','-w','-c',d+'.c','-o',d+'.o'],check=True)
    sz=sum(int(l.split()[1]) for l in subprocess.run(['size','-A',d+'.o'],capture_output=True,text=True).stdout.split('\n') if l.startswith(('.text','.rodata','.data')))
    subprocess.run(['gcc','-O2','-w',f'-DHDR="{d}.h"',f'{HERE}/pdrv.c',d+'.o','-o',d+'.x'],check=True)
    return ('dfa' if '#define RX_ENGINE "dfa"' in e else 'vm'),sz,d+'.x',('1' if '#define RX_VM_FRAMELESS 1' in e else '0')
def go(x,rs):
    inp=''.join(f'{k} {pos} {t.encode("latin1").hex()}\n' for _,k,pos,t in rs)
    return [l.split() for l in subprocess.run([x],input=inp,capture_output=True,text=True).stdout.splitlines()]
def summ(fn):
    G=collections.OrderedDict()
    for l in open(fn):
        f=l.rstrip('\n').split('\t')
        if f[0]!='pattern' and f[6]=='1': G.setdefault(f[1],[]).append((float(f[3])/float(f[2]),float(f[4])/float(f[2]),f[0]))
    for c,v in G.items():
        print('%-15s n%d'%(c,len(v)),' | '.join('%s mean %.2f med %.2f max %.2f worse %d'%(n,math.exp(sum(math.log(x[i]) for x in v)/len(v)),sorted(x[i] for x in v)[len(v)//2],max(x[i] for x in v),sum(x[i]>1.044 for x in v)) for i,n in ((0,'move'),(1,'split'))))
if __name__=='__main__':
    if sys.argv[1:2]==['--sum']: summ(sys.argv[2]); sys.exit()
    extra=sys.argv[1:]; print('pattern\tcell\ttoday\tmove\tsplit\tframeless\tmoves')
    for p,ex,lo,de in PATS:
        A=[build(m,p,extra,m) for m in ('today','move','splitb')]
        if None in A: print('FAIL',p); continue
        mv='1' if A[0][0]=='vm' and A[1][0]=='dfa' else '0'
        print(f'{p}\tsize\t{A[0][1]}\t{A[1][1]}\t{A[2][1]}\t{A[0][3]}\t{mv}')
        rs=rows(p,ex,lo,de); X=[go(a[2],rs) for a in A]
        for (n,*_),x,y,z in zip(rs,*X):
            f='' if (x[1],x[3:])==(y[1],y[3:])==(z[1],z[3:]) else '\tDIFF'
            print(f'{p}\t{n}\t{x[2]}\t{y[2]}\t{z[2]}\t{A[0][3]}\t{mv}{f}')
