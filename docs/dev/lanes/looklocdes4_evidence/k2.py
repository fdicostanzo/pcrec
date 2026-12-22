import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes4'); from ag import *
for p,u,s in (('(?<=key=)[a-z]+[^#]*d(?:$|^)',b'key=ab ',b''),('(?<=key=)[a-z]+[^#]*d(?:$|^)',b'key=ab ',b'#d'),('(?<=key=)[a-z]+[^#]*d[^#]*;(?:$|^)',b'key=ab ;',b''),('(?<=key=)[a-z]+[^#]*;[^#]*d(?:$|^)',b'key=ab ;',b'')):
    print(p,s,{a:gr(a,'byte',p,u,s) for a in('U','UK','N:G')},flush=True)
