import sys;sys.argv=['x']
exec(open('/home/pcrec/projects/pcrec/worktrees/findwhy/docs/dev/lanes/findwhy_evidence/read_fw.py').read().split("print('man row'")[0].replace("print(","(lambda *a:None)("))
cells=lambda I,f,lim,ts:[(M[i][8],i,int(M[i][2]),f(i),t,c[i,t,f(i)][0]/c[i,t,'K'][0]) for i in I for t in ts if (i,t,'K') in c and c[i,t,f(i)][0]/c[i,t,'K'][0]>lim]
MD=('none','late','dense','near')
pick=lambda i:'S' if int(M[i][2])<=2 else 'M'
def line(name,f,I):
    o=[]
    for g in MD+('natural',):
        x=[ana.gm(q) for i in I for q in [[c[i,t,f(i)][0]/c[i,t,'K'][0] for t in(NAT if g=='natural' else(g,)) if (i,t,'K') in c]] if q];o.append('%s %.3f'%(g,ana.gm(x)))
    b=cells(I,f,1.10,NAT);n=sum((i,t,'K') in c for i in I for t in NAT);w=max([c[i,t,f(i)][0]/c[i,t,'K'][0] for i in I for t in NAT if (i,t,'K') in c])
    los=[i for i in I if (i,'none','K') in c and c[i,'none','K'][0]/c[i,'none','D'][0]>1.1];fx=sum(c[i,'none',f(i)][0]/c[i,'none','D'][0]<=1.08 for i in los)
    print('%-46s'%name,' '.join(o),'nat>1.10 %d of %d (%d pat) worst %.2f repaired %d/%d'%(len(b),n,len({x[1] for x in b}),w,fx,len(los)))
ch=[i for i in walk if not half(i)];ju=[i for i in walk if half(i)]
dens=lambda i:int(M[i][5]) # bytes in the stop set
F={'pick S<=2 M':pick,'K<=2, M over 2':lambda i:'K' if int(M[i][2])<=2 else 'M','K<=2, T over 2':lambda i:'K' if int(M[i][2])<=2 else 'T',
 'K<=3, M over':lambda i:'K' if int(M[i][2])<=3 else 'M','pick, K if stop set > 128':lambda i:'K' if dens(i)>128 else pick(i),'K<=2 or stop set>128, else M':lambda i:'K' if dens(i)>128 or int(M[i][2])<=2 else 'M'}
for n,f in F.items():
    for h,I in(('choose',ch),('judge',ju),('all',walk)):line(n+' '+h,f,I)
print('\nJUDGED half natural cells over 1.10 under the pick')
for x in sorted(cells(ju,pick,1.10,NAT),key=lambda x:-x[5]):
    i,t=x[1],x[4];a=x[3];print('%.2f %-40s %-5s cmp %d arm %s stopset %d width %s | cyc %.2f>%.2f ins %.1f>%.1f tk %.2f>%.2f miss/KB %.0f>%.0f'%(x[5],x[0][:40],t,x[2],a,dens(i),M[i][3],c[i,t,'K'][0],c[i,t,a][0],c[i,t,'K'][1],c[i,t,a][1],c[i,t,'K'][2],c[i,t,a][2],1024*c[i,t,'K'][3],1024*c[i,t,a][3]))
print('\nchoosing half natural')
for x in sorted(cells(ch,pick,1.10,NAT),key=lambda x:-x[5]):
    i,t=x[1],x[4];a=x[3];print('%.2f %-40s %-5s cmp %d arm %s stopset %d | cyc %.2f>%.2f ins %.1f>%.1f tk %.2f>%.2f miss/KB %.0f>%.0f'%(x[5],x[0][:40],t,x[2],a,dens(i),c[i,t,'K'][0],c[i,t,a][0],c[i,t,'K'][1],c[i,t,a][1],c[i,t,'K'][2],c[i,t,a][2],1024*c[i,t,'K'][3],1024*c[i,t,a][3]))
print('\nmade texts over 1.10, whole pop')
for x in sorted(cells(walk,pick,1.10,MD),key=lambda x:-x[5]):
    i,t=x[1],x[4];a=x[3];print('%.2f %-40s %-5s h%d cmp %d arm %s set %d w %s | cyc %.2f>%.2f ins %.1f>%.1f tk %.2f>%.2f'%(x[5],x[0][:40],t,half(i),x[2],a,dens(i),M[i][3],c[i,t,'K'][0],c[i,t,a][0],c[i,t,'K'][1],c[i,t,a][1],c[i,t,'K'][2],c[i,t,a][2]))
print('\nK over D still over 1.10 natural after the pick:',[(round(ana.gm([c[i,t,pick(i)][0]/c[i,t,'D'][0] for t in NAT]),2),M[i][8],i) for i in walk if ana.gm([c[i,t,pick(i)][0]/c[i,t,'D'][0] for t in NAT])>1.1])
print('natural ratio M or S over D, all:',ana.gm([ana.gm([c[i,t,pick(i)][0]/c[i,t,'D'][0] for t in NAT]) for i in walk]))
g=[1/ana.gm([c[i,t,pick(i)][0]/c[i,t,'K'][0] for t in NAT]) for i in walk];print('patterns natural gain: >10%% faster %d, within 10%% %d, slower %d of %d'%(sum(x>1.1 for x in g),sum(1/1.1<=x<=1.1 for x in g),sum(x<1/1.1 for x in g),len(g)))
