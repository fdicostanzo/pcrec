import os,sys
os.environ.update(MODE='long',OUT='/var/tmp/pcrec-pcrec/scratch/crit-tagdesign2/verify/out',J='4');sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/crit-tagdesign2/tree/docs/dev/lanes/tagdesign_evidence');sys.dont_write_bytecode=True
import instr
def rows():
    o=[]
    for g in('.*','.+'):
        for k in(2,4,8,12):
            p=('^'+','.join(['('+g+')']*k)+'$').encode()
            for n,t in(('commas',b','*4000),('a,',b'a,'*2000),('ab12,',b'ab12,'*800)):o.append(('%s %d %s'%(g,k,n),'m',p,'x',t))
    return o
instr.long_rows=rows
if __name__=='__main__':instr.main()
