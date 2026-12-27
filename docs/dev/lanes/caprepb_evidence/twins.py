"""caprepb: the twin pins of tests/core/run_core_tests.sh: each artifact's hash, and the hash with repair 1's spellings undone.  twins.py PCREC WORKDIR"""
import hashlib,os,re,subprocess,sys
sys.path.insert(0,os.path.dirname(os.path.realpath(__file__)));import sweep as W
exe,D=sys.argv[1:];os.makedirs(D,exist_ok=True);os.chdir(D)
AB=re.compile(rb"(\(abi |\.abi = |PCREC_RX_ABI_H \+ 0\) != |#define PCREC_RX_ABI_H )[0-9]+")
for fl in '-fno-long-lookaround-dfa','-fprefilter':
    for p in '(?<=ab)c','(?<=a|bc)c':
        subprocess.run([exe,fl,'--features','lookaround','-p','rx','--pattern',p,'-o','a.c'],check=True,capture_output=True)
        T=[open(f,'rb').read() for f in ('a.c','a.h')];U=[W.undo(t.decode('latin-1')).encode('latin-1') for t in T]
        print(fl,p,*(hashlib.sha256(b''.join(AB.sub(rb'\1N',x) for x in X)).hexdigest()[:16] for X in (T,U)),sum(a!=b for t,u in zip(T,U) for a,b in zip(t.split(b'\n'),u.split(b'\n'))),'lines')
