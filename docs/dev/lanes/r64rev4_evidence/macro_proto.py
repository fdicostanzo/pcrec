#!/usr/bin/env python3
"""r64rev4: THE MACRO FORM of the window search's byte walk, made BY HAND from
today's artifacts (walk_vector.md rev 4 §3.4), and its two proofs on this Mac.
Throwaway text, never kit text. No timing.

Per pattern (ROWS below, ~20 of different site classes) it compiles TODAY's
artifact (the base build, no walk function: main 3a139fb2d) and writes, from
that one file:
  off.c  today's artifact, as emitted;
  mac.c  rev 4's DEFAULT form: the walk piece P (B-walk's `while (..) C++; `
         or B-walk-table's `{ size_t K = C; while (..) K++; C = K; } `),
         moved BYTE FOR BYTE into one file-scope line
             #define <UP>_MF<h>_WV(<H>s, <H>n, <H>c) P
         written where E-find's define writes (ahead of the matcher), and the
         piece in the statement replaced by `<UP>_MF<h>_WV(<H>s, <H>n, <H>c) `
         (no `;`: the body is the row's find text whole, its own `;` or `}`
         included). The parameters ARE the site's names and so are the
         arguments: no parentheses (rev 4's choice 3);
  fn.c   the CONTROL arm, rev 4's vector-level shape with no level rendered:
         mac.c plus, after the #define, the always-inline pair `<H>wv__body`
         (whose statement is the macro's use) and its selector `<H>wv`, then
         `#undef` and `#define <UP>_MF<h>_WV(..) <H>c = <H>wv(..);` (the
         redefinition rev 4 §3.4.4 writes under a vector level);
  a1.c   U2's function form exactly (r64cut_evidence/a1_census.py's splice
         of today's piece; walk_vector.md rev 3.1 §3.4.1-2).
PROOF 1 (tokens): `CC -E -P` of off and mac give the same C token stream,
  and so do fn and a1 (the control arm IS U2's function after preprocessing).
PROOF 2 (machine code): `objdump -d --no-show-raw-insn`, addresses cut, of
  `CC -O<l> -w -fPIC -c` objects: mac against off, and fn against off (the
  control, which must move where U2's census said it moves), at gcc-16 and
  Apple clang, -O2 and -O3.
Also: mac.c compiles warning-free at -Wall -Wextra -Wshadow -Werror (gcc-16).

Usage: macro_proto.py PCREC OUTDIR U2CENSUS_TSV  (prints one TSV row a pattern)
"""
import os, re, subprocess, sys

PC, OUT, CEN = sys.argv[1:4]
CCS = [('gcc-16', 'gcc'), ('clang', 'cla')]
LEVELS = ('O2', 'O3')

# (id, u2time id or '-', args, pattern): the classes named in the report
ROWS = [
    ('p01', 'n0527', ['--no-captures'], r'\d{8}'),
    ('p02', 'n0529', ['--no-captures'], r'([.!?])\s'),
    ('p03', 'n0530', ['--no-captures'], r'([[:upper:]]{2})\b'),
    ('p04', 'n0533', ['--no-captures'], r'\d{16}'),
    ('p05', 'n0534', ['--no-captures'], r'([^a-z ])'),
    ('p06', 'n0535', ['--no-captures'], r'[aeiou0-9_]{2}[A-Z]'),
    ('p07', 'n0532', ['--no-captures'], r'[A-Za-z0-9]'),
    ('p08', 'c0068', [], r'\w*\b\w'),
    ('p09', 'c0069', [], r'[a-z]*\b[0-9]'),
    ('p10', 'c0071', [], r'\W*(?<!\W)\w'),
    ('p11', 'c0124', [], r'(?<![a-c])\d'),
    ('p12', 'c0406', [], r'(*UCP)\w\d\w\D'),
    ('p13', 'c80468', ['-e', 'utf8'], r'[a-z]*\b[0-9]'),
    ('p14', 'c80492', ['-e', 'utf8'], r'\b\w'),
    ('p15', 'c0087', [], r'[^\p{L}]'),
    ('p16', 'c0002', [], r'a|b|c|d|e'),
    ('p17', 'n0548', ['--no-captures'], r'[ab0-9][0-9]{2}'),
    ('p18', 'n0553', ['--no-captures'], r'[A-Fa-f](?=[0-9])'),
    ('p19', 'n0604', ['--no-captures'], r'[!#$%&*+/=?^]'),
    ('p20', 'c0084', [], r'[aeiou0-9_]{2}[A-Z]'),
    ('p21', 'c0106', [], r'(*UCP)(?i)[[:lower:]]'),
    ('p22', '-', ['--no-captures'], r'(?<=[!?])[a-z]{3}'),
    ('p23', '-', ['--no-captures', '-i'], r'(?<=\d)[A-Z][a-z]{2}'),
]

