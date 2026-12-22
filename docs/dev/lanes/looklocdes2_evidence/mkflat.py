"""mkflat.py REPO OUTDIR: table (b): (a) with G1's total continuation mass spread evenly over the 64 continuation bytes; its ASCII and lead rows are
(a)'s own. Table (c), an observation only: (b) with each lead byte raised above any two continuation bytes together (a case pair is two).
Integers only. Also re-derives (a) in integers as the control (must equal u8g2s30's 256 rows)."""
import re,sys,os
R,out=sys.argv[1:3]; BIG=10**12; SHARE=30
def rows(p,which=0):
    t=[0]*256; seen=-1
    for l in open(p):
        if re.match(r'    freq',l): seen+=1
        m=re.match(r'        row (..) (\d+)',l)
        if m and seen==which: t[int(m[1],16)]=int(m[2])
    return t
asc=rows(R+'/src/findings/default.rxt')[:128]
A=[];first=None
for l in open(R+'/third_party/ucd-16.0.0/UnicodeData.txt',encoding='utf8'):
    f=l.split(';');cp=int(f[0],16)
    if f[1].endswith(', First>'): first=cp;continue
    r=range(first,cp+1) if f[1].endswith(', Last>') else [cp]; first=None
    A+=[c for c in r if c>=0x80 and f[2] not in('Cs','Co')]
n=[0]*256; follow={}
for c in A:
    b=chr(c).encode(); 
    for x in b: n[x]+=1
    follow.setdefault(b[0],set()).update(b[1:])
def rnd(a,b): return (2*a+b)//(2*b)
ta=sum(asc); base=[rnd(asc[i]*(100-SHARE)*BIG,ta*100) for i in range(128)]
def scale(cnt): return rnd(cnt*SHARE*BIG,100*len(A))
cont=sum(n[0x80:0xc0])
def ta_(): 
    c=n[:]
    for l,s in follow.items(): c[l]=max(c[l],max(n[x] for x in s))
    return base+[scale(x) for x in c[128:]]
flat=rnd(cont*SHARE*BIG,64*100*len(A))
def tb(pair=0):
    t=ta_()
    for b in range(0x80,0xc0): t[b]=flat
    for l in follow: t[l]=max(t[l],pair)
    return t
def write(name,t,desc):
    L=['analysis '+name,'    freq','        question '+desc,'        reader byte-rate (docs/spec/findings.md §4)','        analyzer mkflat.py','        encoding utf8','        serves byte-rate when utf8 via unigram']
    L+=['        row %02x %d'%(b,c) for b,c in enumerate(t) if c]+['        provenance','            source authored','            retrieved 2026-12-21']
    open(out+'/'+name+'.rxt','w').write('\n'.join(L)+'\n')
if __name__=='__main__':
    a=ta_(); ref=rows(R+'/docs/dev/lanes/u8bench_evidence/analyses/u8g2s30.rxt'); print('(a) in integers equals u8g2s30: %d of 256 rows'%sum(x==y for x,y in zip(a,ref)))
    b=tb(); c2=tb(2*flat+-(-3*10**12//10**6)); os.makedirs(out,exist_ok=True)
    write('u8flat',b,'every continuation byte at one rate (G1 total over 64), 30% of characters'); write('u8a',a,'the ruled table'); write('u8pair',c2,'u8flat with lead bytes above any two continuation bytes')
    for nm,t in(('a',a),('b',b),('c',c2)):
        s=sum(t); p=lambda x:1e6*t[x]/s
        print(nm,'sum',s,'non-ascii %.1f%%'%(100*sum(t[128:])/s),'cont min/max ppm %.0f %.0f'%(min(map(p,range(128,192))),max(map(p,range(128,192)))),'leads',sorted({round(p(l)) for l in follow}),'F0 %.0f'%p(0xf0),'C3 %.0f'%p(0xc3))
        c=max(t[128:192]); m=min(t[128:192])
        print('  ascii above the top cont rate:',''.join(chr(i) for i in range(32,127) if t[i]>c),'| between:',''.join(chr(i) for i in range(32,127) if m<=t[i]<=c),'| letters below all:',''.join(chr(i) for i in range(97,123) if t[i]<m))
    print('chars',len(A),'bytes',sum(n),'cont',cont,'flat/char',cont/64/len(A),'raw G1 leads below flat',sum(scale(n[l])<flat for l in follow),'of',len(follow))
