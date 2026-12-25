import glob, re, subprocess, sys   # usage: tie.py TREE (built); corpus patterns whose search would call the match entry on a split
W=sys.argv[1] + '/'; B=W+'build/pcrec'
P=set()
for f in glob.glob(W+'tests/**/*.rxt',recursive=True):
    for l in open(f,errors='replace'):
        m=re.match(r'^pattern (.*)$',l)
        if m and re.search(r'[$]|\\[zZ]',m[1]) and re.search(r'\((?!\?[:=!>#])',m[1]): P.add(m[1])
print('patterns',len(P)); n=0
def run(*a): return subprocess.run([B,'-p','rx','--features','all',*a],capture_output=True).stdout
for p in sorted(P):
    a=run('-o','-','--no-captures','--pattern',p)
    if b'revend_ctx' not in a: continue
    if b'RX_ENGINE "vm"' not in run('-o','-','--pattern',p): continue
    g=[l for l in run('--emit-facts=byte','--pattern',p).decode(errors='replace').split('\n') if 'group_offsets' in l]
    n+=1; print(p[:80],'|',' '.join(g)[:200])
print('ties',n)
