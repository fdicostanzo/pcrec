"""capwhy: what -fno-tree-slp-vectorize changed in the search function of each pattern: the differing instructions of on against son."""
import re,subprocess,sys,difflib,os
O='/var/tmp/pcrec-pcrec/scratch/capwhy/lay'
def f(d,a):
    t=subprocess.run(['objdump','-d','--no-show-raw-insn','--no-addresses',f'{d}/{a}.o'],capture_output=True,text=True,check=True).stdout
    b=re.search(r'<%s_prefilter[^>]*>:\n(.*?)\n\n'%a,t,re.S)[1]
    return [re.sub(r'\s+',' ',re.sub(r'<[^>]*>','',re.sub(r'\b[0-9a-f]+ <','<',l))).strip() for l in b.split('\n')]
for i in sorted(os.listdir(O)):
    if not i.isdigit():continue
    x,y=f(f'{O}/{i}','on'),f(f'{O}/{i}','son');m=[l for l in difflib.ndiff(x,y) if l[0] in'-+' and 'nop' not in l]
    print(i,'on',len(x),'son',len(y),'| only in on:','; '.join(l[2:] for l in m if l[0]=='-')[:330],'| only in son:','; '.join(l[2:] for l in m if l[0]=='+')[:330])
