"""how states, registers, operations grow: families by k, under each identity. a cell is states (without groups)/registers/widest step; `-` = over 20,000 raw states."""
import os,sys,subprocess
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__));W=os.path.abspath(H+'/../../../..')
OF=['client: ([^,\\n]+)','server: ([^,\\n]*)','request: "([^"\\n]*)"','upstream: "([^"\\n]*)"','host: "([^"\\n]*)"','referrer: "([^"\\n]*)"']
NG=lambda k:r'^(\d{4}/\d\d/\d\d \d\d:\d\d:\d\d) \[(\w+)\] (\d+)#(\d+): (?:\*(\d+) )?(.*?)'+''.join('(?:, %s)?'%x for x in OF[:k])+'$'
F=[('(.*),(.*).. k groups',lambda k:'^(.*)'+',(.*)'*(k-1)+'$'),('(\\S+)\\s+(\\S+).. k',lambda k:'^'+r'\s+'.join([r'(\S+)']*k)+'$'),('(.*) - (.*).. k (two-letter separators)',lambda k:'^(.*)'+' - (.*)'*(k-1)+'$'),
('(?:(a)|(b)|..)* k arms',lambda k:'^(?:'+'|'.join('(%c)'%(97+i) for i in range(k))+')*$'),('(?:(a+)|(b+)|..)* k arms',lambda k:'^(?:'+'|'.join('(%c+)'%(97+i) for i in range(k))+')*$'),
('(\\w+)? (\\w+)?.. k optional',lambda k:'^'+' ?'.join([r'(\w+)?']*k)+'$'),('((\\w+),){1,k}',lambda k:r'^(?:(\w+),){1,%d}(\w+)$'%k),('nginx error line, k optional parts (real order)',lambda k:NG(k) if k<=6 else None),('(.*)x.{k} (doubles without groups too)',lambda k:'(.*)x(.{%d})'%k)]
for n,f in F:
    print(n)
    for id in('thread','tag','value'):
        K=(0,2,4,5,6) if n[0]=='n' else(2,4,8,12,16)
        def cell(k):
            q=subprocess.run([W+'/scripts/watchdog','-s','60','-m','4g','-c','60','-S','taggrow','--','python3',H+'/tagmodel.py','size','m' if n[0]=='n' else '',f(k)],capture_output=True,text=True,env=dict(os.environ,IDENT=id,RAWCAP='20000',NORETRY='1'))
            d=dict(x.split('=') for x in (q.stdout.strip().splitlines() or [''])[-1].split() if '=' in x);return '%s%s/%s/%s'%(d['states'],'(%s)'%d['plain_states'] if 'plain_states' in d else '',d['regs'],d['maxops']) if 'states' in d else '-'
        with ThreadPoolExecutor(5) as P:o=list(P.map(cell,K))
        print('  %-7s'%id,*('k=%d %s'%x for x in zip(K,o)),sep='  ');sys.stdout.flush()