WALK = re.compile(r'while \((rx_mf(\d+))_c( [+-] \d+)? < rx_mf\d+_n && !\(.*?\)\) rx_mf\d+_c\+\+; ')
TABW = re.compile(r'\{ size_t (rx_mf(\d+))_k = rx_mf\d+_c; while \(rx_mf\d+_k( [+-] \d+)? < rx_mf\d+_n && '
                  r'!rx_mf\d+_st\[rx_mf\d+_s\[rx_mf\d+_k(?: [+-] \d+)?\]\]\) rx_mf\d+_k\+\+; '
                  r'rx_mf\d+_c = rx_mf\d+_k; \} ')
DEFPOINT = '\n#ifndef __has_attribute\n'
TOK = re.compile(r'''\s*(?:([A-Za-z_]\w*)|(\.?\d(?:[eEpP][+-]|[\w.])*)|("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|'''
                 r'''(<<=|>>=|\.\.\.|->|\+\+|--|<<|>>|<=|>=|==|!=|&&|\|\||[-+*/%&|^!=<>]=|##|[^\s]))''')


def tokens(path, cc):
    r = subprocess.run([cc, '-E', '-P', '-w', '-I', os.path.dirname(path), path], capture_output=True, text=True,
                       encoding='latin-1')
    if r.returncode:
        return None
    return [m.group(0).strip() for m in TOK.finditer(r.stdout) if m.group(0).strip()]


def dis(o):
    t = subprocess.run(['objdump', '-d', '--no-show-raw-insn', o], capture_output=True, text=True).stdout
    return [re.sub(r'^\s*[0-9a-f]+:\s*', '', l) for l in t.splitlines()[2:]]


def splice(src):
    """off -> (mac, fn, a1, form, d)."""
    hits = [(m, 'cmp') for m in WALK.finditer(src)] + [(m, 'tab') for m in TABW.finditer(src)]
    assert len(hits) == 1, f'{len(hits)} walk pieces'
    m, form = hits[0]
    h = m.group(1)                                    # rx_mf<h>
    S, N, C = h + '_s', h + '_n', h + '_c'
    up = h.upper() + '_WV'                            # RX_MF<h>_WV
    fn = h + '_wv'
    piece = m.group(0)
    params = f'{S}, {N}, {C}'
    define = f'#define {up}({params}) {piece}\n'
    use = f'{up}({params}) '
    at = src.rfind(DEFPOINT, 0, m.start())
    assert at > 0, 'no define point'
    at += 1
    mac = src[:at] + define + src[at:m.start()] + use + src[m.end():]
    sig = f'(const unsigned char *{S}, size_t {N}, size_t {C})'
    pair = (f'static inline __attribute__((always_inline, unused)) size_t {fn}__body{sig}\n'
            f'{{\n    {use}\n    return {C};\n}}\n\n'
            f'static inline __attribute__((always_inline)) size_t {fn}{sig}\n'
            f'{{\n    return {fn}__body({params});\n}}\n\n'
            f'#undef {up}\n#define {up}({params}) {C} = {fn}({params});\n')
    fnc = src[:at] + define + pair + src[at:m.start()] + use + src[m.end():]
    a1pair = (f'static inline __attribute__((always_inline, unused)) size_t {fn}__body{sig}\n'
              f'{{\n    {piece}\n    return {C};\n}}\n\n'
              f'static inline __attribute__((always_inline)) size_t {fn}{sig}\n'
              f'{{\n    return {fn}__body({params});\n}}\n\n')
    a1 = src[:at] + a1pair + src[at:m.start()] + f'{C} = {fn}({params}); ' + src[m.end():]
    d = (m.group(3) or ' + 0').replace(' ', '')
    return mac, fnc, a1, form, str(int(d))


