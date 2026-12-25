import subprocess,re
S=__import__('os').path.dirname(__import__('os').path.abspath(__file__))
def ins(*a):
    r=subprocess.run(['perf','stat','-x,','-e','instructions:u','--no-inherit','python3','-I',S+'/grow1.py',*a],capture_output=True,text=True)
    return int(re.search(r'^(\d+),',r.stderr,re.M).group(1))
for p in ['(?:(?>(a)|a[^z]*)z)?','(b)?']:
    for l in ['','nullex']:
        o=[]
        for n in (4000,8000,16000):
            o.append('%d: %.1fM'%(n,(ins(p,l,str(n))-ins(p,l,str(n),'x'))/1e6))
        print(p,l or 'today',o,flush=True)
