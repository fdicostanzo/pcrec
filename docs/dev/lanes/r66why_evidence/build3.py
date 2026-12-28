"""r66why round 3: round 2's arms of o003 and o017 with the captures written by 8-byte stores (-fno-tree-slp-vectorize), nothing else changed. Output scratch/r66time/why3 (OUT2=3)."""
import os,random,re,shutil,subprocess,sys
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));os.environ.setdefault('NOBUILD2','1')
import build as b,build2 as c
O='/var/tmp/pcrec-pcrec/scratch/r66time/why3';F='-fno-tree-slp-vectorize';R=[];red=0
body=lambda s,p:re.sub(r'\.L[A-Za-z]*\d+|\b(ta|zw)(?=_)','@',c.cut(s,p)[1])
for key in('o003','o017'):
    s,d=f'{b.O}/{key}',f'{O}/{key}';shutil.copytree(s+'/t',d+'/t',dirs_exist_ok=True);shutil.copyfile(s+'/ta.h',d+'/ta.h')
    g=lambda x,*f:b.sh('gcc','-O2',*f,'-w','-S',f'{s}/{x}.c','-o','-')
    ta,zw=g('ta',F),g('zw',F);assert body(ta,'ta')==body(g('ta'),'ta') and body(zw,'zw')==body(g('zw'),'zw'),'the search function moved'
    assert ta!=g('ta');xn=re.sub(r'\bzw(?=_)','xn',b.asm(zw,'97')['xn']);V={'ta':ta,'tb':re.sub(r'\bta(?=_)','tb',ta),'zw':zw,'xn':xn,'wa':re.sub(r'\bta(?=_)','wa',c.wa(ta))}
    for n,r in(('yb',c.YA('')),('yc',c.YC),('yf',c.YF)):V[n]=re.sub(r'\bxn(?=_)',n,c.ed(xn,'xn',*r))
    for n,t in V.items():open(f'{d}/{n}.s','w').write(t);b.sh('gcc','-c',f'{d}/{n}.s','-o',f'{d}/{n}.o')
    red+=c.link(key,d,list(V),'3',R)
open(O+'/count.tsv','w').write('\n'.join(R)+'\n');print('BUILD3 COMPLETE red',red);sys.exit(bool(red))
