"""how states, registers, operations grow: families by k, under each identity. a cell is states/registers/widest step; `-` = over 20,000 raw states."""
import os,sys,subprocess
H=os.path.dirname(os.path.abspath(__file__));W=os.path.abspath(H+'/../../../..')
F=[('(.*),(.*).. k groups',lambda k:'^(.*)'+',(.*)'*(k-1)+'$'),('(\\S+)\\s+(\\S+).. k',lambda k:'^'+r'\s+'.join([r'(\S+)']*k)+'$'),('(.*) - (.*).. k (two-letter separators)',lambda k:'^(.*)'+' - (.*)'*(k-1)+'$'),
('(?:(a)|(b)|..)* k arms',lambda k:'^(?:'+'|'.join('(%c)'%(97+i) for i in range(k))+')*$'),('(?:(a+)|(b+)|..)* k arms',lambda k:'^(?:'+'|'.join('(%c+)'%(97+i) for i in range(k))+')*$'),
('(\\w+)? (\\w+)?.. k optional',lambda k:'^'+' ?'.join([r'(\w+)?']*k)+'$'),('((\\w+),){1,k}',lambda k:r'^(?:(\w+),){1,%d}(\w+)$'%k),('(.*)x.{k} (doubles without groups too)',lambda k:'(.*)x(.{%d})'%k)]
for n,f in F:
    print(n)
    for id in('thread','tag','value'):
        o=[]
        for k in(2,4,8,12,16):
            q=subprocess.run([W+'/scripts/watchdog','-s','60','-m','4g','-c','60','-S','taggrow','--','python3',H+'/tagmodel.py','size','',f(k)],capture_output=True,text=True,env=dict(os.environ,IDENT=id,RAWCAP='20000'))
            d=dict(x.split('=') for x in (q.stdout.strip().splitlines() or [''])[-1].split() if '=' in x);o.append('%s/%s/%s'%(d['states'],d['regs'],d['maxops']) if 'states' in d else '-')
        print('  %-7s'%id,*('k=%d %s'%x for x in zip((2,4,8,12,16),o)),sep='  ');sys.stdout.flush()
