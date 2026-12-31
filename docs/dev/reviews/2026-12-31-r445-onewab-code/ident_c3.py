import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/crit-onewab-code/ident')
from cost import run
big=['--max-emit-code-bytes=100000000','--max-emit-bytes=100000000','--warn-emit-bytes=0']
X=['\\x%02x'%b for b in range(0x80,0x100)]
def alts(k): return '(?:'+'|'.join(X[i]+X[(i*7+1)%k] for i in range(k))+')?' if k else ''
for fl,tag in (([],'DEFAULT-LIMITS'),(big,'limits raised')):
    print('==',tag)
    for k in (0,30,120):
        for n in (120,240,480,960,1920):
            run('k=%d n=%d'%(k,n),'^(?:(a{%d})|[^\\n]{%d})(b*)%s-'%(n,n,alts(k)),fl)
