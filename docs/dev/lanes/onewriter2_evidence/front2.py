"""The one jump turned round (section 7).   front2.py OUT_DIR CORE TAG PART SCRATCH: SCRATCH holds run/ (time.py's) and front/ (front.py's)"""
import sys, os, re, subprocess, statistics as st, collections
sys.dont_write_bytecode=True
E=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[E]
import pop, ana
O,CORE,TAG,PART,S=sys.argv[1:6]; O+='/'+TAG; os.makedirs(O)
rows=[r for r in ana.load(E+'/cells.tsv') if r['kind']=='L' and r['ins_t']<=45 and r['engine']=='vm']
ids=[int(r['n']) for r in rows]
out=collections.defaultdict(list); note=[]
for n in ids:
    d='%s/%d'%(O,n); os.makedirs(d); src=S+'/front/%d/'%n
    T={p:open(src+p+'.c',encoding='latin-1').read() for p in ('Zt','Zu','Zs')}
    a='(void)subject; (void)subject_length;\n'; s=T['Zs']; j=s.index(a,s.index('if (start <= start_max) do {'))
    g=s[:j]+'__asm__("" : "+r"(subject_length));\n'+s[j:]
    T['Zg']=g.replace('Zs','Zg').replace('ZS','ZG')
    open(d+'/f.c','w',encoding='latin-1').write(s.replace('Zs','Zf').replace('ZS','ZF'))
    subprocess.run(['gcc','-O2','-w','-S',d+'/f.c','-o',d+'/f0.s'],check=True)
    x=open(d+'/f0.s').read(); i=x.index('Zf_prefilter:'); m=re.compile(r'\tja\t(\.L\d+)\n').search(x,i)
    pre=x[i:m.start()]; assert pre.count('\n')<14, n
    y=x[:m.start()]+'\tjbe\t.LKEEP\n\tret\n.LKEEP:\n'+x[m.end():]; ok='xorl\t%eax, %eax' in pre; note.append((n,ok,'leaq\t-1' in pre))
    open(d+'/f1.s','w').write(y); T['Zf']='/* NCAPS as Zs */\n__asm__(".include \\"%s/f1.s\\"");\n'%d
    pop.build(d,T,TAG,10)
    for l in range(10):
        r=pop.must('setarch','-R','taskset','-c',CORE,'%s/x%d'%(d,l),'time',str(l),'30','60000','L','%s/%d/L'%(S+'/run',n))
        for q in r.splitlines(): k,arm,cyc,*_=q.split('\t'); out[n,arm].append(float(cyc))
print('eax zero before the test, merged test:',note)
for n in ids: print(n,' '.join('%s %.2f'%(a,st.median(out[n,a])) for a in ('Zt','Zu','Zs','Zg','Zf')))
for a in ('Zu','Zs','Zg','Zf'): print(a,'median over today %+.2f'%st.median(st.median(out[n,a])-st.median(out[n,'Zt']) for n in ids))
