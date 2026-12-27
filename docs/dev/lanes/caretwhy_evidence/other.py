"""The same loops in patterns that have no `^`, as pcrec compiles them TODAY (no harness form): today | the changed copy.   other.py PCREC"""
import os,subprocess,sys,tempfile,one
S=one.S;H=os.path.dirname(os.path.abspath(__file__));src=open(H+'/../carettime_evidence/drv.c').read()
for pat,call,text,name,vs in((r'\n\s*(?:\n|$)','A',b'\n'*4096,'blank lines',('thread','hold')),('[a-z]*;','M',b'x'*4096,'exactly here, no ;',('thread','hold')),(r'x|\s*$','A',b'\n'*4096,'white space to the end',('thread','hold')),
 (r'.*=\d(?:$|\s)','A',b'=a'*2047+b'=7','one match',('peek','peek ;; thread')),('q[^;]*;(?=;)','A',b'xqa;'+b'q'*4092,'end missing',('peek','thread')),(r'\w+\s[0-9](?:$|\s)','A',b'a'*4093+b' 7','one long word',('thread','hold'))):
    d=tempfile.mkdtemp(prefix='other.',dir=S);open(d+'/text','wb').write(text)
    for v in vs:
        for p in('ta','tb','zw'):
            z=subprocess.run([sys.argv[1],'-p',p,'--features','all','-fno-comments','-o',f'{d}/{p}.c','--pattern',pat],capture_output=True,text=True);assert not z.returncode,z.stderr
        try:c=one.change(open(d+'/zw.c').read(),v)
        except Exception as e:print(name,v,'not applicable',str(e)[:60]);continue
        open(d+'/zw.c','w').write(c);b=0
        for p in('ta','tb','zw'):b|=subprocess.run(['gcc','-O2','-w','-c',f'{d}/{p}.c','-o',f'{d}/{p}.o'],capture_output=True).returncode
        if b:print(name,v,'no build');continue
        subprocess.run(['gcc','-O2','-w','-I',d,H+'/../carettime_evidence/drv.c',d+'/ta.o',d+'/tb.o',d+'/zw.o','-o',d+'/x'],check=True)
        R={l.split('\t')[3]:l.split('\t') for l in subprocess.run(['taskset','-c','6',d+'/x','time','0','7','300000'],input=f'{call} {d}/text\n',capture_output=True,text=True).stdout.splitlines()}
        t,n=R['today'],R['new'];st=one.re.search(r'TA_DFA_SCAN "([^"]*)"',open(d+'/ta.c').read());print('%-24s %-22s %-14s %-15s today %6.2f c/B (%.2f c/i)  changed %6.2f c/B (%.2f c/i)  %s'%(pat,name,v,st and st[1],float(t[5])/len(text),float(t[5])/float(t[6]),float(n[5])/len(text),float(n[5])/float(n[6]),'ANSWER MOVED' if int(n[4])&1 else ''),flush=True)
