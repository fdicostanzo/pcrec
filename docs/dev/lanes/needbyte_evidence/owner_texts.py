import subprocess,tempfile,json
S='/var/tmp/pcrec-pcrec/scratch/needbyte'
D=tempfile.mkdtemp(dir=S)
C=[('landmark-walk','utf8',r'(?i)sel(?:ab)*ect',['select','select ','the select of a row ']),
('landmark-walk','byte',r'[0-9]+ABCDEFG',['1ABCDEFG','1ABCDEFG ']),
('landmark-walk','byte',r'[a-z]+@x',['a@x ','abc@x, ','see bob@x now ']),
('landmark-walk','byte',r'[0-9]*aa[bc]',['aab','12aab ']),
('landmark-walk','byte',r'(?<=q)@(?:a|b)*z',['q@z','q@abz ']),
('landmark-walk','byte',r'\b[a-z]+@x\b',['c@x ','see bob@x now ']),
('char-step','utf8',r'(*UCP)\bfoo\b',['foo ','foo, ','the foo of it ']),
('char-step','utf8',r'(*UCP)(?m)\bfoo$',['foo\n',' foo\n','the foo\n']),
('char-step','utf8',r'(*UCP)x\B',['xxxx ','xa ','box axe ']),
('char-step','utf8',r'(*UCP)\b\w+@',['x@','bob@ ','mail bob@ now ']),
('attempt','byte',r'(?m)^a[^\n]*\n',['a\n','abc def\n','abc def\nxyz\n']),
('unfixed start','byte',r'\bab(?:cab)*d',['abd '])]
for scan,enc,p,us in C:
    ex=[]
    for t,b in enumerate((S+'/refmain/build/pcrec',S+'/pcrec.r2')):
        c=f'{D}/{t}.c'
        subprocess.run([b,'-p','rx','--features','all','-e',enc,'-o',c,'--pattern',p],check=True,capture_output=True)
        subprocess.run(['gcc','-O2','-w','-D_GNU_SOURCE','-DRX_U8=%d'%(enc=='utf8'),f'-DART="{c}"','-o',c[:-2],S+'/one.c'],check=True,capture_output=True); ex.append(c[:-2])
    for u in us:
        n=16000//len(u); open(D+'/t','w').write(u*n)
        a,b=[list(map(int,subprocess.run([x,D+'/t','0','all'],capture_output=True).stdout.split()[:2])) for x in ex]
        print(f'{scan} {enc} {p} text {u!r} x{n}: matches {a[1]} {b[1]}; {a[0]/max(a[1],1):.0f} -> {b[0]/max(b[1],1):.0f}  {b[0]/a[0]:.2f}')
