#!/usr/bin/env python3
# FACTS_PCREC stand-in: runs the clean pcrec, then spoils its listing by $PLANT
import sys,os,subprocess,re,zlib
B='/var/tmp/pcrec-pcrec/scratch/crit-featmix-code/borrow.658c33ab/build/pcrec'
a=sys.argv[1:]
r=subprocess.run([B]+a,capture_output=True,stdin=subprocess.DEVNULL)
pl=os.environ['PLANT']
if pl=='toolarge' and '--emit-facts=byte,utf8' in a:
    log=open(os.environ['PLANTLOG'],'a').write(repr(a)+'\n'); sys.stderr.write('pcrec: pattern too large: 1 bytes\n'); sys.exit(1)
if r.returncode or '--emit-facts' not in a:
    sys.stdout.buffer.write(r.stdout); sys.stderr.buffer.write(r.stderr); sys.exit(r.returncode)
pat=os.fsencode(a[a.index('--pattern')+1]) if '--pattern' in a else b''
t=r.stdout.decode('latin-1'); h=zlib.crc32(pat+' '.join(a).encode())
look=bool(re.search(rb'\(\?<?[=!]|\\b',pat))
log=lambda: open(os.environ['PLANTLOG'],'a').write(repr(pat)+'\n')
def sub(fact,f):
    global t
    def g(m):
        v=f(m[2]); 
        if v!=m[2]: log()
        return m[1]+v
    t=re.sub(r'(?m)^(byte\t%s\tpattern\tE\d\tderived\t(?:yes|no)\t)([^\t]*)'%fact,g,t)
if pl=='crash' and h%150==0 and b'tests' not in pat: log(); os.kill(os.getpid(),11)
if pl=='dead': sub('group_offsets',lambda v:re.sub(r'=tracked\([^;]*',r'=dead',v))
if pl=='spell' and h%60==0: sub('group_offsets',lambda v:v.replace('S+','S~')); sub('req_whole_run',lambda v:v and '<'+v+'>' if v!='none' else v)
if pl=='nowidth' and h%60==0: sub('width',lambda v:'?'+v)
if look:
    if pl=='byte': sub('req_set',lambda v:v+',7' if v!='none' else '7')
    if pl=='distance': sub('req_set_maxoff',lambda v:re.sub(r':(\d+)',lambda m:':%d'%max(0,int(m[1])-1),v))
    if pl=='run': sub('req_whole_run',lambda v:v+'07' if v!='none' else v)
    if pl=='width': sub('width',lambda v:re.sub(r'\[(\d+)',lambda m:'[%d'%(int(m[1])+1),v))
    if pl=='first': sub('start_set',lambda v:'1:'+'80'+'0'*62 if ':' in v else v)
    if pl=='group': sub('group_offsets',lambda v:re.sub(r'S\+(\d+)',lambda m:'S+%d'%(int(m[1])+1),v))
sys.stdout.buffer.write(t.encode('latin-1'))
