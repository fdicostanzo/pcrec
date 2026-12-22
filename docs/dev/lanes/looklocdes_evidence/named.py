import sys,subprocess,tempfile,os; S='/var/tmp/pcrec-pcrec/scratch/looklocdes/'; sys.path.insert(0,S); from corp import *
ENG=b'the cat sat on the mat and then she ate the bread with some tea later '
J=[('byte','(?<=qz)e',[ENG,b'q~',b'z~',b'e~',b'qz '],b'~qze~'),('u30','(?<=qz)e',[ENG,b'q~',b'z~',b'e~',b'qz '],b'~qze~'),('u30','(?<=é)e',[ENG,'é~'.encode(),b'e~','è~'.encode()],'~ée~'.encode()),
('byte','(?<=the )e[0-9]{1,3}xqz',[ENG],b'~the e1xqz~'),('byte','(?<=te)(?:z.|.z)',[ENG,b'te ',b'z~'],b'~teza~'),('byte','(?<=foobarbaz)x.{0,3}quux',[ENG,b'x~',b'q~'],b'~foobarbazxquux~'),('byte','(?<=qz)(?:a.|.a)',[ENG,b'qz ',b'a~'],b'~qzaa~'),
('utf8/u30','(?<=é)e',[ENG,'é~'.encode(),b'e~'],'~ée~'.encode()),('utf8/u30','(?<=é)x',[ENG,'é~'.encode(),b'x~','è~'.encode()],'~éx~'.encode()),('utf8/u30','Straße',[ENG,b'S~','ß~'.encode()],'~Straße~'.encode())]
def n(d,u,t):
    r=subprocess.run(['perf','stat','-e','instructions:u','-x,',d,str(1<<20),u.hex(),t.hex(),'20'],capture_output=True,text=True); return int(r.stderr.split(',')[0]),r.stdout.strip()
for c,p,us,t in J:
    a,b=c.split('/') if '/' in c else (c,c)
    with tempfile.TemporaryDirectory(dir=S) as d:
        for w,(B,k) in {'o':('M',a),'n':('M' if '/' in c else 'S2',b)}.items():
            os.mkdir(d+'/'+w); comp(S+B+'/build/pcrec',CFG[k],p,['-o',d+'/'+w+'/rx.c']); subprocess.run(['gcc','-O2','-w','-I'+d+'/'+w,'-o',d+'/'+w+'/m',d+'/'+w+'/rx.c',S+'reg.c'])
        o=[]
        for u in us:
            x,y=n(d+'/o/m',u,t),n(d+'/n/m',u,t); o.append('%s %.1f/%.1f%s'%(u[:8].decode(),x[0]/1e6-8.5,y[0]/1e6-8.5,'' if x[1]==y[1] else ' ANSWERS'))
        print(c,p,'|',' | '.join(o))
