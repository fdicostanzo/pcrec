"""what else differs between two identical copies: the data's place, or the order of the arms?"""
import subprocess,os,sys,random,statistics as st
B='/var/tmp/pcrec-pcrec/scratch/carettime/b';S='/var/tmp/pcrec-pcrec/scratch/caretwhy/which';E=sys.argv[1]+'/../carettime_evidence/drv.c';os.makedirs(S,exist_ok=True)
src=open(E).read();a='{ "today", ta_search, ta_match }, { "twin", tb_search, tb_match }';assert a in src
open(S+'/swap.c','w').write(src.replace(a,'{ "twin", tb_search, tb_match }, { "today", ta_search, ta_match }'))
def go(k,cell,name,drv,data,sect):
    o={'today':[],'twin':[],'new':[]};s=f'{B}/{k}'
    for j in range(8):
        for x in('ta','tb','zw'):
            r=random.Random(f'{k}{j}{x}{name}');t='.text\n.p2align 6\n.skip %d, 0x90\n'%(16*(j%4)+64*r.randrange(256))
            if data:t+=''.join('.section %s\n.p2align 6\n.skip %d\n'%(q,32*r.randrange(1,128)) for q in('.rodata,"a"','.data.rel.ro.local,"aw"'))
            open(f'{S}/{x}.s','w').write(t)
        subprocess.run(['gcc','-O2','-w','-I',s,drv,*[y for x in('ta','tb','zw') for y in(f'{S}/{x}.s',f'{s}/{x}.o')],'-o',S+'/x'],check=True)
        z=subprocess.run(['taskset','-c','6',S+'/x','time',str(j),'3','300000'],input='%s %s/t/%s\n'%(cell[0],s,cell[1]),capture_output=True,text=True)
        for l in z.stdout.splitlines():f=l.split('\t');o[f[3]].append(float(f[5]))
    m=min(o['today']+o['twin']);print(k,name.ljust(22),*('%s %.2f [%s]'%(a,st.mean(o[a])/m,' '.join('%.2f'%(v/m) for v in o[a])) for a in('today','twin')),flush=True)
for k,c in(('11f2fa0a7b',('A','dense.4096')),('df8c3a77ae',('A','dense.4096')),('80cac9b60f',None),('9122c91d43',None)):
    if not c:t=sorted(os.listdir(f'{B}/{k}/t'))[0];c=('A',t)
    go(k,c,'text pads only',E,0,0);go(k,c,'text and data pads',E,1,0);go(k,c,'arms swapped',S+'/swap.c',0,0)
