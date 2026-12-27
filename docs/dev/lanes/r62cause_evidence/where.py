"""r62cause: per jump of rx_search, entries seen and entries flagged M in the branch stacks after time T0. where.py SCRIPT T0 LABEL"""
import sys,re,collections
seen=collections.Counter();mis=collections.Counter();n=0
for l in open(sys.argv[1]):
    m=re.match(r'\s*([\d.]+):\s*(.*)',l)
    if not m or float(m[1])<float(sys.argv[2]):continue
    n+=1
    for e in m[2].split():
        g=re.match(r'rx_search\+(0x[0-9a-f]+)/\S+?/([MP])/',e)
        if g:seen[g[1]]+=1;mis[g[1]]+=g[2]=='M'
t=sum(mis.values()) or 1
print(f'{sys.argv[3]} | stacks {n} | '+'  '.join(f'+{k} {mis[k]}M/{seen[k]} {100*mis[k]/t:.0f}%' for k in sorted(seen,key=lambda k:int(k,16))))
