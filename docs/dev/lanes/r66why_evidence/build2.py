"""r66why round 2: `xn` with one part of `before` put back (ya..yf), and `before` with only the compare and jump added (wa). Output scratch/r66time/why2 (time.py and ana.py: OUT2=1)."""
import os,random,shutil,subprocess,sys
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import build as b,re
O='/var/tmp/pcrec-pcrec/scratch/r66time/why2'
def cut(s,p):
    a=s.index(f'\n{p}_prefilter:');z=s.index(f'\t.size\t{p}_prefilter',a);return s[:a],s[a:z],s[z:]
def ed(s,p,*R):
    h,m,t=cut(s,p)
    for x,y in R:x=re.escape(x).replace('LAB',r'(\.L\d+)');assert len(re.findall(x,m))==1,x;m=re.sub(x,lambda q:y.replace('LAB',q[1]) if 'LAB' in y else y,m)
    return h+m+t
nop3='\t.byte 0x0f,0x1f,0x00\n'
YA=lambda n:[('\tmovq\t%rax, %rdi\n\tje\t',n+'\tje\t'),('\tsubq\t%r13, %rdi\n\tmovq\t%rdi, %rdx\n\tmovq\t%rdi, %rsi\n','\tsubq\t%r13, %rax\n\tmovq\t%rax, %rdx\n\tmovq\t%rax, %rsi\n')]
YC=[('\tmovq\t%r12, %rax\n\tmovl\t$97, %esi\n','\tmovl\t$97, %esi\n'),('\tsubq\t%rdx, %rax\n\tmovq\t%rax, %rdx\n','\tnegq\t%rdx\n\taddq\t%r12, %rdx\n')]
YD=[('LAB:\n\txorl\t%eax, %eax\n\tcmpq','LAB:\n\txorl\t%edx, %edx\n\tcmpq'),('\tmovq\t8(%rsp), %rax\n\tmovq\t%rsi, (%rax)\n\tmovq\t%rbx, 8(%rax)\n\tmovl\t$1, %eax\n','\tmovq\t8(%rsp), %rax\n\tmovl\t$1, %edx\n\tmovq\t%rsi, (%rax)\n\tmovq\t%rbx, 8(%rax)\n'),
    ('LAB:\n\taddq\t$24, %rsp\n\t.cfi_def_cfa_offset 56\n\tpopq','LAB:\n\taddq\t$24, %rsp\n\t.cfi_def_cfa_offset 56\n\tmovl\t%edx, %eax\n\tpopq')]
LD='\tmovl\t4(%rsp), %r8d\n';YE=[(LD,''),('\tsubq\t%r13, %rdi\n','\tsubq\t%r13, %rdi\n'+LD)]
YF=[(LD,''),*YA(''),*YC,*YD];YF[2]=(YF[2][0],YF[2][1].replace('%rax\n','%rax\n'+LD,1))
def wa(s):
    h,m,t=cut(s,'ta');x=re.search(r'\tjnb\t(\.L\d+)\n(\tmovq\t%r1\d, %rdx\n\tleaq\t(0?\(%\w+,%rax\)), %rdi\n)',m);y=re.search(r'\tmovl\t4\(%rsp\), %\w+\n(?:\tmovq\t%rax, %rsi\n|\tsubq\t%\w+, %rax\n|\tleaq\t[^\n]*%rcx\n)*(\.L\d+):\n',m);assert x and y
    land='\tmovq\t%rax, %rsi\n' if '\tmovq\t%rax, %rsi\n' in y[0] else ''
    e=m.rindex('\t.cfi_endproc');m=m[:e]+f'.Lr66hit:\n{land}\tjmp\t{y[1]}\n'+m[e:]
    return h+m.replace(x[0],f'\tjnb\t{x[1]}\n\tcmpb\t$97, {x[3]}\n\tje\t.Lr66hit\n'+x[2],1)+t
def link(key,d,arms,tag,R):
    bad=0;open(d+'/arms.h','w').write(''.join(f'A({x})\n' for x in arms));shutil.copyfile(b.H+'/drv.c',d+'/drv.c');b.sh('gcc','-O2','-w','-I',d,'-c',d+'/drv.c','-o',d+'/drv.o')
    for j in range(1,b.LAY+1):
        r=random.Random(f'{tag}{key}{j}');o=arms[:];r.shuffle(o);q=[]
        for k,x in enumerate(o):open(f'{d}/p{k}.s','w').write('.text\n.p2align 6\n.skip %d, 0x90\n'%(16*((j+k)%4)+64*r.randrange(64)));q+=[f'{d}/p{k}.s',f'{d}/{x}.o']
        b.sh('gcc',d+'/drv.o',*q,'-o',f'{d}/x{j}')
    z=subprocess.run([d+'/x1','count'],input=''.join(f'{d}/t/{t}\n' for t in sorted(os.listdir(d+'/t'))),capture_output=True,text=True)
    old={tuple(l.split('\t')[:2]):l.rstrip('\n').split('\t')[7:] for l in open(b.O+'/count.tsv')}
    for l in z.stdout.splitlines():R.append('\t'.join([key,l]+old[key,l.split('\t')[0]]));bad+='\tWRONG\t' in l
    print(key,arms,z.returncode);return bad+(z.returncode!=0)
if __name__=='__main__':
    R=[];red=0
    for key in('o003','o017','o016','o021'):
        s,d=f'{b.O}/{key}',f'{O}/{key}';shutil.copytree(s+'/t',d+'/t',dirs_exist_ok=True);arms=['ta','tb','zw','xn']
        for x in(*(f'{a}.o' for a in arms),'ta.h'):shutil.copyfile(f'{s}/{x}',f'{d}/{x}')
        xn=open(s+'/xn.s').read();V={'wa':re.sub(r'\bta(?=_)','wa',wa(b.sh('gcc','-O2','-w','-S',s+'/ta.c','-o','-')))}
        if key in('o003','o017'):
            for n,r in(('ya',YA(nop3)),('yb',YA('')),('yc',YC),('yd',YD),('ye',YE),('yf',YF)):V[n]=re.sub(r'\bxn(?=_)',n,ed(xn,'xn',*r))
        for n,t in V.items():open(f'{d}/{n}.s','w').write(t);b.sh('gcc','-c',f'{d}/{n}.s','-o',f'{d}/{n}.o')
        red+=link(key,d,arms+list(V),'2',R)
    open(O+'/count.tsv','w').write('\n'.join(R)+'\n');print('BUILD2 COMPLETE red',red);sys.exit(bool(red))
