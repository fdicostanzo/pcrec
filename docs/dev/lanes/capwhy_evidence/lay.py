"""capwhy: the arms of each pattern, one change each, timed over L code layouts.   lay.py build L | run | read
Every arm is the emitted C under its own prefix; a layout links the SAME objects with a pad of nops before each arm, in a drawn link order, and the driver takes the arms in a drawn order (caretwhy_evidence/null2.py's method). Figures are the MEAN over the layouts.
 off    today (build/pcrec)          off2  the same text again: the null arm
 on     --harness=vm-free-search     nc    --no-captures
 son, soff  on and off compiled with -fno-tree-slp-vectorize: the two halves of a span are stored one by one
 sep    on, an empty asm between group 0's two writes and the groups' writes: only the merging across that line is stopped
 ncv    nc, group 0's pair stored by one 16-byte store, written by hand: the reverse control
 tab    on, the byte loop's test read from a 256-byte table      stab  tab and son
 apart  on, an empty asm after the byte loop (findwhy's arm B): gcc cannot join its step with the near-miss step
 nolen  on, without the "fewer bytes left than the match needs" test inside the scan loop
 seedk  on, the start state after a skip is the constant it always is (the skip has compared the bytes the lookbehind asks)
 own    on, the byte loop moved unchanged into an always-inline function with its own cursor (what D240 asks)
 sseedk seedk and son
 peek   on, a landmark whose previous byte is not the required '-' is passed over by one compare, before the reverse walk
 jump   on, an empty asm in one arm of "back up W bytes from the needed byte, else stay": gcc must branch where it wrote a conditional move
 walk   on, its two memchr streams replaced by a byte loop on the same two bytes
 lmk    nc (the landmark walk) with the groups filled as on fills them"""
import collections,os,random,re,shutil,statistics as st,subprocess,sys
H=os.path.dirname(os.path.abspath(__file__));W=H.split('/docs/')[0];O='/var/tmp/pcrec-pcrec/scratch/capwhy/lay'
T='/var/tmp/pcrec-pcrec/scratch/mgr/capspeed/w'
P=collections.OrderedDict([(8,r'(\bfoo\b)'),(9,'(a(b(c)d)e)'),(13,r'\b(cat|dog)\b'),(15,'(dog|cat|bird|fish)'),(25,'(cat|car|carpet|dog|do)'),(26,'(ab|cd)(ef|gh)'),(29,'((?<=foo)bar)'),(30,r'(\p{Lowercase}+)(\p{Uppercase})'),(34,r'(\d+)-x'),(36,r'\b(\d{4})\b'),(37,'([^a-z ])'),(38,r'([.!?])\s'),(40,'((?<=abc)z)'),(41,r'([+-])\d'),(42,'(b|c)'),(43,'(cat|dog)(s|es)'),(44,'((?:a|aq)(?:xy){0,4}q)'),(45,'(a|bc|de)[a-z]{8}.q')])
K40='15'
DENSE={40:'abcz',41:'-- -7--',42:'b',43:'cats',44:'aq',45:'abcdefghiqq'}   # wide.py's subjects
def truth(t):
    e=re.sub(r'\w+_s\[\w+_c\]','x',t).replace('&&',' and ').replace('||',' or ');assert re.fullmatch(r'[x0-9()<>= andor]*',e),e
    return [int(bool(eval(e,{'x':x}))) for x in range(256)]
def one(src,old,new,n=1):
    assert src.count(old)==n,(old,src.count(old));return src.replace(old,new)
