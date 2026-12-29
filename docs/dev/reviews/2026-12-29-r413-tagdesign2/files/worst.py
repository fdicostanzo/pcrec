import os,sys
os.environ.update(MODE='long',OUT='/var/tmp/pcrec-pcrec/scratch/crit-tagdesign2/fix/out',J='2');sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/crit-tagdesign2/tree/docs/dev/lanes/tagdesign_evidence');sys.dont_write_bytecode=True
import instr
def rows():
    o=[]
    for k in(2,4,8,12):o.append(('plus %d'%k,'m',b'^'+b','.join([b'(.+)']*k)+b'$','long',b','*4000+b'\n'))
    for k in(4,12):o.append(('plus %d, a,a,'%k,'m',b'^'+b','.join([b'(.+)']*k)+b'$','long',b'a,'*2000+b'\n'))
    o.append(('plus 4 slashes','m',b'^(.+)/(.+)/(.+)/(.+)$','long',b'/'*4000+b'\n'))
    o.append(('spaces log (.+) (.+) (.+) (.+)','m',b'^(.+) (.+) (.+) (.+)$','long',b' '*4000+b'\n'))
    o.append(('spaces 4, words 1 letter','m',b'^(.+) (.+) (.+) (.+)$','long',b'a '*2000+b'b\n'))
    return o
instr.long_rows=rows
if __name__=="__main__":instr.main()
