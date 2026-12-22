import sys,subprocess,re
sys.path.insert(0,sys.argv[2]); from pats import P,N
bin,S=sys.argv[1],sys.argv[2]; W='/home/pcrec/projects/pcrec/worktrees/quadwalk'
eng=sys.argv[3:] or ['auto','dfa']
for k in N:
  for e in eng:
    prev=None
    for n in N[k]:
      a=[bin,'-p','rx','-o',S+'/o.c','--pattern',P[k](n)]+(['--engine=dfa'] if e=='dfa' else [])
      r=subprocess.run([W+'/scripts/watchdog','-s','120','-m','4g','-S','quadwalk','--','nice','perf','record','-e','instructions:u','-F','2000','-o',S+'/p.data']+a,capture_output=True,text=True)
      st=subprocess.run(['perf','stat','-x,','-e','instructions:u,user_time']+a,capture_output=True,text=True).stderr.splitlines()
      v=[l.split(',') for l in st if 'instructions' in l or 'user_time' in l]
      ins=float(v[0][0])/1e6; ut=float(v[1][0])/1e9
      rep=subprocess.run(['perf','report','-i',S+'/p.data','--stdio','--no-children','-F','overhead,symbol'],capture_output=True,text=True).stdout
      top=[(m[2].strip(),float(m[1])) for m in re.finditer(r'^\s+([\d.]+)%\s+\[\.\]\s+(\S+)',rep,re.M)][:7]
      print(k,e,n,'rc',r.returncode,'Minstr %.0f'%ins,'x%.2f'%(ins/prev) if prev else '-','user %.2f'%ut,' '.join('%s:%.0f'%t for t in top),(r.stderr.strip().splitlines() or [''])[0][:90] if r.returncode else '')
      prev=ins
