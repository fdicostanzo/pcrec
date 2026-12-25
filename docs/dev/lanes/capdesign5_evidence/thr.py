import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/crit-u4d')
import mh,re
W=['--warn-emit-bytes=1']
def code(e): m=re.search(r'\((\d+) of code',e); return int(m[1]) if m else None
k=lambda c:' '.join(re.findall(r'#define RX_UNROLL_K(?:_WHY)? (\S+)',c))
def show(p,ex=[]):
    ra,ea,a=mh.comp(p,False,W+ex,mh.S+'/mh/c'); rb,eb,b=mh.comp(p,True,W+ex,mh.S+'/mh/d')
    return code(ea),k(a),code(eb),k(b),ea[:0]
for pad in range(0,60,3):
    p='(a)(?:foo(?:bar|baz|qu+x)*%s[0-9]{3,9}){10,60}z'%('k?'*0+'(?:m|no)'*(pad//3))
    r=show(p); print(pad,r,flush=True)
    if r[1]!=r[3]: print('DIFF',p); break
    if r[0] and r[1].startswith('1 ') : break
