src=open('/home/pcrec/projects/pcrec/worktrees/findwhy/docs/dev/lanes/findwhy_evidence/read_fw2.py').read().split("ch=[i for")[0];exec(src)
import subprocess
ch=[i for i in walk if not half(i)];ju=[i for i in walk if half(i)];n_=lambda i:int(M[i][2])
print('patterns by group choose/judge: >=4',sum(n_(i)>3 for i in ch),sum(n_(i)>3 for i in ju))
for nm,a in(('T','T'),('M','M'),('S','S')):
    for h,I in(('choose',ch),('judge',ju)):line('K<=3, %s over 3 %s'%(nm,h),(lambda i,a=a:'K' if n_(i)<=3 else a),I)
    line('only the >=4 patterns, arm '+a,lambda i,a=a:a,[i for i in walk if n_(i)>3])
line('only the 2-compare patterns, S',lambda i:'S',[i for i in walk if n_(i)==2]);line('only the 1-compare, S',lambda i:'S',[i for i in walk if n_(i)==1]);line('only the 3-compare, M',lambda i:'M',[i for i in walk if n_(i)==3])
f=lambda i:'K' if n_(i)<=3 else 'M'
print('M over 3, any cell over 1.05:');[print('  %.2f %s %s cmp %d'%(x[5],x[0][:60],x[4],x[2])) for x in sorted(cells(walk,f,1.05,NAT+MD),key=lambda x:-x[5])]
for t in NAT+MD:
    x=[c[i,t,'M'][0]/c[i,t,'K'][0] for i in walk if n_(i)>3 and (i,t,'K') in c];x.sort();print('  >=4 on %-6s n %d median %.2f best %.2f worst %.2f'%(t,len(x),x[len(x)//2],x[0],x[-1]))
x=[ana.gm([c[i,t,f(i)][0]/c[i,t,'D'][0] for t in NAT]) for i in walk];print('window over walk on natural >1.10:',sum(y>1.1 for y in x),'of',len(x),'today',sum(ana.gm([c[i,t,'K'][0]/c[i,t,'D'][0] for t in NAT])>1.1 for i in walk))
x=[ana.gm([c[i,t,'K'][0]/c[i,t,'D'][0] for t in NAT]) for i in walk if n_(i)>3];print('  of the >=4 today',sum(y>1.1 for y in x),'mended',sum(ana.gm([c[i,t,'M'][0]/c[i,t,'D'][0] for t in NAT])>1.1 for i in walk if n_(i)>3))
S0='/var/tmp/pcrec-pcrec/scratch/findwhy/o/b/'
def sz(i,a):
    o=subprocess.run(['gcc','-O2','-w','-c','-o','/var/tmp/pcrec-pcrec/scratch/readtimes/z.o',S0+i+'/'+a+'.c']);l=subprocess.run(['size','/var/tmp/pcrec-pcrec/scratch/readtimes/z.o'],capture_output=True,text=True).stdout.split('\n')[1].split();return int(l[0])+int(l[1])
z=sorted(sz(i,'M')-sz(i,'K') for i in walk if n_(i)>3);print('bytes M-K for >=4: median',z[len(z)//2],'range',z[0],z[-1],'n',len(z))
for p in('([^a-z ])','\\\\b(\\\\d{4})\\\\b'):
    for i in walk:
        if M[i][8]==p:print(p,i,'cmp',M[i][2],{t:' '.join('%s %.2f'%(a,c[i,t,a][0]) for a in'KDSTM') for t in NAT+MD if (i,t,'K') in c})
