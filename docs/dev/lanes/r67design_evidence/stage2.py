"""r67 prototype census, stage 2 (THROWAWAY): over stage 1's rows (a.c = main's default D, r.c = the R-67 text R):
  TOK   clang -E -P (arm64 and -target x86_64) of D and R: the same C tokens (clang takes the #else arm = today's loop)
  GTOK  gcc-16 -E -P of D and R: tokens differ (gcc takes the one loop)
  MC    machine code, objdump -d, addresses and branch-target offsets cut: clang arm64 O2/O3, clang x86 O2/O3 (R == D
        expected), gcc-16 O2/O3 (R != D expected: the movers)
  WARN  gcc-16 -O2 -Wall -Wextra -Wshadow over R: the warnings by kind
  ANS   find-all answers over made subjects: gcc D (today's text under gcc: what the deny row gives), gcc R (one loop),
        clang R (today's loop), clang -U__clang__ R (the one loop forced under clang), gcc -U__GNUC__ R (today's loop
        forced under gcc by the preprocessor), all equal
python3 stage2.py DIR [every] [ids..]"""
import os, re, sys, json, subprocess, random, struct
from concurrent.futures import ThreadPoolExecutor
DIR = sys.argv[1]; EVERY = int(sys.argv[2]) if len(sys.argv) > 2 else 1
PROTO = os.path.dirname(os.path.abspath(__file__))
X86 = ['/usr/bin/clang', '-target', 'x86_64-apple-macos']
ARM = ['/usr/bin/clang']
GCC = ['gcc-16']
TOKRE = re.compile(r'[A-Za-z_]\w*|0[xX][0-9a-fA-F]+[uUlL]*|\d+[uUlL]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|->|\+\+|--|<<=|>>=|<<|>>|<=|>=|==|!=|&&|\|\||[-+*/%&|^]=|\S')


def sh(a, cwd, t=120):
    r = subprocess.run(a, cwd=cwd, capture_output=True, timeout=t)
    return r.returncode, r.stdout.decode('latin-1'), r.stderr.decode('latin-1')


def toks(cc, f, d, extra=()):
    rc, o, e = sh(cc + list(extra) + ['-E', '-P', f], d)
    return TOKRE.findall(o) if rc == 0 else None


def dis(cc, f, d, lv, tag):
    o = '%s/%s.o' % (d, tag)
    rc, _, e = sh(cc + ['-O%d' % lv, '-w', '-c', '-o', o, f], d)
    if rc: return None
    rc, out, _ = sh(['objdump', '-d', '--no-show-raw-insn', o], d)
    L = []
    for l in out.splitlines()[2:]:
        l = re.sub(r'^\s*[0-9a-f]+:\s*', '', l)
        l = re.sub(r'0x[0-9a-f]+ <([^>+]+)(\+0x[0-9a-f]+)?>', r'<\1>', l)
        L.append(l)
    return '\n'.join(L)


def subjects(pat, seed, path):
    R = random.Random(seed)
    al = sorted(set(c for c in pat if 32 <= c < 127)) or [97]
    base = list(b'abcdefghijklmnopqrstuvwxyz0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ .,;:!?-_()[]{}<>=+*/\\\'"@#$%^&|~`\n\t')
    prose = b'The quick brown fox, 1234 jumps over the lazy dog: 2024-12-30 at 10:45; see http://x.org/a?b=c. '
    S = [b'', prose, prose * 20]
    for i in range(400):
        n = R.choice([1, 2, 3, 5, 8, 13, 21, 40, 80, 200]) if i < 380 else R.randint(1000, 4096)
        mix = R.random()
        S.append(bytes(R.choice(al) if R.random() < mix else R.choice(base) for _ in range(n)))
    S.append(bytes(range(256)))
    with open(path, 'wb') as f:
        for s in S: f.write(struct.pack('<I', len(s)) + s)


