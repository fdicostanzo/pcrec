import sys,re,subprocess,os
P,TSV,OUT=sys.argv[1:4]
rates={a:(lambda d:[d.get(b,0) for b in range(256)])({int(l.split()[0],16):int(l.split()[1]) for l in open(f)}) for a,f in (('default',OUT+'/../rate.txt'),('log',OUT+'/../rate_log.txt'),('weblog',OUT+'/../rate_weblog.txt'))}
SH=re.compile(r'static const unsigned char rx_mf\d+_sh\[256\] = \{ ([0-9, ]+) \};')
seen=set()
for l in list(open(TSV))[1:]:
    f=l.rstrip('\n').split('\t')
    if f[0]!='nocap' or f[1] in seen: continue
    seen.add(f[1]); p=f[1].encode().decode('unicode_escape')
    o=OUT+'/x.c'; subprocess.run([P,'-p','rx','--features','all','--no-captures','-o',o,'--pattern',p],check=True)
    sh=[int(x) for x in SH.search(open(o,encoding='latin-1').read())[1].split(',')]
    r=['%s=%.2f'%(a,sum(v[b]*sh[b] for b in range(256))/sum(v)) for a,v in rates.items()]
    r.append('flat=%.2f'%(sum(sh)/256))
    print(f[1],'k=%d'%max(sh),*r,sep='\t')
