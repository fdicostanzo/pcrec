"""walk loop of each build, read from objdump: jumps per walked byte is measured; here: does the one-jump loop span two 64-byte lines, how many ALU steps; against cycles a byte on `none`."""
import sys,re,subprocess,collections,statistics as st
f=sys.argv[1];LAY=[0,16,32,48]
V={}
for l in open(f):
    x=l.rstrip('\n').split('\t')
    if len(x)<14 or x[3]!='none':continue
    V[x[0],x[1],int(x[2])%4]=tuple(map(float,x[9:13]))
def loop(so):
    t=subprocess.run(['objdump','-d','--no-show-raw-insn',so],capture_output=True,text=True).stdout
    b=re.search(r'<rx__search>:\n(.*?)\n\n',t,re.S)[1].split('\n');I=[]
    for l in b:
        m=re.match(r'\s+([0-9a-f]+):\t(\S+)\s*(.*)',l)
        if m:I.append((int(m[1],16),m[2],m[3]))
    best=None
    for k,(a,op,ar) in enumerate(I):
        if op[0]=='j':
            m=re.match(r'([0-9a-f]+)',ar);T=int(m[1],16)
            if T<a:
                j=[q for q in range(k) if I[q][0]==T]
                if j and any(I[q][1].startswith('movz') for q in range(j[0],k)):
                    e=I[k+1][0] if k+1<len(I) else a+2
                    if best is None or e-T<best[1]-best[0]:best=(T,e,[I[q][1:] for q in range(j[0],k+1)])
    return best
R=collections.defaultdict(list)
for (i,a,z),v in V.items():
    if abs(v[2]-1)>.05:continue
    b=loop(f'{f}.so/{i}.{a}.{LAY[z]}.so')
    if not b or len(b[2])!=round(v[1]):continue
    ops=[o for o,_ in b[2]];alu=sum(not(o.startswith(('mov','j')) or o in('test','cmp') ) for o in ops)+sum(o[0]=='j' for o in ops)
    R[(b[0]//64!=(b[1]-1)//64),alu].append((v[0],i,a))
for k in sorted(R):
    c=sorted(x[0] for x in R[k]);print('spans two lines' if k[0] else 'one line       ','ALU steps',k[1],'n',len(c),'cycles p10 %.2f median %.2f p90 %.2f'%(c[len(c)//10],st.median(c),c[len(c)*9//10]))
