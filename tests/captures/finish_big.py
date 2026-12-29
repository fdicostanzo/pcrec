"""tests/captures/finish_big.py -- [ENG-TDFA] a copy of docs/dev/lanes/tagdesign_evidence/big.py (the frozen original), so that the
suite does not read a lane's evidence.
the LARGE patterns (many moving groups) and their texts. rows(): (name, flags, pattern, origin, text bytes).
origin: look = main's first look; bench = pcrec-bench, verbatim; rfc / semver / regular use = written outside this project, as published; own = this lane's."""
import random
W8='alpha beta gamma delta order paid late north south river stone maple'.split()
def _r(k):return random.Random('tagdesign '+k)
def log(n=200):
    r=_r('log');o=[]
    for i in range(n):o.append('10.%d.%d.%d - bob [28/Dec/2026:23:%02d:%02d -0500] "GET /a/b%d/index.html?x=%d HTTP/1.1" %d %d "http://%s.example.com/p%d" "Mozilla/5.0 (X11; Linux) Gecko/%d"'%(r.randrange(256),r.randrange(256),r.randrange(256),i//60%60,i%60,i,r.randrange(99),r.choice([200,304,404]),r.randrange(99999),r.choice(W8),i,r.randrange(10**6)))
    return '\n'.join(o)+'\n'
def csv(k=12,n=200,q=False):
    r=_r('csv%d%d'%(k,q));L=[]
    for i in range(n):L.append(','.join(('"%s, %s"'%(r.choice(W8),r.choice(W8)) if q and r.random()<.4 else 'field%d value %d'%(j,r.randrange(1000)) if r.random()<.9 else '') for j in range(k)))
    return '\n'.join(L)+'\n'
def lines(k,f,n=200):
    r=_r(k);return '\n'.join(f(r,i) for i in range(n))+'\n'
w=lambda r:r.choice(W8)
COMMA=lambda k:r'^(.*)'+r',(.*)'*(k-1)+'$'
SEM=r'^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$'
IP=r'(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)'
def iso(r,i):
    s=' '*r.randrange(2)+r.choice(['2026-%02d-%02d'%(r.randrange(1,13),r.randrange(1,29)),'2026-W%02d-%d'%(r.randrange(1,53),r.randrange(1,8)),'2026-%03d'%r.randrange(1,366)])
    if r.random()<.8:
        s+=r.choice('T ')+'%02d'%r.randrange(24)+r.choice(['',':15',':15:27',':15:27.123'])
        s+=r.choice(['','Z',' Z','+05:30','-0800'])
    return s
def ng(r,i):
    s='2026/12/%02d 11:%02d:%02d [error] %d#%d: '%(i%28+1,i%60,i*7%60,r.randrange(9999),r.randrange(99))
    s+=('*%d '%r.randrange(10**6) if r.random()<.8 else '')+'open() "/srv/www/%s/%s.html" failed (2: No such file or directory)'%(w(r),w(r))
    if r.random()<.9:s+=', client: 10.0.%d.%d'%(r.randrange(256),r.randrange(256))
    if r.random()<.8:s+=', server: %s.example.com'%w(r)
    if r.random()<.8:s+=', request: "GET /%s/%s.html HTTP/1.1"'%(w(r),w(r))
    if r.random()<.6:s+=', host: "www.example.com"'
    return s
def rows():
    L=log();C=csv()
    R=[
    ('kv','',r'(\w+)=(\d+)','look',' '.join('key%d=%d'%(i,i*37%1000) for i in range(300))),
    ('log-class','m',r'^(\S+) (\S+) (\S+) \[([^\]]+)\] "(\S+) (\S+) ([^"]*)" (\d+) (\d+) "([^"]*)" "([^"]*)"$','look',L),
    ('log-dots','m',r'^(.*) - (.*) \[(.*)\] "(.*) (.*) (.*)" (\d+) (\d+) "(.*)" "(.*)"$','look',L),
    ('comma-2','m',COMMA(2),'own',C),('comma-4','m',COMMA(4),'own',C),('comma-8','m',COMMA(8),'look',C),('comma-12','m',COMMA(12),'own',C),
    ('nested-ab','',r'(?:(a+)+b|(a+)c)','look',('a'*12+'c ')*60),
    ('comma-8-lazy','m',r'^(.*?)'+r',(.*?)'*7+'$','own',csv(8)),
    ('comma-8-class','m',r'^([^,]*)'+r',([^,]*)'*7+'$','own',csv(8)),
    ('csv-quoted','m',r'^(?:"([^"]*)"|([^,"]*)),(?:"([^"]*)"|([^,"]*)),(?:"([^"]*)"|([^,"]*)),(?:"([^"]*)"|([^,"]*))$','own',csv(4,q=True)),
    ('uri-rfc3986','m',r'^(([^:/?#\n]+):)?(//([^/?#\n]*))?([^?#\n]*)(\?([^#\n]*))?(#(.*))?$','rfc',lines('uri',lambda r,i:r.choice(['http://','ftp://','','mailto:'])+w(r)+'.example.com/'+w(r)+'/'+w(r)+r.choice(['','?a=1&b=%d'%i])+r.choice(['','#'+w(r)]))),
    ('semver','m',SEM,'semver',lines('sem',lambda r,i:'%d.%d.%d'%(r.randrange(30),r.randrange(30),r.randrange(30))+r.choice(['','-alpha.1','-rc.%d.x7'%i,'-0.3.7'])+r.choice(['','+build.%d'%i]))),
    ('ls-long','m',r'^([-dlbcps])([rwxsStT-]{9})\s+(\d+)\s+(\S+)\s+(\S+)\s+(\d+)\s+(\w+\s+\d+\s+[\d:]+)\s+(.*)$','regular use',lines('ls',lambda r,i:r.choice('-dl')+'rwxr-xr-x  %d %s %s %8d Dec %2d %02d:15 %s %s.txt'%(r.randrange(9),w(r),w(r),r.randrange(10**7),r.randrange(1,29),r.randrange(24),w(r),w(r)))),
    ('syslog','m',r'^(\w{3}\s+\d+\s+\d\d:\d\d:\d\d)\s+(\S+)\s+([^:\[\s]+)(?:\[(\d+)\])?:\s*(.*)$','regular use',lines('sys',lambda r,i:'Dec %2d 11:%02d:07 host%d %s%s: %s %s: %s=%d'%(i%28+1,i%60,r.randrange(9),w(r),r.choice(['','[%d]'%r.randrange(9999)]),w(r),w(r),w(r),i))),
    ('nginx-error','m',r'^(\d{4}/\d\d/\d\d \d\d:\d\d:\d\d) \[(\w+)\] (\d+)#(\d+): (?:\*(\d+) )?(.*?)(?:, client: ([^,\n]+))?(?:, server: ([^,\n]*))?(?:, request: "([^"\n]*)")?(?:, host: "([^"\n]*)")?$','regular use',lines('ng',ng)),
    ('kv-quoted','',r'''(\w+)=(?:"([^"]*)"|'([^']*)'|(\S+))''','own',lines('kvq',lambda r,i:' '.join(w(r)+'='+r.choice(['"%s %s"'%(w(r),w(r)),"'%s'"%w(r),str(i)]) for _ in range(6)))),
    ('kv-loop','m',r'^(?:(\w+)=(\w*);?)+$','own',lines('kvl',lambda r,i:';'.join(w(r)+'='+r.choice([w(r),'']) for _ in range(r.randrange(1,8))))),
    ('path-ext','m',r'^(.*)/(.*)/(.*)\.(.*)$','own',lines('path',lambda r,i:'/'.join(w(r) for _ in range(r.randrange(3,8)))+'.tar.gz')),
    ('email-loops','',r'((\w+)[.+-])*(\w+)@((\w+)\.)+(\w+)','own',lines('em',lambda r,i:'%s.%s-%d@%s.%s.com, '%(w(r),w(r),i,w(r),w(r)))),
    ('loops-3','m',r'^(((\w+),?)+;?)+$','own',lines('l3',lambda r,i:';'.join(','.join(w(r) for _ in range(r.randrange(1,5))) for _ in range(3)))),
    ('py-trace','',r'File "(.*)", line (\d+), in (.*)','regular use',lines('py',lambda r,i:'  File "/usr/lib/%s/%s.py", line %d, in %s'%(w(r),w(r),i,w(r)))),
    ('iso8601-moment','m',r'^\s*((?:[+-]\d{6}|\d{4})-(?:\d\d-\d\d|W\d\d-\d|W\d\d|\d\d\d|\d\d))(?:(T| )(\d\d(?::\d\d(?::\d\d(?:[.,]\d+)?)?)?)([+-]\d\d(?::?\d\d)?|\s*Z)?)?$','bench',lines('iso',iso)),
    ('ipv4-owasp','m','^'+r'\.'.join([IP]*4)+'$','bench',lines('ip',lambda r,i:'.'.join(str(r.randrange(256)) for _ in range(4)))),
    ('userpass','',(r'''(?:username|USERNAME|user|USER)[ \t]*=[ \t]*["']([a-zA-Z0-9.@_\-+]{3,30})["']\s*[,;]?\s*(?:\s*(?:\#|//)[^\n\r]*[\n\r])*(?:password|pass|PASSWORD|PASS)[ \t]*=[ \t]*["']([^"']{5,30})["']'''),'bench',lines('up',lambda r,i:'username = "%s.%s", %spassword = "%s%d-secret"'%(w(r),w(r),r.choice(['','// note\n']),w(r),i))),
    ('log-dots-lazy','m',r'^(.*?) - (.*?) \[(.*?)\] "(.*?) (.*?) (.*?)" (\d+) (\d+) "(.*?)" "(.*?)"$','own',L),
    ('words-16','m','^'+r'\s+'.join([r'(\S+)']*16)+'$','own',lines('w16',lambda r,i:' '.join(w(r) for _ in range(16)))),
    ('dots-any-8','m',r'(.*)a(.*)b(.*)c(.*)d(.*)e(.*)f(.*)g(.*)h','own',lines('da',lambda r,i:'xx'.join('abcdefgh')+' '+w(r))),
    ]
    return [(n,f,p.encode(),o,t.encode()) for n,f,p,o,t in R]
if __name__=='__main__':
    for n,f,p,o,t in rows():print(n,f or '-',o,len(t),p.decode(),sep='\t')
