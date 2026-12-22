import glob,sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes2/'); import tabsum as s
import statistics as st
ls=sorted(f.split('tab_cv_')[1][:-4] for f in glob.glob(s.X+'tab_cv_*.tsv')); A={'a':7,'b':8,'c':9}; tot={k:[] for k in A}
print('%-6s %3s | %-34s | %-34s | %s'%('lang','n','(a): lose/even/gain geomean worst','(b)','(c)'))
for l in ls:
    R=s.rd('cv_'+l); o=[]
    for k,i in A.items():
        c=[(s.cls(float(r[6]),float(r[i])),float(r[i])/float(r[6])) for r in R]; tot[k]+=c; n=lambda q:sum(x[0]==q for x in c)
        o.append('%2d+%d/%2d/%2d+%d %.2f x%-5.2f%s'%(n('L'),n('l'),n('e'),n('G'),n('g'),s.gm([x[1] for x in c]),max(x[1] for x in c),' HARMS' if n('L')*4>len(R) else ''))
    print('%-6s %3d | %-34s | %-34s | %s'%(l,len(R),*o))
for k,c in tot.items(): n=lambda q:sum(x[0]==q for x in c); print(k,'all',len(c),'lose',n('L'),'small',n('l'),'even',n('e'),'gain',n('G'),'small',n('g'),'geomean %.2f median %.2f worst x%.2f'%(s.gm([x[1] for x in c]),st.median(x[1] for x in c),max(x[1] for x in c)))
