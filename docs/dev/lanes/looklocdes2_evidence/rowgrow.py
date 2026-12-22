"""rowgrow.py: for every row of SPAN's table, texts on which TODAY'S search ends early (its landmark is behind or absent); loads at n, 2n, 4n
(2, 4, 8 KiB) of today's build N, the rev-1 prototype (S2, row no-scan in place) and the rev-2 prototype S3. Verdict: NEW-GROWTH when S3 grows
more than x4.4 over 4n and N does not."""
import sys,os,re,subprocess,tempfile; X=os.environ.get('LL2','/var/tmp/pcrec-pcrec/scratch/looklocdes2/'); sys.path.insert(0,X+'N/tests/litscan')
import gate_growth as g
B={'N':X+'N/build/pcrec','S2':'/var/tmp/pcrec-pcrec/scratch/looklocdes/S2/build/pcrec','S3':X+'S4/build/pcrec'}
V=['--engine=vm']; F=['--engine=vm','-fprefilter']; H=['-fno-req-handoff']; U=['-I',X+'an','--analysis','u8flat']
R=[ # row, enc, flags, pattern, [(prefix, unit, suffix)]
('one-run','byte',[],r'(?<=id:)([^#]*)zone\1',[(b'zone ',b'id: ',b'')]),
('one-run','byte',[],r'(?<=ab)[a-z]*host=',[(b'host= ',b'ab ',b'')]),
('no-reentry','byte',V,r'(?<=user=)(.*)host=\1',[(b'host=',b'user=',b'')]),
('no-reentry','byte',V,r'(?<=therein).*quux(\w)\1',[(b'quux ',b'therein ',b'')]),
('no-reentry','byte',H,r'(?<=user=).*host=',[(b'host=',b'user=',b'')]),
('landmark-free','byte',[],r'(?<=foo)\w*',[(b'foo ',b'fo ',b''),(b'',b'foo ',b'')]),
('landmark-free','byte',[],r'(?<=foo)(\w*)\1#?',[(b'foo ',b'fo ',b''),(b'',b'foo ',b'')]),
('landmark-free','byte',[],r'(?<=ab)(\d*)\w*\1',[(b'',b'ab ',b'')]),
('denied','byte',['DENY'],r'(?<=user=)(.*)host=\1',[(b'host=',b'user=',b'')]),
('no-rate','utf8',[],r'(?<=user=)(.*)host=\1',[(b'host=',b'user=',b'')]),
('no-rate','utf8',[],r'(?<=user=).*host=',[(b'host=',b'user=',b'')]),
('no-landmark','byte',[],r'(?<=user=)(.*)h\1',[(b'',b'user=',b''),(b'h ',b'user=',b''),(b'',b'user=',b' h')]),
('no-landmark','byte',[],r'(?<=user=)([a-z=]*)h(\w)\2',[(b'',b'user=',b''),(b'h ',b'user=',b'')]),
('no-landmark','byte',[],r'(?<=user=).*h',[(b'',b'user=',b''),(b'h ',b'user=',b''),(b'h\n',b'user=',b'')]),
('no-landmark','byte',[],r'(?<=user=).*[hk]\d',[(b'',b'user=',b''),(b'h1 ',b'user=',b'')]),
('no-landmark','byte',[],r'(?<=foobar)\d*x',[(b'x ',b'foobar ',b''),(b'',b'foobar1',b'')]),
('no-landmark','byte',F,r'(?<=user=)(.*)h',[(b'',b'user=',b''),(b'h ',b'user=',b'')]),
('no-landmark','byte',[],r'(?<=(user=)).*h',[(b'',b'user=',b''),(b'h ',b'user=',b'')]),
('no-landmark','byte',[],r'(?<=user=)(\w*)-?.*\1#',[(b'',b'user=',b''),(b'#',b'user=',b'')]),
('no-restart','byte',[],r'(?<=(zq))bar',[(b'bar ',b'zqb ',b''),(b'',b'bar ',b'')]),
('no-restart','byte',[],r'(?<=(zq))bar.*bar',[(b'bar bar ',b'zqb ',b''),(b'',b'zqbar ',b'')]),
('no-restart','byte',[],r'(?<=z)ee*',[(b'ze ',b'z ',b'')]),
('nothing-rarer','byte',[],r'(?<=tee)qz',[(b'qz ',b'tee ',b''),(b'',b'teeq ',b'')]),
('nothing-rarer','byte',[],r'(?<=tee)qz(.*)qz\1',[(b'qz ',b'tee ',b''),(b'',b'teeqz ',b'')]),
('nothing-rarer','byte',[],r'(?<=user=)host=(.*)host=\1',[(b'host=',b'user=',b''),(b'user=host= host= ',b'user=',b'')]),
('landmark-free','byte',[],r'(?<=user=)h(.*)#\1',[(b'#h ',b'user=',b''),(b'',b'user=h',b'')]),
('holds','byte',[],r'((?<=qz)e)\1',[(b'e ',b'qz',b''),(b'',b'qze ',b'')]),
('holds','byte',[],r'(?<=qz)host(.*)\1',[(b'host ',b'qz',b''),(b'',b'qzh',b''),(b'',b'host ',b'')]),
('holds','byte',[],r'(?<=qz)host(.*)host\1',[(b'host ',b'qz',b''),(b'qzhost host ',b'qzh',b''),(b'qzhost host ',b'host ',b'')]),
('landmark-free','byte',[],r'(?<=qz)host[^;]*host(\w)\1',[(b'host ',b'qz',b''),(b'qzhost ',b'qzh',b''),(b'',b'qzhost ',b'')]),
('holds','byte',[],r'(?<=qz)host.*host',[(b'host ',b'qz',b''),(b'qzhost ',b'qzh',b''),(b'',b'qzhost\n',b'')]),
('holds','byte',[],r'(?<=qz)host[a-z ]*;\d*7',[(b'host ',b'qz',b''),(b'',b'qzhost ',b''),(b'',b'qzhost ',b';')]),
('holds','byte',[],r'(?<=user=)e(\w*)-?\1',[(b'e ',b'user=',b''),(b'',b'user=e',b'')]),
('nothing-rarer','byte',[],r'(?<=a)a(\w)\1',[(b'aab',b'ab',b''),(b'',b'a',b'')]),
('holds','utf8',U,'(?<=é)e(.*)\\1',[(b'e ','é '.encode(),b''),(b'','ée'.encode(),b'')]),
('landmark-out','byte',[],r'(?<=user=)(.*)host=\1',[(b'host=',b'user=',b'')]),
('landmark-out','byte',[],r'(?<=serial:)([^#]*)zone\1',[(b'zone ',b'serial: ',b'')]),
('landmark-out','byte',[],r'(?<=Subject: ).*(Re): \1',[(b'Re: ',b'Subject: ',b'')]),
('landmark-out','byte',[],r'(?<=therein).*quux',[(b'quux ',b'therein ',b'')]),
('landmark-out','byte',[],r'(?<=qx)a.{3}x',[(b'x ',b'qxa ',b'')]),
('landmark-out','byte',[],r'(?<=jk)b\w.*k',[(b'jkbak ',b'jkba',b'')]),
('landmark-out','byte',[],r'(?<=user=)([a-z=]*)#{2}\1',[(b'## ',b'user=',b'')]),
]
bad=0; wrong=0
for row,enc,fl,p,ts in R:
    with tempfile.TemporaryDirectory(dir=X) as d:
        ok={}
        for b,pc in B.items():
            os.mkdir(d+'/'+b); os.environ.pop('PROTO_DENY',None); f=[x for x in fl if x!='DENY']
            if 'DENY' in fl and b!='N': os.environ['PROTO_DENY']='1'
            os.environ['PROTO_ROW']='1'
            r=subprocess.run([pc,'-p','rx','--features','all','-e',enc,*f,'-o',d+'/'+b+'/rx.c','--pattern',p],capture_output=True)
            if r.returncode: print(b,p,'REFUSED',r.stderr[:120]); continue
            ok[b]=(re.findall(rb'PROTO row (\S+)',r.stderr) or [b'-'])[-1].decode(); g.counter(X+'N',d+'/'+b)
        got=ok.get('S3'); wrong+=got!=row
        same=open(d+'/N/rx.c').read()==open(d+'/S3/rx.c').read()
        for pre,u,suf in ts:
            L={}
            for b in ok:
                try: L[b]=[g.loads(d+'/'+b,pre,u,2048*m,suf)[1] for m in (1,2,4)]
                except subprocess.SubprocessError as e: L[b]=[1,1,1]; print('   ',b,'ERR',str(e)[-60:])
            q={b:v[2]/max(v[0],1) for b,v in L.items()}; ng=q['S3']>4.4 and q['N']<=4.4; bad+=ng
            print('%-13s %-13s %-34s %-4s %r + %r* + %r'%(row,'' if got==row else 'GOT '+got,p,'same C' if same else 'moves',pre,u,suf)); print('      ','  '.join('%s %s x%.1f'%(b,'/'.join(map(str,v)),q[b]) for b,v in L.items()),'NEW-GROWTH' if ng else 'rev1-growth' if q.get('S2',0)>4.4 and q['N']<=4.4 else 'old growth' if q['N']>4.4 else '',flush=True)
print('rows not as expected',wrong,'new growth',bad)
