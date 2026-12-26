exec(open('/home/pcrec/projects/pcrec/worktrees/findwhy/docs/dev/lanes/findwhy_evidence/read_fw2.py').read().split("ch=[i for")[0])
rest=[i for i in ids if M[i][1]!='walk'];L=[]
for i in rest:
    for t in NAT+('none','late','dense','near'):
        if (i,t,'K') in c:
            k,d=c[i,t,'K'],c[i,t,'D']
            if k[0]/d[0]>1.10:L.append((k[0]/d[0],M[i][1],M[i][8],t,k,d,i))
print('non-walk cells over 1.10:',len(L),'patterns',len({x[6] for x in L}),{s:len({x[6] for x in L if x[1]==s}) for s in('memchr','pair','horspool','other')})
seen=collections.Counter()
for x in sorted(L,key=lambda x:-x[0]):
    seen[x[6]]+=1
    if seen[x[6]]>1:continue
    print('%7.2f %-8s %-5s %-50s K %.2fc %.1fi %.2ftk %.0fm | D %.2fc %.1fi %.2ftk %.0fm'%(x[0],x[1],x[3],x[2][:50],*x[4][:3],1024*x[4][3],*x[5][:3],1024*x[5][3]))
z=[x for x in L if x[5][0]<=.05];print('cells where the walk needs one presence scan (<=0.05 c/byte):',len(z),'patterns',len({x[6] for x in z}),'K cycles a byte median',st.median(x[4][0] for x in z),'worst',max(x[4][0] for x in z))
