"""Large word lists on the DFA: the default against the same without the anchored machine, then the
default at a limit 1,000 bytes above the smaller one. Which row fits it? argv: COMPILER"""
import subprocess,re
import sys; B=sys.argv[1]  # a compiler built with -DPCREC_HARNESS -DPCREC_CAND_TRACE
def r(b,p,*o):
    x=subprocess.run(['nice',b,'--features','all','-p','rx','--warn-emit-bytes=1',*o,'-o','-','--pattern',p],capture_output=True)
    e=x.stderr.decode('latin-1')
    rows=[l.split('\t')[3].split()[0] for l in e.split('\n') if l.startswith('CANDTRACE\tfallback')]
    m=re.findall(r'artifact: (\d+) bytes of emitted C source \((\d+)',e); w=re.findall(r'^pcrec: (?!warning|note)(.*)',e,re.M)
    s=re.search(r'#define RX_ENGINE +(.*)',x.stdout.decode('latin-1'))
    return x.returncode,m[-1] if m else '',s[1] if s else '',','.join(rows),(w or [''])[-1][:140]
def words(n,k=1): return '|'.join('w%dx%d'%(i,i*7919%1009) for i in range(n))
if __name__=='__main__':
    big=['--max-emit-bytes=99999999','--max-emit-code-bytes=99999999']
    for n in (300,900,2000):
        for tail in ('\\s+$','\\s+','$','[a-z]{1,30}\\s+$'):
            p='(?:%s)'%words(n)+tail
            d=r(B,p,*big,'--engine=dfa'); a=r(B,p,*big,'--engine=dfa','--harness=no-anchored-dfa')
            print(n,tail,'default',d[0],d[1],'noA',a[0],a[1],end=' ')
            if d[1] and a[1] and int(a[1][0])+2000<int(d[1][0]):
                L=int(a[1][0])+1000
                print('| at',L,*r(B,p,'--max-emit-bytes=%d'%L,big[1],'--engine=dfa')[:1],r(B,p,'--max-emit-bytes=%d'%L,big[1],'--engine=dfa')[3:],end='')
            print(flush=True)
