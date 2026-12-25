import json,subprocess,os,re
S='/var/tmp/pcrec-pcrec/scratch/crit-u4d';P=S+'/trial/build/pcrec'
pop=json.load(open('/var/tmp/pcrec-pcrec/scratch/capdesign4/pop.json')); n=k=c=0
for tag,enc,fl,p in pop:
    if tag!=pop[0][0] or enc=='utf8' or '{' not in p: continue
    q=subprocess.run([P,'-p','rx','--features','all','-o','-','--pattern',p.encode('latin1')]+(['-i'] if 'i' in fl else []),capture_output=True,env=dict(os.environ,CAPMODE='splitb',TIE='inline'),timeout=30)
    t=q.stdout.decode('latin1')
    if 'return rx_prefilter(subject, subject_length, search_from, capture_spans);' not in t: continue
    n+=1; m=re.search(r'RX_VM_RUNGS 0x([0-9a-f]+)',t)
    if m and int(m[1],16)&16: c+=1
print(pop[0][0],'split with {:',n,'with a live counter loop',c)