def row(x):
    i = x['id']; d = os.path.join(DIR, i); r = dict(id=i)
    for cc, nm in ((ARM, 'arm'), (X86, 'x86')):
        a, b = toks(cc, 'a.c', d), toks(cc, 'r.c', d)
        r['tok_' + nm] = 'na' if a is None or b is None else ('eq' if a == b else 'DIFF')
    a, b = toks(GCC, 'a.c', d), toks(GCC, 'r.c', d)
    r['tok_gcc'] = 'na' if a is None or b is None else ('eq' if a == b else 'diff')
    for cc, nm in ((ARM, 'arm'), (X86, 'x86'), (GCC, 'gcc')):
        for lv in (2, 3):
            A, B = dis(cc, 'a.c', d, lv, 'A_%s%d' % (nm, lv)), dis(cc, 'r.c', d, lv, 'R_%s%d' % (nm, lv))
            r['mc_%s%d' % (nm, lv)] = 'na' if A is None or B is None else ('eq' if A == B else 'moved')
    rc, _, e = sh(GCC + ['-O2', '-Wall', '-Wextra', '-Wshadow', '-c', '-o', 'W.o', 'r.c'], d)
    rc0, _, e0 = sh(GCC + ['-O2', '-Wall', '-Wextra', '-Wshadow', '-c', '-o', 'W0.o', 'a.c'], d)
    k = lambda e: sorted(set(re.findall(r'\[(-W[\w-]+)\]', e)))
    r['warn_r'] = k(e); r['warn_a'] = k(e0)
    # answers
    pat = re.search(rb'Pattern: (.*?) \*/', open(d + '/a.c', 'rb').readline())
    subjects(pat[1] if pat else b'x', i, d + '/subj.bin')
    os.system('cp %s/driver.c %s/driver.c' % (PROTO, d))
    arms = {'gccD': (GCC, 'a.c', []), 'gccR': (GCC, 'r.c', []), 'clangR': (ARM, 'r.c', []),
            'clangR_forced': (ARM, 'r.c', ['-U__clang__']), 'gccR_forced': (GCC, 'r.c', ['-U__GNUC__'])}
    ans = {}
    for k2, (cc, f, ex) in arms.items():
        rc, _, e = sh(cc + ['-O2', '-w'] + ex + ['-o', 'x_' + k2, 'driver.c', f], d)
        if rc: ans[k2] = 'NOBUILD ' + e[:120]; continue
        rc, o, e = sh(['timeout', '60', './x_' + k2, 'subj.bin'], d, 90)
        ans[k2] = o.strip() if rc == 0 else 'RC%d' % rc
    r['ans'] = ans
    r['ans_eq'] = len(set(ans.values())) == 1 and not any(v.startswith(('NOBUILD', 'RC')) for v in ans.values())
    # forced arms really took the other loop: count the one loop's pointer bound in their preprocessed text
    r['forced_check'] = (len(re.findall(r'_l; ', sh(ARM + ['-U__clang__', '-E', '-P', 'r.c'], d)[1])) > 0,
                         len(re.findall(r'_l; ', sh(GCC + ['-U__GNUC__', '-E', '-P', 'r.c'], d)[1])) == 0)
    return r


if __name__ == '__main__':
    S1 = json.load(open(DIR + '/stage1.json'))
    rows = [x for x in S1 if x.get('sites')]
    if len(sys.argv) > 3: rows = [x for x in rows if x['id'] in sys.argv[3:]]
    rows = rows[::EVERY]
    with ThreadPoolExecutor(8) as P: R = list(P.map(row, rows))
    json.dump(R, open(DIR + '/stage2_%d.json' % EVERY, 'w'), indent=0)
    from collections import Counter
    for k in ('tok_arm', 'tok_x86', 'tok_gcc', 'mc_arm2', 'mc_arm3', 'mc_x862', 'mc_x863', 'mc_gcc2', 'mc_gcc3'):
        print(k, dict(Counter(r[k] for r in R)))
    print('answers equal', sum(r['ans_eq'] for r in R), 'of', len(R))
    print('forced arms took the other loop', Counter(r['forced_check'] for r in R))
    print('warnings R', Counter(w for r in R for w in r['warn_r']), 'warnings D', Counter(w for r in R for w in r['warn_a']))
    for r in R:
        if not r['ans_eq'] or 'DIFF' in (r['tok_arm'], r['tok_x86']) or r['mc_arm2'] == 'moved' or r['mc_x862'] == 'moved':
            print('ATTN', r['id'], {k: v for k, v in r.items() if k != 'ans'}, r['ans'])