def arms(i,s):
    A={'off':s['off'],'off2':s['off'].replace('off_','off2_').replace('OFF_','OFF2_'),'on':s['on'],'nc':s['nc']};F={}
    ren=lambda x,a,b:re.sub(r'\b%s_'%a.upper(),b.upper()+'_',re.sub(r'\b%s_'%a,b+'_',x))
    A['son']=ren(s['on'],'on','son');F['son']='-fno-tree-slp-vectorize'
    m=re.search(r'if \(capture_spans\) \{ (capture_spans\[0\]\[0\] = \(ptrdiff_t\)([^;]*); capture_spans\[0\]\[1\] = \(ptrdiff_t\)([^;]*);) \}',s['nc'])
    v=ren(s['nc'],'nc','ncv')
    x=ren(s['on'],'on','sep');A['sep'],k=re.subn(r'(if \(capture_spans\) \{ capture_spans\[0\]\[0\] = [^\n]*)(\n\s*if \(capture_spans\) \{\n)',r'\1\2__asm__("" : : : "memory");\n',x);assert k,i
    A['soff']=ren(s['off'],'off','soff');F['soff']='-fno-tree-slp-vectorize'
    A['ncv']=v.replace(m[1],'_mm_storeu_si128((__m128i*)capture_spans[0], _mm_set_epi64x((long long)(%s),(long long)(%s)));'%(m[3],m[2])).replace('#include <string.h>','#include <string.h>\n#include <emmintrin.h>',1)
    if i in(37,38):
        x=ren(s['on'],'on','tab');m=re.search(r'while \((\w+_c < \w+_n) && !\((.*?)\)\) (\w+_c)\+\+;(?= if \()',x)
        x=x[:m.start()]+'{ static const unsigned char tw[256] = {%s}; while (%s && !tw[%s[%s]]) %s++; }'%(','.join(map(str,truth(m[2]))),m[1],m[3][:-1]+'s',m[3],m[3])+x[m.end():]
        A['tab']=x;A['stab']=ren(x,'tab','stab');F['stab']=F['son']
    if i in(36,37,38):
        x=ren(s['on'],'on','own');m=re.search(r'while \((\w+)_c < \w+_n && !\((.*?)\)\) \w+_c\+\+;(?= if \()',x);h='static inline __attribute__((always_inline)) size_t own_walk(const unsigned char *s, size_t n, size_t c)\n{\n    while (c < n && !(%s)) c++;\n    return c;\n}\n'%m[2].replace(m[1]+'_s','s').replace(m[1]+'_c','c')
        x=x[:m.start()]+'%s_c = own_walk(%s_s, %s_n, %s_c);'%((m[1],)*4)+x[m.end():];A['own']=x.replace('static int own_prefilter(',h+'static int own_prefilter(',1);assert A['own'].count('own_walk')==2
    if i==36:
        x=ren(s['on'],'on','apart');m=re.search(r'while \((\w+_c) < [^;]*?\) \w+_c\+\+;(?= if \()',x);A['apart']=x[:m.end()]+' __asm__("" : "+r"(%s));'%m[1]+x[m.end():]
    if i==34:
        a='landmark_position = (size_t)((const unsigned char *)q - subject);\n';A['peek']=one(ren(s['on'],'on','peek'),a,a+'        if (landmark_position <= search_from || subject[landmark_position - 1] != 45) { landmark_position++; continue; }\n')
    if i in(13,43,44,45):A['nolen'],k=re.subn(r'            if \(subject_length - scan_position < \d+ULL\) return 0;\n','',ren(s['on'],'on','nolen'));assert k==1
    if i in(43,44,45):A['jump']=one(ren(s['on'],'on','jump'),'    } else\n        handoff_position = search_from;','    } else { __asm__(""); handoff_position = search_from; }')
    if i in(41,42):
        x=ren(s['on'],'on','walk');m=re.search(r'if \((\w+)_ha < \w+_c\) .*?\w+_c = \w+_ha < \w+_hb \? \w+_ha : \w+_hb;',x);b=re.findall(r'_s\[\w+_h[ab]\] == (\d+)',m[0]);assert len(b)==2
        A['walk']=x[:m.start()]+'while (Q_c < Q_n && !(Q_s[Q_c] == %s || Q_s[Q_c] == %s)) Q_c++;'.replace('Q',m[1])%tuple(b)+x[m.end():]
    if i==40:
        x=ren(s['on'],'on','seedk');x,k=re.subn(r'handoff_position \? seedk_forward_primed_seed_state\[[^;]*;','%s;'%K40,x);assert k==1
        x,k=re.subn(r'scan_position \? seedk_forward_primed_seed_state\[[^;]*;','%s;'%K40,x);assert k==1
        A['seedk']=one(x,'    unsigned forward_prime_row = seedk_prime_fwd(subject, subject_length, handoff_position);\n','');A['sseedk']=ren(A['seedk'],'seedk','sseedk');F['sseedk']=F['son']
    if i==29:
        x=ren(s['on'],'on','seedk');a='forward_state = handoff_position ? seedk_forward_primed_seed_state[forward_prime_row * 6 + seedk_forward_byte_class[subject[handoff_position - 1]]] : 0;'
        b='scan_position ? seedk_forward_primed_seed_state[seedk_prime_fwd(subject, subject_length, scan_position) * 6 + seedk_forward_byte_class[subject[scan_position - 1]]] : 0;'
        K='18'   # the seed row of a text that ends in foo
        x=one(x,'    unsigned forward_prime_row = seedk_prime_fwd(subject, subject_length, handoff_position);\n','');x=one(x,a,'forward_state = %s;'%K);A['seedk']=one(x,b,'%s;'%K);A['sseedk']=ren(A['seedk'],'seedk','sseedk');F['sseedk']=F['son']
    if i==30:
        g=lambda q:q[0]+' if (capture_spans) { capture_spans[1][0] = (ptrdiff_t)%s; capture_spans[1][1] = (ptrdiff_t)%s - 1; capture_spans[2][0] = (ptrdiff_t)%s - 1; capture_spans[2][1] = (ptrdiff_t)%s; }'%(q[1],q[2],q[2],q[2])
        A['lmk'],k=re.subn(r'if \(capture_spans\) \{ capture_spans\[0\]\[0\] = \(ptrdiff_t\)(\w+); capture_spans\[0\]\[1\] = \(ptrdiff_t\)(\w+); \}',g,ren(s['nc'],'nc','lmk'));assert k==2
    return A,F
