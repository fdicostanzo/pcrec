import json,sys,subprocess,os,re,random,tempfile,ctypes as C
sys.argv=['x','b','n','a','b','o']; 
src=open('/var/tmp/pcrec-pcrec/scratch/needbyte/price.py').read().split("a={(r['enc']")[0].replace("base,new,A,B,out=sys.argv[1:6]","")
exec(src)
S='/var/tmp/pcrec-pcrec/scratch/needbyte'
a={(r['enc'],r['p']):r for r in json.load(open(S+'/base119.json'))}; b={(r['enc'],r['p']):r for r in json.load(open(S+'/r2.json'))}
mv=sorted(k for k in a if a[k]['h']!=b[k]['h'])
DR='''#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include ART
int main(int c,char**v){FILE*f=fopen(v[1],"rb");unsigned n;while(fread(&n,4,1,f)==1){unsigned char*s=malloc(n?n:1);if(n&&fread(s,1,n,f)!=n)return 9;
for(unsigned i=0;i<=n;i++){if(RX_U8&&i<n&&(s[i]&0xC0)==0x80)continue;ptrdiff_t p[RX_NCAPS+1][2];int r=(int)rx_search(s,n,i,p);if(r==1)printf("%td,%td ",p[0][0],p[0][1]);else printf("%d ",r);}
puts("");free(s);}return 0;}'''
open(S+'/dd.c','w').write(DR)
D=tempfile.mkdtemp(dir=S)
def one(ix):
    i,k=ix; enc,ps=k; p=ps.encode('latin1'); u8=enc=='utf8'; rng=random.Random(1000+i); c0=f'{D}/{i}'
    subprocess.run([S+'/pcrec.r2','-p','rx','--features','all','-e',enc,'-o',c0+'.c','--pattern',p],check=True,capture_output=True)
    subprocess.run(['nice','gcc','-O1','-w','-fsanitize=address,undefined','-DRX_U8=%d'%u8,f'-DART="{c0}.c"','-o',c0,S+'/dd.c'],check=True,capture_output=True)
    c,us=units(p,u8,rng)
    al=[ch.encode('utf8' if u8 else 'latin1') for ch in sorted(set(re.sub(r'\\.|[()\[\]{}?*+|^$.]','',p.decode('utf8' if u8 else 'latin1')))|set('a \nzX1'))]
    sub=[b'']
    for _ in range(220):
        n=rng.randint(1,14); few=rng.sample(al,min(len(al),rng.choice((1,2,2,3,5,9))))
        sub.append(b''.join(rng.choice(few) for _ in range(n)))
    for _ in range(180):
        if us: sub.append(b''.join(rng.choice([rng.choice(us),rng.choice(al)*rng.randint(0,3)]) for _ in range(rng.randint(1,5)))[:60] if not u8 else b''.join(rng.choice([rng.choice(us),rng.choice(al)*rng.randint(0,3)]) for _ in range(rng.randint(1,4))))
    EX=['foo','xfoo','foo\n','ab@x\n','xyzabcd','12xyzabcd','a\u00e9','aa\u00e9','stra\u00dfe','STRASSE','strasse']
    for x in EX+['abbc','@x@x','ab ']:
        for q in ('','%s ','a%s','%s%s',' %s','%s\n','foo %s'): sub.append((q.replace('%s',x)).encode('utf8' if u8 else 'latin1'))
    open(c0+'.t','wb').write(b''.join(len(s).to_bytes(4,'little')+s for s in sub))
    r=subprocess.run([c0,c0+'.t'],capture_output=True,text=True)
    L=r.stdout.splitlines(); bad=[];n=m=0
    if r.returncode or len(L)!=len(sub): return k,'RUN %s %s'%(r.returncode,r.stderr[:300]),0,0
    for s,l in zip(sub,L):
        g=l.split(); j=0
        for at in range(len(s)+1):
            if u8 and at<len(s) and s[at]&0xc0==0x80: continue
            e=pm(c,s,at); w='%d,%d'%e if e else '0'; n+=1; m+=bool(e)
            if g[j]!=w: bad.append((s,at,w,g[j]))
            j+=1
    return k,bad[:3],n,m
with ThreadPoolExecutor(3) as ex: R=list(ex.map(one,enumerate(mv)))
print(len(R),'patterns',sum(r[2] for r in R),'cells',sum(r[3] for r in R),'matches',[r for r in R if r[1]][:10]); print('no match cells:',[r[0] for r in R if not r[3]])
