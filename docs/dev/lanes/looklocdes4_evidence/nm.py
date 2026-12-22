import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes4'); from lab import *
Z=R+'run/z/t/'; T='/var/tmp/pcrec-pcrec/scratch/looklocdes2/t/'
for u,p,n in ((b'foo12,','foo\\d*,',1<<20),(b'foo12,\n'+b'mnopr uvw 3\n'*4,'foo\\d*,',1<<20),(b'key=on ','(?<=key=)[a-z ]*,',1<<20),(b'key=ab ','(?<=key=)[a-z]+[^#]*d(?:$|^)',1<<14)):
    f=D+'tmp/nm_'+hashlib.sha256(u).hexdigest()[:10]+'_%d'%n; open(f,'wb').write(u*(n//len(u))); a,b_=cost('N','byte',p,f),cost('N:G','byte',p,f); print(p,u[:20],n,'%.3f -> %.3f x%.4f'%(a[0],b_[0],b_[0]/a[0]))
