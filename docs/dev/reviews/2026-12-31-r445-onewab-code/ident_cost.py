import subprocess,sys,resource,os
R='/var/tmp/pcrec-pcrec/scratch/crit-onewab-code'
B={'base':R+'/borrow.1398e94e/build/pcrec','subj':R+'/borrow.9113eeb3/build/pcrec'}
def run(name,pat,flags=()):
    row=[]
    outs=[]
    for t in ('base','subj'):
        if open(R+'/HOLD').read().strip()=='HOLD': sys.exit('HOLD')
        os.makedirs(R+'/ident/o_'+t,exist_ok=True); o=R+'/ident/o_'+t+'/out.c'
        cmd=['/home/pcrec/projects/pcrec/scripts/watchdog','-s','120','-m','4g','-S','ident','--','perf','stat','-x,','-e','instructions:u','-o',R+'/ident/perf.txt','/usr/bin/time','-f','%M %U','-o',R+'/ident/time.txt',B[t],'--features','all','-p','rx','--engine=dfa',*flags,'-o',o,'--pattern',pat]
        r=subprocess.run(cmd,capture_output=True,text=True)
        ins=[l for l in open(R+'/ident/perf.txt') if 'instructions' in l]
        ins=int(ins[0].split(',')[0]) if ins and ins[0].split(',')[0].isdigit() else -1
        tm=open(R+'/ident/time.txt').read().split('\n')[-2]
        txt=open(o,'rb').read() if r.returncode==0 else b''
        outs.append(txt)
        row.append((r.returncode,ins/1e6,tm,len(txt),txt.count(b'\n    if (match_end - at <'),r.stderr[-160:].strip() if r.returncode else ''))
    same=outs[0]==outs[1]
    print(name,'same' if same else 'DIFF','rc %s/%s Minstr %.0f -> %.0f (x%.2f) rss/user %s -> %s bytes %d runs %d gs %s %s'%(row[0][0],row[1][0],row[0][1],row[1][1],row[1][1]/max(row[0][1],1),row[0][2],row[1][2],row[1][3],row[1][4],b'__groups(' in outs[1],row[1][5]),flush=True)
