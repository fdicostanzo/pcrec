#!/usr/bin/env python3
"""bt.py SECS cc1 args..: run cc1 under gdb, stop after SECS, print the stack"""
import subprocess,sys,time,os,signal
s=float(sys.argv[1]); a=sys.argv[2:]
p=subprocess.Popen(['gdb','-batch','-iex','set debuginfod enabled off','-ex','run','-ex','bt 60','-ex','kill','--args']+a,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
time.sleep(s)
for d in os.listdir('/proc'):
    if d.isdigit():
        try: st=open(f'/proc/{d}/stat').read().rsplit(')',1)[1].split()
        except OSError: continue
        if int(st[1])==p.pid and open(f'/proc/{d}/comm').read().strip()=='cc1': os.kill(int(d),signal.SIGINT)
try: o=p.communicate(timeout=20)[0]
except subprocess.TimeoutExpired: p.kill(); o='timeout'
print(o)
