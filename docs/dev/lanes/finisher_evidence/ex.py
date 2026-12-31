import subprocess,sys,re
W,T=sys.argv[1:3]
for p in [r'(a+)b(c+)(?=de)',r'\G(a+)b(c+)',r'\b(\d{4})\b',r'(a)(b+)(c*)d',r'((a)|ab){0,2047}c',r'(a)\1',r'(a)$b',r'(((a)))']:
  for e in (None,'dfa','vm'):
    arm=['--engine='+e] if e else []
    base=['-p','rx','--features','all','-o','-']+arm+['--pattern',p]
    r=subprocess.run([W+'/build/pcrec']+base,capture_output=True,text=True)
    t=subprocess.run([T]+base,capture_output=True,text=True)
    rows=[l for l in t.stderr.split('\n') if 'finisher' in l]
    g=lambda k:(re.findall(r'#define RX_'+k+r' "?([^"\n]*)"?',r.stdout) or ['-'])[0]
    print(p,e or 'default','|rc',r.returncode,'ENGINE',g('ENGINE'),'VM_SEARCH',g('VM_SEARCH'),'WHY',g('ENGINE_WHY'),'SEL',g('ENGINE_SEL'),'groups_fn','rx__groups(' in r.stdout,'|',r.stderr.strip()[:170])
    for l in rows: print('      ',l)
