"""Stall counters per code placement for one of lw.py's programs (built with LAY=17): counters.py PROGRAM-DIR TEXT PATTERN ARM,ARM name=rHEX ..  (r1000001a0 = dispatch slots the front end left empty, Zen 4)"""
import subprocess,os,sys
D,txt,pat,arms=sys.argv[1],sys.argv[2],sys.argv[3].encode().hex(),sys.argv[4].split(',')
for kv in ['cycles=']+sys.argv[5:]:
    k,c=kv.split('='); row={}
    for j in range(17):
        q=subprocess.run(['setarch','-R','taskset','-c','4',f'{D}/x{j}','time','-',pat,str(j),'9','200000',txt,'e',f'{D}/{txt}.txt'],capture_output=True,text=True,env=dict(os.environ,LW_EV=c)); assert not q.returncode,q.stderr
        for l in q.stdout.splitlines(): t,m,a,ns,cy=l.split('\t'); row.setdefault(a,[]).append(float(cy))
    for a in arms: print('%-10s %-3s'%(k,a),' '.join('%6.0f'%x for x in row[a]))