def build(L):
    for i,p in P.items():
        d=f'{O}/{i:02d}';os.makedirs(d,exist_ok=True);s={}
        for a,b,x in(('on','pcrec-harness',['--harness=vm-free-search']),('off','pcrec',[]),('nc','pcrec',['--no-captures'])):
            subprocess.run([f'{W}/build/{b}',*x,'-p',a,'--features','all','-o',f'{d}/{a}.c','--pattern',p],check=True);s[a]=open(f'{d}/{a}.c').read()
        assert re.search(r'ON_VM_SEARCH "dfa"',s['on'])
        A,F=arms(i,s);ks=list(A)
        for a,t in A.items():
            open(f'{d}/{a}.c','w').write(re.sub(r'#include "\w+\.h"',f'#include "{a}.h"',t))
            if a not in s:
                b={'off2':'off','ncv':'nc','lmk':'nc'}.get(a,'on');h=open(f'{d}/{b}.h').read();open(f'{d}/{a}.h','w').write(re.sub(r'\b%s_'%b.upper(),a.upper()+'_',re.sub(r'\b%s_'%b,a+'_',h)))
            subprocess.run(['gcc','-O2','-w',*F.get(a,'').split(),'-c','-I',d,f'{d}/{a}.c','-o',f'{d}/{a}.o'],check=True)
        open(f'{d}/arms.h','w').write('#define ARMS '+' '.join('X(%s,%d)'%(a,2 if a=='lmk' else a not in('nc','ncv')) for a in ks)+'\n')
        subprocess.run(['gcc','-O2','-w','-I',d,'-c',H+'/drv.c','-o',f'{d}/drv.o'],check=True)
        args=[]
        for t in 'ASNF':
            f=f'{T}/{i:02d}/{t}.txt'
            if i in DENSE:
                if t in 'AS':continue
                f=f'{d}/{t}.src';u=DENSE[i]+' ';open(f,'w').write(u*(4096//len(u)) if t=='F' else open(f'{T}/29/N.txt').read())
            if os.path.exists(f):shutil.copy(f,f'{d}/{t}.txt');args+=[t,f'{d}/{t}.txt']
        if i==38:open(f'{d}/N.txt','w').write(re.sub('[.!?]','',open(f'{T}/29/N.txt').read()));args+=['N',f'{d}/N.txt']
        args+=['I',f'{d}/F.txt']
        open(f'{d}/args','w').write('\0'.join([p]+args))
        for j in range(L):
            R=random.Random(f'{i} {j}');o=ks[:];R.shuffle(o);fs=[]
            for n,a in enumerate(ks):open(f'{d}/p{a}.s','w').write('.text\n.p2align 6\n.skip %d, 0x90\n'%(16*((j+n*(j//4))%4)+64*R.randrange(256)))
            for a in o:fs+=[f'{d}/p{a}.s',f'{d}/{a}.o']
            subprocess.run(['gcc',f'{d}/drv.o',*fs,'-o',f'{d}/x{j}','-lpcre2-8','-z','noexecstack'],check=True)
        r=subprocess.run([f'{d}/x0',p,'0','1',*args],capture_output=True,text=True);print('%02d %-32s arms %s | %s rc %d'%(i,p,' '.join(ks),r.stdout.replace('\n',' ').replace('\t',':'),r.returncode))
    open(O+'/L','w').write(str(L))
def run():
    L=int(open(O+'/L').read())
    with open(O+'/time.tsv','w') as w:
        for j in range(L):
            for i in P:
                d=f'{O}/{i:02d}';p,*a=open(d+'/args').read().split('\0')
                r=subprocess.run(['setarch','-R','taskset','-c','6',f'{d}/x{j}',p,'3',str(j),*a],capture_output=True,text=True);assert not r.returncode,(i,j,r.stdout[-200:])
                w.write(''.join(f'{i}\t{j}\t{l}\n' for l in r.stdout.splitlines()))
def read():
    D=collections.defaultdict(lambda:collections.defaultdict(lambda:collections.defaultdict(list)))
    for l in open(O+'/time.tsv'):
        i,j,t,a,ns=l.split('\t');D[int(i),t][a][j].append(float(ns))
    nul=[]
    for (i,t),d in D.items():
        m={a:[min(x) for x in e.values()] for a,e in d.items()};f=lambda a:st.mean(m[a]);nul.append(abs(f('off2')/f('off')-1))
        print('%-31s %s | '%(P[i],t)+'  '.join('%s %.1f (%.1f-%.1f)'%(a,f(a),min(x),max(x)) for a,x in m.items())+' | on/off %.2f on/nc %.2f off2/off %.2f'%(f('on')/f('off'),f('on')/f('nc'),f('off2')/f('off')))
    nul.sort();print('null arm: %d cells, median %.1f %%, largest %.1f %%'%(len(nul),100*nul[len(nul)//2],100*nul[-1]))
if __name__=='__main__':{'build':lambda:build(int(sys.argv[2])),'run':run,'read':read}[sys.argv[1]]()