def main():
    os.makedirs(OUT, exist_ok=True)
    u2 = {}
    for l in open(CEN):
        r = l.rstrip('\n').split('\t')
        if len(r) > 8 and r[0].startswith('Darwin'):
            u2[(r[3], r[1][:3], r[2])] = r[8]
    cols = [f'{t}{l}' for _, t in CCS for l in LEVELS]
    print('id\tu2id\tform\td\ttok_mac\ttok_fn_a1\tstrict\t' + '\t'.join(f'mac_{c}' for c in cols) + '\t' +
          '\t'.join(f'fn_{c}' for c in cols) + '\t' + '\t'.join(f'u2_{c}' for c in cols) + '\tpattern')
    for i, u2id, args, pat in ROWS:
        d = f'{OUT}/{i}'
        os.makedirs(d, exist_ok=True)
        r = subprocess.run([PC, '-p', 'rx', '--features', 'all', *args, '-o', f'{d}/off.c', '--pattern', pat],
                           capture_output=True)
        if r.returncode:
            print(f'{i}\t{u2id}\tCOMPILE\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t{pat}')
            continue
        src = open(f'{d}/off.c', encoding='latin-1').read()
        try:
            mac, fnc, a1, form, dd = splice(src)
        except AssertionError as e:
            print(f'{i}\t{u2id}\tSHAPE:{e}\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t{pat}')
            continue
        for v, t in (('mac', mac), ('fn', fnc), ('a1', a1)):
            open(f'{d}/{v}.c', 'w', encoding='latin-1').write(t)
        tk = {}
        for cc, _ in CCS:
            tk[cc] = {v: tokens(f'{d}/{v}.c', cc) for v in ('off', 'mac', 'fn', 'a1')}
        tok_mac = all(tk[cc]['off'] is not None and tk[cc]['off'] == tk[cc]['mac'] for cc, _ in CCS)
        tok_fn = all(tk[cc]['fn'] is not None and tk[cc]['fn'] == tk[cc]['a1'] for cc, _ in CCS)
        st = subprocess.run(['gcc-16', '-O2', '-std=gnu11', '-Wall', '-Wextra', '-Wshadow', '-Werror', '-fPIC', '-c',
                             '-o', f'{d}/strict.o', f'{d}/mac.c'], capture_output=True, text=True)
        same = {}
        for cc, t in CCS:
            for lv in LEVELS:
                obj = {}
                for v in ('off', 'mac', 'fn'):
                    o = f'{d}/{v}.{t}{lv}.o'
                    rc = subprocess.run([cc, f'-{lv}', '-w', '-fPIC', '-c', '-o', o, f'{d}/{v}.c']).returncode
                    obj[v] = dis(o) if rc == 0 else None
                same[('mac', t + lv)] = 'eq' if obj['mac'] is not None and obj['mac'] == obj['off'] else 'MOVED'
                same[('fn', t + lv)] = 'eq' if obj['fn'] is not None and obj['fn'] == obj['off'] else 'moved'
        u2c = [u2.get((u2id, t, lv), '-') for _, t in CCS for lv in LEVELS]
        print(f'{i}\t{u2id}\t{form}\t{dd}\t{"eq" if tok_mac else "DIFF"}\t{"eq" if tok_fn else "DIFF"}\t'
              f'{"ok" if st.returncode == 0 else "FAIL"}\t' +
              '\t'.join(same[('mac', c)] for c in cols) + '\t' + '\t'.join(same[('fn', c)] for c in cols) + '\t' +
              '\t'.join(u2c) + f'\t{pat}')
        sys.stdout.flush()


main()
