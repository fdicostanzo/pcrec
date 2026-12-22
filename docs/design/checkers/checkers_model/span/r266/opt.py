import sys,os
sys.path.insert(0,sys.argv[1]); os.environ.setdefault('ANDSPIKE_PCRE2','libpcre2-8.so.0')
import p2cb as p, re
def run(host,op,s,opt,extra=0):
    c=p.Code('('+host+')(?C1)',opt|extra); b=s.encode()
    def cb(k):
        ov=k.offset_vector; return 0 if re.fullmatch(op,s[ov[2]:ov[3]]) else 1
    rc,ov=c.match(b,0,0,cb); return ov[0] if rc>0 else None
for host,op,s in [('.*','b.*','ab'),('a+','a','baab'),('.*?','b','ab'),(r'\d+','7','127'),('.*','b','aab')]:
    print(host,op,s,'NO_OPT',run(host,op,s,p.NO_OPT),'default',run(host,op,s,0),'default+DOTALL',run(host,op,s,0,0x20))
